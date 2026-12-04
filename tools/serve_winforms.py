"""
=== panedrone: server for the .NET (WinForms) viewer (base_url = http://localhost:9003/api/). Only the routes that client calls, with the responses it expects (COCO JSON,
category_id = index in its own 23-name class list). Replaces the older server of that client; the model and the inference are
the ones of this repository (tools/model.py, tools/predict.py), as in tools/serve.py.

    python tools/serve_winforms.py      no arguments: the settings are the constants below

    POST   /api/shared                                 upload (multipart "file") -> 201, the path to pass back below
    DELETE /api/shared?rel_path=...                    deletes an uploaded image -> 204
    GET    /api/inference/by-rel-path/as-json?rel_path=...   prediction as COCO JSON, coordinates in the image
                                                       downscaled to the model input (the client's "norm size")
    GET    /api/dnn/current-model-path                 the name shown in the client's title
    GET    /api/dnn/hot-reload                         eNNN.pt of ${FP_RUN} (paths.json), newest first
    POST   /api/dnn/hot-reload?h5_path=...|last        loads a checkpoint ("last" = the newest)
"""
import glob
import os
import re
import sys
import threading
import time
from datetime import datetime

import cv2
import uvicorn
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as mdl  # noqa: E402
import paths  # noqa: E402
from predict import detect  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEIGHTS = os.path.join(ROOT, "weights")  # without ${FP_RUN}: the shipped weights
# the client keeps the paths the server returned on upload (its DS.xml) and sends them back: they are relative to
# ${FP_WINFORMS} (paths.json; default winforms_shared/, git-ignored), the plans lie in its POOL subfolder
POOL = "front-end/static/pool/shared"
HOST = "localhost"
PORT = 9003
CONF = 0.5
MAX_BYTES = 50 * 1024 * 1024

# the client indexes its own copy of this list (in its Shared/ sources): category_id = index here
CLIENT_CLASSES = ["BG", "doors", "bathtub", "bed", "bed2", "door", "door-s", "door2", "h-wall", "l-sofa", "opening",
                  "shower", "sink", "sofa1", "sofa2", "sofa3", "stair", "stove", "toilet", "vanity", "wall", "window",
                  "door-f"]


class Model:
    net = None
    size = 1024
    name = ""
    device = "cpu"  # always: the GPU is left to the training
    lock = threading.Lock()  # one request on the network at a time; also guards a hot reload


def load(path):
    net, size, epoch = mdl.load(path, Model.device, score_thresh=CONF)
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    with Model.lock:
        Model.net, Model.size, Model.name = net, size, f"{os.path.splitext(rel)[0]}_{Model.device}"
    print(f"{rel}: epoch {epoch}, input {size}, {Model.device}")


def checkpoints():
    """what the training sees: eNNN.pt of ${FP_RUN} (paths.json, read again on every call), newest first.
    last.pt is skipped: train.py replaces it every epoch, and on Windows a file held open by the server would make
    that replace fail."""
    paths.reload()
    try:
        out = glob.glob(os.path.join(paths.value("FP_RUN"), "e*.pt"))
    except KeyError:
        out = glob.glob(os.path.join(WEIGHTS, "*.pt"))
    return sorted(out, key=os.path.getmtime, reverse=True)


def to_rel(path):
    return os.path.relpath(path, ROOT).replace("\\", "/")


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
        raise HTTPException(400, f"{rel_path}: not in {POOL}/")
    if not os.path.isfile(p):
        raise HTTPException(404, f"{rel_path}: no such file in {root}")
    return p


def coco_json(h, w, objects):
    """the format of the old Mask R-CNN server: bbox [x, y, w, h], segmentation [[4 corners]]"""
    now = datetime.now().isoformat()
    anns = []
    for i, o in enumerate(objects):
        poly = o["poly"]
        xs, ys = poly[0::2], poly[1::2]
        x0, y0 = max(0.0, min(xs)), max(0.0, min(ys))
        x1, y1 = min(float(w), max(xs)), min(float(h), max(ys))
        area = abs(sum(xs[k] * ys[k - 1] - xs[k - 1] * ys[k] for k in range(len(xs)))) / 2
        anns.append({"id": i, "image_id": 1, "iscrowd": 0, "category_id": CLIENT_CLASSES.index(o["class"]),
                     "bbox": [x0, y0, x1 - x0, y1 - y0], "area": area, "segmentation": [poly]})
    return {
        "info": {"year": str(datetime.now().year), "version": "2.0.0", "description": Model.name,
                 "contributor": "-", "url": "-", "date_created": now},
        "licenses": [{"id": 1, "url": "-", "name": "-"}],
        "categories": [{"id": i, "name": n, "supercategory": ""} for i, n in enumerate(CLIENT_CLASSES)],
        "images": [{"id": 1, "width": w, "height": h, "license": 1, "file_name": f"inference ({h}, {w}, 3)",
                    "date_captured": now}],
        "annotations": anns,
    }


app = FastAPI(title="torch-floorplans for the .NET viewer")


@app.exception_handler(Exception)
def on_error(request, err):
    return JSONResponse(status_code=400, content={"message": f"Failed to execute: {request.method}: {request.url}. "
                                                             f"Detail: {err}"})


@app.get("/api/dnn/current-model-path")
def current_model_path():
    return Model.name


@app.get("/api/dnn/hot-reload")
def list_checkpoints():
    return [to_rel(p) for p in checkpoints()]


@app.post("/api/dnn/hot-reload")
def hot_reload(h5_path: str):  # parameter name kept for the client
    path = checkpoints()[0] if h5_path == "last" else os.path.join(ROOT, h5_path)
    load(path)
    return Model.name


@app.post("/api/shared", status_code=201)
def upload(file: UploadFile = File(...)):
    stem, ext = os.path.splitext(os.path.basename(file.filename or "plan.png"))
    stem = re.sub(r"[^\w.\- ]+", "_", stem).strip(" .") or "plan"
    root = winforms_root()
    pool = os.path.join(root, POOL)
    os.makedirs(pool, exist_ok=True)
    out, i = os.path.join(pool, stem + ext), 1
    while os.path.exists(out):
        out, i = os.path.join(pool, f"{stem}_{i}{ext}"), i + 1
    with open(out, "wb") as f:
        f.write(file.file.read(MAX_BYTES))
    return os.path.relpath(out, root).replace("\\", "/")


@app.delete("/api/shared", status_code=204)
def delete(rel_path: str):
    os.remove(shared_path(rel_path))


@app.get("/api/inference/by-rel-path/as-json")
def infer(rel_path: str):
    path = shared_path(rel_path)
    bgr = cv2.imread(path, cv2.IMREAD_COLOR)
    if bgr is None:
        raise HTTPException(400, f"{rel_path}: not an image")
    # the client draws in the image downscaled to the model input: downscale here (INTER_AREA, as plan_io.prepare),
    # so that the polygons come out in those pixels
    h, w = bgr.shape[:2]
    s = Model.size / max(h, w)
    if s < 1:
        bgr = cv2.resize(bgr, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    h, w = bgr.shape[:2]
    t0 = time.time()
    with Model.lock:
        objects = detect(Model.net, bgr, Model.size, Model.device)
    print(f"{os.path.basename(path)}: {len(objects)} objects, {time.time() - t0:.2f} s")
    return coco_json(h, w, objects)


def main():
    ckpts = checkpoints()
    assert ckpts, "no checkpoints: ${FP_RUN} has no eNNN.pt yet"
    load(ckpts[0])
    uvicorn.run(app, host=HOST, port=PORT)


if __name__ == "__main__":
    main()
