"""
=== panedrone: input / output shared by tools/predict.py (PyTorch) and tools/predict_onnx.py (OpenCV DNN, ONNX Runtime;
no torch needed): request preparation, mask -> polygon, JSON and overlay.
"""
import json
import os

import cv2
import numpy as np

CLASSES = ["wall", "window", "door", "door-s", "door2", "opening", "door-f"]  # labels 1..7
# BGR overlay colours per class
COLORS = {"wall": (255, 120, 0), "window": (255, 0, 255), "door": (0, 200, 255), "door2": (0, 0, 255),
          "opening": (0, 200, 0), "door-s": (0, 160, 0), "door-f": (160, 0, 160)}
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp")


def list_images(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += sorted(os.path.join(p, f) for f in os.listdir(p) if f.lower().endswith(IMAGE_EXT))
        else:
            out.append(p)
    return out


def prepare(bgr, size):
    """-> grey image (HxW uint8) with the longest side == size, and the scale applied. Down: INTER_AREA (other
    interpolations eat thin dashes (openings) and hatching when a big drawing is downscaled). Up: INTER_CUBIC, here
    and not by torchvision (bilinear): 29% fewer objects lost on drawings of ~600 px, measured with v36w1, which was
    trained on torchvision's stretch (docs/adr/0018, 0021); train.py --cubic-up stretches the same way."""
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY) if bgr.ndim == 3 else bgr
    h, w = g.shape
    s = size / max(h, w)
    if s < 1:
        return cv2.resize(g, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA), s
    if s > 1:
        return cv2.resize(g, (round(w * s), round(h * s)), interpolation=cv2.INTER_CUBIC), s
    return g, 1.0


def mask_poly(mask):
    """binary mask -> 4-corner polygon (minAreaRect of the largest contour) or None"""
    cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return None
    return cv2.boxPoints(cv2.minAreaRect(max(cnts, key=cv2.contourArea))).reshape(-1)


def result(path, h, w, objects, model):
    return {"image": os.path.basename(path), "width": w, "height": h, "model": model, "objects": objects}


def out_class(name):
    """the class the user sees: one 'wall' -- for the hatched class of docs/adr/0014 and the subclasses of 0007"""
    return "wall" if name == "h-wall" or name.startswith("wall-") else name


def obj(label, score, poly, scale, names=CLASSES):
    p = (np.asarray(poly, np.float64) / scale).round(1).tolist()
    return {"class": out_class(names[int(label) - 1]), "score": round(float(score), 4), "poly": p}


def draw(bgr, objects):
    out = bgr.copy() if bgr.ndim == 3 else cv2.cvtColor(bgr, cv2.COLOR_GRAY2BGR)
    fill = out.copy()
    for o in objects:
        p = np.round(np.array(o["poly"]).reshape(-1, 2)).astype(np.int32)
        cv2.fillPoly(fill, [p], COLORS[o["class"]])
    out = cv2.addWeighted(fill, 0.45, out, 0.55, 0)
    for o in objects:
        p = np.round(np.array(o["poly"]).reshape(-1, 2)).astype(np.int32)
        cv2.polylines(out, [p], True, COLORS[o["class"]], 1, cv2.LINE_AA)
    return out


def save(out_dir, path, bgr, res):
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(path))[0]
    json.dump(res, open(os.path.join(out_dir, stem + ".json"), "w"))
    cv2.imwrite(os.path.join(out_dir, stem + ".png"), draw(bgr, res["objects"]))
