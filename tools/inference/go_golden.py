"""
=== panedrone: the numbers the Go server (goserve/, docs/adr/0094) is held to: what OpenCV and torchvision make of a
picture and of a mask on the way to and from the model, for goserve/services to give the same without them.

    python tools/inference/go_golden.py     writes goserve/services/testdata/golden.json

  grey    cv2.cvtColor BGR2GRAY of colours
  jpeg    cv2.imdecode of JPEG files in colour, every way of thinning the chroma
  area    cv2.resize INTER_AREA of grey pictures (plan_io.prepare's shrink)
  paste   torchvision's paste_masks_in_image of 28x28 masks and their boxes, at 0.5
  poly    plan_io.mask_poly of masks, for a class given out as the rectangle, as the hull and as the polygon
Kept in the repository: a change of goserve that parts from Python fails its golden runs (go test ./...).
"""
import base64
import json
import os
import sys

import cv2
import numpy as np
import torch
from torchvision.models.detection.roi_heads import paste_masks_in_image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import plan_io  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                   "goserve", "services", "testdata", "golden.json")


def b64(a):
    return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode("ascii")


def bits(m):
    """a mask row after row, eight pixels a byte, the first in the high bit"""
    return b64(np.packbits(np.asarray(m, bool).reshape(-1)))


def grey(rng):
    c = np.concatenate([rng.integers(0, 256, (200, 3)), [[0, 0, 0], [255, 255, 255], [255, 0, 0], [0, 255, 0],
                                                         [0, 0, 255], [1, 1, 1], [254, 255, 255]]]).astype(np.uint8)
    y = cv2.cvtColor(c[None], cv2.COLOR_BGR2GRAY)[0]
    return [[int(b), int(g), int(r), int(v)] for (b, g, r), v in zip(c, y)]  # b, g, r, grey


def jpeg(rng):
    """a tinted sheet with lines, as a scanned page is: the file and the colours OpenCV reads of it (b, g, r)"""
    out = []
    for name, ratio in (("444", 0x111111), ("422", 0x211111), ("420", 0x221111), ("440", 0x121111), ("411", 0x411111)):
        for w, h in ((64, 48), (61, 43)):
            pic = np.empty((h, w, 3), np.uint8)
            pic[:] = (205, 228, 236)
            for _ in range(9):
                a, b = ((int(rng.integers(0, w)), int(rng.integers(0, h))) for _ in range(2))
                cv2.line(pic, a, b, [int(v) for v in rng.integers(0, 256, 3)], int(rng.integers(1, 6)))
            file = cv2.imencode(".jpg", pic, [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, ratio])[1]
            out.append({"name": f"{name} {w}x{h}", "file": b64(file), "bgr": b64(cv2.imdecode(file, cv2.IMREAD_COLOR))})
    return out


def area(rng):
    out = []
    for (w, h), (dw, dh) in [((97, 61), (64, 40)), ((120, 90), (60, 45)), ((120, 90), (40, 30)), ((131, 77), (50, 29)),
                             ((200, 33), (64, 11)), ((90, 150), (61, 102)), ((64, 64), (63, 63)),
                             ((150, 107), (64, 45)), ((96, 96), (24, 24)), ((157, 100), (100, 64))]:
        src = rng.integers(0, 256, (h, w)).astype(np.uint8)
        src[h // 3:h // 3 + 2] = 0  # a thin dark line on the noise
        dst = cv2.resize(src, (dw, dh), interpolation=cv2.INTER_AREA)
        out.append({"w": w, "h": h, "dw": dw, "dh": dh, "src": b64(src), "dst": b64(dst)})
    return out


def blob(rng, side=28):
    """a soft mask as the network gives: a shape drawn and blurred"""
    m = np.zeros((side, side), np.float32)
    c = (float(rng.uniform(8, 20)), float(rng.uniform(8, 20)))
    size = (float(rng.uniform(4, 26)), float(rng.uniform(2, 26)))
    if rng.random() < 0.5:
        cv2.ellipse(m, (c, size, float(rng.uniform(0, 180))), 1.0, -1)
    else:
        cv2.fillPoly(m, [np.int32(np.round(cv2.boxPoints((c, size, float(rng.uniform(0, 180))))))], 1.0)
    return np.clip(cv2.GaussianBlur(m, (0, 0), float(rng.uniform(0.6, 2.0))) * float(rng.uniform(0.7, 1.3)), 0, 1)


def paste(rng):
    out = []
    w, h = 90, 70
    for i in range(24):
        m = blob(rng)
        x0, y0 = float(rng.uniform(-8, 70)), float(rng.uniform(-8, 50))
        box = [x0, y0, x0 + float(rng.uniform(0.3, 60)), y0 + float(rng.uniform(0.3, 60))]
        if i == 0:
            box = [10.0, 12.0, 38.0, 40.0]
        if i == 1:
            box = [78.5, 61.0, 90.0, 70.0]  # at the picture's corner
        full = paste_masks_in_image(torch.from_numpy(m)[None, None], torch.tensor([box], dtype=torch.float32),
                                    (h, w))[0, 0].numpy() >= 0.5
        out.append({"mask": b64(m), "box": [float(np.float32(v)) for v in box], "w": w, "h": h, "bits": bits(full)})
    return out


def shapes(rng):
    """binary masks: what a pasted mask may be"""
    out = []
    for _ in range(16):  # rotated rectangles: walls, windows
        m = np.zeros((70, 90), np.uint8)
        r = ((float(rng.uniform(20, 70)), float(rng.uniform(20, 50))),
             (float(rng.uniform(3, 70)), float(rng.uniform(2, 30))), float(rng.uniform(0, 180)))
        cv2.fillPoly(m, [np.int32(np.round(cv2.boxPoints(r)))], 1)
        out.append(m)
    for _ in range(12):  # sectors: a door's leaf and its swing
        m = np.zeros((70, 90), np.uint8)
        a = float(rng.uniform(0, 360))
        cv2.ellipse(m, (int(rng.integers(20, 70)), int(rng.integers(20, 50))), (int(rng.integers(8, 30)),) * 2, a, 0,
                    float(rng.uniform(40, 120)), 1, -1)
        out.append(m)
    for _ in range(8):  # an L and a T: far from a rectangle
        m = np.zeros((70, 90), np.uint8)
        x, y, t = int(rng.integers(5, 40)), int(rng.integers(5, 30)), int(rng.integers(2, 9))
        m[y:y + t, x:x + int(rng.integers(15, 45))] = 1
        m[y:y + int(rng.integers(10, 35)), x:x + t] = 1
        out.append(m)
    for _ in range(8):  # ellipses
        m = np.zeros((70, 90), np.uint8)
        cv2.ellipse(m, ((float(rng.uniform(25, 65)), float(rng.uniform(20, 50))),
                        (float(rng.uniform(4, 50)), float(rng.uniform(4, 40))), float(rng.uniform(0, 180))), 1, -1)
        out.append(m)
    for _ in range(8):  # several blobs and specks: the largest is taken
        m = (rng.random((40, 50)) < 0.08).astype(np.uint8)
        cv2.rectangle(m, (int(rng.integers(0, 30)), int(rng.integers(0, 25))),
                      (int(rng.integers(30, 50)), int(rng.integers(25, 40))), 1, -1 if rng.random() < 0.7 else 1)
        out.append(m)
    for _ in range(6):  # noise alone: specks of no area
        out.append((rng.random((20, 24)) < 0.12).astype(np.uint8))
    one = np.zeros((9, 9), np.uint8)
    one[4, 4] = 1
    row = np.zeros((9, 30), np.uint8)
    row[3, 2:27] = 1
    col = np.zeros((30, 9), np.uint8)
    col[4:22, 5] = 1
    diag = np.eye(25, dtype=np.uint8)
    full = np.ones((30, 44), np.uint8)
    ring = np.zeros((40, 40), np.uint8)
    cv2.circle(ring, (20, 20), 15, 1, 3)
    cv2.rectangle(ring, (17, 17), (23, 23), 1, -1)  # a blob in a hole
    return out + [one, row, col, diag, full, ring, np.zeros((8, 8), np.uint8)]


def poly(rng):
    out = []
    for m in shapes(rng):
        for cls in ("wall", "door", "fireplace"):
            p = plan_io.mask_poly(m.astype(bool), cls)
            out.append({"w": m.shape[1], "h": m.shape[0], "bits": bits(m), "class": cls,
                        "poly": None if p is None else [float(v) for v in p]})
    return out


def main():
    rng = np.random.default_rng(94)
    out = {"cv2": cv2.__version__, "poly_classes": list(plan_io.POLY_CLASSES),
           "region_classes": list(plan_io.REGION_CLASSES), "region_part": plan_io.REGION_PART,
           "poly_tol": [plan_io.POLY_TOL, plan_io.POLY_TOL_MIN, plan_io.POLY_TOL_MAX],
           "grey": grey(rng), "area": area(rng), "paste": paste(rng), "poly": poly(rng),
           "jpeg": jpeg(np.random.default_rng(95))}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, separators=(",", ":"))
    print(OUT, f"{os.path.getsize(OUT) // 1024} KB: grey {len(out['grey'])}, area {len(out['area'])}, "
               f"paste {len(out['paste'])}, poly {len(out['poly'])}, jpeg {len(out['jpeg'])}, OpenCV {cv2.__version__}")


if __name__ == "__main__":
    main()
