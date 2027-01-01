"""
=== panedrone: the ruler -- COCO AP of checkpoints on a labelled set of real plans (COCO JSON + images): bbox AP and
poly AP (the polygon of the mask, what a client draws), overall and per class. Ground truth: an object's
polygon, or the rectangle of a bbox-only object. Classes are matched by name; other categories are ignored.

Wall ends (the last columns): every elongated axis-aligned ground-truth wall (length >= 3 x thickness) is matched to
the predicted wall (score >= 0.5) with the best box IoU (>= 0.3); at each of its two ends the signed error along the
wall is measured in wall thicknesses (+ the prediction runs past the end, - it stops short). Printed: the share of
ends more than one thickness over / under, for all walls and for long ones (longer than 0.15 of the image side,
where the error is largest). AP hardly sees this: a 700 px wall 30 px too long still has IoU 0.95.

    python tools/inference/eval_coco.py GT.json IMAGES_DIR e130=runs/x/e130.pt e140=runs/x/e140.pt \
        [--only files.txt] [--merge-f] [--save preds_eval]
    python tools/inference/eval_coco.py GT.json IMAGES_DIR runs/x      (every eNNN.pt of the run, docs/adr/0015)

--only     : a text file with image file names to evaluate (one per line); default: every image of GT.json on disk
--merge-f  : door-f counted as door2 in ground truth and predictions
--no-upscale: a request smaller than the model input goes in at its own size (torchvision would scale it up to the
             input side, blurring a small drawing); bigger ones are scaled down as usual
--shrink N : test on small requests -- every image is first downscaled (INTER_AREA) to the longest side N; the
             predictions are mapped back to the original pixels, so the ground truth is unchanged
--save     : keep each checkpoint's predictions as <dir>/<name>.json (image_id, category_name, score, bbox, poly)
"""
import argparse
import contextlib
import io
import json
import os
import sys

import cv2
import numpy as np
import torch
from pycocotools import mask as mask_util
from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import model as mdl  # noqa: E402
import paths  # noqa: E402
import plan_io  # noqa: E402


def ground_truth(path, images_dir, only, merge_f):
    d = json.load(open(path))
    names = {c["id"]: c["name"] for c in d["categories"]}
    classes = [c for c in plan_io.CLASSES if not (merge_f and c == "door-f")]
    keep = {im["id"]: im for im in d["images"]
            if os.path.exists(os.path.join(images_dir, im["file_name"])) and (only is None or im["file_name"] in only)}
    anns = []
    for a in d["annotations"]:
        n = names[a["category_id"]]
        if merge_f and n == "door-f":
            n = "door2"
        if n == "h-wall":  # docs/adr/0001: a class of its own in training, one "wall" on the ruler and at the output
            n = "wall"
        if a["image_id"] not in keep or n not in classes:
            continue
        seg = a.get("segmentation")
        if not isinstance(seg, list) or not seg or not isinstance(seg[0], list):
            x, y, w, h = a["bbox"]
            seg = [[x, y, x + w, y, x + w, y + h, x, y + h]]
        if n in plan_io.REGION_CLASSES:  # docs/adr/0105: region against region, a label of lines or of the sector
            seg = [plan_io.region(np.concatenate([np.asarray(p, float) for p in seg]))]
        anns.append({"id": len(anns) + 1, "image_id": a["image_id"], "category_id": classes.index(n) + 1,
                     "bbox": a["bbox"], "area": float(a["bbox"][2] * a["bbox"][3]), "iscrowd": 0,
                     "segmentation": seg})
    gt = COCO()
    gt.dataset = {"images": list(keep.values()), "annotations": anns,
                  "categories": [{"id": i + 1, "name": c} for i, c in enumerate(classes)]}
    with contextlib.redirect_stdout(io.StringIO()):
        gt.createIndex()
    return gt, classes


def predict(ckpt, gt, images_dir, device, no_upscale=False, shrink=0, progress=0):
    net, size, epoch = mdl.load(ckpt, device, score_thresh=0.05)
    out = []
    n = len(gt.imgs)
    for k, (iid, im) in enumerate(gt.imgs.items(), 1):
        if progress and (k % progress == 0 or k == n):
            print(f"  {os.path.basename(str(ckpt))}: {k}/{n} images", flush=True)
        bgr = cv2.imread(os.path.join(images_dir, im["file_name"]), cv2.IMREAD_COLOR)
        f = 1.0
        if shrink and max(bgr.shape[:2]) > shrink:
            f = shrink / max(bgr.shape[:2])
            bgr = cv2.resize(bgr, (round(bgr.shape[1] * f), round(bgr.shape[0] * f)), interpolation=cv2.INTER_AREA)
        g, s = plan_io.prepare(bgr, size, net.colour, up=not net.pad, neg=net.neg)
        s *= f
        if no_upscale:  # min_size / max_size of the request itself == scale 1 inside the model
            net.transform.min_size, net.transform.max_size = (min(g.shape[:2]),), max(g.shape[:2])
        x = torch.from_numpy(plan_io.chw(g)).to(device)
        with torch.no_grad():
            r = net([x])[0]
        for lab, sc, box, m in zip(r["labels"].cpu(), r["scores"].cpu(), r["boxes"].cpu().numpy(),
                                   r["masks"].cpu().numpy()[:, 0]):
            x1, y1, x2, y2 = (box / s).tolist()
            cls = plan_io.out_class(net.class_names[int(lab) - 1])
            poly = plan_io.mask_poly(m >= 0.5, cls if cls in plan_io.REGION_CLASSES else None)
            poly = [x1, y1, x2, y1, x2, y2, x1, y2] if poly is None else (np.asarray(poly) / s).tolist()
            out.append({"image_id": iid, "category_name": cls,
                        "score": float(sc),
                        "bbox": [x1, y1, x2 - x1, y2 - y1], "poly": [float(v) for v in poly]})
    return out, epoch


def coco_ap(gt, preds, classes, typ):
    cat = {c: i + 1 for i, c in enumerate(classes)}
    res = []
    for p in preds:
        if p["category_name"] not in cat:
            continue
        r = {"image_id": p["image_id"], "category_id": cat[p["category_name"]], "score": p["score"]}
        if typ == "bbox":
            r["bbox"] = p["bbox"]
        else:
            im = gt.imgs[p["image_id"]]
            rle = mask_util.merge(mask_util.frPyObjects([p["poly"]], im["height"], im["width"]))
            rle["counts"] = rle["counts"].decode()
            r["segmentation"] = rle
        res.append(r)
    present = [cat[c] for c in classes if gt.getAnnIds(catIds=[cat[c]])]
    with contextlib.redirect_stdout(io.StringIO()):
        e = COCOeval(gt, gt.loadRes(res) if res else COCO(), typ)
        e.params.catIds, e.params.maxDets = present, [1, 10, 400]
        e.evaluate()
        e.accumulate()
    pr = e.eval["precision"][:, :, :, 0, -1]  # IoU x recall x class
    m = lambda x: float(np.mean(x[x > -1])) if (x > -1).any() else -1.0
    per = {c: m(pr[0, :, k]) for k, c in enumerate(c for c in classes if cat[c] in present)}  # AP50 per class
    return m(pr), m(pr[0]), per


END_SCORE, END_IOU, LONG = 0.5, 0.3, 0.15


def _axis_box(poly):
    p = np.asarray(poly, np.float64).reshape(-1, 2)
    return (*p.min(0), *p.max(0))


def _box_iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0


def wall_ends(gt, preds, classes):
    """-> share of wall ends over / under by more than one thickness: (all over, all under, long over, long under)"""
    by_img = {}
    for p in preds:
        if p["category_name"] == "wall" and p["score"] >= END_SCORE:
            by_img.setdefault(p["image_id"], []).append(_axis_box(p["poly"]))
    errs, long_errs = [], []
    for a in gt.loadAnns(gt.getAnnIds(catIds=[classes.index("wall") + 1])):
        x, y, gw, gh = a["bbox"]  # not "segmentation": COCOeval turns it into RLE in place
        g = (x, y, x + gw, y + gh)
        if min(gw, gh) <= 0 or max(gw, gh) < 3 * min(gw, gh) or a["image_id"] not in by_img:
            continue
        b = max(by_img[a["image_id"]], key=lambda c: _box_iou(g, c))
        if _box_iou(g, b) < END_IOU:
            continue
        im = gt.imgs[a["image_id"]]
        if gw >= gh:
            t, ln, e = gh, gw, (g[0] - b[0], b[2] - g[2])
        else:
            t, ln, e = gw, gh, (g[1] - b[1], b[3] - g[3])
        for v in e:
            errs.append(v / t)
            if ln > LONG * max(im["width"], im["height"]):
                long_errs.append(v / t)
    def share(x, over):
        if not x:
            return -1.0
        x = np.asarray(x)
        return float(np.mean(x > 1 if over else x < -1))

    return share(errs, True), share(errs, False), share(long_errs, True), share(long_errs, False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gt")
    ap.add_argument("images")
    ap.add_argument("ckpts", nargs="+", help="name=path.pt, or a run folder: every eNNN.pt in it")
    ap.add_argument("--only")
    ap.add_argument("--merge-f", action="store_true")
    ap.add_argument("--save")
    ap.add_argument("--no-upscale", action="store_true")
    ap.add_argument("--shrink", type=int, default=0)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args()
    a.gt, a.images = paths.expand(a.gt), paths.expand(a.images)  # ${FP_REAL}/... works on Linux and Windows
    only = {l.strip() for l in open(a.only) if l.strip()} if a.only else None
    gt, classes = ground_truth(a.gt, a.images, only, a.merge_f)
    n = {c: len(gt.getAnnIds(catIds=[i + 1])) for i, c in enumerate(classes)}
    print(f"{len(gt.imgs)} images, objects: " + " ".join(f"{c} {k}" for c, k in n.items()))
    print(f"{'model':14s} | bbox AP  AP50 | poly AP  AP50 | poly AP50 per class: " + " ".join(classes)
          + " | wall ends >1T over under, long over under")
    specs = []
    for spec in a.ckpts:
        if "=" not in spec and os.path.isdir(spec):  # a run: its epochs in order
            run = os.path.basename(os.path.normpath(spec))
            specs += [f"{run[-6:]}:{f[:-3]}={os.path.join(spec, f)}" for f in sorted(os.listdir(spec))
                      if f.startswith("e") and f.endswith(".pt")]
        else:
            specs.append(spec)
    for spec in specs:
        name, path = spec.split("=", 1)
        preds, epoch = predict(path, gt, a.images, a.device, a.no_upscale, a.shrink)
        if a.merge_f:
            for p in preds:
                if p["category_name"] == "door-f":
                    p["category_name"] = "door2"
        if a.save:
            os.makedirs(a.save, exist_ok=True)
            json.dump(preds, open(os.path.join(a.save, name + ".json"), "w"))
        b = coco_ap(gt, preds, classes, "bbox")
        p = coco_ap(gt, preds, classes, "segm")
        e = wall_ends(gt, preds, classes)
        print(f"{name:14s} | {b[0]:6.3f} {b[1]:5.3f} | {p[0]:6.3f} {p[1]:5.3f} | "
              + " ".join(f"{p[2].get(c, -1):.2f}" for c in classes)
              + " | " + " ".join(f"{100 * v:4.1f}%" for v in e), flush=True)


if __name__ == "__main__":
    main()
