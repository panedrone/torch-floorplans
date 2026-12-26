"""
=== panedrone: what got worse -- a build's network against the last winner on the real drawings of the real check
(tools/inference/real_val.py: train and val of FP_REAL, 181 drawings labelled by hand). The author, 2026-12-25: "all is caught on
my sudden guesses so far; I would like it automated". The last step of the build, after the real check's row.

The winner is the shipped weights of git's HEAD (the last version pushed), or --base. Both networks on every drawing,
their answers over SCORE kept; an object of the hand labels is found where a box of its class covers it by IoU over
MATCH. Four lists, each the new network's against the winner's:

  lost     the objects the winner found and the new one does not -- what the new one gives in their place: another
           class, or nothing;
  gained   the other way round (counted, not drawn);
  false    the new network's boxes over nothing of their class, where the winner had no box of that class;
  doubled  two boxes of the new network of two classes over one place (IoU over MATCH), where the winner had not
           (a single door and a double door over one door, 2026-12-25).

Out: runs/r50v2_1024_VER/real_diff/: report.txt (the counts a class, the lists), and a sheet of crops for each list,
the worst first (the winner's score for the lost, the new one's for the false and the doubled): the winner left, the
new one right, each over the drawing, the hand label green. The sheets show real drawings: they stay in runs/, never
in git. The winner's answers are kept in runs/real_diff_cache/ by its blob, computed once.

    python tools/inference/real_diff.py VER [--ckpt path.pt] [--base path.pt] [--limit N]
"""
import argparse
import collections
import json
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import eval_coco  # noqa: E402
import real_val  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WEIGHTS = "weights/r50v2_1024.pt"
CACHE = os.path.join(ROOT, "runs", "real_diff_cache")
SCORE = 0.5  # an answer counted from this score
MATCH = 0.5  # box IoU: an object found, two boxes over one place
SHEET_N = 24  # crops a sheet
CROP = 256  # px a side of a crop
COLOURS = {"wall": (230, 150, 40), "window": (220, 60, 230), "door": (40, 200, 240), "door-s": (60, 160, 60),
           "door2": (40, 130, 250), "opening": (60, 100, 150), "door-f": (180, 60, 180), "fireplace": (0, 0, 200)}


# ...................................................... the lists: plain numbers, no network (tests/test_real_diff.py)

def iou(a, b):
    """IoU of two boxes x, y, w, h"""
    w = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    h = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    i = w * h
    return i / (a[2] * a[3] + b[2] * b[3] - i)


def found(obj, preds):
    """the best answer of the object's class over it (IoU over MATCH), or None"""
    best = max((p for p in preds if p["cls"] == obj["cls"]), key=lambda p: iou(obj["bbox"], p["bbox"]), default=None)
    return best if best is not None and iou(obj["bbox"], best["bbox"]) > MATCH else None


def instead(obj, preds):
    """what an answer of another class lies over the object (the most overlapping, IoU over MATCH), or None"""
    best = max((p for p in preds if p["cls"] != obj["cls"]), key=lambda p: iou(obj["bbox"], p["bbox"]), default=None)
    return best if best is not None and iou(obj["bbox"], best["bbox"]) > MATCH else None


def compare(objs, base, new):
    """one drawing: objs the hand labels, base and new the answers over SCORE ({cls, bbox, score}) -> the lists of
    dicts: lost (obj, base: the winner's answer, now: what the new one gives instead or None), gained (obj), false
    (p), doubled (p, q)"""
    out = {"lost": [], "gained": [], "false": [], "doubled": []}
    for o in objs:
        fb, fn = found(o, base), found(o, new)
        if fb and not fn:
            out["lost"].append({"obj": o, "base": fb, "now": instead(o, new)})
        elif fn and not fb:
            out["gained"].append({"obj": o})
    for p in new:
        over = [o for o in objs if o["cls"] == p["cls"] and iou(o["bbox"], p["bbox"]) > MATCH]
        had = [q for q in base if q["cls"] == p["cls"] and iou(q["bbox"], p["bbox"]) > MATCH]
        if not over and not had:
            out["false"].append({"p": p})

    def pairs(ps):
        return [(p, q) for i, p in enumerate(ps) for q in ps[i + 1:]
                if p["cls"] != q["cls"] and iou(p["bbox"], q["bbox"]) > MATCH]

    def same(p, a):  # one class, one place
        return p["cls"] == a["cls"] and iou(p["bbox"], a["bbox"]) > MATCH

    seen = pairs(base)
    for p, q in pairs(new):
        if not any(same(p, a) and same(q, b) or same(p, b) and same(q, a) for a, b in seen):
            out["doubled"].append({"p": p, "q": q})
    return out


def counts(lists):
    """the lists of every drawing -> {list: Counter of classes} (lost: 'class -> what instead')"""
    c = {k: collections.Counter() for k in ("lost", "gained", "false", "doubled")}
    for d in lists:
        for e in d["lost"]:
            c["lost"][f"{e['obj']['cls']} -> {e['now']['cls'] if e['now'] else 'nothing'}"] += 1
        for e in d["gained"]:
            c["gained"][e["obj"]["cls"]] += 1
        for e in d["false"]:
            c["false"][e["p"]["cls"]] += 1
        for e in d["doubled"]:
            c["doubled"][" + ".join(sorted((e["p"]["cls"], e["q"]["cls"])))] += 1
    return c


# ........................................................................................... the networks and the sheets

def head_weights():
    """the shipped weights of git's HEAD in the cache by their blob -> path"""
    blob = subprocess.run(["git", "rev-parse", f"HEAD:{WEIGHTS}"], cwd=ROOT, capture_output=True, text=True,
                          check=True).stdout.strip()
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, f"{blob[:12]}.pt")
    if not os.path.exists(path):
        with open(path, "wb") as fh:
            subprocess.run(["git", "cat-file", "blob", blob], cwd=ROOT, stdout=fh, check=True)
    return path


def answers(ckpt, gt, device, cache=None):
    """{image_id: [{cls, bbox, score, poly}]} over SCORE; kept in `cache` when given"""
    if cache and os.path.exists(cache):
        with open(cache, encoding="utf-8") as fh:
            return {int(k): v for k, v in json.load(fh).items()}
    preds, _ = eval_coco.predict(ckpt, gt, "", device)
    out = {i: [] for i in gt.imgs}
    for p in preds:
        if p["score"] >= SCORE:
            out[p["image_id"]].append({"cls": p["category_name"], "bbox": p["bbox"], "score": round(p["score"], 3),
                                       "poly": [round(v, 1) for v in p["poly"]]})
    if cache:
        with open(cache, "w", encoding="utf-8") as fh:
            json.dump(out, fh)
    return out


def draw(img, preds, objs, box):
    """the crop `box` (x0, y0, x1, y1) of img with the answers outlined in their class's colour and named, the hand
    labels green -> CROP x CROP"""
    x0, y0, x1, y1 = box
    c = img[y0:y1, x0:x1].copy()
    for o in objs:
        x, y, w, h = o["bbox"]
        cv2.rectangle(c, (int(x - x0), int(y - y0)), (int(x + w - x0), int(y + h - y0)), (0, 170, 0), 1)
    f = CROP / max(c.shape[:2])
    c = cv2.resize(c, (max(1, round(c.shape[1] * f)), max(1, round(c.shape[0] * f))), interpolation=cv2.INTER_AREA
                   if f < 1 else cv2.INTER_CUBIC)
    for p in preds:
        pts = ((np.array(p["poly"]).reshape(-1, 2) - [x0, y0]) * f).round().astype(np.int32)
        col = COLOURS.get(p["cls"], (0, 0, 0))
        cv2.polylines(c, [pts], True, col, 2)
        tx, ty = pts.min(axis=0)
        cv2.putText(c, f"{p['cls']} {p['score']:.2f}", (int(max(0, tx)), int(max(10, ty - 2))),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.38, col, 1, cv2.LINE_AA)
    out = np.full((CROP, CROP, 3), 255, np.uint8)
    out[:c.shape[0], :c.shape[1]] = c
    return out


def sheet(path, items, gt, base, new, objs_of, title):
    """items [(image_id, bbox, caption)], the worst first -> the sheet: the winner | the new one, two pairs a row"""
    if not items:
        return
    tiles, imgs = [], {}
    for iid, (x, y, w, h), cap in items[:SHEET_N]:
        if iid not in imgs:
            imgs[iid] = cv2.imread(gt.imgs[iid]["file_name"], cv2.IMREAD_COLOR)
        img = imgs[iid]
        m = max(w, h) * 0.8 + 20
        x0, y0 = int(max(0, x + w / 2 - m)), int(max(0, y + h / 2 - m))
        x1, y1 = int(min(img.shape[1], x + w / 2 + m)), int(min(img.shape[0], y + h / 2 + m))
        box = (x0, y0, x1, y1)

        def near(ps):
            return [p for p in ps if iou(p["bbox"], (x0, y0, x1 - x0, y1 - y0)) > 0]

        pair = np.hstack([draw(img, near(base[iid]), near(objs_of[iid]), box), np.full((CROP, 4, 3), 120, np.uint8),
                          draw(img, near(new[iid]), near(objs_of[iid]), box)])
        cap_ = np.full((18, pair.shape[1], 3), 255, np.uint8)
        cv2.putText(cap_, cap, (4, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)
        tiles.append(np.vstack([cap_, pair, np.full((6, pair.shape[1], 3), 90, np.uint8)]))
    while len(tiles) % 2:
        tiles.append(np.full_like(tiles[0], 255))
    rows = [np.hstack([tiles[i], np.full((tiles[i].shape[0], 10, 3), 90, np.uint8), tiles[i + 1]])
            for i in range(0, len(tiles), 2)]
    head = np.full((26, rows[0].shape[1], 3), 255, np.uint8)
    cv2.putText(head, title + "   (left: the winner, right: the new one, green: the hand label)", (4, 18),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.imwrite(path, np.vstack([head] + rows))


def run(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("version")
    ap.add_argument("--ckpt", help="default: the newest eNNN.pt of runs/r50v2_1024_VER")
    ap.add_argument("--base", help="default: the shipped weights of git's HEAD")
    ap.add_argument("--limit", type=int, default=0, help="the first N drawings only")
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args(argv)
    v = a.version
    run_dir = os.path.join(ROOT, "runs", f"r50v2_1024_{v}")
    ckpt = a.ckpt or real_val.newest(run_dir)
    base_ckpt = a.base or head_weights()
    fd, tmp = tempfile.mkstemp(suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(real_val.merged(a.limit), fh)
        gt, classes = eval_coco.ground_truth(tmp, "", None, False)
    finally:
        os.remove(tmp)
    cache = None
    if not a.base and not a.limit:
        cache = os.path.splitext(base_ckpt)[0] + ".json"
    base = answers(base_ckpt, gt, a.device, cache)
    new = answers(ckpt, gt, a.device)
    objs_of = {i: [{"cls": classes[o["category_id"] - 1], "bbox": o["bbox"]} for o in gt.imgToAnns[i]]
               for i in gt.imgs}
    per = {i: compare(objs_of[i], base[i], new[i]) for i in gt.imgs}
    c = counts(per.values())
    out = os.path.join(run_dir, "real_diff")
    os.makedirs(out, exist_ok=True)
    name = os.path.relpath(base_ckpt, ROOT).replace("\\", "/")
    lines = [f"{v} ({os.path.basename(ckpt)}) against the winner {name} on {len(gt.imgs)} real drawings, "
             f"score >= {SCORE}, IoU > {MATCH}"]
    for k, what in (("lost", "found by the winner, not now (-> what instead)"), ("gained", "found now, not by the winner"),
                    ("false", "new boxes over nothing of their class"), ("doubled", "two classes over one place, new")):
        lines.append(f"{k}: {sum(c[k].values())} -- {what}")
        lines += [f"  {n:>4}  {key}" for key, n in c[k].most_common()]
    with open(os.path.join(out, "report.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    lost = sorted(((i, e["obj"]["bbox"], f"{e['obj']['cls']} -> {e['now']['cls'] if e['now'] else 'nothing'}"
                    f" (winner {e['base']['score']:.2f})", e["base"]["score"]) for i, d in per.items()
                   for e in d["lost"]), key=lambda t: -t[3])
    false = sorted(((i, e["p"]["bbox"], f"{e['p']['cls']} {e['p']['score']:.2f} over nothing of it", e["p"]["score"])
                    for i, d in per.items() for e in d["false"]), key=lambda t: -t[3])
    doubled = sorted(((i, e["p"]["bbox"], f"{e['p']['cls']} {e['p']['score']:.2f} + {e['q']['cls']} "
                       f"{e['q']['score']:.2f}", min(e["p"]["score"], e["q"]["score"])) for i, d in per.items()
                      for e in d["doubled"]), key=lambda t: -t[3])
    for k, items in (("lost", lost), ("false", false), ("doubled", doubled)):
        sheet(os.path.join(out, f"{k}.png"), [t[:3] for t in items], gt, base, new, objs_of,
              f"{v} {k}: {len(items)}")
    print("what got worse, " + " | ".join(f"{k} {sum(c[k].values())}" for k in ("lost", "gained", "false", "doubled"))
          + f" -> {os.path.relpath(out, ROOT)}", flush=True)
    for k in ("lost", "doubled"):
        top = ", ".join(f"{key} {n}" for key, n in c[k].most_common(5))
        if top:
            print(f"  {k}: {top}", flush=True)
    return c


if __name__ == "__main__":
    run()
