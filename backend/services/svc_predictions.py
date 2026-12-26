"""the predictions of the viewer in web/: a picture through the model, a gallery image from the cache on disk or
predicted and put there, an upload or a URL (and saved into the gallery when asked)"""
import os
import urllib.request

import cv2
import numpy as np

import plan_io
from cache import cache_file, latest_file, read_json, write_json
from checkpoints import run_checkpoints
from config import CKPT, MAX_BYTES
from services import svc_gallery
from services.errors import BadRequest


def predict(engine, bgr, image_name):
    if bgr is None:
        raise BadRequest(f"{image_name}: not an image")
    h, w = bgr.shape[:2]
    out = plan_io.coco(image_name, h, w, engine.detect(bgr, image_name), engine.name)
    out["info"]["device"] = engine.device
    return out


def cached(engine, path):
    """the prediction of a gallery image already on disk, or None: the server's checkpoint's own, else the last one
    of any checkpoint (its badge in the viewer names the checkpoint that made it). Files written before the "latest"
    file existed are found by the keys of the checkpoints at hand, the newest file wins"""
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


def of_gallery(engine, path, image, refresh=False):
    """a gallery image: the prediction from the cache on disk (cached()), or predicted and put there; refresh (the
    re-infer button) always predicts with the server's checkpoint"""
    if not refresh and (out := cached(engine, path)) is not None:
        out["info"]["device"] = engine.device  # the key holds the device; older files lack the field
        return out
    if refresh:
        engine.follow()
    model_path = engine.path
    out = predict(engine, cv2.imread(path, cv2.IMREAD_COLOR), image)
    if engine.path == model_path and os.path.isfile(model_path):  # a hot reload during the prediction, or the
        write_json(cache_file(model_path, engine.device, path), out)  # checkpoint's file gone: no key for it
        write_json(latest_file(engine.device, path), out)
    return out


def of_bytes(engine, gallery_dirs, data, name, save):
    """an uploaded or downloaded picture; save: into the gallery first, then predicted as a gallery image"""
    bgr = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if save and bgr is not None:
        name = svc_gallery.save(gallery_dirs, data, bgr, name)
        return of_gallery(engine, svc_gallery.path_of(gallery_dirs, name), name)
    return predict(engine, bgr, name)


def download(url):
    """-> (the bytes, a name for them)"""
    if not url.startswith(("http://", "https://")):
        raise BadRequest("http(s) URL expected")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "torch-floorplans"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read(MAX_BYTES)
    except Exception as e:
        raise BadRequest(f"{url}: {e}")
    return data, os.path.basename(url.split("?")[0]) or "url"
