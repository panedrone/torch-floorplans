"""
=== panedrone: preview of what Mask R-CNN gets from tools/training/torch/data.py in training (augmentation on).
<out>/NNN.png: left -- original + GT, middle -- augmented image as the model gets it, right -- the same + GT masks
(fill + contour) and the boxes recomputed from the masks. Asserts that every box is the tight box of its mask.
CPU only.

    python tools/training/augmentation/aug_preview.py data/train [num] [--out aug_preview]
"""
import argparse
import html
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
from data import CLASSES, PlanDataset, load_image  # noqa: E402

COLORS = {1: (148, 0, 211), 2: (30, 144, 255), 3: (255, 80, 80), 4: (60, 180, 75), 5: (255, 165, 0), 6: (200, 150, 0), 7: (160, 0, 160)}


def draw(img, masks, labels, boxes=None):
    out = img.astype(np.float32).copy()
    for k, (m, c) in enumerate(zip(masks, labels)):
        col = np.array(COLORS[int(c)], np.float32)
        mb = m > 0
        out[mb] = out[mb] * 0.55 + col * 0.45
    out = out.astype(np.uint8)
    for k, (m, c) in enumerate(zip(masks, labels)):
        cnt, _ = cv2.findContours((m > 0).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(out, cnt, -1, COLORS[int(c)], 1)
        if boxes is not None:
            x1, y1, x2, y2 = [int(round(v)) for v in boxes[k]]
            cv2.rectangle(out, (x1, y1), (x2 - 1, y2 - 1), COLORS[int(c)], 1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data", help="output dir of synth_plans.py")
    ap.add_argument("num", nargs="?", type=int, default=24)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
                                                  "aug_preview"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    ds = PlanDataset(a.data, train=True)
    rng = np.random.default_rng(0)
    idx = rng.choice(len(ds.items), size=min(a.num, len(ds.items)), replace=False)
    n0 = n1 = 0
    per0, per1 = np.zeros(len(CLASSES) + 1, int), np.zeros(len(CLASSES) + 1, int)
    rows = []
    for j, i in enumerate(idx):
        im, rgb, masks, labels = load_image(ds.items[int(i)][2], *ds.items[int(i)][:2])
        x, t = ds.prepare(im, rgb, masks, labels)
        img = (x.permute(1, 2, 0).numpy() * 255).round().astype(np.uint8)
        m, lab, box = t["masks"].numpy(), t["labels"].numpy(), t["boxes"].numpy()
        for k in range(len(lab)):  # box == tight box of its mask (+-1 px)
            ys, xs = np.nonzero(m[k])
            tight = np.array([xs.min(), ys.min(), xs.max() + 1, ys.max() + 1])
            assert np.abs(tight - box[k]).max() <= 1.0, (im["file_name"], k, tight, box[k])
        n0 += len(labels); n1 += len(lab)
        np.add.at(per0, labels, 1); np.add.at(per1, lab, 1)
        left = draw(rgb, masks, labels)
        right = draw(img, m, lab, box)
        sep = np.full((img.shape[0], 6, 3), 128, np.uint8)
        pan = np.concatenate([left, sep, img, sep, right], axis=1)
        cv2.putText(pan, f"{len(labels)} -> {len(lab)} instances | {im['file_name'][:60]}", (8, 18),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
        name = f"{j:03d}.png"
        cv2.imwrite(os.path.join(a.out, name), cv2.cvtColor(pan, cv2.COLOR_RGB2BGR))
        rows.append(f'<p>{html.escape(name)}<br><img src="{name}" width="100%"></p>')
    open(os.path.join(a.out, "index.html"), "w").write("<html><body>" + "\n".join(rows) + "</body></html>")
    print(f"saved {len(idx)} previews to {a.out} (index.html); plans: {len(ds.items)}")
    print(f"GT instances kept after augmentation: {n1}/{n0} ({100 * n1 / max(n0, 1):.1f}%)")
    print("per class kept: " + ", ".join(f"{c} {per1[k + 1]}/{per0[k + 1]}" for k, c in enumerate(CLASSES)))
    print("mask/box consistency: OK (every box is the tight box of its mask, <= 1 px)")


if __name__ == "__main__":
    main()
