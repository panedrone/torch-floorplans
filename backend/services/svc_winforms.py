"""the .NET (WinForms) viewer: its pool of uploaded plans, the checkpoints it may load, a prediction in the
format of the old Mask R-CNN server"""
import os
import re
from datetime import datetime

import cv2

import paths
from checkpoints import checkpoints
from config import CLIENT_CLASSES, CONF, MAX_BYTES, POOL, ROOT, to_rel
from services.errors import BadRequest, NotFound


def winforms_root():
    """${FP_WINFORMS} (paths.json, read again on every call)"""
    paths.reload()
    try:
        return paths.value("FP_WINFORMS")
    except KeyError:
        return os.path.join(ROOT, "winforms_shared")


def shared_path(rel_path):
    """a path the client got from POST /api/shared -> the file under ${FP_WINFORMS}; nothing outside POOL is
    reachable"""
    root = winforms_root()
    p = os.path.realpath(os.path.join(root, rel_path))
    if os.path.dirname(p) != os.path.realpath(os.path.join(root, POOL)):
        raise BadRequest(f"{rel_path}: not in {POOL}/")
    if not os.path.isfile(p):
        raise NotFound(f"{rel_path}: no such file in {root}")
    return p



def coco_json(h, w, objects, model_name):
    """the format of the old Mask R-CNN server: bbox [x, y, w, h], segmentation [[the polygon]] (docs/adr/0020)"""
    now = datetime.now().isoformat()
    anns = []
    for i, o in enumerate(o for o in objects if o["score"] >= CONF):  # the network gives from LOW: CONF as before
        poly = o["poly"]
        xs, ys = poly[0::2], poly[1::2]
        x0, y0 = max(0.0, min(xs)), max(0.0, min(ys))
        x1, y1 = min(float(w), max(xs)), min(float(h), max(ys))
        area = abs(sum(xs[k] * ys[k - 1] - xs[k - 1] * ys[k] for k in range(len(xs)))) / 2
        anns.append({"id": i, "image_id": 1, "iscrowd": 0, "category_id": CLIENT_CLASSES.index(o["class"]),
                     "bbox": [x0, y0, x1 - x0, y1 - y0], "area": area, "segmentation": [poly]})
    return {
        "info": {"year": str(datetime.now().year), "version": "2.0.0", "description": model_name,
                 "contributor": "-", "url": "-", "date_created": now},
        "licenses": [{"id": 1, "url": "-", "name": "-"}],
        "categories": [{"id": i, "name": n, "supercategory": ""} for i, n in enumerate(CLIENT_CLASSES)],
        "images": [{"id": 1, "width": w, "height": h, "license": 1, "file_name": f"inference ({h}, {w}, 3)",
                    "date_captured": now}],
        "annotations": anns,
    }



def upload(stream, filename):
    """-> the path under ${FP_WINFORMS} the client passes back (a free name in POOL, never overwrites)"""
    stem, ext = os.path.splitext(os.path.basename(filename or "plan.png"))
    stem = re.sub(r"[^\w.\- ]+", "_", stem).strip(" .") or "plan"
    root = winforms_root()
    pool = os.path.join(root, POOL)
    os.makedirs(pool, exist_ok=True)
    out, i = os.path.join(pool, stem + ext), 1
    while os.path.exists(out):
        out, i = os.path.join(pool, f"{stem}_{i}{ext}"), i + 1
    with open(out, "wb") as f:
        f.write(stream.read(MAX_BYTES))
    return os.path.relpath(out, root).replace("\\", "/")


def delete(rel_path):
    os.remove(shared_path(rel_path))


def listed(engine, fixed):
    """the checkpoints the client may pick; fixed (/prod/): only the model held"""
    return [to_rel(engine.path)] if fixed else [to_rel(p) for p in checkpoints()]


def hot_reload(engine, fixed, h5_path):
    """loads one of the listed checkpoints ("last": the first); fixed: nothing -> the name the client shows"""
    if fixed:
        return engine.winforms_name
    offered = checkpoints()
    if not offered:
        raise NotFound("no checkpoints")
    if h5_path == "last":
        path = offered[0]
    else:  # only what the list offers: no path from the request reaches torch.load
        path = {to_rel(p): p for p in offered}.get(h5_path.replace("\\", "/"))
        if path is None:
            raise NotFound(f"{h5_path}: not among the checkpoints")
    engine.load(path)
    return engine.winforms_name


def infer(engine, rel_path):
    """the client draws in the image downscaled to the model input: downscaled here (INTER_AREA, as
    plan_io.prepare), so that the polygons come out in those pixels"""
    path = shared_path(rel_path)
    bgr = cv2.imread(path, cv2.IMREAD_COLOR)
    if bgr is None:
        raise BadRequest(f"{rel_path}: not an image")
    h, w = bgr.shape[:2]
    s = engine.size / max(h, w)
    if s < 1:
        bgr = cv2.resize(bgr, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    h, w = bgr.shape[:2]
    return coco_json(h, w, engine.detect(bgr, os.path.basename(path)), engine.winforms_name)
