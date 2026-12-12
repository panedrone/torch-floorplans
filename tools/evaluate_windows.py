"""
=== panedrone: the windows evaluator (docs/adr/0006 R45, R75, R77; the windows of tools/synth/windows.py), and the
audit's window checks (tools/audit_synth.py: LIMITS, audit_plan()). The lines: is what a window's label holds what the rules
say, after the resample of R28, as the network gets it? Reads a synthetic set (the image entries carry "wins": the
label of every window, the wall's thickness in the sheet's pixels, its number of lines k, and for a window of R75
the thick line's middle and width as shares of the thickness) and reads every window across its band at 9 places
along its middle part, taking the median profile.

Every window, across the whole gap from face to face (the sill to the outer edge; the author, 2026-12-09: "the
colours may be anything, but there can be no grey mush in the window's area from the edge of the sill to the edge
of the outer wall"); the faces are found on the wall beyond the jambs (its run of the wall's thickness t), the
wall's colour is not compared:
  crisp      every run darker than half the way from the gap's paper to its darkest line is a line no wider
             than LINE_HAIRS hair widths of the sheet (plus AA_TOL px; R75: its middle line as `thin` allows),
             and the window shows its lines (k, R75: three) standing PAPER_GAP levels below the paper on both
             sides, no fainter line (20..PAPER_GAP levels: a grey line), and no edge of a line going up to its
             paper over more than SOFT_MAX px (a band of grey at its side): lines, paper, nothing in between.
Every window, tilted and in figured gaps too (R77, the label's pixels):
  paper      the dark (nearer the label's 5th percentile than its 80th) at most WIN_DARK_MAX of the label, and the
             light level paper (PAPER_LIGHT and lighter) or a fill WIN_FILL_OVER levels over the lines
A window of R75 (one thick line between two face lines, labelled by the gap):
  three      three lines (dark runs standing PROM levels below the paper on both sides)
  faces      the outer two on the faces (within EDGE_TOL px)
  thin       the middle one not wider than WIN_THICK_W allows (plus EDGE_TOL px)
  middle     its middle within WIN_THICK_OFF of the thickness off the axis (plus EDGE_TOL px)
  sill       the face lines (the sill, the outer line) not thicker than it (plus AA_TOL px)
A window of two lines and more (labelled by its outermost lines):
  lines      as many lines inside the label as the window has
  edges      the outermost lines at the label's edges (within WIN_MARGIN plus EDGE_TOL px)
  extra      more lines than drawn: a face line, a sill or a reveal inside the label
  merged     fewer lines than drawn: the lines melted into one another
Printed by the sheet's scale (its long side against the drawing's 1024); the failed windows kept as crops in --crops.
Tilted windows and windows of figured gaps (R55) are counted apart: their profile is not one straight band.

    python tools/evaluate_windows.py data/synth_v86
    python tools/evaluate_windows.py data/synth_v86 --n 500 --crops data/eval_window_lines

With --ink, the ink: how dark is the inside of a window's label? A window is the band of its
thin lines with paper between them (docs/adr/0006 R45); a label that is ink through and through teaches that a solid
dark wall may be a window. Reads a synthetic set (instances_*.json + images/) or a pass of the augmentation
(labels/*.json + images/), and prints for the window labels:
  dark      the share of the label's pixels darker than --dark (ink)
  middle    the same for the middle third across the band (between the lines there should be paper)
  black     the share of windows whose middle is dark over --black: no paper inside at all
by the label's thickness (its short side, px); and keeps the --worst darkest windows as crops (the label outlined)
in --crops.

    python tools/evaluate_windows.py data/synth_v85 --ink
    python tools/evaluate_windows.py data/aug_v85 --ink --n 3000 --crops data/eval_window_ink
"""
import argparse
import collections
import glob
import json
import math
import os
import random
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth_plans as sp  # noqa: E402

EDGE_TOL = 1.5  # px the antialiasing and the resample may move an edge
IN_TOL = 0.75  # px past the label's edge a line still counts as its own (past it: the wall's end, a face line)
PROM = 20  # levels a line stands below the paper on both sides of it (its prominence)
PAPER_GAP = sp.INK_CONTRAST  # levels the paper between the lines of a window stands over them (R62)
LINE_HAIRS = 2  # a window's line at most this many hair widths of the sheet wide
AA_TOL = 0.75  # px the antialiasing and the resample add to a line's width
FLAT, FLAT_LVL = 1.5, 8  # px and levels of a flat stretch: a fill between the lines, its own paper
SOFT_MAX = 2.0  # px from 15% to 85% of a line's edge; drawn lines take 1-1.75 (data v86, 97th percentile), a band of
#                 grey between a line and its paper takes more
WIN_DARK_MAX = 0.5  # R77: the dark at most this share of a window's label
PAPER_LIGHT, WIN_FILL_OVER = 200, 100  # R77: the light level paper, or a fill this many levels over the lines
BG_TOL = 12  # R83: levels the resample and the antialiasing may take off a window's background as seen
SCALES = ((0, 0.75), (0.75, 1.0), (1.0, 1.01), (1.01, 2.0))
THICK = ("three", "faces", "thin", "middle", "sill", "crisp")
LINES = ("lines", "edges", "extra", "merged", "crisp")


def _axes(item):
    """-> (the label's middle, along unit, the label's length, across unit, its width) or None. Along is the gap's
    axis when the entry carries it ("axis", since data v87); else the side of the label's box whose length is
    farther from the wall's thickness t (wrong on a window about as long as its wall is thick)"""
    p = np.float32(item["poly"]).reshape(-1, 2)
    box = cv2.boxPoints(cv2.minAreaRect(p))
    if item.get("axis"):
        a0, a1 = np.float32(item["axis"]).reshape(2, 2)
        u = a1 - a0
        la = float(np.hypot(*u))
        if la < 2:
            return None
        u = u / la
        v = np.float32([-u[1], u[0]])
        c = p.mean(0)
        pu, pv = (p - c) @ u, (p - c) @ v
        c = c + u * (pu.max() + pu.min()) / 2 + v * (pv.max() + pv.min()) / 2
        return c, u, float(pu.max() - pu.min()), v, float(pv.max() - pv.min())
    t = item["t"]
    e1, e2 = box[1] - box[0], box[2] - box[1]
    l1, l2 = float(np.hypot(*e1)), float(np.hypot(*e2))
    if min(l1, l2) < 2:
        return None
    (ea, la), (ex, lx) = ((e1, l1), (e2, l2)) if abs(l2 - t) <= abs(l1 - t) else ((e2, l2), (e1, l1))
    return box.mean(0), ea / la, la, ex / lx, lx


def profile(img, item):
    """-> (median profile across the label, sample offsets px, half the label's width across) or None"""
    ax = _axes(item)
    if ax is None:
        return None
    c, u, la, v, lx = ax
    qs = np.arange(-lx / 2 - 1, lx / 2 + 1 + 1e-6, 0.25)
    rows = _sample(img, c, u, v, np.linspace(-0.3, 0.3, 9) * la, qs)
    return np.median(rows, 0), qs, lx / 2


def _sample(img, c, u, v, along, across):
    pts = c[None, None, :] + np.asarray(along)[:, None, None] * u + np.asarray(across)[None, :, None] * v
    return cv2.remap(img, pts[..., 0].astype(np.float32), pts[..., 1].astype(np.float32), cv2.INTER_LINEAR,
                     borderValue=255).astype(np.float32)


def gap_profile(img, item):
    """-> (median profile across the gap from face to face, sample offsets px from the gap's middle) or None. The
    gap's middle across: its axis when the entry carries it; else where the wall beyond the jambs (both ends, a few
    px past them) is darkest over a run of its thickness t, the label staying inside the gap"""
    t = item["t"]
    ax = _axes(item)
    if ax is None:
        return None
    c, u, la, v, lx = ax
    gq = np.arange(-t / 2, t / 2 + 1e-6, 0.25)
    if item.get("axis"):
        a0, a1 = np.float32(item["axis"]).reshape(2, 2)
        m = (a0 + a1) / 2
        rows = _sample(img, m, u, v, np.linspace(-0.3, 0.3, 9) * float(np.hypot(*(a1 - a0))), gq)
        return np.median(rows, 0), gq
    span = (t - lx) / 2  # the label may sit anywhere in the gap
    qs = np.arange(-t / 2 - span - 2, t / 2 + span + 2 + 1e-6, 0.25)
    along = [sgn * (la / 2 + d) for sgn in (-1, 1) for d in np.arange(1, 1 + max(2.0, t / 3), 0.5)]
    jamb = np.median(_sample(img, c, u, v, along, qs), 0)
    best, o = None, 0.0
    for off in np.arange(-max(0.0, span), max(0.0, span) + 1e-6, 0.25):
        m = np.abs(qs - off) <= t / 2
        if m.all() or not m.any():
            continue
        score = jamb[~m].mean() - jamb[m].mean()
        if best is None or score > best:
            best, o = score, off
    rows = _sample(img, c, u, v, np.linspace(-0.3, 0.3, 9) * la, gq + o)
    return np.median(rows, 0), gq


def lines_of(pr, qs=None, half=None):
    """-> [(index of the darkest point, prominence)] of the lines of a profile: the local minima standing PROM levels
    or more below the paper on both sides (the brightest point before a darker one, left and right). A line at an
    edge of the label (qs, half given) needs it on the inner side only: past a face may lie a dark floor or wall"""
    out, n = [], len(pr)
    for i in range(n):
        if (i and pr[i - 1] < pr[i]) or (i + 1 < n and pr[i + 1] < pr[i]):
            continue
        if i and pr[i - 1] == pr[i]:  # a flat bottom counts once, at its first point
            continue
        lp = rp = pr[i]
        j = i - 1
        while j >= 0 and pr[j] >= pr[i]:
            lp, j = max(lp, pr[j]), j - 1
        j = i + 1
        while j < n and pr[j] >= pr[i]:
            rp, j = max(rp, pr[j]), j + 1
        prom = min(lp, rp) - pr[i]
        if qs is not None and qs[i] <= -half + EDGE_TOL:
            prom = rp - pr[i]
        elif qs is not None and qs[i] >= half - EDGE_TOL:
            prom = lp - pr[i]
        if prom >= PROM:
            k0 = out[-1][0] if out else None
            if k0 is not None and max(pr[k0:i + 1]) - max(pr[k0], pr[i]) < PROM:  # no paper between: one line
                if pr[i] < pr[k0]:  # (a solid bar's flat bottom with a ripple of a level or two, 2026-12-10)
                    out[-1] = (i, prom)
                continue
            if out and qs is not None and qs[i] - qs[out[-1][0]] < 1.0:  # one line: its darker point
                if pr[i] < pr[out[-1][0]]:
                    out[-1] = (i, prom)
                continue
            out.append((i, prom))
    return out


def width_of(pr, qs, i, prom):
    """px of the line at i, measured at half its prominence"""
    lvl = pr[i] + prom / 2
    a = b = i
    while a > 0 and pr[a - 1] <= lvl:
        a -= 1
    while b + 1 < len(pr) and pr[b + 1] <= lvl:
        b += 1
    return qs[b] - qs[a] + 0.25


def soft_edge(pr, qs, i, step):
    """-> (px the side of the line at i (step -1: left, +1: right) takes from 15% to 85% of the way up to its paper,
    the paper's level) or None when nothing stands PROM levels over the line on that side. Its paper: where the rise
    first rests (FLAT px within FLAT_LVL levels: a flat fill between the lines, of any tone) or tops out"""
    n, flat = len(pr), int(round(FLAT / 0.25))
    j = i
    while 0 <= j + step < n and pr[j + step] >= pr[j] - 3:
        seg = pr[j:j + step * flat:step] if 0 <= j + step * flat < n else None
        if seg is not None and pr[j] - pr[i] >= PROM and seg.max() - seg.min() <= FLAT_LVL:
            break  # a flat stretch: the paper (or the fill) of this side
        j += step
    peak = pr[j]
    if peak - pr[i] < PROM:
        return None
    lo, hi = pr[i] + 0.15 * (peak - pr[i]), pr[i] + 0.85 * (peak - pr[i])
    a = None
    for k in range(i, j + step, step):
        if a is None and pr[k] >= lo:
            a = k
        if pr[k] >= hi:
            return abs(qs[k] - qs[a]), float(peak)
    return None


def crisp(img, item, f):
    """-> (the check, why it failed: "few" lines, a "wide" line, a "soft" edge, a "weak" line, or ""): see "crisp"
    in the docstring"""
    r = gap_profile(img, item)
    if r is None:
        return True, ""
    pr, qs = r
    hair = (max(1, round(1 / f)) if f < 1 else 1) * f
    wmax = LINE_HAIRS * hair + AA_TOL
    ls = lines_of(pr, qs, qs[-1])
    strong = [(i, p) for i, p in ls if p >= PAPER_GAP]
    if any(p < PAPER_GAP for _, p in ls):
        return False, "weak"
    if len(strong) < (3 if item.get("thick") else item["k"]):
        return False, "few"
    mid = None
    if item.get("thick"):  # R75: its thick line is the line nearest its middle, as `thin` allows
        cm = item.get("c", 0.0) * item["t"]
        mid = min(strong, key=lambda lp: abs(qs[lp[0]] - cm))[0]
    for i, p in strong:
        if i != mid and width_of(pr, qs, i, p) > wmax:
            return False, "wide"
        for step in (-1, 1):
            if (step < 0 and qs[i] <= qs[0] + EDGE_TOL) or (step > 0 and qs[i] >= qs[-1] - EDGE_TOL):
                continue  # a line on a face: past it lies the floor or the wall
            e = soft_edge(pr, qs, i, step)
            if e is not None and e[0] > SOFT_MAX:
                return False, "soft"
            if e is not None and e[1] - pr[i] < PAPER_GAP:
                return False, "weak"  # the paper of this side, a flat grey band, too near the line
    return True, ""


def net_of(img):
    """the sheet at the network's input (a big one shrunk to 1024, a small one as it is) -> (it, its factor)"""
    k = min(1.0, 1024 / max(img.shape[:2]))
    return (cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else img), k


def box_of(net, k, item):
    """a window's box at the network's input: the measure of the real windows (2026-12-10)"""
    q = np.float32(item["poly"]).reshape(-1, 2) * k
    (x0, y0), (x1, y1) = np.floor(q.min(0)).astype(int), np.ceil(q.max(0)).astype(int)
    return net[max(0, y0):y1, max(0, x0):x1]


def window_bg(box, item):
    """R83 (2026-12-10) -> (ok, the background as seen: the box's 80th percentile) or None (no "lines", a box under
    12 px): the window's box at the network's input on the sheet's paper WIN_PAPER_TONE, less BG_TOL"""
    if "lines" not in item or item.get("type") == 2:  # type 2: two lines as close as the real, R77 checks it
        return None
    px = box.ravel()
    if px.size < 12:
        return None
    bg = float(np.percentile(px, 80))
    need = sp.WIN_PAPER_TONE - BG_TOL
    return bg >= need, bg


def mostly_paper(box, item):
    """R77 -> (the check, the dark share, the light level, the dark level) or None for a box under 12 px (the window's
    box at the network's input, 2026-12-10)"""
    px = box.ravel().astype(np.float32)
    if px.size < 12:
        return None
    light, dark = float(np.percentile(px, 80)), float(np.percentile(px, 5))
    share = float((px < (light + dark) / 2).mean())
    ok = share <= WIN_DARK_MAX and (light >= PAPER_LIGHT or light - dark >= WIN_FILL_OVER)
    return ok, share, light, dark


def check(img, item, f=1.0):
    """-> (category, dict of its checks) of one window, or None"""
    r = profile(img, item)
    if r is None:
        return None
    pr, qs, half = r
    thick = bool(item.get("thick"))
    res = dict.fromkeys(THICK if thick else LINES, False)
    ls = lines_of(pr, qs, half)
    res["crisp"], *res["levels"] = crisp(img, item, f)
    if thick:
        t = item["t"]
        res["three"] = len(ls) == 3
        if res["three"]:
            (a0, pa), (m, pm), (b1, pb) = ls
            res["faces"] = abs(qs[a0] + half) <= EDGE_TOL and abs(qs[b1] - half) <= EDGE_TOL
            res["thin"] = width_of(pr, qs, m, pm) <= max(2.0, sp.WIN_THICK_W[1] * t) + EDGE_TOL
            mid = qs[m] if pr[m] < pr[min(m + 1, len(pr) - 1)] else qs[m]
            a, b = m, m  # the middle of a flat line: the middle of its bottom
            while b + 1 < len(pr) and pr[b + 1] == pr[m]:
                b += 1
            mid = (qs[a] + qs[b]) / 2
            res["middle"] = abs(mid) <= sp.WIN_THICK_OFF * t + EDGE_TOL
            wm = width_of(pr, qs, m, pm)
            res["sill"] = max(width_of(pr, qs, a0, pa), width_of(pr, qs, b1, pb)) <= wm + AA_TOL
        return "thick", res
    tol = sp.WIN_MARGIN + EDGE_TOL
    inside = [i for i, _ in ls if -half - IN_TOL <= qs[i] <= half + IN_TOL]  # lines in the label
    k = item["k"]
    res["lines"] = len(inside) == k
    res["extra"] = len(inside) > k
    res["merged"] = len(inside) < k
    if inside:
        res["edges"] = abs(qs[inside[0]] + half) <= tol and abs(qs[inside[-1]] - half) <= tol
    return "lines", res


INK_BUCKETS = ((0, 3), (3, 5), (5, 8), (8, 12), (12, 20), (20, 1e9))  # buckets of the label's short side, px


def ink_plans(root, n, seed):
    """-> [(image path, [window polygons])], at most n images, a fixed sample"""
    out = []
    coco = glob.glob(os.path.join(root, "instances_*.json"))
    if coco:
        d = json.load(open(coco[0], encoding="utf-8"))
        win = {c["id"] for c in d["categories"] if c["name"] == "window"}
        by = collections.defaultdict(list)
        for a in d["annotations"]:
            if a["category_id"] in win and a.get("segmentation"):
                by[a["image_id"]].append(a["segmentation"][0])
        for im in d["images"]:
            out.append((os.path.join(root, "images", im["file_name"]), by.get(im["id"], [])))
    else:
        for f in sorted(glob.glob(os.path.join(root, "labels", "*.json"))):
            out.append((f, None))
    random.Random(seed).shuffle(out)
    out = out[:n]
    if coco:
        return out
    res = []
    for f, _ in out:
        d = json.load(open(f, encoding="utf-8"))
        res.append((os.path.join(root, "images", d["image"]["file_name"]),
                    [a["segmentation"][0] for a in d["annotations"] if a.get("category") == "window"
                     and a.get("segmentation")]))
    return res


def ink_measure(img, seg):
    """-> (short side px, label mask, middle-third mask, polygon) of one window label, or None"""
    p = np.array(seg, np.float32).reshape(-1, 2)
    if len(p) < 3:
        return None
    (cx, cy), (w, h), ang = cv2.minAreaRect(p)
    t = min(w, h)
    if t < 1 or max(w, h) < 2:
        return None
    m = np.zeros(img.shape, np.uint8)
    cv2.fillPoly(m, [np.round(p).astype(np.int32)], 1)
    mid = ((cx, cy), (w / 3, h) if w < h else (w, h / 3), ang)  # the middle third across the band
    mm = np.zeros(img.shape, np.uint8)
    cv2.fillPoly(mm, [np.round(cv2.boxPoints(mid)).astype(np.int32)], 1)
    mm &= m
    if not m.any():
        return None
    return t, m, mm, p


def ink_main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("set", help="a synthetic set or a pass of the augmentation")
    ap.add_argument("--ink", action="store_true")
    ap.add_argument("--n", type=int, default=1000, help="images to read (a fixed sample)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--dark", type=int, default=100, help="a pixel this dark or darker is ink")
    ap.add_argument("--black", type=float, default=0.8, help="a middle this dark (share) is no paper")
    ap.add_argument("--worst", type=int, default=24)
    ap.add_argument("--crops", default="", help="a folder for the crops of the darkest windows")
    a = ap.parse_args(argv)

    rows = collections.defaultdict(list)  # bucket -> [(dark, middle)]
    worst = []
    for path, segs in ink_plans(a.set, a.n, a.seed):
        if not segs:
            continue
        img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            continue
        ink = img <= a.dark
        for seg in segs:
            r = ink_measure(img, seg)
            if r is None:
                continue
            t, m, mm, p = r
            dark = float(ink[m > 0].mean())
            mid = float(ink[mm > 0].mean()) if mm.any() else dark
            b = next(i for i, (lo, hi) in enumerate(INK_BUCKETS) if lo <= t < hi)
            rows[b].append((dark, mid))
            worst.append((mid, dark, path, p))
    allr = [x for v in rows.values() for x in v]
    if not allr:
        print("no window labels")
        return
    print(f"{a.set}: {len(allr)} windows; ink <= {a.dark}; black = middle dark over {a.black}")
    print(f"{'thickness px':>14} {'windows':>8} {'dark':>6} {'middle':>7} {'black':>7}")
    for i, (lo, hi) in enumerate(INK_BUCKETS):
        v = rows.get(i)
        if not v:
            continue
        d = np.array(v)
        name = f"{lo}-{hi:g}" if hi < 1e9 else f"{lo}+"
        print(f"{name:>14} {len(v):>8} {d[:, 0].mean():>6.2f} {d[:, 1].mean():>7.2f} "
              f"{(d[:, 1] > a.black).mean():>6.1%}")
    d = np.array(allr)
    print(f"{'all':>14} {len(d):>8} {d[:, 0].mean():>6.2f} {d[:, 1].mean():>7.2f} {(d[:, 1] > a.black).mean():>6.1%}")

    if a.crops:
        os.makedirs(a.crops, exist_ok=True)
        worst.sort(key=lambda w: (-w[0], -w[1]))
        for k, (mid, dark, path, p) in enumerate(worst[:a.worst]):
            img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
            x0, y0 = np.maximum(p.min(0) - 30, 0).astype(int)
            x1, y1 = (p.max(0) + 30).astype(int)
            c = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_GRAY2BGR)
            c = cv2.resize(c, None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
            cv2.polylines(c, [np.round((p - (x0, y0)) * 4).astype(np.int32)], True, (0, 0, 255), 1)
            cv2.imwrite(os.path.join(a.crops, f"{k:02d}_mid{mid:.2f}_{os.path.basename(path)}"), c)
        print(f"the {min(a.worst, len(worst))} darkest windows: {a.crops}")



# the audit's window checks: check -> (what is counted, the limit as a share of it); docs/adr/0006 "The audit of a
# built set". 2026-12-09, a little over data v86 (4000 plans: 1.1%, 10.8%, 2.3%, 19.7%): a set worse than it stops
# the build
LIMITS = {
    "window_black": ("windows", 0.04),  # R28, R63: no paper inside the label of a window of lines
    "window_merged": ("windows", 0.13),  # R45, R63: fewer lines in the label than drawn
    "window_extra": ("windows", 0.03),  # R45: a face line, a sill or a reveal inside the label
    "window_thick": ("thick windows", 0.25),  # R75: not three lines, faces off, the line wide or off the axis, a fat sill
    # R77 (2026-12-09): a window mostly its paper; 5.1% of the real windows break it, data v87's generator 43%; read
    # in the sets whose windows carry the gap's axis (from v87): a set drawn before is not judged by it
    "window_paper": ("all windows", 0.22),  # R77, at the network's input: the real 18.9%, three seeds 19.1% (2026-12-10)
    # R79, R78 (2026-12-09): a window shorter than two thicknesses of its wall (real labels: 4.7% under 2); its lines
    # darker than the darkest 5% of the wall round it by DARKER_THAN_WALL (real: 0 of 51); read as window_paper is
    "window_short": ("all windows", 0.01),
    "window_dark_lines": ("all windows", 1.0),  # R78 (2026-12-09): measured, no limit -- a window may be darker
    # R82 (2026-12-09): fewer than two lines seen across a straight window's gap from face to face (one line is no window)
    "window_edges": ("straight windows", 0.02),
    # never paler than nature (2026-12-10): a window's contrast at the network's input under PALER levels (its box,
    # the 80th percentile against the 5th, as measured on the real windows: 0.6%, 3%, 8.2%; three seeds of 200
    # plans with the dense windows 0.1-0.4%, 1.3-3.3%, 6.5-9.7%)
    "window_paler_25": ("windows seen", 0.01),
    "window_paler_40": ("windows seen", 0.04),
    "window_paler_60": ("windows seen", 0.14),  # five seeds of 300 plans 6.2-12.9% (2026-12-12; was 0.11, 0.10)
    # R83 (2026-12-10): the background of a window as seen darker than the sheet's paper WIN_PAPER_TONE less BG_TOL;
    # read in the sets whose windows carry "lines" (v88)
    "window_bg": ("windows by lines", 0.5),  # at the network's input: the real 49%, three seeds 30% (2026-12-10)
    # what a window is (2026-12-09): windows in walls under WIN_THIN_T px at the network's input, few as on the real
    # (7% of the real windows; 39% in v88's first trial)
    "window_thin_wall": ("windows asked", 0.12),
    # the fill of a window (the author, 2026-12-11): its merged lines not lighter than its wall's fill by
    # WIN_FILL_OVER, a grey window in a frame; measured, no limit until three seeds are run
    "window_grey": ("windows filled", 1.0),  # merged lines (2026-12-11): a mush in a dark frame or not lighter
    # than its wall's fill by WIN_FILL_OVER; measured, no limit until three seeds are run
}
PALER = (25, 40, 60)  # never paler than nature: the levels of contrast checked
SHORT_TOL = 1.0  # px the rounding of a gap's ends may take off its length
DARKER_THAN_WALL = 30  # levels
WIN_BLACK = 0.8  # a window of lines with its middle third darker than 100 (the ink) in more of its pixels
WIN_INK = 100


def darker_than_wall(img, item, walls):
    """R78: how many levels the lines of a window (the 5th percentile of its label) are darker than the darkest 5% of
    the labelled wall round it (walls: a bool mask) -> levels, or None with no wall round it"""
    q = np.round(np.float32(item["poly"]).reshape(-1, 2)).astype(np.int32)
    m = np.zeros(img.shape, np.uint8)
    cv2.fillPoly(m, [q], 1)
    v = img[m > 0]
    if v.size < 12:
        return None
    (_, _), (a, b), _ = cv2.minAreaRect(np.float32(q))
    ring = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=int(min(15, max(3, max(a, b) / 2))))
    wv = img[(ring > 0) & (m == 0) & walls]
    if wv.size <= 10:
        return None
    return float(np.percentile(wv, 5) - np.percentile(v, 5))


def wall_fill(img, item, walls):
    """merged lines (2026-12-11): the fill of the labelled wall round it -- the median of the wall's pixels
    in a ring round the label (an outline is thin, the median is the fill) -> a level, or None with no wall round it"""
    q = np.round(np.float32(item["poly"]).reshape(-1, 2)).astype(np.int32)
    m = np.zeros(img.shape, np.uint8)
    cv2.fillPoly(m, [q], 1)
    (_, _), (a, b), _ = cv2.minAreaRect(np.float32(q))
    ring = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=int(min(15, max(3, max(a, b) / 2))))
    wv = img[(ring > 0) & (m == 0) & walls]
    return float(np.median(wv)) if wv.size > 10 else None


def audit_plan(p, found, n):
    """the window checks of one plan (p: tools/audit_synth.py's plan): the windows as the network gets them (the
    image entry's "wins"); tilted windows and those of figured gaps by R77 only"""
    for k in ("windows", "thick windows", "all windows"):
        n.setdefault(k, 0)
    allw = [w for w in p.im.get("wins", []) if w.get("axis")]
    lined = [w for w in p.im.get("wins", []) if "lines" in w]  # the windows drawn as a band of lines
    if lined:
        n["windows asked"] = n.get("windows asked", 0) + len(lined)
        net = min(1.0, 1024 / max(p.im["width"], p.im["height"]))
        for w in lined:
            if w["t"] * net < sp.WIN_THIN_T:
                found["window_thin_wall"].append({"plan": p.name, "t": round(w["t"] * net, 1)})
    wins = [w for w in p.im.get("wins", []) if not w.get("tilted") and not w.get("fig")]
    img = p.image() if wins or allw else None
    for w in allw:  # R79, R78
        x0, y0, x1, y1 = w["axis"]
        if math.hypot(x1 - x0, y1 - y0) < sp.WIN_MIN_T * w["t"] - SHORT_TOL:
            found["window_short"].append({"plan": p.name, "len": round(math.hypot(x1 - x0, y1 - y0), 1), "t": w["t"]})
        if not w.get("thick") and not w.get("dark"):
            d = darker_than_wall(img, w, p.ids() > 0)
            if d is not None and d >= DARKER_THAN_WALL:
                found["window_dark_lines"].append({"plan": p.name, "by": round(d)})
    if allw:  # never paler than nature (2026-12-10): at the network's input, the measure of the real windows
        net, k = net_of(img)
    for w in allw:
        v = box_of(net, k, w)
        if v.size < 12:
            continue
        n["windows seen"] = n.get("windows seen", 0) + 1
        c = float(np.percentile(v, 80) - np.percentile(v, 5))
        for lv in PALER:
            if c < lv:
                found[f"window_paler_{lv}"].append({"pale": bool(w.get("pale")), "plan": p.name, "seen": round(c)})
    walls = p.ids() > 0 if allw else None
    for w in allw:  # merged lines (2026-12-11): the generator's measure, the wall's fill round it; a mush's darkest
        if w.get("thick") or w.get("type") == 5:  # point stands for its lines (no dark frame); a bar, a cluster: no mush
            continue
        fill = wall_fill(img, w, walls)
        if fill is None:
            continue
        x0, y0, x1, y1 = w["axis"]
        runs = sp.fill_runs(net, k, k, (x0, y0), (x1, y1), 0.0, math.hypot(x1 - x0, y1 - y0), w["t"])
        n["windows filled"] = n.get("windows filled", 0) + 1
        bad = [(m, lo) for wd, m, lo, nl in runs if sp.is_mush(wd, nl) and (lo < fill - BG_TOL or m < fill + sp.WIN_FILL_OVER)]  # BG_TOL: the resample
        if bad:
            found["window_grey"].append({"plan": p.name, "mush": round(bad[0][0]), "darkest": round(bad[0][1]),
                                         "wall": round(fill), "type": w.get("type")})
    # 2026-12-10: a pale window's lines merge into a light band, as the real pale windows do -- the checks of the
    # paper between dark lines leave it out (its contrast and length are checked above)
    allw = [w for w in allw if not w.get("pale")]
    wins = [w for w in wins if not w.get("pale")]
    for w in allw:  # R83 (amended 2026-12-10)
        bg = window_bg(box_of(net, k, w), w)
        if bg is not None:
            n["windows by lines"] = n.get("windows by lines", 0) + 1
            if not bg[0]:
                found["window_bg"].append({"plan": p.name, "lines": w["lines"], "bg": round(bg[1])})
    for w in allw:  # R77
        mp = mostly_paper(box_of(net, k, w), w)
        if mp is not None:
            n["all windows"] += 1
            if not mp[0]:
                found["window_paper"].append({"plan": p.name, "dark": round(mp[1], 2), "light": round(mp[2]),
                                              "lines": round(mp[3])})
    n.setdefault("straight windows", 0)
    for w in wins:  # R82
        if not w.get("axis"):
            continue
        g = gap_profile(img, w)
        if g is None:
            continue
        n["straight windows"] += 1
        seen = len(lines_of(g[0], g[1], w["t"] / 2))
        if seen < 2:
            found["window_edges"].append({"plan": p.name, "seen": seen, "k": w["k"], "t": w["t"]})
    if not wins:
        return True
    ink = img <= WIN_INK
    for w in wins:
        r = check(img, w, p.f)
        if r is None:
            continue
        cat, res = r
        if cat == "thick":
            n["thick windows"] += 1
            bad = [k for k in THICK if k != "crisp" and not res[k]]  # crisp: not an audit check
            if bad:
                found["window_thick"].append({"plan": p.name, "failed": bad, "t": w["t"]})
            continue
        n["windows"] += 1
        if res["merged"]:
            found["window_merged"].append({"plan": p.name, "k": w["k"], "t": w["t"]})
        if res["extra"]:
            found["window_extra"].append({"plan": p.name, "k": w["k"], "t": w["t"]})
        m = ink_measure(img, w["poly"])
        if m is not None:
            _, mk, mm, _ = m
            if mm.any() and ink[mm > 0].mean() > WIN_BLACK:
                found["window_black"].append({"plan": p.name, "k": w["k"], "t": w["t"]})
    return True


def main():
    if "--ink" in sys.argv[1:]:
        return ink_main()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("set", help="a synthetic set (instances_*.json + images/)")
    ap.add_argument("--n", type=int, default=0, help="images to read, 0: all")
    ap.add_argument("--crops", default="", help="a folder for the crops of the failed windows")
    ap.add_argument("--worst", type=int, default=24)
    a = ap.parse_args()
    coco = glob.glob(os.path.join(a.set, "instances_*.json"))
    if not coco:
        raise SystemExit(f"no instances_*.json in {a.set}")
    ims = [im for im in json.load(open(coco[0], encoding="utf-8"))["images"] if im.get("wins")]
    if not ims:
        raise SystemExit(f"{a.set}: no image entry carries \"wins\" (drawn before R75?)")
    if a.n:
        ims = ims[:a.n]
    by = {"thick": {i: [] for i in range(len(SCALES))}, "lines": {i: [] for i in range(len(SCALES))}}
    apart = {"tilted": 0, "fig": 0}
    paper = {"straight": [], "tilted": [], "fig": []}  # R77: every window
    failed = []
    for im in ims:
        img = cv2.imread(os.path.join(a.set, "images", im["file_name"]), cv2.IMREAD_GRAYSCALE)
        if img is None:
            continue
        f = max(im["width"], im["height"]) / sp.SIZE
        b = next((i for i, (lo, hi) in enumerate(SCALES) if lo <= f < hi), len(SCALES) - 1)
        net, k = net_of(img)
        for item in im["wins"]:
            mp = mostly_paper(box_of(net, k, item), item)
            if mp is not None:
                paper["tilted" if item.get("tilted") else "fig" if item.get("fig") else "straight"].append(mp)
            if item.get("tilted") or item.get("fig"):
                apart["tilted" if item.get("tilted") else "fig"] += 1
                continue
            r = check(img, item, f)
            if r is None:
                continue
            cat, res = r
            ok = all(res[k] for k in THICK) if cat == "thick" else (res["lines"] and res["edges"] and res["crisp"])
            res["all"] = ok
            by[cat][b].append(res)
            if not ok:
                failed.append((im["file_name"], img, item, cat, res))
    print(f"{a.set}: {len(ims)} sheets; apart: {apart['tilted']} tilted windows, {apart['fig']} in figured gaps")
    print(f"\nR77, mostly paper (dark at most {WIN_DARK_MAX} of the label; light {PAPER_LIGHT}+ or {WIN_FILL_OVER} over the lines)")
    print(f"{'windows':>10} {'n':>6} {'dark>max':>9} {'grey':>7} {'fails':>7} {'dark p50':>9}")
    for g, v in paper.items():
        if v:
            sh = np.array([x[1] for x in v])
            grey = np.mean([x[2] < PAPER_LIGHT and x[2] - x[3] < WIN_FILL_OVER for x in v])
            print(f"{g:>10} {len(v):>6} {np.mean(sh > WIN_DARK_MAX):>9.1%} {grey:>7.1%} "
                  f"{np.mean([not x[0] for x in v]):>7.1%} {np.median(sh):>9.2f}")
    for cat, names in (("thick", THICK), ("lines", LINES)):
        allr = [r for v in by[cat].values() for r in v]
        if not allr:
            continue
        title = "R75, one thick line between the faces" if cat == "thick" else "R45, two lines and more"
        print(f"\n{title}: {len(allr)} windows")
        cols = (*names, "all")
        print(f"{'scale':>10} {'windows':>8} " + " ".join(f"{k:>7}" for k in cols))
        for i, (lo, hi) in enumerate(SCALES):
            v = by[cat][i]
            if v:
                print(f"{f'{lo}-{hi}':>10} {len(v):>8} " + " ".join(f"{np.mean([r[k] for r in v]):>7.1%}" for k in cols))
        print(f"{'all':>10} {len(allr):>8} " + " ".join(f"{np.mean([r[k] for r in allr]):>7.1%}" for k in cols))
    if a.crops and failed:
        os.makedirs(a.crops, exist_ok=True)
        for k, (fn, img, item, cat, res) in enumerate(failed[:a.worst]):
            p = np.float32(item["poly"]).reshape(-1, 2)
            x0, y0 = np.maximum(p.min(0) - 20, 0).astype(int)
            x1, y1 = (p.max(0) + 20).astype(int)
            c = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_GRAY2BGR)
            c = cv2.resize(c, None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
            cv2.polylines(c, [np.round((p - (x0, y0)) * 4).astype(np.int32)], True, (0, 0, 255), 1)
            bad = "-".join(n for n in res if n not in ("all", "levels", "extra", "merged") and not res[n])
            cv2.putText(c, res["levels"][0], (2, 12),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
            bad += "-extra" if res.get("extra") else "-merged" if res.get("merged") else ""
            cv2.imwrite(os.path.join(a.crops, f"{k:02d}_{cat}_{bad.strip('-')}_{fn}"), c)
        print(f"\n{min(a.worst, len(failed))} failed windows: {a.crops}")


if __name__ == "__main__":
    main()
