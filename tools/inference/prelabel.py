"""
=== panedrone: draft labels for real plans -- a trained checkpoint predicts, the result is written as COCO JSON next to
the images (as image annotators expect for "import COCO with images"); a person then corrects them by
docs/adr/0001-classes.md. Polygons are in the image's own pixels.

    python tools/inference/prelabel.py runs/r50v2_1024_v14/e200.pt data/real/images --out data/real/images/prelabels.json \
        [--conf 0.5]
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import model as mdl  # noqa: E402
import plan_io  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ckpt")
    ap.add_argument("images", help="directory with the images")
    ap.add_argument("--out", required=True)
    ap.add_argument("--conf", type=float, default=0.5)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args()
    net, size, epoch = mdl.load(a.ckpt, a.device, score_thresh=a.conf)
    coco = {"images": [], "annotations": [],
            "categories": [{"id": i + 1, "name": c} for i, c in enumerate(plan_io.CLASSES)],
            "info": {"description": f"draft labels by {os.path.basename(a.ckpt)} (epoch {epoch}), to be corrected"}}
    for path in plan_io.list_images([a.images]):
        bgr = cv2.imread(path, cv2.IMREAD_COLOR)
        if bgr is None:
            print("cannot read", path)
            continue
        h, w = bgr.shape[:2]
        g, s = plan_io.prepare(bgr, size, net.colour, up=not net.pad, neg=net.neg)
        x = torch.from_numpy(plan_io.chw(g)).to(a.device)
        with torch.no_grad():
            r = net([x])[0]
        iid = len(coco["images"]) + 1
        coco["images"].append({"id": iid, "file_name": os.path.basename(path), "width": w, "height": h})
        n = 0
        for lab, sc, m in zip(r["labels"].cpu(), r["scores"].cpu(), r["masks"].cpu()):
            poly = plan_io.mask_poly(m[0].numpy() >= 0.5)
            if poly is None:
                continue
            p = (np.asarray(poly, np.float64) / s).reshape(-1, 2)
            bx, by = p.min(0)
            bw, bh = p.max(0) - p.min(0)
            coco["annotations"].append({"id": len(coco["annotations"]) + 1, "image_id": iid,
                                        "category_id": int(lab), "segmentation": [p.round(1).reshape(-1).tolist()],
                                        "bbox": [round(float(v), 1) for v in (bx, by, bw, bh)],
                                        "area": float(cv2.contourArea(p.astype(np.float32))), "iscrowd": 0,
                                        "score": round(float(sc), 4)})
            n += 1
        print(f"{os.path.basename(path)}: {n} objects")
    json.dump(coco, open(a.out, "w"))
    print(f"{len(coco['images'])} images, {len(coco['annotations'])} objects -> {a.out}")


if __name__ == "__main__":
    main()
