"""
=== panedrone: furniture stamps (docs/adr/0001): every furniture / fixture box of a hand-labelled COCO set (beds,
sofas, bath, toilet, sink, vanity, shower, stove, stairs -- any category that is not one of our classes) is cut out as a
background stamp for tools/training/generator/common/synth_plans.py --furniture. Whatever is labelled as a wall, window, door or opening inside
the box is whitened first: a pasted stamp must bring no unlabelled wall or opening (0001). Index: index.json, one
entry per stamp ("ok": null until checked by eye on tools/training/generator/common/stamps_sheet.py).

    python tools/training/generator/common/stamps_furniture.py GT.json IMAGES_DIR --out stamps_furniture_internal [--only files.txt]
"""
import argparse
import json
import os
import sys
from collections import Counter

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import paths  # noqa: E402
from plan_io import CLASSES  # noqa: E402

PAD = 2  # px around the box: the outline of the piece is often drawn on the box edge
MIN_SIDE = 8  # px; smaller pieces are dots, not furniture


def normalise(g):
    """paper to white, ink kept; None for a piece without contrast"""
    paper = np.percentile(g, 90)
    ink = np.percentile(g, 1)
    if paper - ink < 40:
        return None
    x = (g.astype(np.float32) - ink) / (paper - ink) * (255 - ink) + ink
    return np.clip(x, 0, 255).astype(np.uint8)


def trim_wall_edges(g):
    """wall pieces the hand labels left at the box edge: while the outer row / column is mostly dark, cut it off"""
    dark = g < 128
    y0, y1, x0, x1 = 0, g.shape[0], 0, g.shape[1]
    changed = True
    while changed and y1 - y0 > MIN_SIDE and x1 - x0 > MIN_SIDE:
        changed = False
        for side in ("top", "bottom", "left", "right"):
            line = {"top": dark[y0, x0:x1], "bottom": dark[y1 - 1, x0:x1],
                    "left": dark[y0:y1, x0], "right": dark[y0:y1, x1 - 1]}[side]
            if line.mean() > 0.5:
                if side == "top":
                    y0 += 1
                elif side == "bottom":
                    y1 -= 1
                elif side == "left":
                    x0 += 1
                else:
                    x1 -= 1
                changed = True
    return g[y0:y1, x0:x1]


def box(a):
    x, y, w, h = a["bbox"]
    return int(round(x)), int(round(y)), int(round(x + w)), int(round(y + h))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gt")
    ap.add_argument("images")
    ap.add_argument("--out", required=True)
    ap.add_argument("--only")
    a = ap.parse_args()
    a.gt, a.images = paths.expand(a.gt), paths.expand(a.images)
    only = {l.strip() for l in open(a.only) if l.strip()} if a.only else None
    d = json.load(open(a.gt, encoding="utf-8"))
    names = {c["id"]: c["name"] for c in d["categories"]}
    ours = set(CLASSES) | {"h-wall"}  # a hatched wall is no furniture (docs/adr/0001)
    by_img = {}
    for an in d["annotations"]:
        by_img.setdefault(an["image_id"], []).append(an)
    index, skipped = [], Counter()
    for im in d["images"]:
        path = os.path.join(a.images, im["file_name"])
        if (only is not None and im["file_name"] not in only) or not os.path.exists(path):
            continue
        g = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        h, w = g.shape
        labelled = np.zeros((h, w), bool)  # our classes: never part of a background stamp
        anns = by_img.get(im["id"], [])
        for an in anns:
            if names[an["category_id"]] in ours:
                x0, y0, x1, y1 = box(an)
                labelled[max(0, y0):y1, max(0, x0):x1] = True
        stem = os.path.splitext(im["file_name"])[0].split("_jpg.rf.")[0].split(".rf.")[0][:40]
        for an in anns:
            c = names[an["category_id"]]
            if c in ours:
                continue
            x0, y0, x1, y1 = box(an)
            x0, y0, x1, y1 = max(0, x0 - PAD), max(0, y0 - PAD), min(w, x1 + PAD), min(h, y1 + PAD)
            if min(x1 - x0, y1 - y0) < MIN_SIDE:
                skipped["small"] += 1
                continue
            crop = g[y0:y1, x0:x1].copy()
            cut = labelled[y0:y1, x0:x1]
            if cut.mean() > 0.5:
                skipped["mostly under walls / openings"] += 1
                continue
            crop[cut] = 255
            crop = normalise(crop)
            if crop is None:
                skipped["no contrast"] += 1
                continue
            crop = trim_wall_edges(np.where(crop > 205, 255, crop).astype(np.uint8))
            if min(crop.shape) < MIN_SIDE or (crop < 160).mean() < 0.02:
                skipped["empty after trimming"] += 1
                continue
            fn =f"{c}/{stem}_{an['id']:05d}.png"
            os.makedirs(os.path.join(a.out, c), exist_ok=True)
            cv2.imwrite(os.path.join(a.out, fn), crop)
            index.append({"file": fn, "class": c, "src": im["file_name"], "box": [x0, y0, x1, y1],
                          "from": "labels", "ok": None})
    os.makedirs(a.out, exist_ok=True)
    json.dump(index, open(os.path.join(a.out, "index.json"), "w"), indent=1)
    print(len(index), "furniture stamps:", dict(Counter(e["class"] for e in index)), "skipped:", dict(skipped))


if __name__ == "__main__":
    main()
