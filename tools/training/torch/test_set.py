"""
=== panedrone: the test set of a build (the author, 2026-12-27, docs/adr/0079: "the right test is how we understand
ourselves"; ~~frozen, drawn once for every build~~ -- every build draws and labels by its own rules): N scenes of the
build's own generator, drawn and augmented as a training on the plans drawn on the fly draws them
(tools/training/generator/common/plan_scene.py), from a seed of their own, written as a COCO set, never trained on; the
new run and the previous winner measured on it (tools/inference/test_build.py).

    python tools/training/torch/test_set.py data/test_VER [--n 1000] [--draw 2] [--workers 8]

Scene j is plan j of the seed --draw (the training draws from its own seed, 1), augmented by the recipe of the build
(build_run.AUGMENT) with the dice of the same seed; one scene a plan. 1000 scenes: the author's, for the noise.
"""
import argparse
import json
import multiprocessing
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
from scenes import CLASSES  # noqa: E402

_P = None


def _init(draw, n, aug):
    global _P
    import plan_scene
    _P = plan_scene.Plans(draw, n, n, aug, seed=draw)


def _one(j):
    return _P.drawn(j)


def run(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--draw", type=int, default=2)
    ap.add_argument("--augment", default="runs/augment_v101.json")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args(argv)
    gt = os.path.join(a.out, "instances_test.json")
    if os.path.exists(gt):
        raise SystemExit(f"{a.out} already holds a set")
    os.makedirs(os.path.join(a.out, "images"), exist_ok=True)
    images, anns = [], []
    with multiprocessing.Pool(a.workers, _init, (a.draw, a.n, a.augment)) as pool:
        for j, png, objs, h, w in pool.imap(_one, range(a.n)):
            name = f"test_{a.draw}_{j:05d}.png"
            with open(os.path.join(a.out, "images", name), "wb") as fh:
                fh.write(png)
            images.append({"id": j, "file_name": name, "width": w, "height": h})
            if (j + 1) % 100 == 0 or j + 1 == a.n:
                print(f"  {j + 1}/{a.n} scenes", flush=True)
            for cat, b in objs:
                xy = np.concatenate([np.asarray(r, float).reshape(-1, 2) for r in b["segmentation"]])
                x0, y0 = xy.min(0)
                x1, y1 = xy.max(0)
                anns.append({"id": len(anns) + 1, "image_id": j, "category_id": cat,
                             "segmentation": b["segmentation"], "iscrowd": 0,
                             "bbox": [float(x0), float(y0), float(x1 - x0), float(y1 - y0)],
                             "area": float((x1 - x0) * (y1 - y0))})
    with open(gt, "w") as fh:
        json.dump({"images": images, "annotations": anns, "info": {"draw": a.draw, "n": a.n, "augment": a.augment},
                   "categories": [{"id": k + 1, "name": c} for k, c in enumerate(CLASSES)]}, fh)
    print(f"{a.out}: {len(images)} scenes, {len(anns)} objects", flush=True)


if __name__ == "__main__":
    run()
