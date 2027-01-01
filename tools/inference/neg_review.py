"""
=== panedrone: negative examples from unlabelled real plans (docs/adr/0007). A checkpoint runs over a folder of plans;
a person looks at numbered sheets and marks what is NOT the object the network called it; the marked pieces are cut
out with their surroundings, to be pasted into synthetic plans as unlabelled background.

    python tools/inference/neg_review.py sheets IMAGES_DIR CKPT --out negatives_internal/pool_v28s3
    (look at <out>/sheets/*.jpg, write <out>/marks.json: {"image file": [ids, ...], ...})
    python tools/inference/neg_review.py cut --out negatives_internal/pool_v28s3
    python tools/inference/neg_review.py marked --out negatives_internal/pool_v28s3   (the plans with marks, to check them)

sheets: every detection (score >= --score) is outlined in its class colour (wall red, window blue, door orange,
        door2 purple, door-s green, opening cyan) and numbered; <out>/index.json keeps them (id, class, score, poly).
cut:    each marked detection -> <out>/pieces/<n>.png: the detection with its surroundings (--pad), every other
        detection whited out (real walls / windows / doors, unlabelled after pasting), paper whitened, grey;
        <out>/pieces/index.json: source image, the class the network saw, the note. --skip drops marks by note.
The pieces are internal (rights of the source plans unknown): negatives_internal/ is git-ignored.
"""
import argparse
import json
import os
import re
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)

COL = {"wall": (0, 0, 220), "window": (220, 90, 0), "door": (0, 150, 255), "door2": (200, 0, 200),
       "door-f": (200, 0, 200), "door-s": (0, 170, 0), "opening": (200, 200, 0), "gap-line": (0, 160, 160),
       "fireplace": (0, 106, 255)}
EXT = (".jpg", ".jpeg", ".png", ".bmp", ".webp")
# copies of one plan in the viewer pool: name_<date>_<time>, name_adaptive_threshold..., name_x0.5
COPY = re.compile(r"(_20\d\d-\d\d-\d\d_\d\d_\d\d_\d\d|_adaptive_threshold.*|_x0\.5)$")


def read(path):
    data = np.fromfile(path, np.uint8)  # non-ASCII file names on Windows
    return cv2.imdecode(data, cv2.IMREAD_COLOR) if data.size else None


def sheets(a):
    import model as mdl
    from predict import detect
    net, size, _ = mdl.load(a.ckpt, a.device, score_thresh=a.score)
    os.makedirs(os.path.join(a.out, "sheets"), exist_ok=True)
    names, seen = [], set()
    for f in sorted(os.listdir(a.images)):
        stem, ext = os.path.splitext(f)
        key = COPY.sub("", stem)
        if ext.lower() in EXT and key not in seen:
            seen.add(key)
            names.append(f)
    index = {}
    for k, f in enumerate(names):
        img = read(os.path.join(a.images, f))
        if img is None:
            continue
        objs = [o for o in detect(net, img, size, a.device) if o["score"] >= a.score]
        index[f] = [{"id": i, "class": o["class"], "score": round(o["score"], 3), "poly": o["poly"]}
                    for i, o in enumerate(objs)]
        f_ = max(1.0, 1400 / max(img.shape[:2]))
        v = cv2.resize(img, None, fx=f_, fy=f_, interpolation=cv2.INTER_AREA if f_ < 1 else cv2.INTER_CUBIC)
        v = (v.astype(np.float32) * 0.55 + 115).astype(np.uint8)  # faded, so the outlines stand out
        for i, o in enumerate(objs):
            p = np.round(np.asarray(o["poly"]).reshape(-1, 2) * f_).astype(np.int32)
            cv2.polylines(v, [p], True, COL.get(o["class"], (0, 0, 0)), 2)
        for i, o in enumerate(objs):  # numbers last, on top of every outline
            p = np.asarray(o["poly"]).reshape(-1, 2) * f_
            x, y = p.mean(0)
            t = str(i)
            (tw, th), _ = cv2.getTextSize(t, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
            cv2.rectangle(v, (int(x - tw / 2) - 1, int(y - th / 2) - 1), (int(x + tw / 2) + 1, int(y + th / 2) + 1),
                          (255, 255, 255), -1)
            cv2.putText(v, t, (int(x - tw / 2), int(y + th / 2)), cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                        COL.get(o["class"], (0, 0, 0)), 1, cv2.LINE_AA)
        cv2.imwrite(os.path.join(a.out, "sheets", f"{k:03d}.jpg"), v)
    json.dump({"ckpt": a.ckpt, "images": a.images, "score": a.score, "names": names, "detections": index},
              open(os.path.join(a.out, "index.json"), "w"))
    print(f"{len(index)} plans, {sum(len(v) for v in index.values())} detections -> {a.out}/sheets")


def cut(a):
    idx = json.load(open(os.path.join(a.out, "index.json")))
    marks = json.load(open(os.path.join(a.out, "marks.json"), encoding="utf-8"))
    out = os.path.join(a.out, "pieces")
    os.makedirs(out, exist_ok=True)
    notes = {}
    if os.path.exists(os.path.join(a.out, "notes.txt")):
        for line in open(os.path.join(a.out, "notes.txt"), encoding="utf-8"):
            f = max((n for n in marks if line.startswith(n + " ")), key=len, default=None)
            if f:
                i, _, t = line[len(f) + 1:].rstrip("\n").split(" ", 2)
                notes[(f, int(i))] = t
    skip = re.compile(a.skip, re.I) if a.skip else None
    pieces, skipped = [], 0
    for f, ids in marks.items():
        img = read(os.path.join(idx["images"], f))
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        det = {d["id"]: d for d in idx["detections"][f]}
        for i in ids:
            note = notes.get((f, i), "")
            if skip and skip.search(note):
                skipped += 1
                continue
            d = det[i]
            p = np.asarray(d["poly"]).reshape(-1, 2)
            (x0, y0), (x1, y1) = p.min(0), p.max(0)
            # the detection with its surroundings (a wardrobe edge alone is two thin lines -- a hollow wall), but every
            # OTHER detection of the plan whited out: those are the real walls / windows / doors, which pasted
            # unlabelled would be label noise
            grow = min(40, max(12, round(a.pad * max(x1 - x0, y1 - y0))))  # not half a plan around a long line
            X0, Y0 = int(max(0, x0 - grow)), int(max(0, y0 - grow))
            X1, Y1 = int(min(g.shape[1], x1 + grow + 1)), int(min(g.shape[0], y1 + grow + 1))
            m = np.ones(g.shape, np.uint8)
            for o in idx["detections"][f]:
                if o["id"] != i:
                    cv2.fillPoly(m, [np.round(np.asarray(o["poly"]).reshape(-1, 2)).astype(np.int32)], 0)
            m = cv2.erode(m, np.ones((7, 7), np.uint8))  # and a few px around them (anti-aliased edges)
            cv2.fillPoly(m, [np.round(p).astype(np.int32)], 1)
            m = m[Y0:Y1, X0:X1]
            c = g[Y0:Y1, X0:X1].astype(np.float32)
            paper = max(1.0, float(np.percentile(c, 90)))  # paper to white, ink kept
            c = np.clip(c * 255 / paper, 0, 255).astype(np.uint8)
            c[m == 0] = 255
            if (c < 200).sum() < 6:
                skipped += 1
                continue
            n = len(pieces)
            cv2.imwrite(os.path.join(out, f"{n:04d}.png"), c)
            pieces.append({"file": f"{n:04d}.png", "source": f, "id": i, "seen_as": d["class"], "note": note})
    json.dump(pieces, open(os.path.join(out, "index.json"), "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    print(f"{len(pieces)} pieces ({skipped} skipped) -> {out}")


def marked(a):
    """the plans with marks: every detection thin in its class colour, the marked ones thick black with their id"""
    idx = json.load(open(os.path.join(a.out, "index.json")))
    marks = json.load(open(os.path.join(a.out, "marks.json"), encoding="utf-8"))
    out = os.path.join(a.out, "marked")
    os.makedirs(out, exist_ok=True)
    for f, ids in marks.items():
        img = read(os.path.join(idx["images"], f))
        f_ = max(1.0, 1400 / max(img.shape[:2]))
        v = cv2.resize(img, None, fx=f_, fy=f_, interpolation=cv2.INTER_AREA if f_ < 1 else cv2.INTER_CUBIC)
        v = (v.astype(np.float32) * 0.55 + 115).astype(np.uint8)
        for d in idx["detections"][f]:
            p = np.round(np.asarray(d["poly"]).reshape(-1, 2) * f_).astype(np.int32)
            hit = d["id"] in ids
            cv2.polylines(v, [p], True, (0, 0, 0) if hit else COL.get(d["class"], (0, 0, 0)), 4 if hit else 1)
            if hit:
                x, y = p.min(0)
                cv2.putText(v, f"{d['id']} {d['class']}", (int(x), max(12, int(y) - 4)), cv2.FONT_HERSHEY_SIMPLEX,
                            0.5, (0, 0, 0), 2, cv2.LINE_AA)
        cv2.imwrite(os.path.join(out, f"{idx['names'].index(f):03d}.jpg"), v)
    print(f"{len(marks)} plans with marks -> {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["sheets", "cut", "marked"])
    ap.add_argument("images", nargs="?")
    ap.add_argument("ckpt", nargs="?")
    ap.add_argument("--out", required=True)
    ap.add_argument("--score", type=float, default=0.5)
    ap.add_argument("--pad", type=float, default=0.5, help="cut: surroundings around the detection, share of its "
                    "long side (12..40 px); other detections in them are whited out")
    ap.add_argument("--skip", help="cut: regex over notes.txt -- marks not to cut (errors that need their context)")
    ap.add_argument("--device", default="cuda")
    a = ap.parse_args()
    {"sheets": sheets, "cut": cut, "marked": marked}[a.mode](a)


if __name__ == "__main__":
    main()
