"""
=== panedrone: label-by-label errors of a checkpoint on a labelled set (made for the synthetic validation set,
docs/adr/0007): what the network misses and what it makes up, with crops to look at.

Every prediction (score >= --score) and every label is rasterised at the image size and matched within its class
(mask IoU >= --iou, greedy by score). What is left is sorted:

  label not matched                    prediction not matched
  - shape:    >= half of it covered by  - shape:    >= half of it on labels of its class (a wall split in
              predictions of its class     two, two windows found as one, a door cut short)
  - confused: >= half of it covered by  - confused: >= half of it on a label of another class
              a prediction of another class
  - miss:     nothing there             - fantasy:  nothing there

"miss" and "fantasy" are the glitches to decide on one by one (label it, or draw negative examples of it); "confused"
and "shape" are mostly between ambiguous drawings and the label rules.

    python tools/training/torch/synth_errors.py data/val_v28/instances_synth.json data/val_v28 runs/x/e200.pt --out errors_v28
        [--score 0.5] [--iou 0.5] [--n 300]

Writes <out>/summary.txt, <out>/errors.json (image, class, kind, box, score) and <out>/<kind>_<n>.jpg sheets of
crops: labels green, predictions red, the object in question thick.
"""
import argparse
import collections
import json
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import eval_coco  # noqa: E402

TILE, PER_SHEET = 320, 24


def raster(poly, h, w):
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.round(np.asarray(poly, np.float64).reshape(-1, 2)).astype(np.int32)], 1)
    return m.astype(bool)


def iou(a, b):
    u = (a | b).sum()
    return (a & b).sum() / u if u else 0.0


def errors_of_image(gts, preds, h, w, thr):
    """gts: [(class, poly)], preds: [(class, poly, score)] -> [(side, class, kind, other, poly, score)]"""
    gm = [raster(p, h, w) for _, p in gts]
    pm = [raster(p, h, w) for _, p, _ in preds]
    matched_g, matched_p = set(), set()
    for pi in sorted(range(len(preds)), key=lambda i: -preds[i][2]):
        best, bi = thr, None
        for gi, (gc, _) in enumerate(gts):
            if gi in matched_g or gc != preds[pi][0]:
                continue
            v = iou(pm[pi], gm[gi])
            if v >= best:
                best, bi = v, gi
        if bi is not None:
            matched_g.add(bi)
            matched_p.add(pi)

    def union(masks, keep):
        u = np.zeros((h, w), bool)
        for m, k in zip(masks, keep):
            if k:
                u |= m
        return u

    out = []
    for gi, (gc, poly) in enumerate(gts):
        if gi in matched_g:
            continue
        a = max(gm[gi].sum(), 1)
        same = (gm[gi] & union(pm, [p[0] == gc for p in preds])).sum() / a
        other = collections.Counter()
        for (pc, _, _), m in zip(preds, pm):
            if pc != gc:
                other[pc] += (gm[gi] & m).sum() / a
        oc, ov = other.most_common(1)[0] if other else (None, 0)
        kind = "shape" if same >= 0.5 else "confused" if ov >= 0.5 else "miss"
        out.append(("label", gc, kind, oc if kind == "confused" else None, poly, None))
    for pi, (pc, poly, sc) in enumerate(preds):
        if pi in matched_p:
            continue
        a = max(pm[pi].sum(), 1)
        same = (pm[pi] & union(gm, [g[0] == pc for g in gts])).sum() / a
        other = collections.Counter()
        for (gc, _), m in zip(gts, gm):
            if gc != pc:
                other[gc] += (pm[pi] & m).sum() / a
        oc, ov = other.most_common(1)[0] if other else (None, 0)
        kind = "shape" if same >= 0.5 else "confused" if ov >= 0.5 else "fantasy"
        out.append(("pred", pc, kind, oc if kind == "confused" else None, poly, sc))
    return out


def crop(img, gts, preds, poly, side):
    h, w = img.shape[:2]
    p = np.asarray(poly, np.float64).reshape(-1, 2)
    (x0, y0), (x1, y1) = p.min(0), p.max(0)
    r = max(x1 - x0, y1 - y0) / 2 + 60
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    a, b = int(max(0, cx - r)), int(max(0, cy - r))
    c, d = int(min(w, cx + r)), int(min(h, cy + r))
    v = img.copy()
    for _, gp in gts:
        cv2.polylines(v, [np.round(np.asarray(gp).reshape(-1, 2)).astype(np.int32)], True, (0, 170, 0), 1)
    for _, pp, _ in preds:
        cv2.polylines(v, [np.round(np.asarray(pp).reshape(-1, 2)).astype(np.int32)], True, (0, 0, 230), 1)
    cv2.polylines(v, [np.round(p).astype(np.int32)], True, (0, 170, 0) if side == "label" else (0, 0, 230), 3)
    t = v[b:d, a:c]
    f = TILE / max(t.shape[:2])
    t = cv2.resize(t, (max(1, round(t.shape[1] * f)), max(1, round(t.shape[0] * f))))
    tile = np.full((TILE + 22, TILE, 3), 255, np.uint8)
    tile[22:22 + t.shape[0], :t.shape[1]] = t
    return tile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gt")
    ap.add_argument("images")
    ap.add_argument("ckpt")
    ap.add_argument("--out", required=True)
    ap.add_argument("--score", type=float, default=0.5)
    ap.add_argument("--iou", type=float, default=0.5)
    ap.add_argument("--n", type=int, default=0, help="the first N images only")
    ap.add_argument("--device", default="cuda")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    gt, classes = eval_coco.ground_truth(a.gt, a.images, None, True)
    if a.n:
        gt.imgs = dict(list(gt.imgs.items())[:a.n])
    preds, epoch = eval_coco.predict(a.ckpt, gt, a.images, a.device)
    by_img = collections.defaultdict(list)
    for p in preds:
        c = "door2" if p["category_name"] == "door-f" else p["category_name"]  # merged, as in the labels
        if p["score"] >= a.score and c in classes:
            by_img[p["image_id"]].append((c, p["poly"], p["score"]))
    n_gt, n_pred = collections.Counter(), collections.Counter()
    kinds = collections.Counter()
    found, sheets = [], collections.defaultdict(list)
    for iid, im in gt.imgs.items():
        gts = [(classes[g["category_id"] - 1], g["segmentation"][0]) for g in gt.loadAnns(gt.getAnnIds(imgIds=[iid]))]
        ps = by_img[iid]
        n_gt.update(c for c, _ in gts)
        n_pred.update(c for c, _, _ in ps)
        errs = errors_of_image(gts, ps, im["height"], im["width"], a.iou)
        if not errs:
            continue
        img = cv2.imread(os.path.join(a.images, im["file_name"]), cv2.IMREAD_COLOR)
        for side, cls, kind, other, poly, sc in errs:
            kinds[(cls, side, kind)] += 1
            p = np.asarray(poly).reshape(-1, 2)
            found.append({"image": im["file_name"], "class": cls, "side": side, "kind": kind, "other": other,
                          "score": sc, "box": [round(float(v)) for v in (*p.min(0), *p.max(0))]})
            if kind in ("miss", "fantasy", "confused"):
                t = crop(img, gts, ps, poly, side)
                label = f"{len(found) - 1} {cls} {kind}" + (f">{other}" if other else "") + \
                    (f" {sc:.2f}" if sc is not None else "")
                cv2.putText(t, label, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
                sheets[f"{side}_{kind}"].append(t)
    lines = [f"{a.ckpt} (epoch {epoch}) on {a.gt}: {len(gt.imgs)} images, score >= {a.score}, mask IoU >= {a.iou}",
             f"{'class':8s} {'labels':>7s} {'miss':>6s} {'confus':>6s} {'shape':>6s} | {'preds':>6s} "
             f"{'fantasy':>7s} {'confus':>6s} {'shape':>6s}"]
    for c in classes:
        lines.append(f"{c:8s} {n_gt[c]:7d} {kinds[(c, 'label', 'miss')]:6d} {kinds[(c, 'label', 'confused')]:6d} "
                     f"{kinds[(c, 'label', 'shape')]:6d} | {n_pred[c]:6d} {kinds[(c, 'pred', 'fantasy')]:7d} "
                     f"{kinds[(c, 'pred', 'confused')]:6d} {kinds[(c, 'pred', 'shape')]:6d}")
    conf = collections.Counter((e["class"], e["other"]) for e in found if e["kind"] == "confused" and e["side"] == "label")
    if conf:
        lines.append("labels found as another class: " + ", ".join(f"{g}>{p} {n}" for (g, p), n in conf.most_common()))
    open(os.path.join(a.out, "summary.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(found, open(os.path.join(a.out, "errors.json"), "w"), indent=0)
    for key, tiles in sheets.items():
        for k in range(0, len(tiles), PER_SHEET):
            part = tiles[k:k + PER_SHEET]
            part += [np.full_like(part[0], 255)] * (-len(part) % 6)
            sheet = np.vstack([np.hstack(part[i:i + 6]) for i in range(0, len(part), 6)])
            cv2.imwrite(os.path.join(a.out, f"{key}_{k // PER_SHEET}.jpg"), sheet)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
