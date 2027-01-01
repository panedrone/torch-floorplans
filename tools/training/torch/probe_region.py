"""
=== panedrone: class scores of the detections that overlap one region of one image, for several checkpoints -- to
follow a single known error across training. The image is greyed and downscaled like tools/inference/predict.py.

    python tools/training/torch/probe_region.py IMAGE x0 y0 x1 y1 name=ckpt.pt [name=ckpt.pt ...] [--walls]
(x0 y0 x1 y1 in the pixels of the image downscaled to the model input side)
"""
import os
import sys

import cv2
import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import model as mdl  # noqa: E402
from data import CLASSES  # noqa: E402
import plan_io  # noqa: E402


def main():
    with_walls = "--walls" in sys.argv  # also show walls (pillars / piers)
    sys.argv = [x for x in sys.argv if x != "--walls"]
    path, x0, y0, x1, y1 = sys.argv[1], *map(int, sys.argv[2:6])
    img = cv2.imread(path)
    for spec in sys.argv[6:]:
        name, p = spec.split("=", 1)
        if not os.path.exists(p):
            continue
        net, size, _ = mdl.load(p, score_thresh=0.02)
        g, _ = plan_io.prepare(img, size, net.colour, up=not net.pad, neg=net.neg)
        x = torch.from_numpy(plan_io.chw(g))
        with torch.no_grad():
            r = net([x])[0]
        out = []
        for b, c, sc in zip(r["boxes"].numpy(), r["labels"].numpy(), r["scores"].numpy()):
            cn = CLASSES[c - 1]
            if cn == "window" or (cn == "wall" and not with_walls):
                continue
            if b[0] < x1 and b[2] > x0 and b[1] < y1 and b[3] > y0:
                out.append((int(b[0]), f"{cn}:{sc:.2f}@x{int(b[0])}-{int(b[2])}"))
        print(f"{name:12s}", " ".join(t for _, t in sorted(out)), flush=True)


if __name__ == "__main__":
    main()
