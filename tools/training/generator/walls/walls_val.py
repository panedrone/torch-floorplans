"""
=== panedrone: the fixed validation of the walls drawn on the fly (the author's ADR of 2026-12-23, walls, not plans):
N drawings of tools/training/generator/walls/walls_gen.py from fixed seeds, not augmented, written as a set of tools/training/generator/common/synth_plans.py
(instances_synth.json, images/), so that every epoch of every run is validated on the same drawings. The real plans
are added to it by tools/training/torch/mix_sets.py, as for the builds before.

    python tools/training/generator/walls/walls_val.py OUT [--n 300] [--seed 2]

Drawing j is walls_gen.draw(SEED * 10**9 + j, stats), the statistics of the drawings before it in the set
(walls_gen.Stats); the training draws from its own seed (train.py --walls).
"""
import argparse
import json
import os

import cv2

import walls_gen
from scenes import CLASSES


def run(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--seed", type=int, default=2)
    a = ap.parse_args(argv)
    if os.path.exists(os.path.join(a.out, "instances_synth.json")):
        raise SystemExit(f"{a.out} already holds a set")
    os.makedirs(os.path.join(a.out, "images"), exist_ok=True)
    cats = {c: k for k, c in enumerate(CLASSES)}
    images, anns = [], []
    stats = walls_gen.Stats()  # the set's own statistics, drawn in order: the same set every time
    for j in range(a.n):
        img, objs = walls_gen.draw(a.seed * 10 ** 9 + j, stats)
        name = f"walls_{a.seed}_{j:05d}.png"
        cv2.imwrite(os.path.join(a.out, "images", name), img)
        images.append({"id": j, "file_name": name, "width": img.shape[1], "height": img.shape[0]})
        for c, rings in objs:
            xy = rings[0]
            x0, y0 = xy.min(0)
            x1, y1 = xy.max(0)
            area = 0.5 * abs(float((xy[:, 0] * (xy[:, 1].take(range(1, len(xy) + 1), mode="wrap")) -
                                    xy[:, 1] * (xy[:, 0].take(range(1, len(xy) + 1), mode="wrap"))).sum()))
            anns.append({"id": len(anns), "image_id": j, "category_id": cats[c],
                         "segmentation": [[round(float(v), 2) for v in r.reshape(-1)] for r in rings],
                         "bbox": [round(float(x0), 2), round(float(y0), 2), round(float(x1 - x0), 2),
                                  round(float(y1 - y0), 2)], "area": area, "iscrowd": 0})
    with open(os.path.join(a.out, "instances_synth.json"), "w", encoding="utf-8") as fh:
        json.dump({"images": images, "annotations": anns,
                   "categories": [{"id": k, "name": c} for c, k in cats.items()]}, fh, separators=(",", ":"))
    print(f"{a.out}: {a.n} drawings, {len(anns)} objects, seed {a.seed}", flush=True)


if __name__ == "__main__":
    run()
