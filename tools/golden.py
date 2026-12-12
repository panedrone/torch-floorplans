"""
=== panedrone: the golden stand (the author, 2026-12-11; spec_simulator_principles.md): approved pictures
of every item of every class spec, drawn by the generator itself, compared pixel for pixel and label for label before
any synthetic set is built.

A case is one plan of the generator: _one_plan() runs as it does for a set, with a fixed stand plan put in place of
make_plan() (an outline, inner walls, a tilted wall, the case's gaps), the subtype under test chosen by the recipe's
own constants (a one-hot weight, a share of 1 or 0), the generator's hooks where it offers them (_nogap_place(),
_nogap_wall()) and the decorations not under test switched off. Nothing is drawn by code of this file: what the test
draws is what the generation draws (the author: "code written for the spec must be the same in the tests and in the
generation"). The picture is the sheet as the network gets it (one resample, the case's scale).

    python tools/golden.py render [CLASS ...]       # the candidates into tests/golden/<class>/candidates/ + sheets
    python tools/golden.py approve CLASS CASE ...   # only on the author's word: the candidate becomes the reference
    python tools/golden.py check [CLASS ...]        # the tests' comparison, printed

The tests: tests/test_golden_<class>.py, one file a class, one test a case. What spec item each case stands for:
tests/golden/<class>/coverage.md.
"""
import collections
import datetime
import hashlib
import json
import os
import random
import re
import shutil
import sys
import tempfile

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth_plans as sp  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOLDEN = os.path.join(ROOT, "tests", "golden")

# the stand: an outline 624 px square, a wall across, a wall half way, a tilted wall cutting the big room's corner
# the rooms as make_plan() gives them: boxes on the walls' axes (2026-12-12: they stood 6 px inside, on the faces, and
# what looks for the wall along a room's side -- the dimension chains inside the rooms -- found none and drew nothing)
ROOMS = [(200.0, 200.0, 512.0, 512.0), (200.0, 512.0, 512.0, 824.0), (512.0, 200.0, 824.0, 824.0)]
POLY = [(200.0, 200.0), (824.0, 200.0), (824.0, 824.0), (200.0, 824.0)]
TOP, BOTTOM, LEFT, RIGHT, ACROSS, HALF, TILTED = range(7)


def walls_of(t_out, t_in):
    """the stand's walls at these thicknesses, joined as make_plan() joins them (to the axes, ends past them)"""
    W, h, k = sp.Wall, t_out / 2, t_in / 2
    return [W((200.0, 200.0), (824.0, 200.0), t_out, h, h, outer=True),
            W((200.0, 824.0), (824.0, 824.0), t_out, h, h, outer=True),
            W((200.0, 200.0), (200.0, 824.0), t_out, outer=True),
            W((824.0, 200.0), (824.0, 824.0), t_out, outer=True),
            W((512.0, 200.0), (512.0, 824.0), t_in, h, h),
            W((200.0, 512.0), (512.0, 512.0), t_in, h, k),
            W((640.0, 824.0 - h), (824.0 - h, 640.0), t_in, k, k)]


def onehot(i, n):
    return tuple(1.0 if j == i else 0.0 for j in range(n))


# every case: the dice and decorations not under test off (a case turns on what it tests)
OFF = dict(P_JOG=0.0, P_GARAGE=0.0, P_LOGGIA=0.0, P_HALL=0.0, P_DENSE=0.0, P_GRAND=0.0, P_CLUTTER=0.0, P_PHOTO=0.0,
           P_TURN=0.0, P_SQUARE=1.0, P_FLOOR=0.0, P_TILES=0.0, P_AT_WIN=0.0, P_MARKS=0.0,
           P_INNER_DIM=0.0, P_WALL_STRIP=0.0, P_JAMBS=0.0, P_FACE_LINE=0.0, P_WALL_PLANT=0.0,
           P_WALL_LETTERS=0.0, P_ENTRY=0.0, P_WIN_GLUED=0.0, P_DOOR_GLUED=0.0, P_NOGAP_DOOR=0.0, P_SHEET=0.0,
           P_DOOR_SILL=0.0, P_FIG=0.0, P_WIN_PALE=0.0, P_EAST=0.0, P_CYR=0.0, P_SLANT=0.0,
           P_TTF=0.0, MIX_STYLES=0.0, P_FAINT_FILL=0.0, GAP_BALANCE=False, P_WIN_BALCONY=0.0, P_BIG=0.0,
           WALL_STYLE_W=onehot(0, 3),  # solid walls
           WIN_TYPES_W=onehot(2, 5), WIN3_LINES_W=onehot(0, 3), P_WIN_MULLION=0.0, P_WIN_ENDS=0.0)  # type 3, three lines
# the plan's own steps that add gaps, walls and decorations of their own: off in every case, on where a case tests them
STEPS = ("place_openings", "balance_sliders", "add_small_walls", "unglue", "clear_sweeps", "decorate", "distract", "furnish", "label_doors")


def case(gaps, t=(12.0, 8.0), f=1.0, on=(), hooks=None, real=False, n=0, **consts):
    """a case: the stand's gaps {wall: [(a, b, kind, side, hinge)]}, its walls' thicknesses (outer, inner), the
    sheet's scale (None: the generator's own, R28), the plan's steps kept on, hooks {name: function of the original},
    recipe constants; real: the generator's own make_plan() in place of the stand (the plan's structure under test,
    its seed the case's name); n: which plan of the case's stream (another throw of the same dice)"""
    return {"gaps": gaps, "t": t, "f": f, "on": on, "hooks": hooks or {}, "real": real, "n": n, "consts": consts}


def throws(name, c, *ns, base=True):
    """the case and more throws of its dice, {name: c, name_nK: plan K of its stream}: what a function draws by its
    own dice (a tick of a dimension chain, the shape of a mark) is run by as many throws as it takes
    (tests/test_golden_coverage.py: every statement of the generator runs in a case); base=False: the throws alone"""
    return {**({name: c} if base else {}), **{f"{name}_n{k}": dict(c, n=k) for k in ns}}


PLAN_STEPS = ("place_openings", "add_small_walls", "unglue", "clear_sweeps")


def plan(f=1.0, on=(), n=0, **consts):
    """a case of the plan's structure: the generator's make_plan() and its own steps of openings and walls"""
    return case({}, f=f, on=PLAN_STEPS + tuple(on), real=True, n=n, **{"GAP_BALANCE": True, **consts})


LAST = {}  # the image entry of the case drawn last, as the generator writes it into a set (the evaluators read it)
PATCHED = set()  # every name of the generator a case has replaced for its drawing (tools/build_run.py checks them back)


def run(name, c):
    """one case through _one_plan() -> (the sheet, a coco dict with the labels and the unlabelled figures)"""
    keep, stash = {}, {}

    def put(k, v):
        if k not in keep:
            keep[k] = getattr(sp, k)  # a name the generator has not: AttributeError, the case is out of date
        PATCHED.add(k)
        setattr(sp, k, v)

    def make_plan(rnd, dense=False, thick=False):
        walls = walls_of(*c["t"])
        for k, g in c["gaps"].items():
            walls[k].cuts = sorted(g)
        stash["walls"] = walls
        return list(POLY), walls, list(ROOMS), c["t"][0]

    tmp = tempfile.mkdtemp(prefix="golden_")
    try:
        for k, v in {**OFF, **c["consts"]}.items():
            put(k, v)
        for k in STEPS:
            if k not in c["on"]:
                put(k, lambda *a, **kw: None)
        if c["f"] is not None:
            s = max(1, int(round(sp.SIZE * c["f"])))
            put("SHEET_SHORT", (s, s))  # the sheet's scale: its short side, the stand square
        if not c["real"]:
            put("make_plan", make_plan)
        for k, h in c["hooks"].items():
            put(k, h(getattr(sp, k)))
        os.makedirs(os.path.join(tmp, "images"))
        entry, anns, _ = sp._one_plan((tmp, "golden-" + name.replace(":", "-"), c["n"]))
        img = cv2.imread(os.path.join(tmp, "images", entry["file_name"]), cv2.IMREAD_UNCHANGED)
        LAST["entry"] = entry
    finally:
        for k, v in keep.items():
            setattr(sp, k, v)
        shutil.rmtree(tmp, ignore_errors=True)
    return img, coco_of(name, img, entry, anns, stash.get("walls", []), c)


def coco_of(name, img, entry, anns, walls, c):
    cats = list(sp.CATS)
    out = []

    def add(k, seg, labelled, **kw):
        out.append({"id": len(out) + 1, "category_id": cats.index(k) + 1, "labelled": labelled, **kw,
                    "segmentation": [[round(float(v), 2) for v in np.asarray(seg, np.float64).reshape(-1)]]})
    wins = entry.get("wins", [])
    for a in anns:
        k = cats[a["category_id"]]
        kw = {}
        if k == "window" and wins:  # what is drawn in it: the window entry of the same place
            m = np.float64(a["segmentation"][0]).reshape(-1, 2).mean(0)
            w = min(wins, key=lambda w_: float(np.hypot(*(np.float64(w_["poly"]).reshape(-1, 2).mean(0) - m))))
            kw = {x: w[x] for x in ("type", "pale", "mush", "lines", "sunk", "thick") if x in w}
        if k == "door-s" and entry.get("slides"):  # its subtype as drawn: the entry of the same place
            m = np.float64(a["segmentation"][0]).reshape(-1, 2).mean(0)
            s = min(entry["slides"], key=lambda s_: float(np.hypot(*(np.float64(s_["axis"]).reshape(2, 2).mean(0) - m))))
            kw = {"sub": s["sub"]}
        add(k, a["segmentation"][0], True, **kw)
    rule = c.get("rule_of", lambda j: "")
    for j, o in enumerate(entry.get("offgap", [])):
        add(o["cls"], o["poly"], False, rule=rule(j), place=place_of(walls, np.float64(o["poly"]).reshape(-1, 2)))
    for o in entry.get("glued", []):
        add(o["cls"], o["poly"], False, rule="R50" if o["cls"] == "window" else "R51", place="glued")
    h, w = img.shape[:2]
    return {"case": name, "images": [{"id": 1, "file_name": f"{name}.png", "width": w, "height": h}],
            "sheet": {"turn": entry.get("turn", 0), "marks": entry.get("marks", 0)},  # what the plan's entry says
            "categories": [{"id": i + 1, "name": k} for i, k in enumerate(cats)], "annotations": out}


def holds(img, coco):
    """what a drawn case holds, counted: the labelled objects by class ("window") and by what is drawn in them
    ("window t3", "window 4 lines", "window pale", "window mush", "door-s face"), the unlabelled figures by rule
    ("R24", "R24 door"), "ink" -- the groups of ink that lie on no label (a mark, a piece of furniture, a word),
    "toned" -- the percent of the sheet neither white nor ink (a floor tone), "marks" -- the unlabelled pillars'
    twins (R37), and of the sheet itself "turned", "oblong", "resized" (1 or 0)"""
    names = {c["id"]: c["name"] for c in coco["categories"]}
    n = collections.Counter()
    g = _grey(img)
    covered = np.zeros(g.shape, np.uint8)
    for a in coco["annotations"]:
        k = names[a["category_id"]]
        if not a["labelled"]:
            n[f"{a['rule']} {k}"] += 1
            n[a["rule"]] += 1
            continue
        cv2.fillPoly(covered, [np.round(np.float64(a["segmentation"][0]).reshape(-1, 2)).astype(np.int32)], 1)
        n[k] += 1
        for x in ("pale", "mush", "sunk", "thick"):
            n[f"{k} {x}"] += bool(a.get(x))
        if a.get("type"):
            n[f"{k} t{a['type']}"] += 1
        if a.get("lines"):
            n[f"{k} {a['lines']} lines"] += 1
        if a.get("sub"):
            n[f"{k} {a['sub']}"] += 1
    paper = int(np.percentile(g, 90))
    ink = ((g < paper - 40) & (cv2.dilate(covered, np.ones((7, 7), np.uint8)) == 0)).astype(np.uint8)
    k, _, stats, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    n["ink"] = int((stats[1:, cv2.CC_STAT_AREA] >= 6).sum())
    n["toned"] = int(round(100 * float(((g >= 150) & (g < 250)).mean())))
    n["marks"] = int(coco.get("sheet", {}).get("marks", 0))
    n["turned"] = int(bool(coco.get("sheet", {}).get("turn")))
    n["oblong"] = int(g.shape[0] != g.shape[1])
    n["resized"] = int(max(g.shape) != sp.SIZE)
    return n


def unmet(cls, name, img, coco):
    """what MUST says the case holds ("7 window t2": just so many; "1+ ink": at least; "2- window": at most) and it
    does not: a case that draws nothing of its spec item is no case (2026-12-12: eight such were found by eye). A
    throw (name_nK) holds what its case does"""
    n = holds(img, coco)
    out = []
    table = MUST.get(cls, {})
    for m in table.get(name, table.get(re.sub(r"_n\d+$", "", name), ())):
        num, what = m.split(" ", 1)
        ok = (n[what] >= int(num[:-1]) if num.endswith("+") else n[what] <= int(num[:-1]) if num.endswith("-")
              else n[what] == int(num))
        if not ok:
            out.append(f"{m} (it holds {n[what]})")
    return out


def place_of(walls, rr, poly=POLY):
    """where a figure stands by its rectangle (the drawing's px: the look-alikes' cases are at scale 1): on a real
    wall (the corner of R24); off a wall or off a corner (in the 12 px zone of one wall or of two, on none); in the
    air; outside the outline"""
    c = rr.mean(0)
    if any(sp._inside(w, c) for w in walls):
        return "corner"
    m = np.zeros((sp.SIZE, sp.SIZE), np.uint8)
    cv2.fillPoly(m, [sp.ipoly(rr)], 1)
    near = sum(bool((sp._wall_zone([w]) & (m > 0)).any()) for w in walls if not w.pillar)
    if near:
        return "corner-off" if near > 1 else "wall-off"
    return "air" if cv2.pointPolygonTest(np.float32(poly), (float(c[0]), float(c[1])), False) >= 0 else "outside"


# ... the cases ..........................................................................................

def W(t_out=12.0, t_in=8.0):
    """windows in every wall of the stand, straight and tilted, two thicknesses long at least (R79)"""
    L = max(60.0, 2.5 * t_out)
    l_in = max(60.0, 2.5 * t_in)
    return {TOP: [(120.0, 120.0 + 1.8 * L), (380.0, 380.0 + 2.2 * L)], BOTTOM: [(200.0, 200.0 + L)],
            LEFT: [(120.0, 120.0 + 1.5 * L)], RIGHT: [(300.0, 300.0 + 1.5 * L)],
            ACROSS: [(380.0, 380.0 + l_in)], TILTED: [(90.0, 90.0 + l_in)]}


def windows(t=(12.0, 8.0), gaps=None, **kw):
    g = gaps or W(*t)
    return case({k: [(a, b, "window", 0, 0) for a, b in v] for k, v in g.items()}, t=t, **kw)


T4 = dict(WIN_TYPES_W=onehot(3, 5), WIN4_LINES_W=(1.0, 0.0), P_WIN_RIMS=1.0, P_WIN_TO_FACE=0.0, P_WIN_BOSS=0.0,
          P_WIN_SILL=0.0, P_WIN_SUNK=0.0)
T5 = dict(WIN_TYPES_W=onehot(4, 5), WIN5_LINES_W=(1.0, 0.0), P_WIN5_RIMS=1.0, P_WIN5_BOSS=0.0, P_WIN5_SILL=0.0)
GREY, FRAMED = onehot(1, 3), onehot(2, 3)
SNAKE = dict(SLIDE_SUB_W=onehot(0, 6))  # the sliding door in its gap: no ink of its own off its label
PALE = dict(P_WIN_PALE=1.0, WIN_PALE_SHARES=(1.0,))
THICK = (24.0, 12.0)


def _doors(*specs):
    """doors along the outline and the inner walls, one a spec (kind, side, hinge), the length by its kind"""
    slots = [(TOP, 120.0), (TILTED, 70.0), (BOTTOM, 120.0), (TOP, 400.0), (ACROSS, 80.0), (ACROSS, 380.0),
             (LEFT, 120.0), (RIGHT, 120.0)]  # every slot clear of the joints (Wall.free() keeps a gap off them)
    gaps = {}
    for (w, a), (kind, side, hinge) in zip(slots, specs):
        gaps.setdefault(w, []).append((a, a + (110.0 if kind == "door2" else 60.0), kind, side, hinge))
    return gaps


# no gap of the stand lies over a joint: the across wall meets the top and the bottom at 312, the half wall the left
# and the across at 312, the tilted wall the bottom and the right at 440 (the generator keeps its gaps off the joints)
ALL_GAPS = {TOP: [(80.0, 160.0, "window", 0, 0)], BOTTOM: [(100.0, 160.0, "door", 1, 0)],
            RIGHT: [(150.0, 240.0, "door-s", 0, 0)],
            ACROSS: [(100.0, 200.0, "door2", -1, 0), (400.0, 460.0, "opening", 0, 0)]}  # no opening outside
SL = {RIGHT: [(140.0, 260.0, "door-s", 0, 0)], ACROSS: [(80.0, 200.0, "door-s", 0, 0)],
      BOTTOM: [(90.0, 160.0, "door-s", 0, 0)], TILTED: [(60.0, 180.0, "door-s", 0, 0)]}


def nogap(place, tilted=False, t=(12.0, 8.0), **consts):
    """R24 doors with no opening and, in the same call, the R65 gap objects, the place forced through the
    generator's hook (tilted: the doors at a wall by the tilted wall)"""
    r65 = []

    def force_place(orig):
        return lambda rnd, places: (orig(rnd, places), place)[1] if place in places else orig(rnd, places)

    def force_wall(orig):
        def pick(rnd, opts):
            got = orig(rnd, opts)
            return next((o for o in opts if o[0].p0[0] == 640.0), got) if tilted else got
        return pick

    def mark_r65(orig):
        def call(*a, **k):
            r65.append(len(sp._OFFGAP))  # what comes before it in _OFFGAP is R24
            return orig(*a, **k)
        return call
    c = case(ALL_GAPS, t=t, P_NOGAP_DOOR=1.0, **consts,
             hooks={"_nogap_place": force_place, "_nogap_wall": force_wall, "gap_objects_without_opening": mark_r65})
    c["rule_of"] = lambda j: "R24" if r65 and j < r65[-1] else "R65"
    return c


CLASSES = {
    "windows": {  # spec_simulator_windows: the types, their Details, the looks; tests/golden/windows/coverage.md
        "t1_bar_framed": windows(WIN_TYPES_W=onehot(0, 5), WIN1_MID_W=(1.0, 0.0, 0.0), WALL_STYLE_W=FRAMED,
                                 t=(14.0, 10.0)),
        "t1_knots": windows(WIN_TYPES_W=onehot(0, 5), WIN1_MID_W=(0.0, 1.0, 0.0), t=(14.0, 10.0)),
        "t1_dash_grey": windows(WIN_TYPES_W=onehot(0, 5), WIN1_MID_W=(0.0, 0.0, 1.0), WALL_STYLE_W=GREY,
                                t=(14.0, 10.0)),
        "t2_thin": windows(WIN_TYPES_W=onehot(1, 5), t=(5.0, 5.0), P_WIN_THIN=1.0),  # every window of a thin wall kept
        "t2_in_thick_wall_never": windows(WIN_TYPES_W=onehot(1, 5), t=THICK),
        "t3_three": windows(),
        "t3_four_framed": windows(WIN3_LINES_W=onehot(1, 3), WALL_STYLE_W=FRAMED),
        "t3_five": windows(WIN3_LINES_W=onehot(2, 3), t=(14.0, 10.0)),
        "t3_ends": windows(P_WIN_ENDS=1.0),
        "t3_joints_long": windows(gaps={TOP: [(330.0, 600.0)], BOTTOM: [(30.0, 290.0)], LEFT: [(60.0, 300.0)]},
                                  P_WIN_MULLION=1.0, P_MULLION_BOX=0.0),
        "t3_joint_boxes": windows(gaps={TOP: [(330.0, 600.0)], BOTTOM: [(30.0, 290.0)]}, P_WIN_MULLION=1.0,
                                  P_MULLION_BOX=1.0, MULLION_BOX_FILL=0.0),
        "t3_joint_boxes_filled": windows(gaps={TOP: [(330.0, 600.0)], BOTTOM: [(30.0, 290.0)]}, P_WIN_MULLION=1.0,
                                         P_MULLION_BOX=1.0, MULLION_BOX_FILL=1.0),
        "t3_full_band": windows(t=THICK, **dict(T4, P_WIN_TO_FACE=1.0)),
        "t4_band": windows(t=THICK, **T4),
        "t4_band_framed": windows(t=THICK, **dict(T4, WALL_STYLE_W=FRAMED)),
        "t4_band_grey": windows(t=THICK, **dict(T4, WALL_STYLE_W=GREY)),
        "t4_three_lines": windows(t=THICK, **dict(T4, WIN4_LINES_W=(0.0, 1.0))),
        "t4_no_faces": windows(t=THICK, **dict(T4, P_WIN_RIMS=0.0)),
        "t4_blocks": windows(t=THICK, **dict(T4, P_WIN_RIMS=0.0, P_WIN_BOSS=1.0, WIN_BOSS_HOLLOW=0.0)),
        "t4_blocks_hollow": windows(t=THICK, **dict(T4, P_WIN_RIMS=0.0, P_WIN_BOSS=1.0, WIN_BOSS_HOLLOW=1.0)),
        "t4_equal_gaps_t3": windows(t=THICK, **dict(T4, WIN_INSET_W=(0.33, 0.34), WIN4_OFF=(0.0, 0.2))),  # a third, centred
        "t4_sill_box": windows(t=THICK, **dict(T4, P_WIN_SILL=1.0)),
        "t4_sunk": windows(t=THICK, **dict(T4, P_WIN_SUNK=1.0)),
        "t4_figured": windows(t=THICK, **dict(T4, P_FIG=1.0, FIG_GAPS=1.0)),
        "t4_in_thin_wall_never": windows(t=(5.0, 5.0), P_WIN_THIN=1.0, **T4),
        "t5_two": windows(t=THICK, **T5),
        "t5_thick_inner": windows(t=(24.0, 20.0), **T5),
        "t5_three_blocks": windows(t=THICK, **dict(T5, WIN5_LINES_W=(0.0, 1.0), P_WIN5_BOSS=1.0)),
        "t5_sill": windows(t=THICK, **dict(T5, P_WIN5_SILL=1.0)),
        "t5_no_faces": windows(t=THICK, **dict(T5, P_WIN5_RIMS=0.0)),
        "pale_framed": windows(f=0.8, WALL_STYLE_W=FRAMED, **PALE),
        "pale_grey": windows(f=0.8, WALL_STYLE_W=GREY, **PALE),
        "pale_thin_solid": windows(t=(8.0, 8.0), **PALE),
        "pale_t2": windows(t=(5.0, 5.0), WIN_TYPES_W=onehot(1, 5), P_WIN_THIN=1.0, **PALE),
        # the scales where one-pixel lines still merge (2026-12-12: at 0.85 they merged as lines two pixels wide)
        "mush_grey": windows(t=(18.0, 12.0), f=0.55, WIN3_LINES_W=onehot(2, 3), WALL_STYLE_W=GREY),
        "mush_framed": windows(t=(14.0, 12.0), f=0.75, WIN3_LINES_W=onehot(2, 3), WALL_STYLE_W=FRAMED),
        "mush_solid": windows(t=(14.0, 12.0), f=0.75, WIN3_LINES_W=onehot(1, 3)),
        "dense_thin": windows(t=(9.0, 7.0), f=0.7),
        "thin_at_input_few": windows(f=0.4),  # walls under 6 px at the input: few windows
        "rows_through_piers": windows(gaps={TOP: [(60.0, 120.0), (145.0, 205.0), (230.0, 290.0)],
                                            BOTTOM: [(60.0, 130.0), (155.0, 225.0)]}),
        "flush_to_corner": windows(gaps={TOP: [(6.0, 120.0)], LEFT: [(6.0, 130.0)], BOTTOM: [(318.0, 410.0)]}),
        "balcony": windows(P_WIN_BALCONY=1.0, BALCONY_GAPS=1.0),
        # R47: a balcony at a door out to it, a swing door's sweep kept clear of it
        "balcony_at_doors": case({TOP: [(80.0, 160.0, "door", 1, 0)], BOTTOM: [(100.0, 210.0, "door2", -1, 0)],
                                  RIGHT: [(150.0, 240.0, "door-s", 0, 0)], LEFT: [(120.0, 200.0, "door", -1, 0)]},
                                 P_WIN_BALCONY=1.0, BALCONY_GAPS=1.0),
        # a wall with no room for the widest middle: the line kept on the axis, as wide as fits
        "t1_tight_wall": windows(WIN_TYPES_W=onehot(0, 5), WIN1_MID_W=(0.0, 1.0, 0.0), t=(10.0, 10.0), f=0.8),
        "t1_bar_solid_knots": windows(WIN_TYPES_W=onehot(0, 5), WIN1_MID_W=(1.0, 0.0, 0.0), t=(14.0, 10.0)),  # R01,
        # R15: the bar only in a framed wall, a knotted line in any other
        "t5_in_thin_wall_never": windows(t=(5.0, 5.0), P_WIN_THIN=1.0, **T5),
        "t4_no_room_t3": windows(t=(6.5, 6.5), **T4),  # no room for a band and its paper: the equal lines of type 3
        **throws("t4_joint_boxes_filled", windows(  # R48: the box filled where the band is narrower than the wall
            t=THICK, gaps={TOP: [(330.0, 600.0)], BOTTOM: [(30.0, 290.0)]},
            **dict(T4, P_WIN_MULLION=1.0, P_MULLION_BOX=1.0, MULLION_BOX_FILL=1.0)), 2, base=False),
        "loggia_and_face_line_no_window": case({TOP: [(60.0, 150.0, "window", 0, 0), (200.0, 290.0, "window", 0, 0)],
                                                BOTTOM: [(30.0, 290.0, "empty", 2, 4)],  # a stick of two hair lines
                                                LEFT: [(330.0, 590.0, "empty", 5.0, 6)]},  # a solid stroke (R56: 4 px at least)
                                               P_FACE_LINE=1.0),
    },
    "doors": {
        "single_open": case(_doors(("door", 1, 0), ("door", 1, 1), ("door", -1, 0), ("door", -1, 1))),
        "single_partial": case(_doors(("door", 1, 4500), ("door", 1, 14500), ("door", -1, 6000), ("door", 1, 3001))),
        "double": case(_doors(("door2", 1, 0), ("door2", 1, 4500), ("door2", 1, 24500), ("door2", 1, 34500))),
        "bifold": case(_doors(("door2", 1, 2), ("door2", -1, 2))),
        # R68: the mark at an outer door (it opens in: its outer face free); an outer wall has no empty gap
        **throws("entrance_marks", case({**ALL_GAPS, TOP: [ALL_GAPS[TOP][0], (400.0, 470.0, "door", -1, 0)]},
                                        P_ENTRY=1.0, **SNAKE), 1, 7, 9),  # a step, an arrow, both
        **throws("entrance_mark_at_door", case({**ALL_GAPS, BOTTOM: [(100.0, 160.0, "door", -1, 0)]}, P_ENTRY=1.0, **SNAKE), 1, 3),
        "sills": case(_doors(("door", 1, 0), ("door2", 1, 0), ("door", -1, 1)), P_DOOR_SILL=1.0, DOOR_SILL_GAPS=1.0),
    },
    "sliding": {**{f"sub_{s}": case(SL, SLIDE_SUB_W=onehot(i, len(sp.SLIDE_SUBS)))
                   for i, s in enumerate(sp.SLIDE_SUBS)},
                # a door on the face with no room at either face is the snake in its gap (R61)
                **throws("faces_in_a_dense_plan", plan(P_DENSE=1.0, SLIDE_SUB_W=onehot(4, 6)), 14, 45, 386, base=False),
                # as many as windows, a tenth outside: n7 on both sides, the inner ones at the small rooms; n6 no inner walls
                **throws("as_many_as_windows", plan(on=("balance_sliders",)), 1, 2, 7, 26, base=False),
                # the count against the windows left: the windows of thin walls became wall, the added doors too
                **throws("counted_after_thin_windows", plan(on=("balance_sliders",), f=0.35), 3, base=False)},
    "openings": {
        "opening": case({HALF: [(120.0, 220.0, "opening", 0, 0)], ACROSS: [(380.0, 480.0, "opening", 0, 0)],
                         TILTED: [(80.0, 170.0, "opening", 0, 0)]}),
    },
    "walls": {
        "solid": case(ALL_GAPS), "grey": case(ALL_GAPS, WALL_STYLE_W=GREY),
        "grey_framed": case(ALL_GAPS, WALL_STYLE_W=FRAMED),
        "solid_faint": case(ALL_GAPS, P_FAINT_FILL=1.0),
        "solid_faint_mottle": case(ALL_GAPS, P_FAINT_FILL=1.0, FAINT_KINDS=["mottle"]),  # R44: a grain, a mottle
        "mixed_styles": case(ALL_GAPS, MIX_STYLES=1.0),
        "thick_outer": case(ALL_GAPS, t=THICK),
        "jambs": case(ALL_GAPS, P_JAMBS=1.0, **SNAKE),
        "strips": case(ALL_GAPS, P_WALL_STRIP=1.0, **SNAKE),
        **throws("plants", case(ALL_GAPS, P_WALL_PLANT=1.0, **SNAKE), 1, 2, 3),  # at an end, at a jamb, anywhere along
        **throws("letters", case(ALL_GAPS, P_WALL_LETTERS=1.0, **SNAKE), 3, 6, base=False),
        "figured_gaps": case(ALL_GAPS, t=THICK, P_FIG=1.0, FIG_GAPS=1.0),
        **throws("figured_plan", plan(P_FIG=1.0, FIG_GAPS=1.0), 5, 48, 63),  # R55 in a plan: no niche over a joint or into another wall
        **throws("figured_some", plan(P_FIG=1.0), 1, 20, 30, base=False),  # some gaps of a wall figured, the others plain
    },
    "lookalikes": {
        **throws("r24_r65_air", nogap("air"), 1), "r24_corner": nogap("corner"),
        # R65: the window drawn off the walls is the plan's own -- pale, a knotted line, a band with no faces
        "r65_pale": nogap("air", **PALE),
        "r65_t1_thick": nogap("air", t=(14.0, 10.0), WIN_TYPES_W=onehot(0, 5), WIN1_MID_W=(0.0, 1.0, 0.0)),
        "r65_t4_no_faces": nogap("air", t=THICK, **dict(T4, P_WIN_RIMS=0.0)), "r24_r65_outside": nogap("outside"),
        "r24_wall_off": nogap("wall-off"), "r24_corner_off": nogap("corner-off"),
        "r24_corner_tilted": nogap("corner", True), "r24_wall_off_tilted": nogap("wall-off", True),
        "r24_corner_off_tilted": nogap("corner-off", True),
        **throws("r50_glued_windows", case(ALL_GAPS, P_WIN_GLUED=1.0), 1, 3, 10),  # a band of lines, a single one
        **throws("r51_glued_doors", case(ALL_GAPS, P_DOOR_GLUED=1.0), 1, 2, 3),  # a swing, a bi-fold, a sliding one
        "phantoms_and_furniture": case(ALL_GAPS, on=("furnish",)),
        # a patio outline with its loose line, a title, a scale bar: the plans of the stream that draw them
        **throws("distractors", case(ALL_GAPS, on=("distract",)), 11, 17, base=False),
        # R53: no zone kept at a window
        **throws("distractors_at_windows", case(ALL_GAPS, on=("distract",), P_AT_WIN=1.0), 1, base=False),
    },
    "plan": {  # spec_simulator_plan: the outline, the rooms, the openings, the walls added
        **throws("rooms", plan(P_JPIER=1.0, P_DOOR_T=1.0, P_DOOR_PIER=1.0, P_CLOSETS=1.0), 3, base=False),
        **throws("rooms_flush_rows", plan(P_WIN_FLUSH=1.0, P_WIN_ROW=1.0, P_TIGHT=1.0), 1, base=False),
        **throws("jogs", plan(P_JOG=1.0), 1, 2, 3, 4, 10, base=False),  # R70: a jog made, a jog given up
        "garage_loggias_hall": plan(P_GARAGE=1.0, P_LOGGIA=1.0, P_HALL=1.0),
        **throws("hall_dense", plan(P_HALL=1.0, P_DENSE=1.0), 1, 72),  # a corridor with a door at one end alone
        **throws("dense", plan(P_DENSE=1.0), 25, 32, 96),  # a stub: a wall that stops in its room
        "grand": plan(P_GRAND=1.0),
        **throws("trimmed_empty", plan(GAP_BALANCE=True, P_LOGGIA=1.0, f=0.5), 1),
        "pillar_rows": plan(P_PILLAR_ROW=1.0),  # R16
        "balcony_doors_sidelights": plan(P_WIN_DOOR=1.0, P_SIDELIGHT=1.0),  # R52; sidelights at the outer doors
    },
    "text": {  # spec_simulator_text
        # the ticks, the units and the tiers of a chain are its own dice: more throws
        **throws("dimensions_hershey", case(ALL_GAPS, on=("decorate",), P_TTF=0.0, P_INNER_DIM=1.0),
                 1, 12, 18, 21, 23),  # n23: a leader at the bottom side
        # a room's name pressed to a wall face, the wall cutting it (v38): the plans with clutter
        **throws("names_at_walls", case(ALL_GAPS, on=("decorate",), P_CLUTTER=1.0), 1, 4, base=False),
        "dimensions_ttf": case(ALL_GAPS, on=("decorate",), P_TTF=1.0, P_INNER_DIM=1.0),
        "cyrillic_slanted": case(ALL_GAPS, on=("decorate",), P_TTF=1.0, P_CYR=1.0, P_SLANT=1.0),
        "eastern": case(ALL_GAPS, on=("decorate",), P_TTF=1.0, P_EAST=1.0),
        "door_labels": case(_doors(("door", 1, 0), ("door2", 1, 0), ("door-s", 0, 0), ("door", -1, 1)),
                            on=("label_doors",), P_DOOR_TEXT=1.0, DOOR_TEXT_EACH=1.0),
    },
    "junk": {  # spec_simulator_junk (ADR 0023): glyphs at random over the sheet, never over a labelled object
        "on_the_stand": case(ALL_GAPS, CHAOS=True, P_JUNK=1.0, JUNK_N=(40, 40)),
        **throws("in_a_plan", plan(CHAOS=True, P_JUNK=1.0), 1, 2, 3, base=False),
        "crowded": case(ALL_GAPS, CHAOS=True, P_JUNK=1.0, JUNK_N=(300, 300), JUNK_SIZE=(0.15, 0.2)),  # some find no free place
        **throws("over_a_photo", plan(CHAOS=True, P_JUNK=1.0, P_PHOTO=1.0), 1, 2, 3, 4, base=False),  # a photograph, its zoom, turn, ink
    },
    "floors": {  # spec_simulator_floors
        **throws("toned_rooms", case(ALL_GAPS, P_FLOOR=1.0, P_TILES=0.0, P_CLEAN=0.0), 1),  # threshold lines
        **throws("tiled_wet_rooms", plan(P_FLOOR=1.0, P_TILES=1.0, P_CLEAN=0.0), 2, 3, base=False),  # R92: a door turned into it
    },
    "sheet": {  # spec_simulator_sheet
        **throws("sheet_in_air", case(ALL_GAPS, P_SHEET=1.0, P_CLEAN=0.0), 5),  # the clips holding the sheet
        # a turned sheet would cut the drawing: laid straight
        **throws("sheet_in_air_dims", plan(on=("decorate",), P_SHEET=1.0, P_CLEAN=0.0), 1, 20, 25, 35, base=False),
        "own_scale": case(ALL_GAPS, f=None),  # R28: the scale the generator takes for the sheet, not the stand's
        "oblong": plan(P_SQUARE=0.0),  # R27: a sheet that is not square
        "turned": case(ALL_GAPS, P_TURN=1.0),
        # R94: a plan of the generator drawn twice as big (its jogs and its empty gaps too), shrunk to the sheet
        "big": plan(on=("balance_sliders",), P_BIG=1.0, BIG_K=(2.0, 2.0), P_JOG=1.0),
    },
    "furniture": {
        # R37: as many marks as the plan has pillars -- a plan with some; the shapes, the layouts and the textures of
        # a group are its dice: more throws
        **throws("marks", plan(P_MARKS=1.0, P_PILLAR_ROW=1.0), 3, 4, 6, 8, 9, 11, 13, 14, 16, 17, 20, 21, 23, 24, 28, 29, 31, 33, 39, 42, 43),
        "furnished_1": case(ALL_GAPS, on=("furnish",)),
        "furnished_2": case(ALL_GAPS, on=("furnish",), t=THICK),
        "clutter": case(ALL_GAPS, on=("furnish",), P_CLUTTER=1.0),
        "at_windows": case({k: [(a, b, "window", 0, 0) for a, b in v] for k, v in W().items()}, on=("furnish",),
                           P_AT_WIN=1.0, AT_WIN_OUT=1.0),  # R53: a piece at every outer window, outside too
        # R53: a toilet right against a window, inside
        **throws("at_windows_toilets", case({k: [(a, b, "window", 0, 0) for a, b in v] for k, v in W().items()},
                                            on=("furnish",), P_AT_WIN=1.0, AT_WIN_TOILET=1.0, AT_WIN_TOILET_BIG=1.0),
                 1, base=False),
        "at_windows_with_doors": case(ALL_GAPS, on=("furnish",), P_AT_WIN=1.0),  # R52: a door gap by a window whole
        **throws("at_small_windows_toilets", case(  # R53: a toilet under a small window
            {TOP: [(120.0, 160.0, "window", 0, 0), (400.0, 444.0, "window", 0, 0)],
             LEFT: [(120.0, 162.0, "window", 0, 0)], RIGHT: [(300.0, 340.0, "window", 0, 0)],
             BOTTOM: [(100.0, 140.0, "window", 0, 0)]}, on=("furnish",), P_AT_WIN=1.0, AT_WIN_TOILET=1.0),
            12, base=False),
        # R34: a circle or an oval with a grey fill is never a pillar
        **throws("marks_grey_circles", plan(P_MARKS=1.0, P_PILLAR_ROW=1.0, MARK_GREY_CIRCLE=1.0), 4, 10, 21, 41, base=False),
        **throws("marks_crosshatch", plan(P_MARKS=1.0, P_PILLAR_ROW=1.0, MARK_TEXTURE=1.0, MARK_TEXTURES=(("crosshatch", 1),)), 1),
        # R22: a turned armchair at the end of a wall beside an empty gap
        "armchair_at_empty_gap": case({**ALL_GAPS, ACROSS: [ALL_GAPS[ACROSS][0], (380.0, 470.0, "empty", 0, 0)],
                                       HALF: [(100.0, 190.0, "empty", 0, 0)]}, on=("furnish",), P_NEAR_GAP=1.0),
        "symbols": None,  # every symbol of _symbol(), below
    },
}


# what a case holds, or it is no case of its item (holds(), unmet())
_GAPS = ("1 window", "1 door", "1 door2", "1 door-s", "1 opening")  # ALL_GAPS
MUST = {
    "windows": {
        "t1_bar_framed": ("7 window t1", "7 window thick"), "t1_knots": ("7 window t1", "7 window thick"),
        "t1_tight_wall": ("7 window t1",), "t1_bar_solid_knots": ("7 window t1", "7 window thick"), "t1_dash_grey": ("7 window t1", "0 window thick"),
        "t2_thin": ("7 window t2",), "t2_in_thick_wall_never": ("7 window", "0 window t2"),
        "t3_three": ("7 window 3 lines",), "t3_four_framed": ("7 window 4 lines",), "t3_five": ("7 window 5 lines",),
        "t3_ends": ("7 window t3",), "t3_joints_long": ("3 window t3",), "t3_joint_boxes": ("2 window t3",),
        "t3_joint_boxes_filled": ("2 window t3",), "t3_full_band": ("7 window t3",),
        "t4_band": ("7 window t4",), "t4_band_framed": ("7 window t4",), "t4_band_grey": ("7 window t4",),
        "t4_three_lines": ("5+ window t4",),  # the inner walls, half as thick, take the cluster
        "t4_no_faces": ("7 window t4",), "t4_blocks": ("7 window t4",), "t4_blocks_hollow": ("7 window t4",),
        "t4_equal_gaps_t3": ("7 window t3",), "t4_sill_box": ("5+ window t4",), "t4_sunk": ("7 window sunk",),
        "t4_figured": ("7 window t4",), "t4_in_thin_wall_never": ("7 window", "0 window t4"),
        "t4_joint_boxes_filled": ("2 window t4",), "t4_no_room_t3": ("7 window", "0 window t4"),
        "t5_two": ("5+ window t5",), "t5_thick_inner": ("7 window t5",), "t5_three_blocks": ("5+ window t5",),
        "t5_sill": ("5+ window t5",), "t5_no_faces": ("5+ window t5",),
        "t5_in_thin_wall_never": ("7 window", "0 window t5"),
        "pale_framed": ("7 window pale",), "pale_grey": ("7 window pale",), "pale_thin_solid": ("7 window pale",),
        "pale_t2": ("7 window pale", "7 window t2"),
        "mush_grey": ("1+ window mush",), "mush_framed": ("5+ window mush",),
        "mush_solid": ("7 window", "0 window mush"),  # never in a solid dark wall
        "dense_thin": ("5+ window",), "thin_at_input_few": ("1+ window", "2- window"),
        "rows_through_piers": ("5 window",), "flush_to_corner": ("3 window",),
        "balcony": ("7 window", "1+ ink"), "balcony_at_doors": ("2 door", "1 door2", "1 door-s", "1+ ink"),
        "loggia_and_face_line_no_window": ("2 window", "1+ ink"),
    },
    "doors": {
        "single_open": ("4 door",), "single_partial": ("4 door",), "double": ("4 door2",), "bifold": ("2 door2",),
        "entrance_marks": ("1+ ink",), "entrance_mark_at_door": ("1+ ink",), "sills": ("2 door", "1 door2"),
    },
    "sliding": {
        "sub_snake": ("4 door-s snake",), "sub_step": ("4 door-s step",), "sub_mark": ("4 door-s mark",),
        "sub_mirror": ("4 door-s mirror",), "sub_face": ("4 door-s face",),
        "sub_pocket": ("3+ door-s pocket",),  # the tilted wall has no room for a pocket
        "faces_in_a_dense_plan": ("1+ door-s face", "1+ door-s snake"),
        "as_many_as_windows_n26": ("7 window", "1 door-s"),
        "counted_after_thin_windows_n3": ("9 window", "9 door-s"), "as_many_as_windows_n7": ("9 window", "4 door-s"),
    },
    "openings": {"opening": ("3 opening",)},
    "walls": {
        "solid": _GAPS, "grey": _GAPS, "grey_framed": _GAPS, "solid_faint": _GAPS, "solid_faint_mottle": _GAPS,
        "mixed_styles": _GAPS, "thick_outer": _GAPS, "figured_gaps": _GAPS, "figured_plan": ("1+ window", "1+ door"),
        "figured_some": ("1+ window", "1+ door"),
        "jambs": ("1+ ink",), "strips": ("1+ ink",), "plants": ("1+ ink",), "letters": ("1+ ink",),
    },
    "lookalikes": {
        **{k: ("2 R24", "4 R65") for k in ("r24_r65_air", "r24_corner", "r24_r65_outside", "r24_wall_off",
                                           "r24_corner_off", "r24_corner_tilted", "r24_wall_off_tilted",
                                           "r24_corner_off_tilted")},
        "r65_pale": ("2 R24", "4 R65"), "r65_t1_thick": ("2 R24", "4 R65"), "r65_t4_no_faces": ("2 R24", "4 R65"),
        "r50_glued_windows": ("1+ R50",), "r51_glued_doors": ("1+ R51",), "distractors_at_windows": ("3+ ink",),
        "phantoms_and_furniture": ("5+ ink",), "distractors": ("3+ ink",),
    },
    "plan": {
        **{k: ("1+ window", "1+ door", "1+ opening") for k in (
            "rooms", "rooms_flush_rows", "garage_loggias_hall", "hall_dense", "dense", "grand", "trimmed_empty",
            "pillar_rows", "balcony_doors_sidelights")},
        "jogs": ("1+ window",),
    },
    "text": {
        "dimensions_hershey": ("30+ ink",), "dimensions_ttf": ("30+ ink",), "cyrillic_slanted": ("20+ ink",),
        "eastern": ("30+ ink",), "names_at_walls": ("30+ ink",), "door_labels": ("3+ ink",),
    },
    "junk": {"on_the_stand": ("10+ ink", "1+ window", "1+ door"), "in_a_plan": ("10+ ink",), "crowded": ("10+ ink",), "over_a_photo": ("1+ window",)},
    "floors": {"toned_rooms": ("10+ toned",), "tiled_wet_rooms": ("1+ ink",)},
    "sheet": {"sheet_in_air": _GAPS, "turned": ("1 turned",), "own_scale": ("1 resized",), "oblong": ("1 oblong",),
              "big": ("1+ window", "1+ door")},
    "furniture": {
        "marks": ("1+ marks",), "marks_grey_circles": ("1+ marks",), "marks_crosshatch": ("1+ marks",), "at_small_windows_toilets": ("5+ ink",),
        "furnished_1": ("10+ ink",), "furnished_2": ("10+ ink",), "clutter": ("30+ ink",),
        "at_windows": ("10+ ink",), "at_windows_toilets": ("10+ ink",), "at_windows_with_doors": ("10+ ink",),
        "armchair_at_empty_gap": ("5+ ink",), "symbols": ("40+ ink",),
    },
}


def symbols(name):
    """every furniture symbol as the generator draws it (_symbol()) at its size, two of each kind by two dice"""
    img = np.full((sp.SIZE, sp.SIZE), 255, np.uint8)
    keep, sp.PX = sp.PX, 1.0
    x = y = 8
    row = 0
    try:
        for kind in sp.FURN:
            w, h = sp._FURN_SIZE.get(kind, (30, 30))
            for j in range(2):
                P = sp._symbol(kind, w, h, 30, random.Random(f"golden:{name}:{kind}:{j}"))
                ph, pw = P.shape
                if x + pw > sp.SIZE - 8:
                    x, y, row = 8, y + row + 12, 0
                img[y:y + ph, x:x + pw] = np.minimum(img[y:y + ph, x:x + pw], P)
                x, row = x + pw + 12, max(row, ph)
    finally:
        sp.PX = keep
    return img, {"case": name, "images": [{"id": 1, "file_name": f"{name}.png", "width": sp.SIZE,
                                           "height": sp.SIZE}], "categories": [], "annotations": []}


def draw_case(cls, name):
    c = CLASSES[cls][name]
    return symbols(name) if c is None else run(f"{cls}:{name}", c)


# ... comparison, review, approval ........................................................................

def masks(coco, shape):
    """every annotation of a coco dict as a mask, for the pixel-wise comparison"""
    out = []
    for a in coco["annotations"]:
        m = np.zeros(shape[:2], np.uint8)
        cv2.fillPoly(m, [np.round(np.float64(a["segmentation"][0]).reshape(-1, 2)).astype(np.int32)], 1)
        out.append((a["category_id"], a["labelled"], m))
    return out


def same(img, coco, ref_img, ref_coco):
    """-> None when the image and every mask are equal pixel for pixel, else what differs"""
    if img.shape != ref_img.shape:
        return f"image: {img.shape} against {ref_img.shape}"
    if (img != ref_img).any():
        return f"image: {int((img != ref_img).sum())} pixels differ"
    a, b = masks(coco, img.shape), masks(ref_coco, img.shape)
    if len(a) != len(b):
        return f"labels: {len(a)} against {len(b)}"
    for i, ((c1, l1, m1), (c2, l2, m2)) in enumerate(zip(a, b)):
        if c1 != c2 or l1 != l2 or (m1 != m2).any():
            return f"label {i + 1}: class / labelled / {int((m1 != m2).sum())} pixels"
    return None


def _grey(img):
    return img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def _sheet(items):
    """a review sheet of a class: every case's sheet, the labelled objects outlined in green, the unlabelled figures
    boxed in red, four cases a row"""
    tiles = []
    for case_, img, coco in items:
        v = cv2.cvtColor(_grey(img), cv2.COLOR_GRAY2BGR)
        for a in coco["annotations"]:
            q = np.round(np.float64(a["segmentation"][0]).reshape(-1, 2)).astype(np.int32)
            if a["labelled"] and a["category_id"] != 1:
                cv2.polylines(v, [q], True, (0, 160, 0), 1)
            elif not a["labelled"]:
                x, y, w, h = cv2.boundingRect(q)
                cv2.rectangle(v, (x - 6, y - 6), (x + w + 6, y + h + 6), (0, 0, 220), 1)
        ys, xs = np.where(_grey(img) < 250)  # everything drawn, a figure outside the outline too, as a square
        if len(xs):
            c, r = ((xs.min() + xs.max()) // 2, (ys.min() + ys.max()) // 2), max(np.ptp(xs), np.ptp(ys)) // 2 + 20
            v = np.pad(v, ((r, r), (r, r), (0, 0)), constant_values=255)[c[1]:c[1] + 2 * r, c[0]:c[0] + 2 * r]
        v = cv2.resize(v, (560, 560), interpolation=cv2.INTER_AREA)
        v = np.pad(v, ((30, 0), (0, 0), (0, 0)), constant_values=255)
        cv2.putText(v, case_, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 0, 0), 2)
        tiles.append(np.pad(v, ((0, 10), (0, 10), (0, 0)), constant_values=255))
    blank = np.full_like(tiles[0], 255)
    rows = [np.hstack(tiles[i:i + 4] + [blank] * (4 - len(tiles[i:i + 4]))) for i in range(0, len(tiles), 4)]
    return np.vstack(rows)


NEGATIVE = ("lookalikes", "furniture")  # their crops show the unlabelled figures alone, not the stand's labels


def _figures(items, labelled=True):
    """every object of the cases but the walls, cut out of the sheet with its wall round it and enlarged pixel for
    pixel, captioned: the case, then the labelled object's class (and a window's type, pale, mush) in green, or the
    unlabelled figure's rule, class and place in red -> None when there is none"""
    tiles = []
    for case_, img, coco in items:
        g = _grey(img)
        names = {c["id"]: c["name"] for c in coco["categories"]}
        for a in coco["annotations"]:
            if a["labelled"] and (names[a["category_id"]] == "wall" or not labelled):
                continue
            q = np.float64(a["segmentation"][0]).reshape(-1, 2)
            (cx, cy), r = q.mean(0), int(np.ptp(q, 0).max() / 2 + 12)
            x0, y0 = max(0, int(cx) - r), max(0, int(cy) - r)
            c = cv2.cvtColor(g[y0:int(cy) + r, x0:int(cx) + r], cv2.COLOR_GRAY2BGR)
            c = cv2.resize(c, (240, 240), interpolation=cv2.INTER_NEAREST)
            c = np.pad(c, ((44, 0), (0, 0), (0, 0)), constant_values=255)
            cv2.putText(c, case_, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 0, 0), 1)
            if a["labelled"]:
                what = names[a["category_id"]] + "".join(
                    f" t{a['type']}" if k == "type" else f" {k}" for k in ("type", "pale", "mush", "sunk", "thick")
                    if a.get(k))
            else:
                what = f"{a.get('rule', '')} {names[a['category_id']]} {a.get('place', '')}"
            cv2.putText(c, what, (4, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                        (0, 140, 0) if a["labelled"] else (0, 0, 200), 1)
            tiles.append(np.pad(c, ((0, 8), (0, 8), (0, 0)), constant_values=255))
    if not tiles:
        return None
    rows = [np.hstack(tiles[i:i + 6] + [np.full_like(tiles[0], 255)] * (6 - len(tiles[i:i + 6])))
            for i in range(0, len(tiles), 6)]
    return np.vstack(rows)


def _dir(cls, *rest):
    return os.path.join(GOLDEN, cls, *rest)


def render(classes):
    for cls in classes:
        cand = _dir(cls, "candidates")
        os.makedirs(cand, exist_ok=True)
        for fn in os.listdir(cand):  # the sheets and the candidates of before
            os.remove(os.path.join(cand, fn))
        items = []
        for name in CLASSES[cls]:
            img, coco = draw_case(cls, name)
            cv2.imwrite(os.path.join(cand, f"{name}.png"), img)
            with open(os.path.join(cand, f"{name}.json"), "w", encoding="utf-8") as f:
                json.dump(coco, f)
            items.append((name, img, coco))
            for m in unmet(cls, name, img, coco):
                print(f"{cls}/{name}: DOES NOT HOLD {m}")
        cv2.imwrite(os.path.join(cand, "review.png"), _sheet(items))
        fig = _figures(items, cls not in NEGATIVE)
        if fig is not None:
            cv2.imwrite(os.path.join(cand, "figures.png"), fig)
        print(f"{cls}: {len(items)} cases, review in {os.path.relpath(cand, ROOT)}")


def approvals(cls):
    path = _dir(cls, "approvals.json")
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


MACHINE = os.path.join(ROOT, "tests", "golden", "machine.json")


def machine():
    """what the pictures of the stand depend on besides the generator: the libraries that draw and the fonts found"""
    try:
        import PIL
        pil = PIL.__version__
    except ImportError:
        pil = None
    fonts = [os.path.basename(f) for f in sp.font_files() + sp.east_font_files()] + \
        [os.path.basename(p) for p, _ in sp.junk_files()]
    return {"opencv": cv2.__version__, "numpy": np.__version__, "pillow": pil,
            "fonts": hashlib.sha1("\n".join(sorted(set(fonts))).encode()).hexdigest()}


def foreign():
    """-> None on the machine the stand was approved on, else why its pictures cannot be drawn again here (a CI
    runner: other libraries, no Pillow, other fonts)"""
    if not os.path.isfile(MACHINE):
        return "no tests/golden/machine.json: the stand was never approved"
    with open(MACHINE, encoding="utf-8") as f:
        there = json.load(f)
    here = machine()
    diff = [k for k in here if here[k] != there.get(k)]
    return f"approved on another machine ({', '.join(diff)} differ)" if diff else None


def approve(cls, names, note):
    with open(MACHINE, "w", encoding="utf-8") as f:  # the pictures are of this machine
        json.dump(machine(), f, indent=1)
    ap = approvals(cls)
    for name in names:
        if name not in CLASSES[cls]:
            raise SystemExit(f"{cls}: no case {name}")
        if not os.path.isfile(_dir(cls, "candidates", f"{name}.png")):
            raise SystemExit(f"{cls}/{name}: no candidate, run render first")
        miss = unmet(cls, name, *draw_case(cls, name))
        if miss:
            raise SystemExit(f"{cls}/{name}: does not hold {'; '.join(miss)} -- no case of its item, not approved")
        for ext in (".png", ".json"):
            os.replace(_dir(cls, "candidates", name + ext), _dir(cls, name + ext))
        with open(_dir(cls, name + ".png"), "rb") as f:
            digest = hashlib.sha1(f.read()).hexdigest()
        ap[name] = {"approved": True, "by": "the author", "date": datetime.date.today().isoformat(), "note": note,
                    "sha1": digest}
        print("approved:", cls, name)
    with open(_dir(cls, "approvals.json"), "w", encoding="utf-8") as f:
        json.dump(ap, f, indent=1)


def check_case(cls, name):
    """-> None when the case is approved and drawn again pixel for pixel, else what is wrong (a difference picture
    left in the class's candidates/)"""
    if not approvals(cls).get(name, {}).get("approved"):
        return "not approved"
    ref_img = cv2.imread(_dir(cls, f"{name}.png"), cv2.IMREAD_UNCHANGED)
    with open(_dir(cls, f"{name}.json"), encoding="utf-8") as f:
        ref = json.load(f)
    img, coco = draw_case(cls, name)
    d = same(img, coco, ref_img, ref)
    if d:
        os.makedirs(_dir(cls, "candidates"), exist_ok=True)
        diff = np.where(img != ref_img, 0, 255).astype(np.uint8) if img.shape == ref_img.shape else img
        cv2.imwrite(_dir(cls, "candidates", f"{name}_diff.png"), diff)
        return d
    miss = unmet(cls, name, img, coco)
    return f"does not hold {'; '.join(miss)}" if miss else None


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    args = sys.argv[2:]
    if cmd == "render":
        render(args or list(CLASSES))
    elif cmd == "approve":
        note = ""
        if "--note" in args:
            j = args.index("--note")
            note, args = args[j + 1], args[:j] + args[j + 2:]
        approve(args[0], args[1:], note)
    else:
        bad = [(c, k, w) for c in (args or CLASSES) for k in CLASSES[c] for w in [check_case(c, k)] if w]
        for c, k, why in bad:
            print(f"{c}/{k}: {why}")
        print("golden: ok" if not bad else f"golden: {len(bad)} cases fail")
        sys.exit(1 if bad else 0)
