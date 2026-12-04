"""
=== panedrone: inference server for the viewer in web/ (FastAPI). Loads a checkpoint once and answers with the
same JSON as tools/predict.py (plan_io.result). Serves web/dist when it is built; API docs at /docs.

    python tools/serve.py      no arguments: the settings are the constants below (CKPT, GALLERY, HOST, PORT, CONF)

    GET  /api/gallery                          [{name, image}] of the images in the gallery folders
    GET  /api/gallery/{image}                  the image itself
    DELETE /api/gallery/{image}                deletes the image file from its gallery folder
    GET  /api/inference/by-gallery?image=...[&refresh=1]  prediction for a gallery image (cached; refresh=1
                                               predicts again)
    POST /api/inference/by-uploaded            prediction for an uploaded image (multipart "file" [, "save"])
    GET  /api/inference/by-url?url=...[&save=1] prediction for an image downloaded from a URL
    save=1 also puts the image into the first gallery folder (a free name, never overwrites)
"""
import os
import re
import sys
import threading
import time
import urllib.request

import cv2
import numpy as np
import torch
import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as mdl  # noqa: E402
import plan_io  # noqa: E402
from predict import detect  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB_DIST = os.path.join(ROOT, "web", "dist")
CKPT = os.path.join(ROOT, "weights", "r50v2_1024.pt")
GALLERY = [os.path.join(ROOT, "preds_web_demo", "commons")]  # the first folder also receives saved images
HOST = os.environ.get("FP_HOST", "127.0.0.1")  # 0.0.0.0 in the container (docker-compose.yml)
PORT = 8000
CONF = 0.5
MAX_BYTES = 50 * 1024 * 1024


def create_app(ckpt, gallery_dirs, device, conf):
    net, size, epoch = mdl.load(ckpt, device, score_thresh=conf)
    print(f"{ckpt}: epoch {epoch}, input {size}, {device}")
    model_name = os.path.basename(ckpt)
    lock = threading.Lock()  # one request on the network at a time
    cache = {}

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
        t0 = time.time()
        with lock:
            objects = detect(net, bgr, size, device)
        print(f"{image_name}: {len(objects)} objects, {time.time() - t0:.2f} s")
        return plan_io.result(image_name, h, w, objects, model_name)

    def decode(data):
        return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)

    def save_to_gallery(data, bgr, name):
        """-> the name under which the image went into the first gallery folder"""
        if not gallery_dirs:
            raise HTTPException(400, "no --gallery folder to save to")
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
            cache[name] = predict(bgr, name)
            return cache[name]
        return predict(bgr, name)

    app = FastAPI(title="torch-floorplans", description="Walls, windows, doors and openings on floor plans")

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
        cache.pop(image, None)
        print("deleted from the gallery:", path)

    @app.get("/api/inference/by-gallery", tags=["Inference"])
    def by_gallery(image: str, refresh: bool = False):
        path = gallery().get(image)
        if path is None:
            raise HTTPException(404, f"{image} is not in the gallery")
        if refresh or image not in cache:
            cache[image] = predict(cv2.imread(path, cv2.IMREAD_COLOR), image)
        return cache[image]

    @app.post("/api/inference/by-uploaded", tags=["Inference"])
    def by_uploaded(file: UploadFile = File(...), save: bool = Form(False)):
        return predict_bytes(file.file.read(MAX_BYTES), file.filename or "upload", save)

    @app.get("/api/inference/by-url", tags=["Inference"])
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

    if os.path.isdir(WEB_DIST):
        app.mount("/", StaticFiles(directory=WEB_DIST, html=True), name="web")
    return app


def main():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    uvicorn.run(create_app(CKPT, GALLERY, device, CONF), host=HOST, port=PORT)


if __name__ == "__main__":
    main()
