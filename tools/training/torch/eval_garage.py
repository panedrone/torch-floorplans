"""
=== panedrone: the garage evaluator (docs/adr/0006 R45): does a checkpoint take the garage door -- one thin line at
the edge of a gap, unlabelled -- for a window? Draws a synthetic set of its own with the generator as it is
(tools/training/generator/common/synth_plans.py, a fixed seed; drawn once and kept in its folder, drawn again when the generator has changed);
the generator writes the gaps with that line into the image entry ("garage"). Prints, per checkpoint:
  garage win   the share of those gaps with a window found over them (score >= 0.5, half of its box or more inside
               the gap)
  garage door  the same for a door of any kind or an opening
  windows      the share of the labelled windows found (box IoU >= 0.5): what the checkpoint gives on real windows
A checkpoint that reads the garage line as a window has garage win far over zero.

    python tools/training/torch/eval_garage.py runs/r50v2_1024_v67/e200.pt weights/r50v2_1024.pt [--n 300] [--seed 45]
    python tools/training/torch/eval_garage.py e200=runs/x/e200.pt runs/y       (name=path, or a run folder: every eNNN.pt in it)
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
DOORS = ("door", "door2", "door-f", "door-s", "opening")
SCORE = 0.5


def the_set(n, seed):
    """the folder of the set drawn by the generator as it is now: drawn here unless it is there already"""
    out = os.path.join(ROOT, "data", f"eval_garage_s{seed}_n{n}")
    stamp = os.path.join(out, "generator.sha1")
    if os.path.isfile(stamp) and open(stamp).read() == generator_stamp():
        return out
    shutil.rmtree(out, ignore_errors=True)
    print(f"drawing {n} plans (seed {seed}) into {out}", flush=True)
    sp.generate(out, n, seed)
    with open(stamp, "w") as f:
        f.write(generator_stamp())
    return out


def score(gt, preds):
    """-> (garage gaps, a window over, a door or an opening over, labelled windows, found)"""
    by_img = {}
    for p in preds:
        if p["score"] >= SCORE:
            by_img.setdefault(p["image_id"], []).append(p)
    names = {c["id"]: c["name"] for c in gt.dataset["categories"]}
    n = win = door = wins = found = 0
    for iid, im in gt.imgs.items():
        mine = by_img.get(iid, [])
        for poly in im.get("garage", []):
            m = np.zeros((im["height"], im["width"]), np.uint8)
            cv2.fillPoly(m, [np.round(np.array(poly).reshape(-1, 2)).astype(np.int32)], 1)
            m = cv2.dilate(m, np.ones((3, 3), np.uint8))  # the gap is a few pixels across
            n += 1
            win += any(p["category_name"] == "window" and inside(p["bbox"], m) >= 0.5 for p in mine)
            door += any(p["category_name"] in DOORS and inside(p["bbox"], m) >= 0.5 for p in mine)
        for a in gt.loadAnns(gt.getAnnIds(imgIds=[iid])):
            if names[a["category_id"]] == "window":
                wins += 1
                found += any(p["category_name"] == "window" and box_iou(p["bbox"], a["bbox"]) >= 0.5 for p in mine)
    return n, win, door, wins, found


def main():
    ap = argparse.ArgumentParser(description="does a checkpoint take the garage door line for a window (R45)")
    ap.add_argument("ckpts", nargs="+", help="name=path.pt, a path, or a run folder: every eNNN.pt in it")
    ap.add_argument("--n", type=int, default=300, help="plans in the set")
    ap.add_argument("--seed", type=int, default=45)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args()
    folder = the_set(a.n, a.seed)
    with contextlib.redirect_stdout(io.StringIO()):
        gt = COCO(os.path.join(folder, "instances_synth.json"))
    head = None
    for name, path in checkpoints(a.ckpts):
        preds, _ = eval_coco.predict(path, gt, os.path.join(folder, "images"), a.device)
        n, win, door, wins, found = score(gt, preds)
        if head is None:
            head = (f"{a.n} plans, seed {a.seed}: gaps with the garage line {n}, labelled windows {wins}\n"
                    f"{'model':16s} | garage win  garage door | windows")
            print(head)
        print(f"{name:16s} | {win / max(1, n):10.1%} {door / max(1, n):12.1%} | {found / max(1, wins):7.1%}",
              flush=True)


if __name__ == "__main__":
    main()
