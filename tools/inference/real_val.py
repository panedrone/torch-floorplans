"""
=== panedrone: the real check -- a build's network on the real drawings labelled by hand that are not the test set:
the train and val splits of FP_REAL (368 labelled, 181 of them with their picture in FP_REAL; never trained on since the 2024 set left the training), the same
drawings for every version, so the rows compare. The last step of the build (tools/training/build_run.py); the test split stays
the ruler of tools/inference/eval_coco.py.

Each build's row goes into runs/real_val.json (kept in git), one row a version, the row of a version measured again
replaced: version, epoch, date, images; poly AP and AP50 overall, poly AP50 per class; wall ends over / under by more
than a thickness (as tools/inference/eval_coco.py).

    python tools/inference/real_val.py VER [--ckpt path.pt] [--limit N]
"""
import argparse
import datetime
import json
import os
import re
import sys
import tempfile

import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import eval_coco  # noqa: E402
import paths  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOG = os.path.join(ROOT, "runs", "real_val.json")
SPLITS = ("train", "val")


def newest(run_dir):
    eps = [f for f in os.listdir(run_dir) if re.fullmatch(r"e\d+\.pt", f)]
    if not eps:
        sys.exit(f"real_val: no checkpoint in {run_dir}")
    return os.path.join(run_dir, max(eps, key=lambda f: int(f[1:-3])))


def merged(limit):
    """the splits in one COCO set: the images numbered anew, their file names the full paths, the classes by name"""
    real = paths.expand("${FP_REAL}")
    images, anns, cats = [], [], None
    for sp in SPLITS:
        with open(os.path.join(real, "annotations", f"instances_{sp}.json"), encoding="utf-8") as fh:
            d = json.load(fh)
        if cats is None:
            cats = d["categories"]
        by_name = {c["name"]: c["id"] for c in cats}
        names = {c["id"]: c["name"] for c in d["categories"]}
        ids = {}
        for im in d["images"]:
            if not os.path.exists(os.path.join(real, sp, im["file_name"])):
                continue  # labelled, its picture not in FP_REAL
            ids[im["id"]] = len(images) + 1
            images.append(dict(im, id=ids[im["id"]], file_name=os.path.join(real, sp, im["file_name"])))
        for a in d["annotations"]:
            if a["image_id"] in ids and names[a["category_id"]] in by_name:
                anns.append(dict(a, id=len(anns) + 1, image_id=ids[a["image_id"]],
                                 category_id=by_name[names[a["category_id"]]]))
    if limit:
        images = images[:limit]
        keep = {im["id"] for im in images}
        anns = [a for a in anns if a["image_id"] in keep]
    return {"images": images, "annotations": anns, "categories": cats}


def run(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("version")
    ap.add_argument("--ckpt", help="default: the newest eNNN.pt of runs/r50v2_1024_VER")
    ap.add_argument("--limit", type=int, default=0, help="the first N drawings only (a quick check; not logged)")
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args(argv)
    v = a.version
    ckpt = a.ckpt or newest(os.path.join(ROOT, "runs", f"r50v2_1024_{v}"))
    fd, tmp = tempfile.mkstemp(suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(merged(a.limit), fh)
        gt, classes = eval_coco.ground_truth(tmp, "", None, False)
    finally:
        os.remove(tmp)
    preds, epoch = eval_coco.predict(ckpt, gt, "", a.device)
    p = eval_coco.coco_ap(gt, preds, classes, "segm")
    e = eval_coco.wall_ends(gt, preds, classes)
    row = {"version": v, "epoch": epoch, "date": datetime.date.today().isoformat(), "images": len(gt.imgs),
           "poly_ap": round(p[0], 3), "poly_ap50": round(p[1], 3),
           "per_class_ap50": {c: round(x, 3) for c, x in p[2].items()},
           "wall_ends": dict(zip(["over", "under", "long_over", "long_under"], [round(x, 3) for x in e]))}
    print(f"real check {v} e{epoch} on {row['images']} drawings: poly AP {row['poly_ap']:.3f} "
          f"AP50 {row['poly_ap50']:.3f} | " + " ".join(f"{c} {x:.2f}" for c, x in row["per_class_ap50"].items())
          + " | wall ends >1T " + " ".join(f"{100 * x:.1f}%" for x in row["wall_ends"].values()), flush=True)
    if a.limit:
        return row
    rows = []
    if os.path.exists(LOG):
        with open(LOG, encoding="utf-8") as fh:
            rows = [r for r in json.load(fh) if r["version"] != v]
    rows.append(row)
    with open(LOG, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, indent=1)
    return row


if __name__ == "__main__":
    run()
