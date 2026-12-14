r"""Crops under every rule of the specs of the simulator (docs/specs/simulator, not published).

The author, 2026-12-09: "to every rule of the spec we add examples of crops, so that I can run my eyes over them".
The generator is run in one process with its drawing functions wrapped: every stroke is known by the function that
drew it and its place, so a crop is taken where the rule's own function drew, not guessed. Each rule gets
docs/specs/simulator/images/rule_NN.png, put right under the rule in its spec (replaced on a rerun); the labels the
rule speaks of are outlined; a rule of the whole sheet shows whole plans.

    .venv\Scripts\python.exe tools\spec_crops.py [--n 160] [--seed 7] [--rules 66,70]

One light process (a few minutes): fine next to a training. When a rule changes, rerun it with --rules.
"""
import argparse
import os
import random
import re
import shutil
import sys
import tempfile
import time

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import synth_plans as sp  # noqa: E402
from progress import progress  # noqa: E402

SPECS = os.path.join(ROOT, "docs", "specs", "simulator")
IMG = os.path.join(SPECS, "images")
RUN = None  # the folder of the plans drawn by run_plans()
plans = []

HITS, STRUCT = [], []
DRAW = ["furnish", "_armchairs_at_empty_gaps", "pieces_at_windows", "wall_plants", "wall_strips", "small_marks",
        "faint_fill", "framed_walls", "hollow_jambs", "draw_balcony", "draw_window", "draw_thick_window",
        "face_lines", "draw_sliding", "draw_door", "entry_marks", "draw_opening", "floor_fills",
        "parquet_floors", "tile_floors", "paste_negatives", "doors_without_opening", "gap_objects_without_opening",
        "glued_lookalikes", "glued_doors", "distract", "wall_letters", "label_doors", "decorate",
        "inner_dims", "dimensions", "robe_label", "sheet_in_air", "phantom"]
STRUCTS = ["add_jogs", "add_garage_front", "add_loggias", "add_hall_passage", "add_small_walls", "add_bays",
           "junction_piers", "figure_gaps", "unglue", "place_openings", "balance_sliders", "balance_empty"]


def _absdiff(u, v):
    if u.dtype == np.uint8:
        return cv2.absdiff(u, v)
    d = np.abs(u.astype(np.float32) - v.astype(np.float32))
    return d * 255 if max(u.max(), v.max()) <= 1 else d


def meta_of(name, args):
    if name in ("draw_window", "draw_thick_window"):
        look = args[6]
        return {k: look.get(k) for k in ("k", "inset", "sunk", "mull", "mbox", "thick", "rims", "face")}
    if name == "draw_door":
        return {"kind": args[4]}
    if name == "draw_sliding":
        return {"style": str(args[5])[:20]}
    if name == "put_text":
        return {"east": any(ord(c) > 0x2000 for c in str(args[1]))}
    return {}


def wrap_draw(name):
    f = getattr(sp, name)

    def g(*args, **kw):
        img = args[0] if args and isinstance(args[0], np.ndarray) else None
        before = img.copy() if img is not None else None
        r = f(*args, **kw)
        out = r if isinstance(r, np.ndarray) and img is not None and r.shape == img.shape else img
        if before is not None and out is not None and out.shape == before.shape:
            ad = _absdiff
            d = ad(out, before)
            if d.ndim == 3:
                d = d.max(2)
            rows, cols = np.flatnonzero(d.max(1) > 8), np.flatnonzero(d.max(0) > 8)
            if len(rows):
                y0, y1, x0, x1 = rows[0], rows[-1] + 1, cols[0], cols[-1] + 1
                d = np.zeros(d.shape, bool)
                d[y0:y1, x0:x1] = ad(out[y0:y1, x0:x1], before[y0:y1, x0:x1]).reshape(y1 - y0, x1 - x0, -1).max(2) > 8
                m = meta_of(name, args)
                if name in ("sheet_in_air", "decorate", "dimensions", "inner_dims", "floor_fills", "parquet_floors",
                            "tile_floors"):
                    ys, xs = np.nonzero(d)
                    HITS.append((name, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1), int(d.sum()), m))
                else:
                    dm = cv2.dilate(d[y0:y1, x0:x1].astype(np.uint8), np.ones((5, 5), np.uint8))
                    n, _, st, _ = cv2.connectedComponentsWithStats(dm)
                    for j in range(1, n):
                        x, y, w, h, a = st[j]
                        x, y = x + x0, y + y0
                        if a >= 12:
                            HITS.append((name, (x, y, x + w, y + h), int(a), m))
        return r
    setattr(sp, name, g)


def snap(walls):
    return {id(w): (repr(getattr(w, "cuts", None)), repr(sorted(getattr(w, "fig", {}).keys()))) for w in walls}


def wrap_struct(name):
    f = getattr(sp, name)

    def g(walls, *args, **kw):
        if not (isinstance(walls, list) and walls and hasattr(walls[0], "p0")):
            return f(walls, *args, **kw)
        s0 = snap(walls)
        r = f(walls, *args, **kw)
        for w in walls:
            old = s0.get(id(w))
            if old is None:
                q = np.array(sp.seg_rect(w.p0, w.p1, w.t), np.float32)
                STRUCT.append((name, q))
            elif old != snap([w])[id(w)]:
                for c in getattr(w, "cuts", []):
                    if repr(c) not in old[0]:
                        STRUCT.append((name, np.array(sp.seg_rect(w.p0, w.p1, w.t, a=c[0], b=c[1]), np.float32)))
        return r
    setattr(sp, name, g)


def run_plans(n, seed, out):
    """n plans of the generator drawn into out, with what each drawing function drew and where"""
    os.makedirs(out + "/images", exist_ok=True)
    for nm in DRAW:
        if hasattr(sp, nm):
            wrap_draw(nm)
    for nm in STRUCTS:
        if hasattr(sp, nm):
            wrap_struct(nm)
    _render, _make_plan = sp.render, sp.make_plan

    def render(*a, **k):  # the loop of _one_plan draws a sheet again: only the last drawing counts
        HITS.clear()
        return _render(*a, **k)

    def make_plan(*a, **k):  # a plan redrawn by the loop of _one_plan leaves nothing of the one before
        STRUCT.clear()
        return _make_plan(*a, **k)

    sp.render, sp.make_plan = render, make_plan
    res, t0 = [], time.time()
    for i in range(n):
        HITS.clear()
        STRUCT.clear()
        entry, anns, _ = sp._one_plan((out, seed, i))
        fx = entry["width"] / sp.CW
        hits = [(fn, [v * fx for v in b], a, m) for fn, b, a, m in HITS if b[0] < sp.CW and b[1] < sp.CH]
        st = [(fn, (q * fx).tolist()) for fn, q in STRUCT]
        res.append({"entry": entry, "anns": anns, "hits": hits, "struct": st, "grand": bool(sp._GRAND)})
        progress(i, n, t0, "plans")
    return res


CATS = ["wall", "window", "door", "door2", "opening", "door-s", "door-f"]
COL = {"wall": (60, 170, 60), "window": (0, 0, 230), "door": (0, 140, 255), "door2": (0, 140, 255),
       "opening": (170, 0, 170), "door-s": (230, 120, 0), "door-f": (0, 140, 255)}
DOORS = ("door", "door2", "door-f")
GAPS = ("window", "door", "door2", "door-f", "door-s", "opening")


def poly_len_t(w):
    a = w["axis"]
    return float(np.hypot(a[2] - a[0], a[3] - a[1])) / max(w["t"], 1e-3)


H = lambda fn, ok=None: ("hit", fn, ok)  # noqa: E731
S = lambda fn: ("struct", fn, None)  # noqa: E731
A = lambda cls, ok=None: ("ann", cls, ok)  # noqa: E731
W = lambda ok=None: ("win", None, ok)  # noqa: E731
E = lambda key, ok=None: ("entry", key, ok)  # noqa: E731
P = lambda ok=None: ("plan", None, ok)  # noqa: E731

# rule -> (selectors, label classes drawn, what the crops show)
RULES = {
    1: ([H("furnish")], (), "pieces of furniture as drawn"),
    2: ([H("furnish", lambda m, a, b: a > 0.35 * (b[2] - b[0]) * (b[3] - b[1]))], (),
        "pieces with the most ink: the filled ones among them"),
    3: ([H("furnish")], (), "pieces: closed outlines, details inside"),
    4: ([H("furnish")], ("wall",), "pieces at walls (wall labels green)"),
    8: ([H("_armchairs_at_empty_gaps"), H("furnish")], (), "armchairs at empty gaps, then other pieces"),
    9: ([H("furnish")], ("wall",), "pieces at walls (wall labels green)"),
    10: ([H("furnish")], ("wall",), "piece sizes against the walls"),
    11: ([H("furnish")], (), "line tones of pieces against the walls"),
    12: ([H("furnish")], GAPS, "pieces near gaps (gap labels drawn)"),
    22: ([H("_armchairs_at_empty_gaps"), H("furnish")], DOORS, "armchairs, some turned"),
    53: ([H("pieces_at_windows")], ("window",), "pieces right against windows (window labels red)"),
    73: ([H("wall_plants")], ("wall",), "plants on walls"),
    6: ([H("wall_strips")], ("wall",), "closet strips joined with walls, labelled walls"),
    7: ([P()], (), "whole plans: one look of walls per plan"),
    16: ([S("add_small_walls")], ("wall",), "pillars in a line, each a wall"),
    18: ([H("wall_strips")], ("wall",), "outlines along filled walls"),
    25: ([S("unglue"), P()], ("wall",), "walls kept apart"),
    34: ([H("small_marks")], ("wall",), "small marks, unlabelled"),
    37: ([A(("wall",), lambda a: a.get("pillar")), H("small_marks")], ("wall",), "labelled pillars, then marks"),
    38: ([P()], (), "whole plans: one look of walls each"),
    41: ([H("small_marks"), A(("wall",), lambda a: a.get("pillar"))], ("wall",), "marks against pillars"),
    42: ([P()], (), "whole plans: no hollow walls, no hatched pillars"),
    43: ([P()], (), "whole plans: no hatched walls"),
    44: ([A(("wall",), lambda a: a.get("faint")), H("faint_fill")], ("wall",), "black walls with a faint pattern"),
    49: ([H("framed_walls")], ("wall",), "framed outer walls, labelled to the whole thickness"),
    55: ([W(lambda w: w["fig"]), S("figure_gaps")], GAPS, "figured gaps"),
    45: ([W()], ("window",), "windows and their labels (red)"),
    47: ([H("draw_balcony")], ("window",), "balconies, unlabelled"),
    48: ([H("draw_window", lambda m, a, b: m.get("mull"))], ("window",), "windows with mullions"),
    52: ([W()], ("window", "wall"), "ends of windows"),
    56: ([S("add_loggias"), E("garage")], GAPS, "thin lines at gap edges, loggias: no window"),
    66: ([H("draw_window", lambda m, a, b: m.get("sunk"))], ("window",), "windows sunk into the wall"),
    69: ([H("face_lines")], ("window", "wall"), "lines along the face of walls between windows"),
    72: ([S("add_bays")], GAPS, "bay windows"),
    75: ([W(lambda w: w.get("thick"))], ("window",), "one thick line between two face lines"),
    76: ([W(lambda w: poly_len_t(w) > 10)], ("window",), "long windows (over 10 wall thicknesses)"),
    77: ([W()], ("window",), "windows: mostly paper"),
    78: ([W(lambda w: w.get("dark")), W()], ("window",), "windows on grey walls in the walls' ink, then others"),
    79: ([W(lambda w: poly_len_t(w) < 3)], ("window",), "the shortest windows (under 3 wall thicknesses)"),
    80: ([H("draw_window", lambda m, a, b: m.get("mull"))], ("window",), "mullions leave the paper"),
    81: ([W(lambda w: w["t"] <= 8)], ("window",), "windows in thin walls: paper between lines"),
    82: ([W(lambda w: w["k"] == 2), W()], ("window",), "two-edge windows"),
    83: ([W()], ("window",), "windows: lines darker than paper"),
    84: ([W()], ("window",), "windows of random lengths"),
    86: ([W(lambda w: w["t"] <= 6)], ("window",), "small windows in walls of 6 px and less"),
    23: ([A(DOORS)], DOORS, "doors at openings"),
    31: ([A(DOORS)], DOORS + ("wall",), "door sweeps cross no wall"),
    46: ([A(DOORS, lambda a: a.get("sill"))], DOORS, "doors with a sill"),
    57: ([A(DOORS)], DOORS, "doors labelled as their swing"),
    60: ([H("draw_sliding")], ("door-s",), "sliding doors: never one bar"),
    61: ([H("draw_sliding")], ("door-s",), "sliding doors: snakes of leaves"),
    64: ([A(("door-s",))], ("door-s",), "sliding doors labelled as their gap"),
    67: ([A(("door-s",))], ("door-s",), "sliding doors labelled as the band of the snake"),
    68: ([H("entry_marks")], GAPS, "marks at empty outer gaps: no label"),
    71: ([H("draw_door", lambda m, a, b: "stick" in str(m.get("kind")) or "leaf" in str(m.get("kind"))), A(DOORS)],
         DOORS, "doors as a leaf alone"),
    14: ([H("floor_fills")], (), "floor fills"),
    33: ([H("parquet_floors")], ("wall",), "parquet floors: no wall"),
    39: ([H("tile_floors"), H("parquet_floors")], ("wall",) + GAPS, "textures inside: background"),
    15: ([H("paste_negatives")], (), "negative pieces"),
    24: ([H("doors_without_opening")], GAPS, "doors with no opening: unlabelled"),
    35: ([P()], GAPS, "whole plans: look-alikes"),
    50: ([E("glued", lambda g: g["cls"] == "window")], GAPS, "window look-alikes glued to walls: no label"),
    51: ([E("glued")], GAPS, "look-alikes glued to walls: no label"),
    65: ([E("offgap")], GAPS, "gap objects off openings: no label"),
    32: ([S("junction_piers")], ("wall",), "lone junctions between passages"),
    54: ([S("add_hall_passage"), A(("door-s", "opening"))], ("wall",) + GAPS, "passages kept clear"),
    70: ([S("add_jogs")], ("wall",), "jogging walls"),
    59: ([W(), A(("door-s",))], (), "no smear: sharp lines"),
    62: ([W(), A(("door-s",))], (), "labelled lines visible against their paper"),
    19: ([P(lambda p: any(h[0] == "sheet_in_air" for h in p["hits"]))], (), "whole plans: sheets in the air"),
    26: ([P(lambda p: p["grand"])], (), "whole plans: large-scale"),
    27: ([P()], (), "whole plans: shapes of the sheet"),
    28: ([P(lambda p: p["entry"]["width"] < 600)], (), "whole plans: small sheets"),
    36: ([P(lambda p: not any(h[0] in ("sheet_in_air", "floor_fills", "parquet_floors", "tile_floors")
                              for h in p["hits"]))], (), "whole plans: clean white"),
    63: ([W(lambda w: w["t"] <= 6), A(("door-s", "opening"))], GAPS, "hair lines on shrunk sheets"),
    21: ([H("decorate"), H("label_doors")], (), "text on the plans"),
    74: ([H("wall_letters")], ("wall",), "pale letters across walls"),
}
NONE = {5: "not implemented: every piece is closed", 13: "not implemented", 29: "no picture: nothing real is used",
        15: "no picture: no negative piece is pasted since R29",
        17: "withdrawn", 20: "withdrawn", 30: "withdrawn", 40: "withdrawn", 58: "withdrawn"}

_im = {}


def image(p):
    fn = p["entry"]["file_name"]
    if fn not in _im:
        _im.clear()
        g = cv2.imread(os.path.join(RUN, "images", fn), cv2.IMREAD_COLOR)
        _im[fn] = g
    return _im[fn]


def candidates(sel, rnd):
    kind, key, ok = sel
    out = []
    for p in plans:
        e = p["entry"]
        if kind == "hit":
            out += [(p, b) for n, b, a, m in p["hits"] if n == key and (ok is None or ok(m, a, b))]
        elif kind == "struct":
            for n, q in p["struct"]:
                if n == key:
                    q = np.array(q).reshape(-1, 2)
                    out.append((p, [*q.min(0), *q.max(0)]))
        elif kind == "ann":
            for a in p["anns"]:
                if CATS[a["category_id"]] in key and (ok is None or ok(a)):
                    x, y, w, h = a["bbox"]
                    out.append((p, [x, y, x + w, y + h]))
        elif kind == "win":
            for w in e.get("wins", []):
                if ok is None or ok(w):
                    q = np.array(w["poly"]).reshape(-1, 2)
                    out.append((p, [*q.min(0), *q.max(0)]))
        elif kind == "entry":
            for g in e.get(key, []):
                if ok is None or ok(g):
                    q = np.array(g["poly"] if isinstance(g, dict) else g).reshape(-1, 2)
                    out.append((p, [*q.min(0), *q.max(0)]))
        elif kind == "plan":
            if ok is None or ok(p):
                out.append((p, None))
    rnd.shuffle(out)
    seen, res = {}, []
    for p, b in out:  # at most two crops of one plan
        k = p["entry"]["file_name"]
        if seen.get(k, 0) < 2:
            seen[k] = seen.get(k, 0) + 1
            res.append((p, b))
    return res


def tile(p, b, show, size=200):
    img = image(p)
    Hh, Ww = img.shape[:2]
    lab = img.copy()
    for a in p["anns"]:
        c = CATS[a["category_id"]]
        if c in show:
            q = np.round(np.array(a["segmentation"][0]).reshape(-1, 2) * 4).astype(np.int32)
            cv2.polylines(lab, [q], True, COL[c], 1, cv2.LINE_AA, shift=2)
    if b is None:
        cr = lab
    else:
        x0, y0, x1, y1 = b
        m = max(16, 0.6 * max(x1 - x0, y1 - y0))
        X0, Y0 = int(max(0, x0 - m)), int(max(0, y0 - m))
        X1, Y1 = int(min(Ww, x1 + m)), int(min(Hh, y1 + m))
        cr = lab[Y0:Y1, X0:X1]
    if cr.size == 0:
        return None
    k = size / max(cr.shape[:2])
    k = min(k, 4.0)
    cr = cv2.resize(cr, (max(1, int(cr.shape[1] * k)), max(1, int(cr.shape[0] * k))),
                    interpolation=cv2.INTER_NEAREST if k > 1 else cv2.INTER_AREA)
    t = np.full((size + 4, size + 4, 3), 235, np.uint8)
    t[2:2 + cr.shape[0], 2:2 + cr.shape[1]] = cr
    return t


CAP = {70: 0.12, 32: 0.12, 16: 0.25, 54: 0.3}
NEED = {48: ("window",), 66: ("window",), 80: ("window",), 60: ("door-s",), 61: ("door-s",)}


def meets(p, b, need):
    for a in p["anns"]:
        if CATS[a["category_id"]] in need:
            x, y, w, h = a["bbox"]
            if x < b[2] and b[0] < x + w and y < b[3] and b[1] < y + h:
                return True
    return False


def sheet(rule, sels, show):
    rnd = random.Random(rule)
    whole = all(s[0] == "plan" for s in sels)
    n, size, per = (6, 300, 3) if whole else (12, 200, 6)
    picked = []
    for s in sels:
        for p, b in candidates(s, rnd):
            if len(picked) >= n:
                break
            if b is not None:
                if rule in NEED and not meets(p, b, NEED[rule]):
                    continue
                if max(b[2] - b[0], b[3] - b[1]) > CAP.get(rule, 0.45) * max(p["entry"]["width"], p["entry"]["height"]):
                    continue
            t_ = tile(p, b, show, size)
            if t_ is None or t_.std() < 12:
                continue
            picked.append(t_)
    tiles = picked
    if not tiles:
        return None
    while len(tiles) % per:
        tiles.append(np.full_like(tiles[0], 255))
    return np.vstack([np.hstack(tiles[i:i + per]) for i in range(0, len(tiles), per)])


def put(fn, rule, md):
    p = os.path.join(SPECS, fn)
    t = open(p, encoding="utf-8").read()
    t = re.sub(r"\n\n!\[rule %d crops\]\(images/rule_%02d\.png\)\n\n\*[^\n]*\*" % (rule, rule), "", t)
    t = re.sub(r"\n\n\*No crops \(R%d\)[^\n]*\*" % rule, "", t)
    i = t.index(f"\nR{rule}. ")
    js = [x for x in (t.find("\n\nR", i + 1), t.find("\n\n![", i + 1), t.find("\n## ", i + 1)) if x > 0]
    j = min(js)
    t = t[:j] + "\n\n" + md + t[j:]
    open(p, "w", encoding="utf-8", newline="\n").write(t)


def compose(only=None):
    """one sheet of crops per rule, written to images/ and put under the rule in its spec"""
    where = {}
    for f in os.listdir(SPECS):
        if f.startswith("spec_simulator_") and f.endswith(".md"):
            text = open(os.path.join(SPECS, f), encoding="utf-8").read()
            for m in re.finditer(r"^R(\d+)\. ", text, re.M):
                where[int(m.group(1))] = f
            for m in re.finditer(r"\]\(images/rule_(\d+)\.png\)", text):  # a spec in paragraphs (windows,
                where.setdefault(int(m.group(1)), None)  # sliding doors): its pictures are made, not put
    missing = []
    for rule, f in sorted(where.items()):
        if only and rule not in only:
            continue
        if rule in NONE:
            if f is not None:
                put(f, rule, f"*No crops (R{rule}): {NONE[rule]}.*")
            continue
        sels, show, cap = RULES[rule]
        s = sheet(rule, sels, show)
        if s is None:
            missing.append(rule)
            continue
        cv2.imwrite(os.path.join(IMG, f"rule_{rule:02d}.png"), s)
        if f is None:
            continue
        leg = (" Labels: " + ", ".join(f"{c} {n}" for c, n in (("walls", "green"), ("windows", "red"),
               ("doors", "orange"), ("sliding doors", "blue"), ("openings", "purple"))
               if (c == "walls" and "wall" in show) or (c == "windows" and "window" in show) or
               (c == "doors" and set(DOORS) & set(show)) or (c == "sliding doors" and "door-s" in show) or
               (c == "openings" and "opening" in show)) + ".") if show else ""
        put(f, rule, f"![rule {rule} crops](images/rule_{rule:02d}.png)\n\n"
                     f"*R{rule}, crops of the generator: {cap}.{leg}*")
    if missing:
        print("no crops found for rules", missing)


def main():
    global RUN, plans
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--n", type=int, default=160)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--rules", default="", help="only these rules, e.g. 66,70")
    a = ap.parse_args()
    if not os.path.isdir(SPECS):
        sys.exit("docs/specs/simulator is not in this checkout")
    only = {int(x) for x in a.rules.split(",") if x.strip()}
    RUN = tempfile.mkdtemp(prefix="spec_crops_")
    try:
        plans = run_plans(a.n, a.seed, RUN)
        compose(only)
    finally:
        shutil.rmtree(RUN, ignore_errors=True)


if __name__ == "__main__":
    main()
