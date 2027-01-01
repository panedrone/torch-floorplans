"""the gallery of the viewer in web/: its images by name, saving into it, deleting from it"""
import os
import re

import cv2

import plan_io
from services.errors import BadRequest, NotFound


def listing(gallery_dirs):
    """basename -> path; the first folder wins on equal names (folder order, sorted inside a folder)"""
    out = {}
    for p in plan_io.list_images(gallery_dirs):
        out.setdefault(os.path.basename(p), p)
    return out


def path_of(gallery_dirs, image):
    """only a file the gallery lists, so no path from the request reaches the disk"""
    path = listing(gallery_dirs).get(image)
    if path is None:
        raise NotFound(f"{image} is not in the gallery")
    return path


def delete(gallery_dirs, image):
    path = path_of(gallery_dirs, image)
    os.remove(path)
    print("deleted from the gallery:", path)


def save(gallery_dirs, data, bgr, name):
    """-> the name under which the image went into the first gallery folder (a free name, never overwrites)"""
    if not gallery_dirs:
        raise BadRequest("no gallery folder to save to")
    stem, ext = os.path.splitext(os.path.basename(name))
    stem = re.sub(r"[^\w.\- ]+", "_", stem).strip(" .") or "plan"
    if ext.lower() not in plan_io.IMAGE_EXT:
        ext, data = ".png", cv2.imencode(".png", bgr)[1].tobytes()
    taken = listing(gallery_dirs)
    out, i = stem + ext, 1
    while out in taken or os.path.exists(os.path.join(gallery_dirs[0], out)):
        out, i = f"{stem}_{i}{ext}", i + 1
    os.makedirs(gallery_dirs[0], exist_ok=True)
    with open(os.path.join(gallery_dirs[0], out), "wb") as f:
        f.write(data)
    print("saved to the gallery:", out)
    return out
