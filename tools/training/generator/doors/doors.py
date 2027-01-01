"""
=== panedrone: part of the synthetic plan generator (tools/training/generator/common/synth_plans.py) -- the doors: swing, double and folding doors, sliding doors, openings, entrance marks; the class of a cut.

Not a module of its own: tools/training/generator/common/synth_plans.py runs every part of tools/training/generator/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

OPEN_DRAWN = True  # back on 2026-12-17 (v101.23, the author: the cause was not in them); was off: the author, 2026-12-16 (v101.18, with the sliding doors): the openings are placed as before, their
# gaps cut, but nothing is drawn in them and nothing labelled (an opening read as the window of type 1); True draws them
SLIDE_DRAWN = True  # back on 2026-12-17 (v101.23, as OPEN_DRAWN); was off: the author, 2026-12-16 (v101.18, by elimination): the sliding doors are placed as before, their gaps
# cut, but nothing is drawn in them and nothing labelled -- no leaves, no frames; True draws them again
import slide_brushes as SB  # docs/adr/0043: the brushes of the sliding doors, reckoned at design time (tools/training/generator/doors/slide_brushes.py)

SLIDE_OVER = (0.06, 0.15)  # R61: each leaf overlaps the next by this share of a leaf
SLIDE_LEAVES = True  # docs/adr/0074 (the author, 2026-12-26: "we draw two lines for the leaves and each leaf by one
# pattern, drawing the zipper"): a leaf drawn by the rows of pixels across a leaf of a real sliding door, stretched along
# it -- tools/training/generator/doors/slide_leaves.json: the leaves of the real train and val sliders on two tracks,
# one list a drawing, each leaf its rows across at the network's input; the tracks, the overlap and the count of leaves
# the brush's own (snake, sunk, wide, slid; the halves by the formulas)
P_SLIDE_LEAVES = 0.5  # ... of the plans, this share draw their sliders' leaves so, the rest by the formulas (the author,
# 2026-12-26: "half and half", as the windows, ADR 0069)
_SLIDE_REAL = []  # the plan's real drawing of leaves, an index into slide_leaves(), or empty: the formulas (by render())
_LEAVES = []


def hollow_rows(rows):
    """a real leaf's rows are a hollow leaf's: two dark lines with a lighter middle, 40 levels at least"""
    return any(rows[k] - max(min(rows[:k]), min(rows[k + 1:])) >= 40 for k in range(1, len(rows) - 1))


def slide_leaves():
    """-> the leaves of slide_leaves.json, one list a drawing, each leaf its rows across (read once)"""
    if not _LEAVES:
        import json as _json
        with open(os.path.join(os.path.dirname(os.path.abspath(SB.__file__)), "slide_leaves.json"),
                  encoding="utf-8") as fh:
            _LEAVES.extend(_json.load(fh))
    return _LEAVES


SLIDE_PALE_MAX = 175  # the halves' leaves in a pale plan no paler than this (the author, 2026-12-18: 215 "very pale", 175 yes)
SLIDE_TIPS = 0.5  # the halves: share drawn grey with their ends in the ink (the rest all in the ink, the ends thicker, SB.PAPER kept) (the author's example, 2026-12-18)
SLIDE_TIP_LEN = (3.0, 5.0)  # ... each end this long, px at the network's input
SLIDE_TIP_GREY = (175, 205)  # ... the leaves' grey
SLIDE_JAMB_BOX = 0.5  # R61: white squares at the jambs of a sliding door (any texture, no wardrobe)


SLIDE_JAMB_SIZE = (0.6, 1.0)  # R61: the side of a jamb square, share of the thickness
SLIDE_JAMB_ROOM = 0.6  # ... drawn only where the leaves between them keep this share of the gap








OPEN_LEN = (0.035, 0.4)  # spec_simulator_openings: an opening this share of the sheet long (R100's law)
import open_brushes as OB  # docs/adr/0043: the brushes of the openings, reckoned at design time (tools/training/generator/doors/open_brushes.py)


WALL_OFF = (0.25, 1.0, 2.0)  # spec_simulator_openings: the wall beside a gap measured a thickness long, this many thicknesses off either jamb


P_DOOR_SILL = 0.5  # docs/adr/0006 R46: plans with sills in door gaps, a double line at the faces (draw_sill) -- the
# author, 2026-12-22: back as a double line alone (~~drawn as the plan's windows~~; off for v168); one coin a drawing,
# its style: every swing door of the plan, single and double, with a sill or none (~~DOOR_SILL_GAPS 0.6 of the gaps~~,
# the author, 2026-12-22)


DOORS_V101 = True  # the author, 2026-12-24: the swing doors as v101.35 drew them (48dad69; v193 e200 against v101.35 on
# the real test: door2 0.24 against 0.49) -- the leaf at 90 on 0.65 of the single doors and 0.5 of the double ones, the
# others 20-70 degrees (door_v101()); a double door's leaves always meet (no P_DOOR2_APART); the sill in P_DOOR_SILL_V101
# of the plans, at every swing door of such a plan, drawn as a window of type 2 (the faces alone, SILL_LOOK). The widths,
# where the doors go, the sliders and the openings as they are ("the sizes cannot touch the quality at all")
P_DOOR_SILL_V101 = 0.33  # a third of the plans: the author, 2026-12-24: "a third of the plans, for symmetry"


def door_v101(rnd, double, hinge):
    """v101.35's leaf (48dad69 order.door_look): a part open on 0.5 of the double doors and 0.35 of the single ones,
    20-70 degrees, its arc mode; the rest at 90 -> the hinge field"""
    if hinge != 2 and rnd.random() < (0.5 if double else 0.35):
        mode = 1 if rnd.random() < 0.3 else 0
        if double and mode == 0 and rnd.random() < P_DOOR2_SWEEP:
            mode = rnd.choice([2, 3])
        hinge += 100 * rnd.randint(20, 70) + 100000 * mode
    return hinge


DOOR_BRUSHES = True  # the author, 2026-12-24: the swing doors by brushes, one of them at random alike (door_brush());
# over door_v101()'s leaf, the rest of DOORS_V101 (the sill) as it is
DOOR_OPEN = (30, 110)  # degrees from closed: the leaf of every swing door, single and double, in a gap or beside a
# wall, thrown even between these, its own dice a door (the author, 2026-12-30; fixed at 45 and 90 since 2026-12-24)
DOOR_OPEN_STICK = (30, 60)  # a leaf whose swing is a straight line: never wider than 60 (the author, 2026-12-30)
DOOR1_BRUSHES = ("arc", "arc", "stick")  # the arc from the leaf's tip back to the closed place, or a straight stick
# there; the stick on a third of the single doors, as when they were the brushes sector45, arc90 and stick45
DOOR2_BRUSHES = ("arc", "arc", "stick", "fold")  # the single ones' on both leaves (one angle a door) and the folding
# zigzag; the leaves apart by P_DOOR2_APART in the swing ones
P_DOOR_HOLLOW = 0.5  # the plans whose every leaf is hollow, an outline DOOR_HOLLOW_W px at the network's input wide
DOOR_HOLLOW_W = 4.0  # (the author, 2026-12-24: "a leaf as a line or hollow", one style a plan, the double doors as the single)
_DOOR_HOLLOW = []  # the plan's style, set by render() (empty: a line)
# The brush of the swing's lines as in nature (the author, 2026-12-26, docs/adr/0078): the arc (or the stick) solid or
# dashed, one brush a plan. The leaf stays solid. No dashed sill (the author, 2026-12-30): a plan whose swings are
# dashed has no sill
P_ARC_DASH = 0.25  # the plans whose swings are dashed (the author, 2026-12-31, docs/adr/0113: back as in v209-v226; none in
# v227 and v228)
ARC_DASH = (3.0, 3.0)  # a dash and a gap, px at the network's input
_ARC_DASH = []  # the plan's brush, set by render() (empty: solid)
# The sill (R46): in P_DOOR_SILL_V101 of the plans, at every swing door; one line at the face the door swings to,
# closing the swing's sector, or two lines, one at each face -- one kind a plan, half each; none with a dashed swing
P_SILL_TWO = 0.5
_SILL_TWO = []  # the plan's sill, set by render() (empty: one line)


def door_stroke(img, pts, ink, lw):
    """a line of the swing (the arc, the stick; the sill, solid alone) through pts by the plan's brush: solid, or dashed as
    ARC_DASH along its length"""
    pts = [np.float64(p) for p in pts]
    if not _ARC_DASH:
        cv2.polylines(img, [ipoly(pts)], False, ink, lw, cv2.LINE_AA)
        return
    g = max(_TSCALE or 1.0, 1e-6)
    dash, gap = ARC_DASH[0] / g, ARC_DASH[1] / g
    on, left = True, dash  # walking along the line: the part of the current dash or gap still to go
    for p, q in zip(pts[:-1], pts[1:]):
        seg = float(np.hypot(*(q - p)))
        s = 0.0
        while s < seg - 1e-9:
            e = min(seg, s + left)
            if on:
                cv2.line(img, ipoly([p + (q - p) * s / seg])[0], ipoly([p + (q - p) * e / seg])[0], ink, lw,
                         cv2.LINE_AA)
            left -= e - s
            s = e
            if left <= 1e-9:
                on = not on
                left = dash if on else gap


def door_open(rnd, mode=2):
    """the hinge field's part for a leaf open at random in DOOR_OPEN (the stick: DOOR_OPEN_STICK) and the line of its swing (door_code(): 2 the arc,
    3 the stick)"""
    return 100 * rnd.randint(*(DOOR_OPEN_STICK if mode == 3 else DOOR_OPEN)) + 100000 * mode


def door_brush(rnd, double, fold=True):
    """the hinge field of a swing door by its brush (the author, 2026-12-24): a single door one of DOOR1_BRUSHES, a
    double one one of DOOR2_BRUSHES, the leaf at random in DOOR_OPEN; the hinge side at random; a double door's leaves
    apart by P_DOOR2_APART; fold False: the folding one left out (the doors with no opening, R24, never folding)"""
    name = rnd.choice([b for b in DOOR2_BRUSHES if fold or b != "fold"] if double else DOOR1_BRUSHES)
    if name == "fold":
        hinge = 2
    else:
        hinge = (0 if double else rnd.choice([0, 1])) + door_open(rnd, 3 if name == "stick" else 2)
    if double and name != "fold" and rnd.random() < P_DOOR2_APART:  # the folding one's leaves always meet (the
        # author, 2026-12-25: a swing double door apart is labelled two single doors, door_labels(); a folding one has
        # no single door to be)
        hinge += 1000000 * rnd.randint(*DOOR2_APART)
    return hinge


def hollow_leaf(img, p, q, inside, ink, lw):
    """a hollow leaf from p to q: an outline DOOR_HOLLOW_W px at the network's input wide, its one long side the leaf's
    line, the rest toward `inside` (a point of the door's label: the leaf stays on the label's edge), white within"""
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = q - p
    L = float(np.hypot(*d))
    if L < 1.0:
        return
    n = np.array([-d[1], d[0]]) / L * DOOR_HOLLOW_W / max(_TSCALE or 1.0, 1e-6)
    m = (p + q) / 2
    if np.dot(np.asarray(inside, float) - m, n) < 0:
        n = -n
    u = d / L  # the hinge end left open and the fill a px off it: the hinge sits on the wall's face, the wall closes
    # the outline there, and no white comes into the wall (a door glued to a whole wall, R51)
    cv2.fillPoly(img, [ipoly([tuple(p + u), tuple(q), tuple(q + n), tuple(p + u + n)])], 255, cv2.LINE_8)
    cv2.polylines(img, [ipoly([tuple(p + u), tuple(q), tuple(q + n), tuple(p + u + n)])], False, ink, lw, cv2.LINE_AA)


P_DOOR_TEXT = 0.6  # share of plans with room labels lying over door swings (each door then 0.35)


P_ENTRY = 0.5  # docs/adr/0006 R68: plans with the mark of an entrance (a step, an arrow in) at an outer gap ...


ENTRY_TWO = 0.3  # ... two marks in this share of them, else one ...


ENTRY_STEP_ALONG = (1.0, 1.6)  # ... the step this many gap lengths along the face ...


ENTRY_STEP_DEPTH = (0.3, 0.8)  # ... this many gap lengths deep (a wall thickness at least) ...


ENTRY_AT_DOOR = 0.4  # ... this share of the marks at an outer swing door (labelled as ever), the rest at an empty gap



P_DOOR2_SWEEP = 0.5  # share of partially open double doors drawn with the whole sweep back to the gap centre
P_DOOR2_APART = 0.3  # 2026-12-19 (the author's crops): share of the double doors whose leaves do not meet, swing and
# folding alike, whatever their opening (~~0.25 of the swing ones~~) ...
P_DOOR_90 = 0.5  # a swing door's leaf at the right angle on this share of the doors, a coin a door (the author,
# 2026-12-22: v173 lost the double doors, 0.39 -> 0.20 on the real test, when 90 fell to one door in a hundred) ...
DOOR_ANG = DOOR_OPEN  # ... the others' leaf, degrees from closed, even between (with DOOR_BRUSHES off)
DOOR2_APART = (10, 50)  # ... the paper between the leaves, per cent of the gap (~~10-30, 10-45~~)


DOOR_TEXT_EACH = 0.5  # the doors' spec: of the plans with text over doors (P_DOOR_TEXT) each door in this share ...
DOOR_TEXT_BLOCK = 0.5  # ... the label a block of the name, the area and the dimensions in this share, else one line
DOOR_ROOMS = ["Half Bathroom", "Bathroom", "Laundry / Utilities", "Laundry", "Closet", "Pantry", "Powder Room",
              "Mud Room", "Walk-in Closet", "Storage", "Utility", "Toilet", "Shower", "Bath", "Linen", "Hall"]


# thickness 0.035 of the side and 0.55% thick AND long walls, synthetic v20: p99 0.020 and none -- such walls got cut
ROBE_TEXT = ["ROBE", "LINEN", "W.I.R.", "CUPBOARD", "CL", "WARDROBE", "PANTRY", "BIR", "ROBE/LINEN", "LIN"]


def cut_class(kind, hinge):
    """the kind of a cut as the thing it is drawn as (annotate(objects=True)); no label's class since docs/adr/0101:
    the labels of a pair are door_labels()'s two "door". Up to v31 a bi-fold door2 (hinge field 2) was "door-f";
    from docs/adr/0001 (2026-12-03) to v221 a door2 like the others"""
    return kind


DOOR_TEXT = ["MUD RM.", "PWD. 2", "PWD.", "STOR.", "BATH", "W.I.C.", "LAUNDRY", "HALL", "FOYER", "CL.", "LINEN",
             "ENS.", "MSTR. BED", "BED 2", "DEN", "GAR.", "PANTRY", "KIT.", "DIN.", "LIV. RM.", "OFFICE", "UTIL."]


def entry_marks(img, walls, gap_mask, poly, rnd):
    """R68: the mark of an entrance on the outer face of a gap of an outer wall -- the step (a rectangle along the gap,
    open to the wall when it stands on the face), the arrow pointing in, or both; at an empty gap from a door's width
    to a double door's, or (ENTRY_AT_DOOR) at an outer swing door. Unlabelled, on free paper only -> how many drawn"""
    forbid = (gap_mask > 0).astype(np.uint8)
    for wl in walls:
        cv2.fillPoly(forbid, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
    for kind, pp, _ in annotate(walls, objects=True):
        if kind != "wall":
            cv2.fillPoly(forbid, [ipoly(pp)], 1, cv2.LINE_8)
    if _PASS is not None:
        forbid[_PASS] = 1  # R54: no arrow through a passage
    forbid = cv2.dilate(forbid, np.ones((3, 3), np.uint8))
    pg = np.array(poly, np.float32)
    S = SIZE * _DK
    empty, doors = [], []
    for wl in walls:
        if not wl.outer or wl.pillar:
            continue
        for a, b, kind, side, hinge in wl.cuts:
            if kind == "empty" and hinge == 0 and 0.025 * S <= b - a <= 0.15 * S:
                empty.append((wl, a, b, kind))
            elif kind in ("door", "door2"):
                doors.append((wl, a, b, kind))
    rnd.shuffle(empty)
    rnd.shuffle(doors)
    ink = _WLOOK["ink"] if rnd.random() < 0.5 else rnd.randint(max(60, _WLOOK["ink"] + 40), 170)
    drawn = 0
    for _ in range(2 if rnd.random() < ENTRY_TWO else 1):
        pool = doors if rnd.random() < ENTRY_AT_DOOR else empty
        while pool:
            wl, a, b, kind = pool.pop()
            h, L, mid = wl.t / 2, b - a, (a + b) / 2
            out = [s for s in (-1, 1) if cv2.pointPolygonTest(
                pg, tuple(float(v) for v in at(wl.p0, wl.p1, mid, s * (h + 3))), False) < 0]
            if len(out) != 1:
                continue
            sgn = out[0]
            what = rnd.choice(("step", "arrow", "both"))
            sl = L * rnd.uniform(*ENTRY_STEP_ALONG)
            s0 = mid - sl / 2 + rnd.uniform(-0.1, 0.1) * L
            depth = max(wl.t, L * rnd.uniform(*ENTRY_STEP_DEPTH))
            off = rnd.choice((0.0, 0.0, rnd.uniform(2, 4) * _GAP_HAIR))  # 0: the step's side is the face itself
            am = mid + rnd.uniform(-0.15, 0.15) * L  # the arrow
            if what == "both":
                tail = off + depth * rnd.uniform(0.7, 0.95)
            else:
                tail = max(2 * wl.t, 8.0, L * rnd.uniform(0.4, 0.9))
            tip = h if kind != "empty" or GAP_BARE or rnd.random() < 0.5 else h * rnd.uniform(0.2, 1.0)  # at the face or in the gap
            head = max(3.0 * _GAP_HAIR + 2, 0.3 * (tail + h - tip))
            hw = head * np.tan(np.radians(rnd.uniform(20, 35)))
            lo = min(s0, am - hw) if what != "arrow" else am - hw
            hi = max(s0 + sl, am + hw) if what != "arrow" else am + hw
            reach = max(off + depth if what != "arrow" else 0.0, tail)
            if _glued_place(img, forbid, wl, lo - 2, hi - lo + 4, sgn, reach + 2, start=5.0) is None:
                continue

            def P(s, q):  # wall coordinates, q off the axis on the outer side
                return ipoly([at(wl.p0, wl.p1, s, sgn * q)])[0]

            if what != "arrow":
                q0, q1 = h + off, h + off + depth
                pts = [P(s0, q0), P(s0, q1), P(s0 + sl, q1), P(s0 + sl, q0)]
                cv2.polylines(img, [np.array(pts)], off > 0, ink, _GAP_HAIR, cv2.LINE_AA)
            if what != "step":
                style = rnd.choice(("open", "filled", "head"))
                t0, base = P(am, tip), tip + head
                hl, hr = P(am - hw, base), P(am + hw, base)
                if style != "head":
                    cv2.line(img, P(am, h + tail), t0 if style == "open" else P(am, base), ink, _GAP_HAIR, cv2.LINE_AA)
                if style == "open" or (style == "head" and rnd.random() < 0.5):
                    cv2.polylines(img, [np.array([hl, t0, hr])], False, ink, _GAP_HAIR, cv2.LINE_AA)
                else:
                    cv2.fillPoly(img, [np.array([hl, t0, hr])], ink, cv2.LINE_AA)
            m = np.zeros_like(forbid)
            cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=lo - 2, b=hi + 2, n0=min(sgn * h, sgn * (h + reach)),
                                            n1=max(sgn * h, sgn * (h + reach))))], 1, cv2.LINE_8)
            forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
            drawn += 1
            break
    return drawn


_SLIDE_PICK = {}  # the plan's sliding doors: one slider brush a wall brush and place ("One look a wall brush", ADR 0043)


def wall_brush(wl):
    """ADR 0043: the wall brush of wl -- (class, style, tone, T): its class of thickness at the network's input (thin,
    middle, thick: tools/training/generator/doors/slide_brushes.WALLS; thicker than the table still thick), its style and the tone its leaves
    are reckoned against (a solid wall's ink, a grey one's grey); None under the thinnest"""
    T = wl.t * _TSCALE
    cls = next((c for c, (lo, hi) in SB.WALLS.items() if lo <= T < hi), "thick" if T >= SB.WALLS["thick"][0] else None)
    tones = getattr(wl, "tones", None) or ("solid", 0, None)
    style = tones[0] if tones[0] in SB.STYLES else "solid"
    tone = tones[1] if style == "solid" or tones[2] is None else tones[2]
    return None if cls is None else (cls, style, tone, T)


def slide_wall(wl):
    """the wall brush of wl for a slider: wall_brush(), a wall from SB.THIN_MIN up to the thin class a thin one"""
    wb = wall_brush(wl)
    if wb is None and wl.t * _TSCALE >= SB.THIN_MIN:
        tones = getattr(wl, "tones", None) or ("solid", 0, None)
        style = tones[0] if tones[0] in SB.STYLES else "solid"
        wb = ("thin", style, tones[1] if style == "solid" or tones[2] is None else tones[2], wl.t * _TSCALE)
    return wb


def slide_ways(wl, brush):
    """the ways the slider brush fits wl as it is: [(leaf px, tracks, texture)] (tools/training/generator/doors/slide_brushes.fits)"""
    wb = slide_wall(wl)
    return SB.fits(brush, wb[3], wb[1], wb[2]) if wb else []


def slide_brush(wl, rnd, inner=None):
    """ADR 0043, "One look a wall brush": the slider brush of wl's wall brush and place (outer or inner), thrown once
    a plan among the brushes of its row (spec_simulator_sliding_doors, "The brushes in numbers") that fit wl -> the
    brush's name, or None: no sliding door in this wall"""
    wb = slide_wall(wl)
    if wb is None:
        return None
    place = ("inner" if not wl.outer else "outer") if inner is None else ("inner" if inner else "outer")
    key = (wb[0], wb[1], place)
    if key not in _SLIDE_PICK:  # among those that fit the wall asking (2026-12-18: a brush that never holds
        # there, thrown among the whole row, left a plan without inner sliders)
        row = [n for n, b in SB.BRUSHES.items() if wb[0] in b["walls"] and b["place"] in ("any", place)
               and slide_ways(wl, n)]
        if not row:
            return None
        _SLIDE_PICK[key] = rnd.choice(row)
    name = _SLIDE_PICK[key]
    return name if name and slide_ways(wl, name) else None


def slide_ok(wl, a, b, rnd):
    """step 5: a sliding door may fill the gap [a, b] of wl -- its wall brush has a slider brush for its place that
    fits it (the table, not a fitting while drawing)"""
    if not gap_wide("door-s", b - a, wl.t):  # GAP_MIN (2026-12-22)
        return False
    # ~~if not clip_ok(seg_rect(wl.p0, wl.p1, wl.t + 4, a=a, b=b)): return False~~ (2026-12-19; past the frame by a
    # fraction of a px all the same, its label then cut at the frame)
    name = slide_brush(wl, rnd)
    # the author, 2026-12-23: no slider whose leaves may reach past the frame -- the gap goes to another kind. Its label
    # at the most: across, a leaf run out along a face (SB.FACE_OFF, the leaf, its outline: 10 px at the network's
    # input a side); along, the slid leaf past a jamb (SB.SLID_OUT)
    u, L = 1.0 / max(_TSCALE, 1e-6), b - a
    out = SB.SLID_OUT[1] * L if name == "slid" else 0.0
    if not clip_ok(seg_rect(wl.p0, wl.p1, wl.t + 20 * u, a=a - out, b=b + out)):
        return False
    wl.slide_max = {**getattr(wl, "slide_max", {}), (a, b): (out, 10 * u)}  # its label at the most, before it is
    # drawn: the label boxes kept apart (label_free(), the author, 2026-12-24)
    return name is not None


def draw_sliding(img, wl, a, b, style, ink, rnd, sub=None, way=None, at_=None):
    """door-s by its brush (docs/adr/0043, spec_simulator_sliding_doors "The brushes in numbers"): sub the slider
    brush (slide_brush(): one a wall brush and place; None -- thrown here, the look-alikes'). The leaves 3-4 px at the
    network's input whatever the wall (an outline at 4, grey at 3), their tracks and
    place across the wall as tools/training/generator/doors/slide_brushes.section() lays them: "snake" two leaves on two tracks (solid leaves SB.PAPER apart, hollow ones on one common line, docs/adr/0104), "slid" one leaf in the wall and one run
    out along a face past the jamb, "sunk" the snake's band in the middle or by a face, "wide" three or four leaves on
    two tracks in turn (or symmetric, fixed panels at the jambs; never three tracks, the author, 2026-12-20). No lone leaf (R60; the pocket withdrawn, ADR 0082), no frame of
    the faces across the gap; white jamb squares in SLIDE_JAMB_BOX of the snakes, jamb lines in 0.6 of the rest.
    style 3: a wardrobe, its name beside. way (leaf px, tracks, texture) and at_ (the sunk band's place, 0..1): the
    stand's, forced. -> (j0, j1, lo, hi): the label (R67), across the band of the leaves alone (past a face where they
    hang on it), along from wall to wall, the jamb squares under it; the slid leaf to its end (the author, 2026-12-21: "uniformly, the rectangle of the zipper itself";
    v157 read empty D1 gaps as sliders); ~~the frame whole -- the jamb squares, the jamb lines across the
    wall~~ (2026-12-17 to 2026-12-21)"""
    t, L = wl.t, b - a
    u = 1.0 / max(_TSCALE, 1e-6)  # one px at the network's input, in the drawing's px
    sub = sub or slide_brush(wl, rnd, inner=style == 3 or None)
    if sub is None:  # a look-alike's wall whose own brush does not fit it: the first brush of the table that does
        sub = next((n for n in SB.BRUSHES if slide_ways(wl, n)), None)  # (lookalikes.phantom() takes such walls only)
    if sub is None:
        raise ValueError(f"no slider brush fits a wall of {wl.t * _TSCALE:.1f} px")
    ways = slide_ways(wl, sub)
    lw, m, tex = way or rnd.choice(ways)
    lt = lw * u
    T = t * _TSCALE
    at_ = (rnd.choice([0.0, 0.5, 1.0]) if at_ is None else at_) if sub == "sunk" else 0.5
    side = rnd.choice([-1, 1])  # which face is face 0 of section()
    if style == 3:
        robe_label(img, wl, a, b, rnd)
    fill = None
    if tex == "grey":
        tones = SB.textures(slide_wall(wl)[1], slide_wall(wl)[2], lw)["grey"] if slide_wall(wl) else SB.GREY_FILL
        fill = rnd.randint(*tones)
    ov = rnd.uniform(*SLIDE_OVER)
    real = None
    if SLIDE_LEAVES and _SLIDE_REAL and sub in ("snake", "sunk", "wide", "slid"):  # ADR 0074: one real leaf
        # a door, its rows made as many as the brush's leaf is px wide, never lighter than the floor under it (R62)
        src = rnd.choice(slide_leaves()[_SLIDE_REAL[0]])
        real = _rows(src, max(1, int(round(lw))))  # stretched, a thin line pales: its darkest row kept as drawn
        real = [v - (min(real) - min(src)) for v in real]
        dk = min(0, seen_ink(img, wl, a, b, int(round(min(real)))) - int(round(min(real))))
        real = [int(round(min(255.0, v + dk))) for v in real]

    def tracks(hollow):  # the tracks' bands: hollow leaves side by side, solid ones with paper between (docs/adr/0104)
        return SB.section(sub if sub in ("sunk", "halves") else "snake", T, lw, m, at_, 0.0 if hollow else SB.PAPER)

    hollow = hollow_rows(real) if real else tex == "outline"
    bands = tracks(hollow)
    if bands is None and real and sub != "slid":  # the real leaf asks for tracks the wall cannot hold: the formulas'
        real, hollow = None, tex == "outline"
        bands = tracks(hollow)
    if bands is None and sub != "slid":
        raise ValueError(f"slider brush {sub} with {lw} px leaves on {m} tracks does not fit a wall of {T:.1f} px")
    qs = [side * ((q0 + q1) / 2 * u - t / 2) for q0, q1 in (bands or [])]  # the tracks' axes, off the wall's axis
    if hollow and len(qs) == 2:  # one common line between the two, not two lines side by side
        d = np.sign(qs[1] - qs[0]) * (u if real else _GAP_HAIR) / 2
        qs = [qs[0] + d, qs[1] - d]

    def leaf(s0, s1, q):  # one leaf from s0 to s1 along, its axis q across, in the door's texture: lt as seen -- the
        # outline's hair lies on the rectangle's edge, half of it outside, so the rectangle is a hair narrower
        if real:  # ADR 0074: the real leaf's rows, each its share of lt, stretched from s0 to s1
            h_ = lt / len(real)
            nx, ny = unit((wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1]))
            c = nx * wl.p0[1] - ny * wl.p0[0]  # the wall's axis, across it
            q0 = round(c + q - lt / 2 - 0.5) + 0.5 - c  # the rows on the pixels' edges: a row split between two px pales
            for r, v in enumerate(real):
                _bar(img, wl, s0, s1, q0 + r * h_, q0 + (r + 1) * h_, v)
            return
        w_ = max(lt - _GAP_HAIR, _GAP_HAIR)
        r = seg_rect(wl.p0, wl.p1, w_, a=s0, b=s1, n0=q - w_ / 2, n1=q + w_ / 2)
        # a hollow leaf white within, its own ground, never the floor through it (the author, 2026-12-25, as the
        # hollow swing leaves)
        cv2.fillPoly(img, [ipoly(r)], 255 if fill is None else fill, cv2.LINE_AA)
        cv2.polylines(img, [ipoly(r)], True, ink, _GAP_HAIR, cv2.LINE_AA)

    e_ = lt / 2
    jbox = sub in ("snake", "sunk", "wide") and style != 3 and rnd.random() < SLIDE_JAMB_BOX
    jb = min(max(3.0, rnd.uniform(*SLIDE_JAMB_SIZE) * t), max(1.0, t - 1)) if jbox else 0.0
    if jbox and L - 2 * jb < SLIDE_JAMB_ROOM * L:  # the squares would eat the gap: the leaves a stub -- none
        jbox, jb = False, 0.0
    j0, j1 = (a + jb, b - jb) if jbox else (a, b)
    mid = (a + b) / 2
    if sub == "halves":  # 2026-12-18: two leaves about the axis, SB.PAPER between, overlapping in the middle, in the plan's hair ink (one
        hi_ink = min(thin_ink(ink), SLIDE_PALE_MAX)  # manner a drawing, thin_ink(), never paler than SLIDE_PALE_MAX);
        # never one line alone (the garage gate's)
        th = max(1, int(round(lt)))
        w_ = (j1 - j0) / (2 - ov)
        # the tips (the author's example, 2026-12-18): every leaf's two ends in the ink, at the jambs and where the
        # leaves overlap; the leaf grey between them (SLIDE_TIPS of the doors), else all in the ink, its tips thicker
        grey = rnd.random() < SLIDE_TIPS
        body = max(hi_ink, min(rnd.randint(*SLIDE_TIP_GREY), SLIDE_PALE_MAX)) if grey else hi_ink  # never paler
        # than SLIDE_PALE_MAX (the author, 2026-12-18: "215 very pale, 175 yes"; ~~SLIDE_TIP_GREY whole, up to 205~~:
        # the leaves read as an empty gap, 40 of 208 halves in v101.49 failed slide_empty, 2026-12-20)
        body, ink = seen_ink(img, wl, a, b, body), seen_ink(img, wl, a, b, ink)  # R62: darker than the floor under
        # them (2026-12-20: a grey leaf on a grey floor vanished, 9 of 208 failed slide_no_shift)
        tl = rnd.uniform(*SLIDE_TIP_LEN) * u

        def seg(s0, s1, n0, n1, tone):  # a bar from s0 to s1 along, n0..n1 across, to the sub-pixel (a filled
            # polygon covers its edge pixels: half a px off each side)
            r = np.array(seg_rect(wl.p0, wl.p1, wl.t, a=s0 + 0.5, b=s1 - 0.5, n0=n0 + 0.5, n1=n1 - 0.5), np.float64)
            cv2.fillPoly(img, [np.round(r * 16).astype(np.int32)], tone, cv2.LINE_AA, shift=4)

        hw = th / 2  # th is the drawing's px already
        ex = 0.0 if grey else min(u, t / 2 - max(abs(q) for q in qs) - hw - u / 2)  # the thick tips: up to a px thicker
        # towards their own face, half a px off it, never into the paper between the leaves (docs/adr/0104)
        for s0, s1, q in ((j0, j0 + w_, qs[0]), (j1 - w_, j1, qs[1])):
            seg(s0, s1, q - hw, q + hw, body)
            n0, n1 = (q - hw, q + hw + ex) if q > 0 else (q - hw - ex, q + hw)
            seg(s0, min(s1, s0 + tl), n0, n1, ink)
            seg(max(s0, s1 - tl), s1, n0, n1, ink)
        lo, hi = min(qs) - th / 2 - ex, max(qs) + th / 2 + ex  # the thick tips the widest element; ~~face to face~~ the band of the leaves (R67; the author,
        # 2026-12-18: "the label by the widest element of the door, never the empty wall")
    elif sub == "slid":  # one leaf in the wall from a jamb, the other along a face run out past the other jamb
        h = rnd.choice([0, 1])
        out = rnd.uniform(*SB.SLID_OUT) * L
        w_ = L / (2 - ov)
        qf = side * (t / 2 + SB.FACE_OFF[0] * u + lt / 2)
        if h == 0:
            leaf(a, a + w_, 0.0)
            leaf(b - w_, b + out, qf)
            j0, j1 = a, b + out
        else:
            leaf(a - out, a + w_, qf)
            leaf(b - w_, b, 0.0)
            j0, j1 = a - out, b
        far_ = abs(qf) + e_
        lo, hi = (-max(e_, t / 2), far_) if side > 0 else (-far_, max(e_, t / 2))
    else:  # the snake (sunk, wide): leaves on the tracks in turn; the wide door symmetric in half of them
        n = 2 if sub in ("snake", "sunk") else rnd.choice(SB.BRUSHES["wide"]["leaves"])
        if style == 3:
            n = rnd.choice([2, 3, 4])
        if sub == "wide" and rnd.random() < 0.5:  # fixed panels at the jambs, two sliding ones between
            order = [0, 1, 1, 0]
            w_ = (j1 - j0) / (4 - 2 * ov)
            spans = [(j0, j0 + w_), (j0 + w_ * (1 - ov), mid), (mid, j1 - w_ * (1 - ov)), (j1 - w_, j1)]
        else:
            order = [k % 2 for k in range(n)]  # two tracks in turn (three, the leaves a staircase, out 2026-12-20)
            w_ = (j1 - j0) / (n - (n - 1) * ov)
            spans = [(j0 + k * w_ * (1 - ov), j1 if k == n - 1 else j0 + k * w_ * (1 - ov) + w_) for k in range(n)]
        qq = [qs[o] for o in order]
        lo, hi = min(qq) - e_, max(qq) + e_
        for (s0, s1), q in zip(spans, qq):
            leaf(s0, s1, q)
    if jbox:  # white squares at the jambs, the leaves between them
        for s_ in (a, b - jb):
            r = seg_rect(wl.p0, wl.p1, jb, a=s_, b=s_ + jb, n0=-jb / 2, n1=jb / 2)
            cv2.fillPoly(img, [ipoly(r)], 255, cv2.LINE_AA)
            cv2.polylines(img, [ipoly(r)], True, ink, _GAP_HAIR, cv2.LINE_AA)
    elif sub not in ("slid", "halves") and rnd.random() < 0.6:
        for s_ in (a, b):
            cv2.line(img, ipoly([at(wl.p0, wl.p1, s_, -t / 2)])[0], ipoly([at(wl.p0, wl.p1, s_, t / 2)])[0], ink,
                     _GAP_HAIR, cv2.LINE_AA)
    # the label across the band of the leaves alone (the author, 2026-12-21), along from wall to wall whatever stands
    # at the jambs ("frames at the ends do not cancel wall to wall"); ~~the frame a part of the door, taken whole
    # across too: the jamb lines across the wall, the squares~~ (2026-12-17 to 2026-12-21)
    if sub != "slid":
        j0, j1 = a, b
    if not hasattr(wl, "ssub"):
        wl.ssub = {}
    wl.ssub[(a, b)] = sub  # the brush drawn, for the image entry
    if sub == "slid":
        return j0, j1, lo, hi
    return j0, j1, max(-t / 2, lo), min(t / 2, hi)


def robe_label(img, wl, a, b, rnd, side=None):
    """ROBE / LINEN / W.I.R. written along the wall next to a wardrobe slider, on one side (side: forced -- off the face
    its leaves hang on), off the gap"""
    txt = rnd.choice(ROBE_TEXT)
    font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_PLAIN, cv2.FONT_HERSHEY_COMPLEX_SMALL])
    sc = rnd.uniform(0.3, 0.5) * PX
    (tw, th), base = text_size(txt, font, sc, 1)
    if tw > (b - a) * 1.2 or tw < 2:
        return
    patch = np.full((th + base + 4, tw + 4), 255, np.uint8)
    put_text(patch, txt, (2, th + 2), font, sc, rnd.randint(0, 110), 1, cv2.LINE_AA)
    vertical = abs(wl.p1[0] - wl.p0[0]) < abs(wl.p1[1] - wl.p0[1])
    if vertical:
        patch = np.rot90(patch, rnd.choice([1, 3]))
    side = rnd.choice([-1, 1]) if side is None else side
    off = wl.t / 2 + rnd.uniform(3, 9) * PX + (patch.shape[1] if vertical else patch.shape[0]) / 2
    cx, cy = at(wl.p0, wl.p1, (a + b) / 2, side * off)
    ph, pw = patch.shape
    x0, y0 = int(cx - pw / 2), int(cy - ph / 2)
    if 0 <= x0 and 0 <= y0 and x0 + pw < SIZE and y0 + ph < SIZE:
        np.minimum(img[y0:y0 + ph, x0:x0 + pw], patch, out=img[y0:y0 + ph, x0:x0 + pw])
        mark_text(x0, y0, patch < 255)


_OPEN_PICK = {}  # the plan's openings: one opening brush a wall brush ("One look a wall brush", ADR 0043)
# ~~P_OPEN_PALE 0.5, OPEN_PALE 110-200: the plans whose openings' lines are pale~~ and ~~P_OPEN_DOTS 1/3: the plans
# whose openings are dotted, dots of 1-2 px~~ (the author, 2026-12-25, v205-v207; withdrawn by him 2026-12-26: "the
# dotted openings away, the pale ones after them" -- "we may not draw a pale nothing at all": a pale dotted opening
# shrunk to the network's input was an empty gap labelled, and v207 e150 put an opening into the empty space between
# two walls; the real pale openings are dense dashes on two lines, ours sparse dots)


# ~~OPEN_AXIS 0.1, the author, 2026-12-25: one dashed line on the axis in this share of the openings~~, withdrawn by
# him 2026-12-26: shrunk and blurred, one thin line from jamb to jamb, and v208 e120 labelled a solid grey line between
# two walls an opening; ~~a line on each face always~~ (of 206 real openings 182 two lines, 16 one on the axis).
# 2026-12-28, the author: the opening of one dashed line back as v101.35 had it (docs/adr/0091: v218 e060 found no
# opening of one line on a real drawing) -- the plan's opening brush (open_brush()): a line on each face, one on a
# face or one on the axis, one look a wall brush, equal weights; the dashes, their gaps and their ink as they are
OPEN_GAP_MIN = 3  # the author, 2026-12-26: the gap between two dashes at the network's input at least this many px
# (v101's 2-4 times PX filled in by the shrink and the blur: a solid line labelled an opening)
_OPEN_DASH = []  # the plan's dash and gap at the network's input, thrown once a drawing (the author, 2026-12-21)


def open_dash(rnd=None):
    """the drawing's dash and gap (OB.throw()), thrown on first use when the sheet has not thrown them"""
    if not _OPEN_DASH:
        r = rnd or random
        _OPEN_DASH[:] = list(OB.throw(r))
    return _OPEN_DASH[0], _OPEN_DASH[1]


def open_fits(L, t):
    """spec_simulator_openings: a gap L long in a wall t thick (the drawing's px) holds OB.DASHES dashes of the
    drawing's pitch at the network's input (~~and the wall holds the double line~~, 2026-12-28: a wall too thin for
    it takes one line)"""
    return gap_wide("opening", L, t) and OB.dashes(L * _TSCALE, *open_dash()) is not None  # GAP_MIN (2026-12-22)


def open_brush(wl, rnd):
    """ADR 0043, "One look a wall brush": the opening brush of wl's wall brush, thrown once a plan among the brushes of
    its row by their weights (one line or two even, docs/adr/0106), kept where it fits wl -> its name, or None (one line on a face then: a wall under the
    thinnest class, or one too thin for the double line)"""
    wb = wall_brush(wl)
    if wb is None:
        return None
    key = (wb[0], wb[1])
    if key not in _OPEN_PICK:
        row = [n for n, b in OB.BRUSHES.items() if wb[0] in b["walls"] for _ in range(b["weight"])]
        _OPEN_PICK[key] = rnd.choice(row) if row else None
    name = _OPEN_PICK[key]
    return name if name and OB.section(name, wb[3]) is not None else None


OPEN_CONTRAST = 200  # the author, 2026-12-26 ("clean the openings of the pale indistinguishable"): an opening's dashes
# this many levels under the paper or the floor of its gap (R62's INK_CONTRAST, 60, left them grey on a grey floor,
# 12-25 levels at the network's input; tools/training/generator/common/label_ink.py)
OPEN_V101 = True  # the author, 2026-12-23: "v101 drew the openings well, today's draws them poorly" -- for now the
# openings of a plan drawn as v101 drew them, the table of their brushes and the one dash a drawing off; the stand's
# forced brushes (sub) as before; the label and where the openings go unchanged


OPEN_LABEL_EDGE = 1  # px at the network's input: what the label of an opening of one line takes on either side of its
# line (the line's antialiased edge)


def open_band(t, qs, lw):
    """the label of an opening across its wall t thick, its lines at qs off the axis, lw wide (the drawing's px): two
    lines -- from face to face (the author, 2026-12-18); one line -- the line alone and OPEN_LABEL_EDGE px of its
    edge on either side, a line on a face a pixel past the face with it (the author, 2026-12-28: "a label does not
    take emptiness", the principles; from face to face it took the bare paper beside the line) -> (n0, n1)"""
    w = lw + 2 * OPEN_LABEL_EDGE / max(_TSCALE, 1e-6)
    if len(qs) != 1 or w >= t:
        return -t / 2, t / 2
    return qs[0] - w / 2, qs[0] + w / 2


def open_lines(wl, a, b):
    """the dashed lines of a drawn opening: two are labelled "opening", one has no label (the author, 2026-12-31,
    docs/adr/0109)"""
    return getattr(wl, "olines", {}).get((a, b), 2)


def open_face(wl, a, b, rnd):
    """the face a one-line opening stands by, -1 or 1: thrown an opening; the openings of a chain (docs/adr/0102,
    wl.chain, set by open_chain()) keep the face of the first of them drawn -- one line from post to post, no step
    from face to face at a post. The coin is thrown either way"""
    side = rnd.choice([-1, 1])
    chain = getattr(wl, "chain", None)
    if chain and any(abs(a - c[0]) < 1e-6 and abs(b - c[1]) < 1e-6 for c in chain["cuts"]):
        chain["face"] = side = chain["face"] or side
    return side


def draw_opening(img, wl, a, b, ink, rnd, sub=None):
    """spec_simulator_openings, "The brushes" (ADR 0043): a doorless passage, dashed lines across the gap from jamb to
    jamb by its brush (open_brush(); sub the stand's, forced) -- "double" one line on each face, "face" one line on a
    face, "axis" one line on the axis (withdrawn 2026-12-21, back 2026-12-28 as v101.35 had them); the dashes as tools/training/generator/doors/open_brushes has them at the
    network's input, whatever the wall and the gap: a dash 5-8 px, a gap 3-4 px (~~3-7, 3-5~~), thrown
    once a drawing (open_dash()),
    the line the drawing's thin line (_GAP_HAIR; ~~1 px, 2 px from a wall of 9 px~~), never shortened, five at least; in a grey wall in its grey, else the ink (R62: darker than the paper of the gap); no solid line
    (a window's), no hatching, no end ticks, no cross"""
    t, L = wl.t, b - a
    if OPEN_V101 and sub is None:  # v101 (88c2868, doors.py draw_opening): each opening its own dice -- a dash 3-7, a
        # gap 2-4 times PX and the gap's hair (R63: the gaps survive the shrink); ~~one dashed line on the axis in 0.4,
        # else one on each face~~ the lines by the plan's opening brush as v101.35 chose them (2026-12-28: a line on
        # each face, one on a face, one on the axis; one line on a face where the brush does not fit the wall); the
        # line the gap's hair, anti-aliased
        tones = getattr(wl, "tones", None)
        grey = tones[2] if tones and tones[0] != "solid" and tones[2] is not None else None
        ink = seen_ink(img, wl, a, b, ink if grey is None else min(grey, 200), OPEN_CONTRAST)
        dash, gap = rnd.uniform(3, 7) * PX * _GAP_HAIR, rnd.uniform(2, 4) * PX * _GAP_HAIR
        gap = max(gap, OPEN_GAP_MIN / max(_TSCALE, 1e-6) + _GAP_HAIR)  # OPEN_GAP_MIN seen: the caps eat a hair
        look = open_brush(wl, rnd) or "face"
        if wl.porch:  # docs/adr/0127: a line on each face
            look = "double"
        qs = {"double": [-t / 2, t / 2], "axis": [0.0], "face": [open_face(wl, a, b, rnd) * (t - _GAP_HAIR) / 2]}[look]
        for q in qs:
            s = a + rnd.uniform(0, gap)
            while s < b:
                e = min(s + dash, b)
                cv2.line(img, ipoly([at(wl.p0, wl.p1, s, q)])[0], ipoly([at(wl.p0, wl.p1, e, q)])[0], ink, _GAP_HAIR,
                         cv2.LINE_AA)
                s = e + gap
        if not hasattr(wl, "oband"):
            wl.oband = {}
        wl.oband[(a, b)] = open_band(t, qs, _GAP_HAIR)
        if not hasattr(wl, "osub"):
            wl.osub = {}
        wl.osub[(a, b)] = look
        wl.olines = getattr(wl, "olines", {})
        wl.olines[(a, b)] = len(qs)
        return
    T, u = t * _TSCALE, 1.0 / max(_TSCALE, 1e-6)
    sub = sub or open_brush(wl, rnd) or "face"
    bands = OB.section(sub, T) or OB.section("face", T)  # a wall too thin for the double line: one line
    side = open_face(wl, a, b, rnd)
    qs = [side * ((q0 + q1) / 2 * u - t / 2) for q0, q1 in bands]
    tones = getattr(wl, "tones", None)
    grey = tones[2] if tones and tones[0] != "solid" and tones[2] is not None else None
    ink = seen_ink(img, wl, a, b, ink if grey is None else min(grey, 200), OPEN_CONTRAST)
    dash, gap = open_dash(rnd)
    dash, gap = dash * u, gap * u
    lw = _GAP_HAIR
    if not hasattr(wl, "oband"):
        wl.oband = {}
    # the label: across the whole wall from face to face (the author, 2026-12-18: an opening takes the gap's whole
    # thickness, a thick wall's too; on the real drawings its label spans the wall) -- of two lines; of one line, the
    # line alone (open_band(), 2026-12-28)
    wl.oband[(a, b)] = open_band(t, qs, lw)
    for q in qs:
        dash_line(img, wl, a, b, q, dash, gap, ink, lw)
    if not hasattr(wl, "osub"):
        wl.osub = {}
    wl.osub[(a, b)] = sub
    wl.olines = getattr(wl, "olines", {})
    wl.olines[(a, b)] = len(qs)


def gap_line_at(wl, side):
    """the gate's line off the wall's axis: side -1 at one face, 1 at the other, anything between"""
    return side * max(0.0, wl.t - _GAP_HAIR) / 2


def draw_gap_line(img, wl, a, b, side, ink):
    """docs/adr/0103, spec_simulator_gap_lines: one thin solid line from jamb to jamb, anywhere across the wall, in the
    plan's thin ink, as far over the paper of the gap as an opening's dashes (OPEN_CONTRAST); nothing else in the gap"""
    q = gap_line_at(wl, side)
    cv2.line(img, ipoly([at(wl.p0, wl.p1, a, q)])[0], ipoly([at(wl.p0, wl.p1, b, q)])[0],
             seen_ink(img, wl, a, b, thin_ink(ink), OPEN_CONTRAST), _GAP_HAIR, cv2.LINE_AA)


def gap_line_label(wl, a, b, side, grow=True):
    """the label of the gate's line: jamb to jamb along the wall, across it the line alone as an opening's of one line
    (open_band()) -- never the gap (the author, 2026-12-30: "we label by the line, not to break the ban")"""
    n0, n1 = open_band(wl.t, [gap_line_at(wl, side)], _GAP_HAIR)
    ga, gb = gap_run(wl, a, b) if grow else (a, b)
    return seg_rect(wl.p0, wl.p1, wl.t, a=ga, b=gb, n0=n0, n1=n1)


def dash_line(img, wl, a, b, q, dash, gap, ink, lw=None):
    """a dashed line along wl from a to b, q off its axis, lw wide (the gap's hair by default), the first dash at a"""
    lw = _GAP_HAIR if lw is None else lw
    s = a
    while s < b:  # each dash a rectangle lw wide: no round caps, the dash and the gap as seen are as given
        e = min(s + dash, b)
        cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, lw, a=s, b=e, n0=q - lw / 2, n1=q + lw / 2))], ink, cv2.LINE_AA)
        s = e + gap


def cross_points(g, p0, p1, a, b, t):
    """spec_simulator_openings, its gap: the points of the profile across the wall from face to face over its stretch
    [a, b] on the drawing shrunk by g (the network's input), the middle three fifths of the stretch, a point every
    quarter px -> (mx, my), float32; profile_at() takes the profile there"""
    o = np.float64(at(p0, p1, 0.0, 0.0))
    U, V = np.float64(at(p0, p1, 1.0, 0.0)) - o, np.float64(at(p0, p1, 0.0, 1.0)) - o
    ss = np.linspace(a + 0.2 * (b - a), b - 0.2 * (b - a), 15)
    qs = np.arange(-t / 2, t / 2 + 1e-9, 0.25 / g)  # a quarter of a px at the network's input
    P = o + ss[:, None, None] * U + qs[None, :, None] * V
    return (g * P[..., 0] + 0.5 * g - 0.5).astype(np.float32), (g * P[..., 1] + 0.5 * g - 0.5).astype(np.float32)


def profile_at(img, pts):
    """the profile across a wall at the points pts (cross_points()) of a grey image: the median over the stretch"""
    return np.median(cv2.remap(img, pts[0], pts[1], cv2.INTER_LINEAR, borderValue=255).astype(np.float32), 0)


def light_mean(pr):
    """the mean of the points of a profile lighter than its own mean (all of it when it is flat): a solid grey has no
    light part"""
    return float(pr[pr >= pr.mean()].mean())


def wall_stretches(wl, a, b):
    """the stretches of the wall's body beside the gap [a, b] -- a thickness long, WALL_OFF off either jamb, on the
    wall and clear of other cuts -> [(s0, s1)]"""
    out = []
    for o in WALL_OFF:
        for s0, s1 in ((b + o * wl.t, b + (o + 1) * wl.t), (a - (o + 1) * wl.t, a - o * wl.t)):
            if 0 <= s0 and s1 <= wl.len and not any(c[0] < s1 and c[1] > s0 for c in wl.cuts):
                out.append((s0, s1))
    return out


def door_code(hinge):
    """hinge field -> (hinge side or door2 style, opening angle in degrees (90 = fully open), arc mode)
    arc mode: 0 short arc at the leaf tip (the whole sweep when fully open), 1 no arc, 2 the whole sweep back to the
    closed position (a partially open double door then looks like a W touching the wall in the middle), 3 a straight
    line from the leaf tip back to the closed position. The field: side + angle x 100 (three digits, 0 = 90; past 90
    since 2026-12-22) + arc mode x 100000 + the paper between a double door's leaves x 1000000"""
    ang = (hinge // 100) % 1000
    return hinge % 100, (ang or 90), (hinge // 100000) % 10


def door_apart(hinge):
    """hinge field -> the share of the gap between a double door's closed leaves (0: they meet in the middle)"""
    return (hinge // 1000000) / 100


def door_geom(wl, a, b, kind, side, hinge):
    """-> annotation polygon, keypoints, leaves [(hinge point, leaf end, arc points)] (side: +1/-1 = swing normal)"""
    t, L = wl.t, b - a
    leaves = []
    hinge0 = hinge
    hinge, ang, _ = door_code(hinge)
    th = math.radians(ang)
    if kind == "door2" and hinge == 2:  # bi-fold -- a zigzag W in front of the gap, no arcs
        depth = t / 2 + 0.18 * L  # shallower, as real folding doors
        n0, n1 = (-t / 2, depth) if side > 0 else (-depth, t / 2)
        poly = seg_rect(wl.p0, wl.p1, t, a=a, b=b, n0=n0, n1=n1)
        kp = {"gap": [at(wl.p0, wl.p1, a), at(wl.p0, wl.p1, b)],
              "hinge": [at(wl.p0, wl.p1, a, side * t / 2), at(wl.p0, wl.p1, b, side * t / 2)],
              "leaf_end": [at(wl.p0, wl.p1, (a + b) / 2, side * t / 2)]}
        return poly, kp, []
    r2 = L * (1 - door_apart(hinge0)) / 2  # a double door's leaf: half the gap, less the paper between the leaves
    hinges = [(a, b)] if kind == "door" and hinge == 0 else [(b, a)] if kind == "door" else [(a, a + r2), (b, b - r2)]
    for hs, es in hinges:
        r = abs(es - hs)
        h = at(wl.p0, wl.p1, hs, side * t / 2)
        # f = 0: the leaf at 90 degrees, f = pi/2: closed (along the wall); a partially open leaf stops at pi/2 - th
        tip = at(wl.p0, wl.p1, hs + (es - hs) * math.cos(th), side * (t / 2 + r * math.sin(th)))
        arc = [at(wl.p0, wl.p1, hs + (es - hs) * math.sin(f), side * (t / 2 + r * math.cos(f)))
               for f in np.linspace(math.pi / 2 - th, math.pi / 2, 24)]
        leaves.append((h, tip, arc))
    # past 90 degrees (the author, 2026-12-22) the arc runs through the leaf across the wall, as deep as the leaf is
    # long, and the tip lies past the hinge: the box out to it along the wall
    depth = t / 2 + (L if kind == "door" else r2) * (1.0 if ang >= 90 else math.sin(th))
    n0, n1 = (-t / 2, depth) if side > 0 else (-depth, t / 2)
    tips = [hs + (es - hs) * math.cos(th) for hs, es in hinges]
    poly = seg_rect(wl.p0, wl.p1, t, a=min([a] + tips), b=max([b] + tips), n0=n0, n1=n1)
    kp = {"gap": [at(wl.p0, wl.p1, a), at(wl.p0, wl.p1, b)],
          "hinge": [lf[0] for lf in leaves], "leaf_end": [lf[1] for lf in leaves]}
    return poly, kp, leaves


def fold_points(wl, a, b, side, hinge=2):
    """the five points of the zigzag W of a folding door in front of the gap [a, b]; leaves apart (door_apart(),
    2026-12-19, the author's crop): six -- a V at each jamb, (jamb, fold, end) and (end, fold, jamb), the paper
    between the two ends"""
    t, L = wl.t, b - a
    g = door_apart(hinge)
    if g:
        r = L * (1 - g) / 2  # a V's length along the wall
        d = 0.36 * r  # as deep for its length as a half of the W
        e = 0.2 * d  # its end back near the wall, off it
        return [at(wl.p0, wl.p1, u, side * (t / 2 + q)) for u, q in
                ((a, 0), (a + r / 2, d), (a + r, e), (b - r, e), (b - r / 2, d), (b, 0))]
    d = 0.18 * L
    # the middle of the W stays off the wall line (folded panels meet in front of the gap), so that a
    # folding door is never "two V's touching the wall" -- that is how two partially open double doors look
    mid = d * (0.45 if (a + b) % 2 < 1 else 0.6)
    depth_k = [0, d, mid, d, 0]
    return [at(wl.p0, wl.p1, a + L * k / 4, side * (t / 2 + depth_k[k])) for k in range(5)]


def slide_label(wl, a, b, grow=True):
    """R67: the label of the sliding door cut [a, b] -- the band of its leaves (draw_sliding()'s, wl.slide) plus
    WIN_MARGIN a side, never past a face but where the leaves hang on it; the whole gap while nothing is drawn yet.
    grow: R102, DOOR_GRIP of the wall at each end as every door (the author, 2026-12-21: "the sliding doors are doors
    too"; ~~struck 2026-12-21 (GAP_GRIP 0): the leaves' run alone~~); False -- the gap alone"""
    sl = getattr(wl, "slide", {}).get((a, b))
    ga, gb = gap_run(wl, a, b, DOOR_GRIP) if grow else (a, b)
    if sl is None:
        return seg_rect(wl.p0, wl.p1, wl.t, a=ga, b=gb)
    j0, j1, lo, hi = sl
    j0, j1 = j0 - (a - ga), j1 + (gb - b)  # the grip at each end, as far as the gap's own (the next gap's half-pier)
    h_ = wl.t / 2
    n0 = lo - WIN_MARGIN * LW if lo < -h_ - 1e-6 else max(-h_, lo - WIN_MARGIN * LW)
    n1 = hi + WIN_MARGIN * LW if hi > h_ + 1e-6 else min(h_, hi + WIN_MARGIN * LW)
    # ~~the door frames at its jambs (hollow_jambs(), wl.jframe) taken whole~~ (2026-12-18 to 2026-12-21: the leaves
    # alone, the author)
    return seg_rect(wl.p0, wl.p1, wl.t, a=j0, b=j1, n0=n0, n1=n1)


def opening_label(wl, a, b, grow=True):
    """R64: the label of the opening cut [a, b] -- the gap along, the wall across from face to face (draw_opening()'s
    wl.oband, 2026-12-18); the whole gap while nothing is drawn. grow: R102 (gap_run()); False -- the gap
    alone"""
    n0, n1 = getattr(wl, "oband", {}).get((a, b), (-wl.t / 2, wl.t / 2))
    ga, gb = gap_run(wl, a, b) if grow else (a, b)
    return seg_rect(wl.p0, wl.p1, wl.t, a=ga, b=gb, n0=n0, n1=n1)


def door_label(wl, a, b, kind, side, hinge, grow=True, half=None):
    """docs/adr/0006 R57: the label of a swing or a folding door as it is drawn -- the gap across the wall and in
    front of it the swing of every leaf (from the leaf closed along the wall round the arc to its tip, back along the
    leaf to the hinge; the chord where the arc is drawn as a straight line, arc mode 3), or the zigzag of a folding
    door; not the box of them (door_geom()'s polygon, kept for every other use)"""
    t = wl.t
    ga, gb = gap_run(wl, a, b, DOOR_GRIP) if grow else (a, b)  # R102 (DOOR_GRIP, back 2026-12-21); grow False -- the
    # gap alone, what the audits measure

    def far(u):
        return at(wl.p0, wl.p1, u, -side * t / 2)

    def near(u):
        return at(wl.p0, wl.p1, u, side * t / 2)

    def clean(pts):  # no point twice in a row (a grown end that met the gap's own)
        out = []
        for p in pts:
            if not out or math.dist(out[-1], p) > 1e-6:
                out.append(p)
        return out[:-1] if len(out) > 1 and math.dist(out[0], out[-1]) <= 1e-6 else out

    code, _, mode = door_code(hinge)
    if kind == "door2" and code == 2:
        pts = fold_points(wl, a, b, side, hinge)
        if half is None:
            return clean([far(ga), far(gb), near(gb), *reversed(pts), near(ga)])
        r = (b - a) * (1 - door_apart(hinge)) / 2  # one half of the zigzag (door_labels()): its gap from its own jamb
        # to the middle of the gap, where the W's middle fold stands; apart, to the end of its own V
        if half == 0:
            return clean([far(ga), far(a + r), near(a + r), *reversed(pts[:3]), near(ga)])
        return clean([far(b - r), far(gb), near(gb), *reversed(pts[-3:]), near(b - r)])
    leaves = door_geom(wl, a, b, kind, side, hinge)[2]

    def swing(lf):  # the closed position, round to the tip, the hinge
        h, tip, arc = lf
        return [arc[-1], tip, h] if mode == 3 else [*reversed(arc), h]

    if kind == "door":
        hs, es = (ga, gb) if code == 0 else (gb, ga)
        return clean([far(hs), far(es), near(es), *swing(leaves[0]), near(hs)])
    if half is not None:  # one leaf of a double door: its gap from its own jamb to the end of its arc, the leaf
        # closed (door_labels()) -- the middle of the gap where the leaves meet; apart, the paper between the two
        # leaves in no label (the author, 2026-12-27; ~~to the middle of the gap~~)
        r = (b - a) * (1 - door_apart(hinge)) / 2
        if half == 0:
            return clean([far(ga), far(a + r), near(a + r), *swing(leaves[0]), near(ga)])
        return clean([far(b - r), far(gb), near(gb), *reversed(swing(leaves[1])), near(b - r)])
    return clean([far(ga), far(gb), near(gb), *reversed(swing(leaves[1])), *swing(leaves[0]), near(ga)])


DOOR2_APART_SINGLES = True  # the author, 2026-12-25: a swing double door whose leaves do not meet (P_DOOR2_APART) is
# labelled two single doors, each from its jamb to the end of its arc round its own leaf as drawn -- one door2 label
# over it set the two kinds against each other (both labels laid over such doors in the inference); a double door whose
# leaves meet was one door2 till 2026-12-29 (DOOR2_MEET_SINGLES)
DOOR2_MEET_SINGLES = True  # the author, 2026-12-29 (docs/adr/0100): a swing double door whose leaves meet is labelled
# two single doors too, each from its jamb to the middle of the gap round its own leaf as drawn -- a leaf of a double
# door is a single door's drawing, and the single door's label came into the inference together with the double
# one's; the drawing is untouched
DOOR2_FOLD_SINGLES = True  # the author, 2026-12-29, from v222 (docs/adr/0101): no class of double doors -- "a door of
# a pair labelled as a single door"; a folding door, the last look the class door2 held, is labelled two single doors
# too, a half of its zigzag each from its jamb to the middle of the gap; the drawing is untouched


def door_labels(wl, a, b, kind, side, hinge, meet=True):
    """the labels of a swing or a folding door -> [(class, polygon, the gap's polygon)]: one, or two single doors for a
    pair (a swing one's leaves apart: DOOR2_APART_SINGLES; meeting: DOOR2_MEET_SINGLES; a folding one:
    DOOR2_FOLD_SINGLES). meet False: the pair whose leaves meet, and every folding one, as the one object it is drawn
    as (annotate(objects=True))"""
    fold = kind == "door2" and door_code(hinge)[0] == 2
    swing2 = kind == "door2" and not fold
    if fold and DOOR2_FOLD_SINGLES and meet or \
            swing2 and (DOOR2_APART_SINGLES if door_apart(hinge) > 0 else DOOR2_MEET_SINGLES and meet):
        return [("door", door_label(wl, a, b, kind, side, hinge, half=k),
                 door_label(wl, a, b, kind, side, hinge, grow=False, half=k)) for k in (0, 1)]
    return [(cut_class(kind, hinge), door_label(wl, a, b, kind, side, hinge),
             door_label(wl, a, b, kind, side, hinge, grow=False))]


def draw_door(img, wl, a, b, kind, side, hinge, ink, lw):
    if kind == "door2" and door_code(hinge)[0] == 2:  # bi-fold zigzag
        pts = fold_points(wl, a, b, side, hinge)
        parts = [pts[:3], pts[3:]] if len(pts) == 6 else [pts]  # apart: two V's, nothing between them
        if _DOOR_HOLLOW:  # the plan's hollow leaves (the author, 2026-12-24): each panel an outline, toward the wall
            wall_pt = at(wl.p0, wl.p1, (a + b) / 2, side * wl.t / 2)
            for part in parts:
                for p, q in zip(part[:-1], part[1:]):
                    hollow_leaf(img, p, q, wall_pt, ink, lw)
        else:
            cv2.polylines(img, [ipoly(p) for p in parts], False, ink, lw, cv2.LINE_AA)  # thin, as on the real plans
        if (a * 7) % 10 < 5:  # small hinge knobs at the folds on about half of them (real ones often have them)
            for k in ((1, 4) if len(pts) == 6 else (1, 3)):
                cv2.circle(img, tuple(int(round(v)) for v in pts[k]), max(1, int(wl.t * 0.15)), ink, -1, cv2.LINE_AA)
        return
    _, _, leaves = door_geom(wl, a, b, kind, side, hinge)
    _, ang, mode = door_code(hinge)
    for h, tip, arc in leaves:
        if _DOOR_HOLLOW:  # the plan's hollow leaves (the author, 2026-12-24): the outline inside the swing
            hollow_leaf(img, h, tip, arc[-1] if ang < 90 else arc[len(arc) // 2], ink, lw)
        else:
            cv2.line(img, ipoly([h])[0], ipoly([tip])[0], ink, lw + 1, cv2.LINE_AA)
        if mode == 0:
            # a partially open leaf gets a short arc at its tip (as on real plans), not the whole sweep
            door_stroke(img, arc if ang >= 90 else arc[:max(4, len(arc) // 3)], ink, lw)
        elif mode == 2:
            door_stroke(img, arc, ink, lw)
        elif mode == 3:
            door_stroke(img, [tip, arc[-1]], ink, lw)
