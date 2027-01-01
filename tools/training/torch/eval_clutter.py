"""
=== panedrone: the clutter evaluator (docs/adr/0006 R53, R54): how much does what stands right against a window or a
wall -- furniture, lines, text, pieces outside -- cost a checkpoint? Draws a synthetic set of its own with the generator
as it is (tools/training/generator/common/synth_plans.py, a fixed seed; drawn once and kept in its folder, drawn again when the generator has
changed). For every labelled window and wall piece the clutter is the share of ink (< 200) in a ring around its
label, off every label (the wall's own faces and the windows excluded), RING of the sheet's long side wide. Prints,
per checkpoint, the recall in bins of the clutter:
  windows  a window is found: a predicted window with box IoU >= 0.5
  walls    a wall piece is found: half of its label or more under the predicted walls (score >= 0.5)
A checkpoint that is not disturbed by clutter has the same recall in every bin.

    python tools/training/torch/eval_clutter.py runs/r50v2_1024_v69/e200.pt weights/r50v2_1024.pt [--n 300] [--seed 53]
    python tools/training/torch/eval_clutter.py e200=runs/x/e200.pt runs/y       (name=path, or a run folder: every eNNN.pt in it)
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
from eval_sills import box_iou, checkpoints, generator_stamp  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SCORE = 0.5
RING = 0.012  # the ring around a label: this share of the sheet's long side
BINS = (0.0, 0.02, 0.08, 0.2, 1.01)  # the clutter: none, a little, much, very much


def the_set(n, seed):
    """the folder of the set drawn by the generator as it is now: drawn here unless it is there already"""
    out = os.path.join(ROOT, "data", f"eval_clutter_s{seed}_n{n}")
    stamp = os.path.join(out, "generator.sha1")
    if os.path.isfile(stamp) and open(stamp).read() == generator_stamp():
        return out
    shutil.rmtree(out, ignore_errors=True)
    print(f"drawing {n} plans (seed {seed}) into {out}", flush=True)
    sp.generate(out, n, seed)
    with open(stamp, "w") as f:
        f.write(generator_stamp())
    return out


def fill(shape, poly):
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.round(np.array(poly, np.float64).reshape(-1, 2)).astype(np.int32)], 1)
    return m


def clutter(folder, gt):
    """-> {ann id: clutter} for every window and wall label; computed once, the image does not change"""
    names = {c["id"]: c["name"] for c in gt.dataset["categories"]}
    out = {}
    for iid, im in gt.imgs.items():
        img = cv2.imread(os.path.join(folder, "images", im["file_name"]), cv2.IMREAD_GRAYSCALE)
        anns = gt.loadAnns(gt.getAnnIds(imgIds=[iid]))
        r = max(2, int(round(RING * max(im["width"], im["height"]))))
        labels = np.zeros(img.shape, np.uint8)
        for a in anns:
            labels |= fill(img.shape, a["segmentation"][0])
        off = cv2.dilate(labels, np.ones((5, 5), np.uint8)) == 0  # off every label and its antialiased edge
        ink = img < 200
        for a in anns:
            if names[a["category_id"]] not in ("window", "wall"):
                continue
            m = fill(img.shape, a["segmentation"][0])
            ring = (cv2.dilate(m, np.ones((2 * r + 1, 2 * r + 1), np.uint8)) > 0) & off
            out[a["id"]] = float(ink[ring].mean()) if ring.any() else 0.0
    return out


def score(gt, preds, clut):
    """-> {"window": [[n, found] per bin], "wall": [...]}"""
    names = {c["id"]: c["name"] for c in gt.dataset["categories"]}
    by_img = {}
    for p in preds:
        if p["score"] >= SCORE:
            by_img.setdefault(p["image_id"], []).append(p)
    res = {k: [[0, 0] for _ in BINS[:-1]] for k in ("window", "wall")}
    for iid, im in gt.imgs.items():
        mine = by_img.get(iid, [])
        shape = (im["height"], im["width"])
        walls = np.zeros(shape, np.uint8)
        for p in mine:
            if p["category_name"] == "wall":
                walls |= fill(shape, p["poly"])
        for a in gt.loadAnns(gt.getAnnIds(imgIds=[iid])):
            k = names[a["category_id"]]
            if a["id"] not in clut:
                continue
            j = next(i for i in range(len(BINS) - 1) if clut[a["id"]] < BINS[i + 1])
            res[k][j][0] += 1
            if k == "window":
                res[k][j][1] += any(p["category_name"] == "window" and box_iou(p["bbox"], a["bbox"]) >= 0.5
                                    for p in mine)
            else:
                m = fill(shape, a["segmentation"][0]) > 0
                res[k][j][1] += int(bool(m.any()) and walls[m].mean() >= 0.5)
    return res


def main():
    ap = argparse.ArgumentParser(description="the recall of windows and walls against the clutter at them (R53)")
    ap.add_argument("ckpts", nargs="+", help="name=path.pt, a path, or a run folder: every eNNN.pt in it")
    ap.add_argument("--n", type=int, default=300, help="plans in the set")
    ap.add_argument("--seed", type=int, default=53)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args()
    folder = the_set(a.n, a.seed)
    with contextlib.redirect_stdout(io.StringIO()):
        gt = COCO(os.path.join(folder, "instances_synth.json"))
    clut = clutter(folder, gt)
    bins = [f"{lo:.0%}-{hi:.0%}" if hi <= 1 else f">{lo:.0%}" for lo, hi in zip(BINS, BINS[1:])]
    head = None
    for name, path in checkpoints(a.ckpts):
        preds, _ = eval_coco.predict(path, gt, os.path.join(folder, "images"), a.device)
        res = score(gt, preds, clut)
        if head is None:
            head = (f"{a.n} plans, seed {a.seed}; clutter bins {', '.join(bins)}; "
                    f"windows {[n for n, _ in res['window']]}, walls {[n for n, _ in res['wall']]}\n"
                    f"{'model':16s} | " + " ".join(f"{'win ' + b:>11s}" for b in bins) + " | "
                    + " ".join(f"{'wall ' + b:>11s}" for b in bins))
            print(head)
        cells = [f"{f / max(1, n):11.1%}" for n, f in res["window"]] + ["|"] + \
                [f"{f / max(1, n):11.1%}" for n, f in res["wall"]]
        print(f"{name:16s} | " + " ".join(cells), flush=True)


if __name__ == "__main__":
    main()
