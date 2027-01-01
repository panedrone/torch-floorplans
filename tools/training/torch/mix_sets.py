"""
=== panedrone: one training set (images/ + instances_synth.json, as tools/training/torch/data.py reads it) from a synthetic set and,
optionally, a labelled set of real plans.

    python tools/training/torch/mix_sets.py OUT --synth data/train_x [--synth-tag data/train_y grand] [--small 0.5 --small-side 640]
        [--real '${FP_REAL}/annotations/instances_train.json' '${FP_REAL}/train' --only files.txt --repeat 23]

--synth DIR    : a synthetic set, all its plans; repeatable.
--synth-tag DIR TAG : a synthetic set, only its plans tagged TAG in their image entry ("grand": the large-scale
                 plans of docs/adr/0006 R26); repeatable.
--small P      : that share of the synthetic plans is downscaled (INTER_AREA) to the longest side --small-side, labels
                 scaled with it. Small requests are scaled up to the model input by torchvision; the model should see
                 the same blur in training as in use.
--export-like  : the downscaled plans go the way of a labelling tool's export (640 x 640
                 JPEG): in P_STRETCH of them the canvas is cut to a non-square window around the plan and stretched
                 to a square (one axis x1..1.8, as a 16:9 sheet squeezed into 640 x 640), the downscale interpolation
                 is random (AREA / LINEAR / CUBIC / NEAREST), and the result is written as JPEG 60..95 (v27, 0001:
                 the real plans left training, their resize dirt must not)
--real         : real plans with their labels as they are (classes by name, other categories dropped).
--repeat K     : every real plan listed K times (training draws plans at random, so K sets the real share).
No symlinks and no copies: an unchanged image is referenced by its path relative to OUT/images, a real plan by its
path as given (keep ${FP_REAL} in it, see tools/common/paths.py, so that the set works from Linux and Windows alike).
Downscaled images are written into OUT/images as PNG.
"""
import argparse
import json
import os
import random
import sys
import time

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import paths  # noqa: E402
from plan_io import CLASSES  # noqa: E402
from banner import banner, finished  # noqa: E402
from progress import progress  # noqa: E402
import full_speed  # noqa: E402,F401  (no power throttling of a hidden window)


P_STRETCH = 0.6
MAX_STRETCH = 1.8
DOWN = [(cv2.INTER_AREA, 0.4), (cv2.INTER_LINEAR, 0.25), (cv2.INTER_CUBIC, 0.25), (cv2.INTER_NEAREST, 0.1)]


def export_like(g, objs, side, rnd):
    """-> (image side x side or uniformly downscaled, fx, fy, ox, oy): new = (old - o) * f"""
    h, w = g.shape[:2]
    ox = oy = 0
    cw, ch = w, h
    if objs and rnd.random() < P_STRETCH:
        xs = [v for x in objs for v in (x["bbox"][0], x["bbox"][0] + x["bbox"][2])]
        ys = [v for x in objs for v in (x["bbox"][1], x["bbox"][1] + x["bbox"][3])]
        horiz = rnd.random() < 0.5  # the window is narrower along x (or y): that axis gets stretched
        lo, hi = (min(xs), max(xs)) if horiz else (min(ys), max(ys))
        full = w if horiz else h
        m = 0.01 * full
        need = hi - lo + 2 * m
        r = min(np.exp(rnd.uniform(0, np.log(MAX_STRETCH))), full / max(need, 1))
        win = full / r
        if r > 1.02:
            a0 = rnd.uniform(max(0, hi + m - win), min(lo - m, full - win))
            a0 = int(round(min(max(a0, 0), full - win)))
            win = int(round(win))
            if horiz:
                g, ox, cw = g[:, a0:a0 + win], a0, win
            else:
                g, oy, ch = g[a0:a0 + win, :], a0, win
            tw = th = side
        else:
            f = side / max(w, h)
            tw, th = round(w * f), round(h * f)
    else:
        f = side / max(w, h)
        tw, th = round(w * f), round(h * f)
    interp = rnd.choices([i for i, _ in DOWN], [p for _, p in DOWN])[0]
    g = cv2.resize(np.ascontiguousarray(g), (tw, th), interpolation=interp)
    ok, buf = cv2.imencode(".jpg", g, [cv2.IMWRITE_JPEG_QUALITY, rnd.randint(60, 95)])
    return cv2.imdecode(buf, cv2.IMREAD_UNCHANGED), buf, tw / cw, th / ch, ox, oy


def run(argv=None):
    """a set mixed (the command line's arguments, or argv): opens with its banner, closes with its time"""
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--synth", action="append", default=[], help="a synthetic set, all its plans (repeatable)")
    ap.add_argument("--synth-tag", action="append", nargs=2, default=[], metavar=("DIR", "TAG"),
                    help="a synthetic set, only its plans tagged TAG in their image entry (repeatable)")
    ap.add_argument("--small", type=float, default=0.0)
    ap.add_argument("--small-side", type=int, default=640)
    ap.add_argument("--export-like", action="store_true")
    ap.add_argument("--real", nargs=2, action="append", default=[], metavar=("GT_JSON", "IMAGES_DIR"),
                    help="a real set, every plan of it on disk (repeatable)")
    ap.add_argument("--only")
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    if not a.synth and not a.synth_tag and not a.real:
        ap.error("--synth, --synth-tag or --real is needed")
    banner("mixed set", f"{a.out} from " + ", ".join(a.synth + [d for d, _ in a.synth_tag] + [r[0] for r in a.real]))
    rnd = random.Random(a.seed)
    img_out = os.path.join(a.out, "images")
    os.makedirs(img_out, exist_ok=True)
    images, anns = [], []
    cats = [{"id": i, "name": c} for i, c in enumerate(CLASSES)]

    def add(im, src_anns, names, fn, f=1.0, fy=None, ox=0.0, oy=0.0, size=None):
        """labels: x' = (x - ox) * f, y' = (y - oy) * fy (fy defaults to f)"""
        fy = f if fy is None else fy
        iid = len(images)
        w, h = size if size else (round(im["width"] * f), round(im["height"] * fy))
        images.append({"id": iid, "file_name": fn, "width": w, "height": h})
        for x in src_anns:
            n = names[x["category_id"]]
            if n == "h-wall":  # docs/adr/0001: kept as a wall whose style is "hatched", the way synthetic walls say it
                n, x = "wall", {**x, "style": "hatched"}
            if n not in CLASSES:
                continue
            seg = x.get("segmentation")
            seg = [[(v - ox) * f if k % 2 == 0 else (v - oy) * fy for k, v in enumerate(p)] for p in seg]                 if isinstance(seg, list) and seg and isinstance(seg[0], list) else []
            b = [(x["bbox"][0] - ox) * f, (x["bbox"][1] - oy) * fy, x["bbox"][2] * f, x["bbox"][3] * fy]
            anns.append({"id": len(anns), "image_id": iid, "category_id": CLASSES.index(n), "segmentation": seg,
                         "bbox": b, "area": float(b[2] * b[3]), "iscrowd": 0,
                         **({"style": x["style"]} if x.get("style") else {})})

    def rel(src):
        return os.path.relpath(src, img_out).replace(os.sep, "/")

    n_small = 0
    for synth, tag in [(x, None) for x in a.synth] + [tuple(x) for x in a.synth_tag]:
        d = json.load(open(os.path.join(synth, "instances_synth.json")))
        if tag is not None:
            d["images"] = [im for im in d["images"] if tag in im.get("tags", [])]
        names = {c["id"]: c["name"] for c in d["categories"]}
        by_img = {}
        for x in d["annotations"]:
            by_img.setdefault(x["image_id"], []).append(x)
        t0 = time.time()
        for i_im, im in enumerate(d["images"]):
            progress(i_im, len(d["images"]), t0, "images")
            src = os.path.join(synth, "images", im["file_name"])
            fn = im["file_name"]
            f = 1.0
            if a.export_like and rnd.random() < a.small and max(im["width"], im["height"]) > a.small_side:
                objs = by_img.get(im["id"], [])
                g, buf, fx, fy, ox, oy = export_like(cv2.imread(src, cv2.IMREAD_GRAYSCALE), objs, a.small_side, rnd)
                fn = os.path.splitext(fn)[0] + f"_x{a.small_side}.jpg"
                with open(os.path.join(img_out, fn), "wb") as fo:
                    fo.write(buf.tobytes())
                n_small += 1
                add(im, objs, names, fn, fx, fy, ox, oy, (g.shape[1], g.shape[0]))
                continue
            if not a.export_like and rnd.random() < a.small and max(im["width"], im["height"]) > a.small_side:
                f = a.small_side / max(im["width"], im["height"])
                g = cv2.imread(src, cv2.IMREAD_UNCHANGED)
                g = cv2.resize(g, (round(im["width"] * f), round(im["height"] * f)), interpolation=cv2.INTER_AREA)
                fn = os.path.splitext(fn)[0] + f"_s{a.small_side}.png"
                cv2.imwrite(os.path.join(img_out, fn), g)
                n_small += 1
            else:
                fn = rel(src)
            add(im, by_img.get(im["id"], []), names, fn, f)
    n_synth = len(images)

    n_real = 0
    for gt, real_dir in a.real:
        only = {l.strip() for l in open(a.only) if l.strip()} if a.only else None
        r = json.load(open(paths.expand(gt)))
        real_dir = real_dir.rstrip("/\\")
        names = {c["id"]: c["name"] for c in r["categories"]}
        by_img = {}
        for x in r["annotations"]:
            by_img.setdefault(x["image_id"], []).append(x)
        for im in r["images"]:
            src = paths.expand(f"{real_dir}/{im['file_name']}")
            if (only is not None and im["file_name"] not in only) or not os.path.exists(src):
                continue
            fn = f"{real_dir}/{im['file_name']}" if "${" in real_dir else rel(src)
            n_real += 1
            for _ in range(a.repeat):
                add(im, by_img.get(im["id"], []), names, fn)
    if a.real:
        print(f"real plans {n_real} x {a.repeat} = {len(images) - n_synth} entries")
    json.dump({"images": images, "annotations": anns, "categories": cats},
              open(os.path.join(a.out, "instances_synth.json"), "w"))
    print(f"synthetic {n_synth} ({n_small} downscaled to {a.small_side}); total {len(images)} images, "
          f"{len(anns)} objects; real share {(len(images) - n_synth) / max(1, len(images)):.2f}")
    finished()


if __name__ == "__main__":
    run()
