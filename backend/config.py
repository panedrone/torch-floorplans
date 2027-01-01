"""the backend's constants and folders; every folder of tools/ on the import path (tools/common/tools_path.py: model,
plan_io, paths, predict, schedule)"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)

import plan_io  # noqa: E402

WEB_DIST = os.path.join(ROOT, "web", "dist")
WEIGHTS = os.path.join(ROOT, "weights")
CKPT = os.path.join(WEIGHTS, "r50v2_1024.pt")  # the shipped weights
GALLERY = [os.path.join(ROOT, "preds_web_demo", "commons")]  # the first folder also receives saved images
DEV_GALLERY = os.path.join(os.path.dirname(os.path.dirname(ROOT)), "torch-floorplans-gallery-dev")  # /dev/: plans kept out of git, beside the folder above the checkout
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
                  "door-f", "fireplace", "gap-line", "open-line"]  # docs/adr/0103, 0106; the client has them at the same index
WINFORMS_ROUTES = ("/api/shared", "/api/dnn/", "/api/inference/by-rel-path/")


def to_rel(path):
    return os.path.relpath(path, ROOT).replace("\\", "/")
