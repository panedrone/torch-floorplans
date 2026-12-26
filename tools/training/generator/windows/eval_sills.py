"""
=== panedrone: the sill evaluator (docs/adr/0006 R46): does a checkpoint take a sill drawn in a door gap for a window?
Draws a synthetic set of its own with the generator as it is (tools/training/generator/common/synth_plans.py, a fixed seed; drawn once and kept
in its folder, drawn again when the generator has changed), runs the checkpoints on it and prints, for the doors that
carry a sill and for those that do not:
  win    the share of the doors with a window found over them (score >= 0.5, half of its box or more inside the
         door's label)
  slide  the same for a sliding door (door-s)
  found  the share of the doors found (a door, door2 or door-f with box IoU >= 0.5)
A checkpoint that reads the sill as a window has win far over the doors without one; found tells whether the door
itself is still seen.

    python tools/training/generator/windows/eval_sills.py runs/r50v2_1024_v65/e200.pt weights/r50v2_1024.pt [--n 200] [--seed 46]
    python tools/training/generator/windows/eval_sills.py e200=runs/x/e200.pt runs/y       (name=path, or a run folder: every eNNN.pt in it)
"""
import argparse
import contextlib
import hashlib
import io
import json
import os
import shutil
import sys

import cv2
import numpy as np
import torch
from pycocotools.coco import COCO

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import eval_coco  # noqa: E402
import synth_plans as sp  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
DOORS = ("door", "door2", "door-f")
SCORE = 0.5


def generator_stamp():
    with open(sp.__file__, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()


def the_set(n, seed):
    """the folder of the set drawn by the generator as it is now: drawn here unless it is there already"""
    out = os.path.join(ROOT, "data", f"eval_sills_s{seed}_n{n}")
    stamp = os.path.join(out, "generator.sha1")
    if os.path.isfile(stamp) and open(stamp).read() == generator_stamp():
        return out
    shutil.rmtree(out, ignore_errors=True)
    print(f"drawing {n} plans (seed {seed}) into {out}", flush=True)
    sp.generate(out, n, seed)
    with open(stamp, "w") as f:
        f.write(generator_stamp())
    return out


def checkpoints(specs):
    """name=path, a path (named by its folder and file), or a run folder (every eNNN.pt in it) -> [(name, path)]"""
    out = []
    for spec in specs:
        if "=" in spec:
            out.append(tuple(spec.split("=", 1)))
        elif os.path.isdir(spec):
            run = os.path.basename(os.path.normpath(spec))
            out += [(f"{run[-3:]}-{f[:-3]}", os.path.join(spec, f)) for f in sorted(os.listdir(spec))
                    if f.startswith("e") and f.endswith(".pt")]
        else:
            folder = os.path.basename(os.path.dirname(os.path.abspath(spec)))
            out.append((f"{folder[-3:]}-{os.path.splitext(os.path.basename(spec))[0]}", spec))
    return out


def box_iou(a, b):
    ax1, ay1, ax2, ay2 = a[0], a[1], a[0] + a[2], a[1] + a[3]
    bx1, by1, bx2, by2 = b[0], b[1], b[0] + b[2], b[1] + b[3]
    iw, ih = max(0.0, min(ax2, bx2) - max(ax1, bx1)), max(0.0, min(ay2, by2) - max(ay1, by1))
    inter = iw * ih
    return inter / max(1e-9, a[2] * a[3] + b[2] * b[3] - inter)


def inside(box, mask):
    """the share of the box's pixels inside the mask"""
    x, y, w, h = (int(round(v)) for v in box)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(mask.shape[1], x + max(1, w)), min(mask.shape[0], y + max(1, h))
    if x1 <= x0 or y1 <= y0:
        return 0.0
    return float(mask[y0:y1, x0:x1].mean())


def score(gt, preds):
    """-> {"sill": counts, "plain": counts}, counts = [doors, a window over, a sliding door over, found]"""
    by_img = {}
    for p in preds:
        if p["score"] >= SCORE:
            by_img.setdefault(p["image_id"], []).append(p)
    out = {"sill": [0, 0, 0, 0], "plain": [0, 0, 0, 0]}
    names = {c["id"]: c["name"] for c in gt.dataset["categories"]}
    for iid, im in gt.imgs.items():
        mine = by_img.get(iid, [])
        for a in gt.loadAnns(gt.getAnnIds(imgIds=[iid])):
            if names[a["category_id"]] not in DOORS:
                continue
            m = np.zeros((im["height"], im["width"]), np.uint8)
            cv2.fillPoly(m, [np.round(np.array(a["segmentation"][0]).reshape(-1, 2)).astype(np.int32)], 1)
            c = out["sill" if a.get("sill") else "plain"]
            c[0] += 1
            c[1] += any(p["category_name"] == "window" and inside(p["bbox"], m) >= 0.5 for p in mine)
            c[2] += any(p["category_name"] == "door-s" and inside(p["bbox"], m) >= 0.5 for p in mine)
            c[3] += any(p["category_name"] in DOORS and box_iou(p["bbox"], a["bbox"]) >= 0.5 for p in mine)
    return out


def main():
    ap = argparse.ArgumentParser(description="does a checkpoint take a sill in a door gap for a window (R46)")
    ap.add_argument("ckpts", nargs="+", help="name=path.pt, a path, or a run folder: every eNNN.pt in it")
    ap.add_argument("--n", type=int, default=200, help="plans in the set")
    ap.add_argument("--seed", type=int, default=46)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args()
    folder = the_set(a.n, a.seed)
    with contextlib.redirect_stdout(io.StringIO()):
        gt = COCO(os.path.join(folder, "instances_synth.json"))
    head = None
    for name, path in checkpoints(a.ckpts):
        preds, epoch = eval_coco.predict(path, gt, os.path.join(folder, "images"), a.device)
        r = score(gt, preds)
        if head is None:
            head = (f"{a.n} plans, seed {a.seed}: doors with a sill {r['sill'][0]}, without {r['plain'][0]}\n"
                    f"{'model':16s} | with a sill: win slide found | without: win slide found")
            print(head)
        cells = []
        for k in ("sill", "plain"):
            n, w, s, f = r[k]
            cells.append(f"{w / max(1, n):5.1%} {s / max(1, n):5.1%} {f / max(1, n):5.1%}")
        print(f"{name:16s} | {cells[0]}       | {cells[1]}", flush=True)


if __name__ == "__main__":
    main()
