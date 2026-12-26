"""the predictions of gallery images kept on disk (preds_web_demo/cache/, git-ignored), one JSON per checkpoint,
device and image version"""
import hashlib
import json
import os
import threading

from config import LOW, PRED_CACHE, SHAPES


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
