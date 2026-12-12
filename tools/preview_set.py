"""
=== panedrone: the preview of a set of tools/synth_plans.py: for its first plans the image and, next to it, the same
with the labels filled in the class colours, door hinges as red dots. tools/synth_plans.py --preview runs it after
the set is written.

    python tools/preview_set.py data/synth_v110 --to preview --n 24
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from banner import banner, finished  # noqa: E402

COL = {"wall": (255, 120, 0), "window": (255, 0, 255), "door": (0, 200, 255), "door2": (0, 0, 255),
       "opening": (0, 200, 0), "door-s": (0, 160, 0), "door-f": (160, 0, 160)}


def run(argv=None):
    """the preview of a set (the command line's arguments, or argv)"""
    ap = argparse.ArgumentParser()
    ap.add_argument("set", help="a set of tools/synth_plans.py (instances_synth.json, images/)")
    ap.add_argument("--to", required=True, help="the folder of the preview pictures")
    ap.add_argument("--n", type=int, default=24, help="this many plans, the first ones")
    a = ap.parse_args(argv)
    banner("preview", f"the first {a.n} plans of {a.set}, labels filled -> {a.to}")
    with open(os.path.join(a.set, "instances_synth.json"), encoding="utf-8") as fh:
        coco = json.load(fh)
    cats = {c["id"]: c["name"] for c in coco["categories"]}
    os.makedirs(a.to, exist_ok=True)
    by = {}
    for ann in coco["annotations"]:
        by.setdefault(ann["image_id"], []).append(ann)
    for im in coco["images"][:a.n]:
        g = cv2.imread(os.path.join(a.set, "images", im["file_name"]), cv2.IMREAD_COLOR)
        ov = g.copy()
        for ann in by.get(im["id"], []):
            p = np.round(np.array(ann["segmentation"][0]).reshape(-1, 2)).astype(np.int32)
            cv2.fillPoly(ov, [p], COL[cats[ann["category_id"]]])
        mix = cv2.addWeighted(g, 0.4, ov, 0.6, 0)
        for ann in by.get(im["id"], []):
            for h in ann.get("door_kp", {}).get("hinge", []):
                cv2.circle(mix, (int(h[0]), int(h[1])), 3, (0, 0, 220), -1)
        cv2.imwrite(os.path.join(a.to, os.path.splitext(im["file_name"])[0] + ".jpg"), np.hstack([g, mix]),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(f"preview: {min(a.n, len(coco['images']))} -> {a.to}")
    finished()


if __name__ == "__main__":
    run()
