"""
=== panedrone: the window ruler (docs/adr/0006, the loop): it measures checkpoints, not a synthetic set (that is
what the evaluators and the audit do) -- on the labelled real plans (${FP_REAL}: val and test), per checkpoint:
  false/plan   the windows found (score >= 0.5) that touch no labelled window (less than MATCH_OVER of the found box
               inside a labelled window's box), per plan; split into
  on wall      ... half of the box or more on a labelled wall (a window over a wall: grey-framed, hatched, watermarked)
  on paper     ... the rest (a thin line in a room, a mark, a text)
  found        the share of the labelled windows found (a found window with box IoU >= FOUND_IOU), overall and by the
               length of the window against the longest side of its plan: the buckets SIZE_BUCKETS
  as wall      the share of the labelled windows taken for a wall: found walls cover half of the window's box or more
               and found windows less than SHARE of it (the wall drawn on through the window)
  both         ... found windows and found walls cover SHARE of it each (a window and a wall on one heap)
  as other     ... another class covers half of it, no window or wall does (mostly door-s: the band of a window read
               as a sliding door)
  piers        the share of the labelled piers found: a wall piece no longer than PIER_K of its thickness, next to a
               window or a door (its box grown by 3 px meets theirs), covered for half its box or more by found walls
AP hardly sees either: one false window is one extra box among hundreds of right ones, and a lost small window or
pier weighs as little as it is small; nor does a window that turns into a wall or a sliding door.

    python tools/training/generator/windows/ruler_windows.py runs/r50v2_1024_v84/e200.pt weights/r50v2_1024.pt [--sets val test] [--worst 5]
    python tools/training/generator/windows/ruler_windows.py v75=runs/r50v2_1024_v75/e200.pt runs/r50v2_1024_v84   (name=path, or a run folder)
"""
import argparse
import contextlib
import io
import os
import sys

import cv2
import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import eval_coco  # noqa: E402
import paths  # noqa: E402
from eval_sills import box_iou, checkpoints  # noqa: E402

CONF = 0.5  # a found object
MATCH_OVER = 0.2  # a found window with this share of its box inside a labelled window's box is no false one
FOUND_IOU = 0.3  # a labelled window is found by a found window with this box IoU (the labels of the real set are the
# whole gap, a found window may be the band of the lines: R45)
ON_WALL = 0.5  # a false window with this share of its box on labelled walls is "on wall"
SIZE_BUCKETS = (0.015, 0.03, 0.06)  # the window's length / the plan's longest side: < 1.5%, 1.5-3%, 3-6%, >= 6%
PIER_K = 2.5  # a pier: a labelled wall piece no longer than this many of its thicknesses
PIER_COVER = 0.5  # ... found when found walls cover this share of its box
TAKEN = 0.5  # a labelled window is "as wall" / "as other" when that class covers this share of its box ...
SHARE = 0.3  # ... and "both" when found windows and found walls cover this share each


def _rect(b):
    x, y, w, h = b
    return int(np.floor(x)), int(np.floor(y)), int(np.ceil(x + w)), int(np.ceil(y + h))


def _over(a, b):
    """the share of box a inside box b (x, y, w, h)"""
    iw = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    ih = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    return iw * ih / max(1e-9, a[2] * a[3])


def _wall_mask(boxes, h, w):
    m = np.zeros((h, w), bool)
    for b in boxes:
        x0, y0, x1, y1 = _rect(b)
        m[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True
    return m


def _poly_mask(polys, h, w):
    m = np.zeros((h, w), np.uint8)
    for p in polys:
        cv2.fillPoly(m, [np.int32(np.round(np.asarray(p, np.float32).reshape(-1, 2)))], 1)
    return m > 0


def _cover(mask, b):
    x0, y0, x1, y1 = _rect(b)
    cut = mask[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
    return float(cut.mean()) if cut.size else 0.0


def _bucket(r):
    return sum(r >= t for t in SIZE_BUCKETS)


def score(gt, classes, preds):
    """-> the totals of one checkpoint on one set, and the false windows per plan"""
    cls = {i + 1: c for i, c in enumerate(classes)}
    t = {"plans": 0, "false_wall": 0, "false_paper": 0, "piers": 0, "piers_found": 0, "as_wall": 0, "both": 0,
         "as_other": 0,
         "win": [0] * (len(SIZE_BUCKETS) + 1), "win_found": [0] * (len(SIZE_BUCKETS) + 1)}
    per_plan = {}
    by_img = {}
    for p in preds:
        if p["score"] >= CONF:
            by_img.setdefault(p["image_id"], []).append(p)
    for iid, im in gt.imgs.items():
        t["plans"] += 1
        H, W = im["height"], im["width"]
        anns = gt.imgToAnns.get(iid, [])
        g_win = [a["bbox"] for a in anns if cls[a["category_id"]] == "window"]
        g_wall = [a["bbox"] for a in anns if cls[a["category_id"]] == "wall"]
        g_gap = g_win + [a["bbox"] for a in anns if cls[a["category_id"]] in ("door", "door2", "door-s", "door-f",
                                                                           "opening")]
        found = by_img.get(iid, [])
        f_win = [p["bbox"] for p in found if p["category_name"] == "window"]
        f_wall = [p["bbox"] for p in found if p["category_name"] == "wall"]
        walls = _wall_mask(g_wall, H, W)
        fw = 0
        for b in f_win:
            if any(_over(b, g) >= MATCH_OVER for g in g_win):
                continue
            x0, y0, x1, y1 = _rect(b)
            cut = walls[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
            on = cut.mean() if cut.size else 0.0
            t["false_wall" if on >= ON_WALL else "false_paper"] += 1
            fw += 1
        per_plan[im["file_name"]] = fw
        m_win = _poly_mask([p["poly"] for p in found if p["category_name"] == "window"], H, W)
        m_wall = _poly_mask([p["poly"] for p in found if p["category_name"] == "wall"], H, W)
        m_other = _poly_mask([p["poly"] for p in found if p["category_name"] not in ("window", "wall")], H, W)
        for g in g_win:
            cw, cl, co = _cover(m_win, g), _cover(m_wall, g), _cover(m_other, g)
            if cw >= SHARE and cl >= SHARE:
                t["both"] += 1
            elif cl >= TAKEN and cw < SHARE:
                t["as_wall"] += 1
            elif co >= TAKEN and cw < SHARE and cl < SHARE:
                t["as_other"] += 1
        side = max(H, W)
        for g in g_win:
            k = _bucket(max(g[2], g[3]) / side)
            t["win"][k] += 1
            t["win_found"][k] += any(box_iou(g, b) >= FOUND_IOU for b in f_win)
        fmask = _wall_mask(f_wall, H, W)
        for g in g_wall:
            lo, hi = sorted((g[2], g[3]))
            if lo <= 0 or hi > PIER_K * lo:
                continue
            grown = (g[0] - 3, g[1] - 3, g[2] + 6, g[3] + 6)
            if not any(_over(grown, o) > 0 for o in g_gap):
                continue
            t["piers"] += 1
            x0, y0, x1, y1 = _rect(g)
            cut = fmask[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
            t["piers_found"] += bool(cut.size) and cut.mean() >= PIER_COVER
    return t, per_plan


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("ckpts", nargs="+", help="name=path.pt, a path, or a run folder: every eNNN.pt in it")
    ap.add_argument("--sets", nargs="+", default=["val", "test"], help="the sets of ${FP_REAL} to use")
    ap.add_argument("--worst", type=int, default=0, help="print the plans with the most false windows, this many")
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args()
    real = paths.expand(paths.value("FP_REAL"))
    sets = []
    for s in a.sets:
        with contextlib.redirect_stdout(io.StringIO()):
            gt, classes = eval_coco.ground_truth(os.path.join(real, "annotations", f"instances_{s}.json"),
                                                 os.path.join(real, s), None, False)
        sets.append((s, gt, classes))
    names = ["<1.5%", "1.5-3%", "3-6%", ">=6%"]
    print(f"{'checkpoint':<14} {'plans':>5} {'false/plan':>10} {'on wall':>8} {'on paper':>8} {'found':>6} "
          + f"{'as wall':>8} {'both':>6} {'as other':>8} " + " ".join(f"{n:>11}" for n in names) + f" {'piers':>11}")
    for name, path in checkpoints(a.ckpts):
        tot, worst = None, {}
        for s, gt, classes in sets:
            preds, _ = eval_coco.predict(path, gt, os.path.join(real, s), a.device)
            t, pp = score(gt, classes, preds)
            worst.update({f"{s}/{k}": v for k, v in pp.items()})
            if tot is None:
                tot = t
            else:
                for k, v in t.items():
                    tot[k] = [x + y for x, y in zip(tot[k], v)] if isinstance(v, list) else tot[k] + v
        n = max(1, tot["plans"])
        fw = tot["false_wall"] + tot["false_paper"]
        win, wf = sum(tot["win"]), sum(tot["win_found"])
        cells = [f"{(100 * f / w if w else 0):5.1f}% {w:>4}" for f, w in zip(tot["win_found"], tot["win"])]
        print(f"{name:<14} {tot['plans']:>5} {fw / n:>10.2f} {tot['false_wall'] / n:>8.2f} "
              f"{tot['false_paper'] / n:>8.2f} {(100 * wf / max(1, win)):>5.1f}% "
              + f"{100 * tot['as_wall'] / max(1, win):>7.1f}% {100 * tot['both'] / max(1, win):>5.1f}% "
              + f"{100 * tot['as_other'] / max(1, win):>7.1f}% " + " ".join(f"{c:>11}" for c in cells)
              + f" {(100 * tot['piers_found'] / max(1, tot['piers'])):5.1f}% {tot['piers']:>4}", flush=True)
        if a.worst:
            for f, v in sorted(worst.items(), key=lambda kv: -kv[1])[:a.worst]:
                if v:
                    print(f"    {v:>3}  {f}")


if __name__ == "__main__":
    main()
