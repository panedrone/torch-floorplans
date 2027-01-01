"""
=== panedrone: the glued evaluator (docs/adr/0006 R50, R51): does a checkpoint take a look-alike glued to a wall
face, unlabelled, for the class it looks like -- a band of lines or an outline of cells for a window, the staggered
leaves for a sliding door, the zigzag for a folding door? Draws a synthetic set of its own with the generator as it
is (tools/training/generator/common/synth_plans.py, a fixed seed; drawn once and kept in its folder, drawn again when the generator has
changed); the generator writes the outline and the class of every look-alike into the image entry ("glued").
Prints, per checkpoint and per class of look-alike, the share of them with an object of that class found over them
(score >= 0.5, half of its box or more inside the look-alike), and next to it the share of the labelled windows found
(box IoU >= 0.5): what the checkpoint gives on real windows. Far over zero: the checkpoint reads the look-alike as
the object.

    python tools/training/torch/eval_glued.py runs/r50v2_1024_v68/e200.pt weights/r50v2_1024.pt [--n 300] [--seed 50]
    python tools/training/torch/eval_glued.py e200=runs/x/e200.pt runs/y       (name=path, or a run folder: every eNNN.pt in it)
"""
import argparse
import contextlib
import io
import os
import shutil
import sys

import cv2
import numpy as np
import torch
from pycocotools.coco import COCO

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import eval_coco  # noqa: E402
import synth_plans as sp  # noqa: E402
from eval_sills import box_iou, checkpoints, generator_stamp, inside  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SCORE = 0.5


def the_set(n, seed):
    """the folder of the set drawn by the generator as it is now: drawn here unless it is there already"""
    out = os.path.join(ROOT, "data", f"eval_glued_s{seed}_n{n}")
    stamp = os.path.join(out, "generator.sha1")
    if os.path.isfile(stamp) and open(stamp).read() == generator_stamp():
        return out
    shutil.rmtree(out, ignore_errors=True)
    print(f"drawing {n} plans (seed {seed}) into {out}", flush=True)
    sp.generate(out, n, seed)
    with open(stamp, "w") as f:
        f.write(generator_stamp())
    return out


CLASSES = ("window", "door-s", "door-f")


def score(gt, preds):
    """-> ({class: [look-alikes, its class found over]}, labelled windows, found)"""
    by_img = {}
    for p in preds:
        if p["score"] >= SCORE:
            by_img.setdefault(p["image_id"], []).append(p)
    names = {c["id"]: c["name"] for c in gt.dataset["categories"]}
    per = {c: [0, 0] for c in CLASSES}
    wins = found = 0
    for iid, im in gt.imgs.items():
        mine = by_img.get(iid, [])
        for g in im.get("glued", []):
            m = np.zeros((im["height"], im["width"]), np.uint8)
            cv2.fillPoly(m, [np.round(np.array(g["poly"]).reshape(-1, 2)).astype(np.int32)], 1)
            m = cv2.dilate(m, np.ones((3, 3), np.uint8))  # a look-alike is a few pixels deep
            per[g["cls"]][0] += 1
            per[g["cls"]][1] += any(p["category_name"] == g["cls"] and inside(p["bbox"], m) >= 0.5 for p in mine)
        for a in gt.loadAnns(gt.getAnnIds(imgIds=[iid])):
            if names[a["category_id"]] == "window":
                wins += 1
                found += any(p["category_name"] == "window" and box_iou(p["bbox"], a["bbox"]) >= 0.5 for p in mine)
    return per, wins, found


def main():
    ap = argparse.ArgumentParser(description="does a checkpoint take a look-alike glued to a wall for its class (R50, R51)")
    ap.add_argument("ckpts", nargs="+", help="name=path.pt, a path, or a run folder: every eNNN.pt in it")
    ap.add_argument("--n", type=int, default=300, help="plans in the set")
    ap.add_argument("--seed", type=int, default=50)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args()
    folder = the_set(a.n, a.seed)
    with contextlib.redirect_stdout(io.StringIO()):
        gt = COCO(os.path.join(folder, "instances_synth.json"))
    head = None
    for name, path in checkpoints(a.ckpts):
        preds, _ = eval_coco.predict(path, gt, os.path.join(folder, "images"), a.device)
        per, wins, found = score(gt, preds)
        if head is None:
            counts = ", ".join(f"{c} {per[c][0]}" for c in CLASSES)
            head = (f"{a.n} plans, seed {a.seed}: glued look-alikes {counts}; labelled windows {wins}\n"
                    f"{'model':16s} | " + " ".join(f"{'as ' + c:>10s}" for c in CLASSES) + " | windows")
            print(head)
        print(f"{name:16s} | " + " ".join(f"{per[c][1] / max(1, per[c][0]):10.1%}" for c in CLASSES)
              + f" | {found / max(1, wins):7.1%}", flush=True)


if __name__ == "__main__":
    main()
