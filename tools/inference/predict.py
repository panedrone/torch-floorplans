"""
=== panedrone: run a trained checkpoint (tools/training/torch/train.py) on floor-plan images with PyTorch. For every image:
<out>/<name>.json (COCO: the polygons of the masks in the image's own pixels, category, score) and <out>/<name>.png (overlay).
The image is greyed (kept in colour for a colour checkpoint, docs/adr/0010) and, when bigger than the model input, downscaled with INTER_AREA (tools/common/plan_io.py).

    python tools/inference/predict.py runs/r50v2_1024/e200.pt plans/ [more images or dirs] --out preds [--conf 0.5]
"""
import argparse
import os
import sys
import time

import cv2
import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import model as mdl  # noqa: E402
import plan_io  # noqa: E402


def detect(net, bgr, size, device):
    """BGR image -> objects of plan_io.obj (polygons in the image's own pixels)"""
    g, s = plan_io.prepare(bgr, size, getattr(net, "colour", False), up=not getattr(net, "pad", False),
                             neg=getattr(net, "neg", False))
    x = torch.from_numpy(plan_io.chw(g)).to(device)
    with torch.no_grad():
        r = net([x])[0]
    objects = []
    names = getattr(net, "class_names", plan_io.CLASSES)
    for lab, sc, m in zip(r["labels"].cpu(), r["scores"].cpu(), r["masks"].cpu()):
        cls = plan_io.out_class(names[int(lab) - 1])
        if cls in plan_io.OFF_CLASSES:  # docs/adr/0049
            continue
        poly = plan_io.mask_poly(m[0].numpy() >= 0.5, cls)  # docs/adr/0021: a door's polygon, else the rectangle
        if poly is not None:
            objects.append(plan_io.obj(lab, sc, poly, s, names))
    return plan_io.one_opening(objects, names)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ckpt")
    ap.add_argument("images", nargs="+", help="image files or directories")
    ap.add_argument("--out", required=True)
    ap.add_argument("--conf", type=float, default=0.5)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args()
    net, size, epoch = mdl.load(a.ckpt, a.device, score_thresh=a.conf)
    print(f"{a.ckpt}: epoch {epoch}, input {size}, {a.device}")
    for path in plan_io.list_images(a.images):
        bgr = cv2.imread(path, cv2.IMREAD_COLOR)
        if bgr is None:
            print("cannot read", path)
            continue
        h, w = bgr.shape[:2]
        t0 = time.time()
        objects = detect(net, bgr, size, a.device)
        plan_io.save(a.out, path, bgr, objects, os.path.basename(a.ckpt))
        print(f"{path}: {len(objects)} objects, {time.time() - t0:.2f} s")


if __name__ == "__main__":
    main()
