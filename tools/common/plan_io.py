"""
=== panedrone: input / output shared by tools/inference/predict.py (PyTorch) and tools/inference/predict_onnx.py (OpenCV DNN, ONNX Runtime;
no torch needed): request preparation, mask -> polygon, the COCO file of a prediction and the overlay.
"""
import json
import os

import cv2
import numpy as np

CLASSES = ["wall", "window", "door", "door-s", "door2", "opening", "door-f", "fireplace", "gap-line",
           "open-line"]  # labels 1..10
# BGR overlay colours per class
COLORS = {"wall": (255, 120, 0), "window": (255, 0, 255), "door": (0, 200, 255), "door2": (0, 106, 255),
          "opening": (45, 82, 160), "door-s": (0, 100, 0), "door-f": (160, 0, 160),
          "fireplace": (226, 43, 138), "gap-line": (0, 160, 160),
          "open-line": (180, 180, 0)}  # gap-line: the gate's line, docs/adr/0103
# the categories of a prediction file: the names, the order and the ids (0..8) of the labels the generator writes
# (tools/training/generator/common/synth_plans.py CATS; tests/test_predictions_coco.py holds the two together), so a prediction opens
# wherever the labels do. Not the order of CLASSES: that one is the order of the model's outputs
COCO_CATS = ["wall", "window", "door", "door2", "opening", "door-s", "door-f", "fireplace", "gap-line", "open-line"]
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp")


def list_images(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += sorted(os.path.join(p, f) for f in os.listdir(p) if f.lower().endswith(IMAGE_EXT))
        else:
            out.append(p)
    return out


def prepare(bgr, size, colour=False, up=True, neg=False):
    g, s = _prepare(bgr, size, colour, up)
    return (255 - g if neg else g), s  # docs/adr/0065: a checkpoint trained on the negative (net.neg) gets it


def _prepare(bgr, size, colour=False, up=True):
    """-> grey image (HxW uint8), or with colour the RGB image (HxWx3, docs/adr/0010), with the longest side == size,
    and the scale applied. Down: INTER_AREA (other
    interpolations eat thin dashes (openings) and hatching when a big drawing is downscaled). Up: INTER_CUBIC, here
    and not by torchvision (bilinear): 29% fewer objects lost on drawings of ~600 px, measured with v36w1, which was
    trained on torchvision's stretch (docs/adr/0003, 0003); train.py --cubic-up stretches the same way.
    up=False (a model with the black square, docs/adr/0014: net.pad): a smaller image is left as it is."""
    if colour:
        g = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB if bgr.ndim == 3 else cv2.COLOR_GRAY2RGB)
    else:
        g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY) if bgr.ndim == 3 else bgr
    h, w = g.shape[:2]
    s = size / max(h, w)
    if s < 1:
        return cv2.resize(g, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA), s
    if s > 1 and up:
        return cv2.resize(g, (round(w * s), round(h * s)), interpolation=cv2.INTER_CUBIC), s
    return g, 1.0


def chw(g):
    """prepare()'s image -> the model input as float32 3xHxW in 0..1: grey repeated to three channels, RGB as it is"""
    x = np.repeat(g[None], 3, 0) if g.ndim == 2 else g.transpose(2, 0, 1)
    return np.ascontiguousarray(x, np.float32) / 255.0


POLY_TOL, POLY_TOL_MIN, POLY_TOL_MAX = 0.15, 2.0, 3.0  # docs/adr/0020: of the short side, px at least, px at most
OFF_CLASSES = ("fireplace",)  # docs/adr/0049 (2026-12-17): not given out, whatever the checkpoint finds
POLY_CLASSES = ("door", "door-f", "fireplace")  # docs/adr/0021: given out as the polygon, the rest as the rectangle (door2 since 2026-12-10; fireplace in since 2026-12-17)


REGION_CLASSES = ("door", "door-f")  # docs/adr/0105: given out as the convex hull of the mask, the sector as whoever looks
# knows it: v226 is taught the leaf and the arc alone; a sector is its own hull
REGION_PART = 0.1  # a piece of the mask smaller than this share of its largest is no part of the door


def region(points):
    """the convex hull of points x0, y0, x1, y1 ... (a list or an N x 2 array) -> a flat list"""
    p = np.asarray(points, np.float32).reshape(-1, 2)
    return cv2.convexHull(p).reshape(-1).tolist()


def mask_poly(mask, cls=None):
    """binary mask -> the polygon of its largest outer contour (docs/adr/0020) as a flat array x0, y0, x1, y1 ..., or
    None: the rotated rectangle (4 corners) when no point of the contour lies deeper inside it than the tolerance
    (POLY_TOL of the short side, POLY_TOL_MIN to POLY_TOL_MAX px), else the contour simplified by approxPolyDP with
    the same tolerance. cls (docs/adr/0021, what the backend gives out): a class not in POLY_CLASSES gets the
    rotated rectangle whatever the mask; None (labels, measures) the polygon for every class"""
    cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return None
    c = max(cnts, key=cv2.contourArea)
    if cls in REGION_CLASSES:  # the lines of a mask of 28 x 28 may come in pieces: the hull round them all
        least = REGION_PART * len(c)
        c = cv2.convexHull(np.concatenate([k for k in cnts if len(k) >= least]))
    rect = cv2.minAreaRect(c)
    box = cv2.boxPoints(rect)
    if cls is not None and cls not in POLY_CLASSES:
        return box.reshape(-1)
    tol = min(POLY_TOL_MAX, max(POLY_TOL_MIN, POLY_TOL * min(rect[1])))
    deep = max(cv2.pointPolygonTest(box, (float(x), float(y)), True) for x, y in c.reshape(-1, 2))
    if deep <= tol and (cls not in REGION_CLASSES or cv2.contourArea(c) > 0.9 * cv2.contourArea(box)):  # a triangle's
        # corners all lie on its rectangle's edges, and it is no rectangle
        return box.reshape(-1)
    p = cv2.approxPolyDP(c, tol, True).reshape(-1, 2)
    if len(p) < 4:
        return box.reshape(-1)
    return p.astype(np.float32).reshape(-1)


def coco(path, h, w, objects, model):
    """objects of obj() -> the prediction for one image as a COCO file: the format of the labels, plus "score" in
    every annotation (the usual extension of COCO results) and the model's name in info.description. bbox is
    [x, y, width, height] of the polygon, cut to the image; segmentation is the polygon itself (docs/adr/0020)"""
    anns = []
    for i, o in enumerate(objects):
        p = o["poly"]
        xs, ys = p[0::2], p[1::2]
        x0, y0 = max(0.0, min(xs)), max(0.0, min(ys))
        x1, y1 = min(float(w), max(xs)), min(float(h), max(ys))
        area = abs(sum(xs[k] * ys[k - 1] - xs[k - 1] * ys[k] for k in range(len(xs)))) / 2
        anns.append({"id": i + 1, "image_id": 1, "category_id": COCO_CATS.index(o["class"]), "score": o["score"],
                     "bbox": [round(x0, 1), round(y0, 1), round(x1 - x0, 1), round(y1 - y0, 1)],
                     "area": round(area, 1), "segmentation": [p], "iscrowd": 0})
    return {"info": {"description": model},
            "images": [{"id": 1, "file_name": os.path.basename(path), "width": w, "height": h}],
            "categories": [{"id": i, "name": c} for i, c in enumerate(COCO_CATS)],
            "annotations": anns}


def out_class(name):
    """the class the user sees: one 'wall' -- for the hatched class of docs/adr/0001 and the subclasses of 0001"""
    return "wall" if name == "h-wall" or name.startswith("wall-") else name


OPENINGS = ("opening", "open-line")  # two dashed lines, one: the checkpoints of v225-v227 (docs/adr/0106, 0109)
OPEN_SAME = 0.7  # the share of the smaller of two openings inside the other: one opening found by both classes


def one_opening(objects, names):
    """an opening found both as one line and as two (docs/adr/0106; the network parts no two classes) given out once,
    the surer; a checkpoint with no class of its own for one line as it was"""
    if "open-line" not in names:
        return objects
    kept = []
    for o in sorted((o for o in objects if o["class"] in OPENINGS), key=lambda o: -o["score"]):
        p = cv2.convexHull(np.float32(o["poly"]).reshape(-1, 2))
        if all(cv2.intersectConvexConvex(p, q)[0] < OPEN_SAME * min(cv2.contourArea(p), cv2.contourArea(q))
               for _, q in kept):
            kept.append((o, p))
    ids = {id(o) for o, _ in kept}
    return [o for o in objects if o["class"] not in OPENINGS or id(o) in ids]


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


def save(out_dir, path, bgr, objects, model):
    """<out_dir>/<name>.json (COCO) and <out_dir>/<name>.png (the overlay)"""
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(path))[0]
    h, w = bgr.shape[:2]
    json.dump(coco(path, h, w, objects, model), open(os.path.join(out_dir, stem + ".json"), "w"))
    cv2.imwrite(os.path.join(out_dir, stem + ".png"), draw(bgr, objects))
