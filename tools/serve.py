"""
=== panedrone: the inference server (FastAPI): one model, two APIs, on one port (PORT, 9003; ~~8000 for the viewer
in web/ besides~~, the author 2026-12-23: one port a server). Loads a checkpoint once and answers
  - the viewer in web/ (http://localhost:9003): the COCO JSON of tools/predict.py (plan_io.coco); serves web/dist when
    it is built;
  - the .NET (WinForms) viewer (its base_url = http://localhost:9003/api/): only the routes that client calls, with the
    responses it expects (COCO JSON, category_id = index in its own 23-name class list).
API docs at /docs. A hot reload from the .NET viewer changes the model for both.
/prod/ (the author, 2026-12-23): both APIs again, /prod/api/... (the .NET viewer's base_url
http://localhost:9003/prod/api/), on the weights GitHub has -- weights/r50v2_1024.pt of origin/main as this clone
last fetched it, read from git, never from the working tree; a hot reload there changes nothing.

    python tools/serve.py          on the CPU (the GPU is left to a training that may be running)
    python tools/serve.py --gpu    on the GPU (CUDA); the other settings are the constants below

The model: the shipped weights (weights/r50v2_1024.pt), the ones a clone of the repository has; /dev/ (below) holds a
model of its own on the newest eNNN.pt of the working folder of checkpoints (the shipped weights when it has none).
A hot reload of the .NET viewer may pick a run's checkpoint.
The working folder is ${FP_CHECKPOINTS} (paths.json; default runs/): every run folder in it, one level down. It
stays the same from run to run: a new run is a new folder in it, and docs/adr/0016 keeps there only the runs of the
current synthetic set and the "keep" ones.

The viewer in web/ (/ shows the gallery of the repository; /dev/ the same viewer on the folder DEV_GALLERY next to the
repository, plans kept out of git, its API under /dev/api/..., on a model of its own on the newest eNNN.pt of the
runs, the working tree's viewer: a click shows the cached prediction, the re-infer button moves it to the newest
checkpoint first):
    GET  /api/gallery                          [{name, image}] of the images in the gallery folders
    GET  /api/gallery/{image}                  the image itself
    DELETE /api/gallery/{image}                deletes the image file from its gallery folder
    GET  /api/inference/by-gallery?image=...[&refresh=1]  prediction for a gallery image (cached on disk in
                                               preds_web_demo/cache/ per checkpoint and image version, so a restart
                                               does not predict again; refresh=1 predicts again)
    POST /api/inference/by-uploaded            prediction for an uploaded image (multipart "file" [, "save"])
    GET  /api/inference/by-url?url=...[&save=1] prediction for an image downloaded from a URL
    save=1 also puts the image into the first gallery folder (a free name, never overwrites)

The .NET viewer:
    POST   /api/shared                                 upload (multipart "file") -> 201, the path to pass back below
    DELETE /api/shared?rel_path=...                    deletes an uploaded image -> 204
    GET    /api/inference/by-rel-path/as-json?rel_path=...   prediction as COCO JSON, coordinates in the image
                                                       downscaled to the model input (the client's "norm size")
    GET    /api/dnn/current-model-path                 the name shown in the client's title
    GET    /api/dnn/hot-reload                         eNNN.pt of the runs in ${FP_CHECKPOINTS}, newest first, then
                                                       the shipped weights
    POST   /api/dnn/hot-reload?h5_path=...|last        loads one of them ("last" = the first)
"""
import argparse
import glob
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from datetime import datetime

import cv2
import numpy as np
import torch
import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as mdl  # noqa: E402
import paths  # noqa: E402
import plan_io  # noqa: E402
from predict import detect  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB_DIST = os.path.join(ROOT, "web", "dist")
WEIGHTS = os.path.join(ROOT, "weights")
CKPT = os.path.join(WEIGHTS, "r50v2_1024.pt")  # the shipped weights
GALLERY = [os.path.join(ROOT, "preds_web_demo", "commons")]  # the first folder also receives saved images
DEV_GALLERY = os.path.join(os.path.dirname(ROOT), "torch-floorplans-gallery-dev")  # /dev/: plans kept out of git
# predictions of gallery images, kept across restarts (git-ignored); one JSON per (checkpoint, image) pair
PRED_CACHE = os.path.join(ROOT, "preds_web_demo", "cache")
SHAPES = ",".join(plan_io.POLY_CLASSES) + "-" + ",".join(plan_io.OFF_CLASSES)  # in the cache keys (with the classes not given out, 0049): another list of polygon classes (docs/adr/0021), another file
# "localhost" listens on 127.0.0.1 and ::1 alike: the .NET client may try ::1 first, and on Windows a refused
# connection is retried for seconds before it falls back; 0.0.0.0 in the container (docker/serve.Dockerfile)
HOST = os.environ.get("FP_HOST", "localhost")
PORT = 9003  # both viewers (web/nginx.conf, web/vite.config.js, the .NET viewer's base_url); ~~8000 the viewer in
# web/, 9003 the .NET one~~ (the author, 2026-12-23: one port a server)
PROD_REF = "origin/main"  # /prod/: the weights GitHub has, as this clone last fetched them
PROD_DIR = os.path.join(WEIGHTS, "prod")  # where they are written out of git (*.pt: git-ignored)
CONF = 0.7  # (0.5 until 2026-12-19, 0.6 until 2026-12-21, the author) what the .NET viewer gets (coco_json()); the viewer in web/ gets everything from LOW and hides by its slider
LOW = 0.05  # the network's own threshold (the author, 2026-12-19: a slider of the confidence in the viewer, to see what
# the empty places hold and what with); the objects at CONF and above are the same as with CONF as the threshold
MAX_BYTES = 50 * 1024 * 1024

# the .NET viewer: the paths it keeps (its DS.xml) are relative to ${FP_WINFORMS} (paths.json; default
# winforms_shared/, git-ignored), the plans lie in its POOL subfolder
POOL = "front-end/static/pool/shared"
# the client indexes its own copy of this list (in its Shared/ sources): category_id = index here
CLIENT_CLASSES = ["BG", "doors", "bathtub", "bed", "bed2", "door", "door-s", "door2", "h-wall", "l-sofa", "opening",
                  "shower", "sink", "sofa1", "sofa2", "sofa3", "stair", "stove", "toilet", "vanity", "wall", "window",
                  "door-f", "fireplace"]
WINFORMS_ROUTES = ("/api/shared", "/api/dnn/", "/api/inference/by-rel-path/")


def to_rel(path):
    return os.path.relpath(path, ROOT).replace("\\", "/")


def run_checkpoints():
    """eNNN.pt of every run folder in the working folder of checkpoints, ${FP_CHECKPOINTS} (paths.json, read again
    on every call; default runs/), newest first. (train.py writes no last.pt
    since 2026-12-08; one left by an older run is skipped: it is not an inference checkpoint.)"""
    paths.reload()
    out = glob.glob(os.path.join(paths.checkpoints_dir(), "*", "e*.pt"))
    return sorted(out, key=os.path.getmtime, reverse=True)


def checkpoints():
    """what a hot reload may load: the training run first, then the shipped weights"""
    return run_checkpoints() + sorted(glob.glob(os.path.join(WEIGHTS, "*.pt")))


class CocoInfo(BaseModel):
    description: str  # the checkpoint the prediction was made by
    device: str = ""  # where the server runs it: "cpu" or "cuda" (not part of COCO; the viewer shows it as a badge)


class CocoImage(BaseModel):
    id: int
    file_name: str
    width: int
    height: int


class CocoCategory(BaseModel):
    id: int
    name: str


class CocoAnnotation(BaseModel):
    id: int
    image_id: int
    category_id: int
    score: float
    bbox: list[float]  # [x, y, width, height]
    area: float
    segmentation: list[list[float]]  # one polygon, 4 corners or more (docs/adr/0020): [[x1, y1, ... xn, yn]]
    iscrowd: int


class CocoPrediction(BaseModel):
    """the answer of the inference routes of the viewer in web/: plan_io.coco()"""
    info: CocoInfo
    images: list[CocoImage]
    categories: list[CocoCategory]
    annotations: list[CocoAnnotation]


class Engine:
    """the one model of the server; a reload swaps it under the lock that every prediction takes"""

    def __init__(self, device):
        self.device = device
        self.lock = threading.Lock()  # one request on the network at a time; also guards a reload
        self.net, self.size, self.path = None, 1024, ""
        self.newest = False  # /dev/: a re-infer of the viewer first loads the newest run checkpoint

    def load(self, path):
        net, size, epoch = mdl.load(path, self.device, score_thresh=LOW)  # outside the lock: requests go on
        with self.lock:
            self.net, self.size, self.path = net, size, path
        print(f"{to_rel(path)}: epoch {epoch}, input {size}, {self.device}")

    @property
    def name(self):
        """the viewer in web/ shows it as the checkpoint"""
        return to_rel(self.path)

    @property
    def winforms_name(self):
        """the .NET viewer shows the file name in its title and what follows the last "_" in its two badges (the
        checkpoint of the shown prediction, the checkpoint the server holds): runs/r50v2_1024_v41d2/e020.pt ->
        runs/r50v2_1024_v41d2/cpu_v41d2-e020, the shipped weights -> weights/cpu_r50v2-1024"""
        folder, stem = os.path.split(os.path.splitext(to_rel(self.path))[0])
        run = os.path.basename(folder).rsplit("_", 1)[-1]
        tag = f"{run}-{stem}" if re.fullmatch(r"e\d+", stem) else stem.replace("_", "-")
        return f"{folder}/{self.device}_{tag}"

    def follow(self):
        """/dev/: on the newest eNNN.pt of the runs; a checkpoint that does not load (still being written) leaves the
        model as it is"""
        run = run_checkpoints() if self.newest else []
        if run and os.path.normcase(os.path.abspath(run[0])) != os.path.normcase(os.path.abspath(self.path)):
            try:
                self.load(run[0])
            except Exception as err:  # noqa: BLE001 -- the next re-infer tries again
                print(f"{to_rel(run[0])}: not loaded ({err}); staying on {self.name}")

    def detect(self, bgr, image_name):
        t0 = time.time()
        with self.lock:
            objects = detect(self.net, bgr, self.size, self.device)
        print(f"{image_name}: {len(objects)} objects, {time.time() - t0:.2f} s")
        return objects


def create_app(engine, gallery_dirs):
    app = FastAPI(title="torch-floorplans", description="Walls, windows, doors and openings on floor plans")
    add_web_api(app, engine, gallery_dirs)
    add_winforms_api(app, engine)

    @app.exception_handler(Exception)
    def on_error(request, err):
        """the .NET viewer expects a 400 with a message; the viewer in web/ gets the plain 500 as before"""
        if request.url.path.startswith(WINFORMS_ROUTES):
            return JSONResponse(status_code=400, content={
                "message": f"Failed to execute: {request.method}: {request.url}. Detail: {err}"})
        return PlainTextResponse("Internal Server Error", status_code=500)

    if os.path.isdir(DEV_GALLERY):  # the viewer on the folder kept out of git; its relative api/ calls land here
        dev = FastAPI()
        dev_engine = Engine(engine.device)  # the newest checkpoint of the runs, whatever the root holds
        dev_engine.newest = True
        run = run_checkpoints()
        dev_engine.load(run[0] if run else CKPT)
        add_web_api(dev, dev_engine, [DEV_GALLERY])
        if os.path.isdir(WEB_DIST):
            dev.mount("/", StaticFiles(directory=WEB_DIST, html=True), name="web")

        @app.get("/dev", include_in_schema=False)
        def dev_root():
            return RedirectResponse("/dev/")  # the viewer's relative api/ calls need the slash

        app.mount("/dev", dev, name="dev")
    pw = prod_weights()
    if pw:  # /prod/: the weights GitHub has, both APIs
        prod = FastAPI()
        prod_engine = Engine(engine.device)
        prod_engine.load(pw)
        add_web_api(prod, prod_engine, gallery_dirs)
        add_winforms_api(prod, prod_engine, fixed=True)
        prod.add_exception_handler(Exception, on_error)
        if os.path.isdir(WEB_DIST):
            prod.mount("/", StaticFiles(directory=WEB_DIST, html=True), name="web")

        @app.get("/prod", include_in_schema=False)
        def prod_root():
            return RedirectResponse("/prod/")

        app.mount("/prod", prod, name="prod")
    if os.path.isdir(WEB_DIST):  # last: it takes every path the routes above leave
        app.mount("/", StaticFiles(directory=WEB_DIST, html=True), name="web")
    return app


# ... the viewer in web/ ..............................................................................................
def file_stamp(path):
    """what tells one version of a file from another without reading it"""
    st = os.stat(path)
    return f"{os.path.abspath(path)}|{st.st_size}|{st.st_mtime_ns}"


def cache_file(model_path, device, image_path):
    """the cache file of a prediction: another checkpoint, device or score threshold, or a changed image -> another
    file, so nothing has to be invalidated; stale files are just never read again. The device is in the key because
    the GPU computes in another precision: its polygons may differ from the CPU's in the last digits"""
    key = f"{file_stamp(model_path)}|{device}|{LOW}|{file_stamp(image_path)}|{SHAPES}"
    return os.path.join(PRED_CACHE, hashlib.sha1(key.encode("utf-8")).hexdigest() + ".json")


def latest_file(device, image_path):
    """the cache file of the last prediction of an image, whatever checkpoint made it: a gallery click shows it
    when the server's checkpoint has none of its own, so a new checkpoint does not re-infer the whole gallery
    behind the author's back; the re-infer button of the viewer (refresh) is what runs the new one"""
    key = f"latest|{device}|{LOW}|{file_stamp(image_path)}|{SHAPES}"
    return os.path.join(PRED_CACHE, hashlib.sha1(key.encode("utf-8")).hexdigest() + ".json")


def read_json(f):
    try:
        with open(f, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None  # missing or broken: the next candidate


def write_json(f, out):
    os.makedirs(PRED_CACHE, exist_ok=True)
    tmp = f"{f}.{threading.get_ident()}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(out, fh)
    os.replace(tmp, f)


def add_web_api(app, engine, gallery_dirs):
    def cached(path):
        """the prediction of a gallery image already on disk, or None: the server's checkpoint's own, else the
        last one of any checkpoint (its badge in the viewer names the checkpoint that made it). Files written
        before the "latest" file existed are found by the keys of the checkpoints at hand, the newest file wins"""
        if not os.path.isfile(engine.path):  # the server's checkpoint removed (docs/adr/0016: a new run cleans
            engine.follow()  # the old ones): /dev/ moves to the newest; else the cache of others answers
        try:
            own = cache_file(engine.path, engine.device, path)
        except OSError:
            own = None
        if own and (out := read_json(own)) is not None:
            return out
        latest = latest_file(engine.device, path)
        if (out := read_json(latest)) is not None:
            return out
        found = []
        for ck in [CKPT] + run_checkpoints():
            try:
                f = cache_file(ck, engine.device, path)
            except OSError:
                continue  # a checkpoint removed meanwhile
            if os.path.isfile(f):
                found.append(f)
        for f in sorted(found, key=os.path.getmtime, reverse=True):
            if (out := read_json(f)) is not None:
                return out  # read only: the cache is written by a prediction, never by a lookup
        return None

    def cached_predict(path, image, refresh=False):
        """a gallery image: the prediction from the cache on disk (cached()), or predicted and put there; refresh
        (the re-infer button) always predicts with the server's checkpoint"""
        if not refresh and (out := cached(path)) is not None:
            out["info"]["device"] = engine.device  # the key holds the device; older files lack the field
            return out
        if refresh:
            engine.follow()
        model_path = engine.path
        out = predict(cv2.imread(path, cv2.IMREAD_COLOR), image)
        if engine.path == model_path and os.path.isfile(model_path):  # a hot reload during the prediction, or the
            write_json(cache_file(model_path, engine.device, path), out)  # checkpoint's file gone: no key for it
            write_json(latest_file(engine.device, path), out)
        return out

    def gallery():
        # basename -> path; the first folder wins on equal names
        out = {}
        for p in plan_io.list_images(gallery_dirs):
            out.setdefault(os.path.basename(p), p)
        return out

    def predict(bgr, image_name):
        if bgr is None:
            raise HTTPException(400, f"{image_name}: not an image")
        h, w = bgr.shape[:2]
        out = plan_io.coco(image_name, h, w, engine.detect(bgr, image_name), engine.name)
        out["info"]["device"] = engine.device
        return out

    def decode(data):
        return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)

    def save_to_gallery(data, bgr, name):
        """-> the name under which the image went into the first gallery folder"""
        if not gallery_dirs:
            raise HTTPException(400, "no gallery folder to save to")
        stem, ext = os.path.splitext(os.path.basename(name))
        stem = re.sub(r"[^\w.\- ]+", "_", stem).strip(" .") or "plan"
        if ext.lower() not in plan_io.IMAGE_EXT:
            ext, data = ".png", cv2.imencode(".png", bgr)[1].tobytes()
        taken = gallery()
        out, i = stem + ext, 1
        while out in taken or os.path.exists(os.path.join(gallery_dirs[0], out)):
            out, i = f"{stem}_{i}{ext}", i + 1
        os.makedirs(gallery_dirs[0], exist_ok=True)
        with open(os.path.join(gallery_dirs[0], out), "wb") as f:
            f.write(data)
        print("saved to the gallery:", out)
        return out

    def predict_bytes(data, name, save):
        bgr = decode(data)
        if save and bgr is not None:
            name = save_to_gallery(data, bgr, name)
            return cached_predict(gallery()[name], name)
        return predict(bgr, name)

    @app.get("/api/gallery", tags=["Gallery"])
    def list_gallery():
        return [{"name": os.path.splitext(n)[0], "image": n} for n in gallery()]  # folder order, sorted inside a folder

    @app.get("/api/gallery/{image}", tags=["Gallery"])
    def gallery_image(image: str):
        path = gallery().get(image)
        if path is None:
            raise HTTPException(404, f"{image} is not in the gallery")
        return FileResponse(path)

    @app.delete("/api/gallery/{image}", tags=["Gallery"], status_code=204)
    def delete_from_gallery(image: str):
        path = gallery().get(image)  # only a file the gallery lists, so no path from the request reaches the disk
        if path is None:
            raise HTTPException(404, f"{image} is not in the gallery")
        os.remove(path)
        print("deleted from the gallery:", path)

    @app.get("/api/inference/by-gallery", tags=["Inference"], response_model=CocoPrediction)
    def by_gallery(image: str, refresh: bool = False):
        path = gallery().get(image)
        if path is None:
            raise HTTPException(404, f"{image} is not in the gallery")
        return cached_predict(path, image, refresh)

    @app.post("/api/inference/by-uploaded", tags=["Inference"], response_model=CocoPrediction)
    def by_uploaded(file: UploadFile = File(...), save: bool = Form(False)):
        return predict_bytes(file.file.read(MAX_BYTES), file.filename or "upload", save)

    @app.get("/api/inference/by-url", tags=["Inference"], response_model=CocoPrediction)
    def by_url(url: str, save: bool = False):
        if not url.startswith(("http://", "https://")):
            raise HTTPException(400, "http(s) URL expected")
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "torch-floorplans"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read(MAX_BYTES)
        except Exception as e:
            raise HTTPException(400, f"{url}: {e}")
        return predict_bytes(data, os.path.basename(url.split("?")[0]) or "url", save)


# ... the .NET (WinForms) viewer .......................................................................................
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


def prod_weights():
    """/prod/: weights/r50v2_1024.pt of PROD_REF out of git into PROD_DIR, named by its blob (written once) -> the
    path, or None when the clone has no such ref"""
    git = ["git", "-C", ROOT]
    try:
        blob = subprocess.run(git + ["rev-parse", f"{PROD_REF}:weights/r50v2_1024.pt"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as err:
        print(f"/prod/: no weights of {PROD_REF} ({err})")
        return None
    path = os.path.join(PROD_DIR, f"r50v2_1024_{blob[:12]}.pt")
    if not os.path.isfile(path):
        os.makedirs(PROD_DIR, exist_ok=True)
        with open(path + ".part", "wb") as fh:
            subprocess.run(git + ["cat-file", "blob", blob], stdout=fh, check=True)
        os.replace(path + ".part", path)
    return path


def add_winforms_api(app, engine, fixed=False):
    """fixed: /prod/ -- the hot reload lists only the model held and loads nothing"""
    tags = [".NET viewer"]

    @app.get("/api/dnn/current-model-path", tags=tags)
    def current_model_path():
        return engine.winforms_name

    @app.get("/api/dnn/hot-reload", tags=tags)
    def list_checkpoints():
        return [to_rel(engine.path)] if fixed else [to_rel(p) for p in checkpoints()]

    @app.post("/api/dnn/hot-reload", tags=tags)
    def hot_reload(h5_path: str):  # parameter name kept for the client
        if fixed:
            return engine.winforms_name
        listed = checkpoints()
        if not listed:
            raise HTTPException(404, "no checkpoints")
        if h5_path == "last":
            path = listed[0]
        else:  # only what the list offers: no path from the request reaches torch.load
            path = {to_rel(p): p for p in listed}.get(h5_path.replace("\\", "/"))
            if path is None:
                raise HTTPException(404, f"{h5_path}: not among the checkpoints")
        engine.load(path)
        return engine.winforms_name

    @app.post("/api/shared", status_code=201, tags=tags)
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

    @app.delete("/api/shared", status_code=204, tags=tags)
    def delete(rel_path: str):
        os.remove(shared_path(rel_path))

    @app.get("/api/inference/by-rel-path/as-json", tags=tags)
    def infer(rel_path: str):
        path = shared_path(rel_path)
        bgr = cv2.imread(path, cv2.IMREAD_COLOR)
        if bgr is None:
            raise HTTPException(400, f"{rel_path}: not an image")
        # the client draws in the image downscaled to the model input: downscale here (INTER_AREA, as
        # plan_io.prepare), so that the polygons come out in those pixels
        h, w = bgr.shape[:2]
        s = engine.size / max(h, w)
        if s < 1:
            bgr = cv2.resize(bgr, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
        h, w = bgr.shape[:2]
        return coco_json(h, w, engine.detect(bgr, os.path.basename(path)), engine.winforms_name)


# ... start ...........................................................................................................
def listen(host, ports):
    """bound sockets for every address of host on every port; localhost is 127.0.0.1 and ::1 whatever the hosts
    file says (on some Linux machines it names only 127.0.0.1)"""
    socks, seen = [], set()
    hosts = ("127.0.0.1", "::1") if host == "localhost" else (host,)
    for port in ports:
        bound = 0
        for family, kind, proto, _, addr in (a for h in hosts
                                             for a in socket.getaddrinfo(h, port, type=socket.SOCK_STREAM)):
            if (family, addr[:2]) in seen:
                continue
            seen.add((family, addr[:2]))
            s = socket.socket(family, kind, proto)
            if family == socket.AF_INET6:
                s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
            if os.name != "nt":  # on Windows SO_REUSEADDR lets a second server take the port
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind(addr)
            except OSError as e:  # no IPv6 on this machine, ...
                s.close()
                print(f"not listening on {addr[0]}:{port}: {e}")
                continue
            socks.append(s)
            bound += 1
        if not bound:
            raise SystemExit(f"cannot listen on {host}:{port}")
    return socks


def main():
    ap = argparse.ArgumentParser(description="the inference server of the viewer in web/ and the .NET viewer")
    ap.add_argument("--gpu", action="store_true", help="run the model on the GPU (CUDA); default: the CPU")
    args = ap.parse_args()
    if args.gpu and not torch.cuda.is_available():
        raise SystemExit("--gpu: CUDA is not available to this torch (a CPU build, or no driver)")
    engine = Engine("cuda" if args.gpu else "cpu")
    engine.load(CKPT)
    app = create_app(engine, GALLERY)
    print(f"the viewer in web/: http://{HOST}:{PORT}, the .NET viewer: http://{HOST}:{PORT}/api/, "
          f"GitHub's weights: /prod/")
    uvicorn.Server(uvicorn.Config(app)).run(sockets=listen(HOST, (PORT,)))


if __name__ == "__main__":
    main()
