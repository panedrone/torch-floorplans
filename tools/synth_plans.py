"""
=== panedrone: procedural synthetic floor plans with exact polygon labels (COCO), for Mask R-CNN training.

A plan: an outer outline with chamfers at 45 and 30/60 degrees and bays, inner walls (straight and 45-degree), wall
styles solid / grey / hollow (outline only) / hatched / hollow-piers (v37: outlined, filled at junctions and
jambs) -- one per plan, or in 40% of the plans the inner walls in their
own style (mostly thin hollow next to filled outer walls). Cut into the walls:
  - windows of any length (small ones too, on tilted walls too), piers between windows, sidelights right next to
    doors; one window look per plan (frame + panes / two thin lines / one line), sometimes lighter than the walls;
  - doors: single "door" and double "door2" swing doors, fully or partially open, with a short arc, no arc, or the
    whole sweep back to the gap centre (a W touching the wall in the middle -- still "door2"); folding
    "door-f" (zigzag W in front of the gap); sliding / pocket "door-s" (thin staggered leaves in the gap);
  - "opening": a single or double DASHED line in a wall gap (docs/adr/0001) -- and empty passages (the wall just
    stops) that are NOT annotated;
  - free-standing pillars and short stubs (walls).
Not annotated noise, so that the model learns what is NOT a wall / door / opening: room names, areas, dimension lines,
dashed look-alikes (ceiling / beam / axis lines, overhead cabinets, a dashed X, porch outlines, titles with an
underline, scale bars), procedural furniture and fixtures (bath, toilet, kitchen, beds, sofas, stairs, plants, TV,
lamps, appliances, ...), notes and dimensions in feet, bold room labels lying over door swings. Text in one face per
plan: OpenCV Hershey or, with Pillow, a real font found on the system (DejaVu, Liberation, Nimbus, Noto, ...;
$SYNTH_FONT_DIR adds a folder).

Labels: walls are cut into pieces by windows and doors, every piece is a 4-corner polygon (rotated for tilted walls);
a window / opening / door-s is the rectangle of its wall gap; a door is the rectangle over the gap and the swing (leaf +
arc). Doors also get "door_kp" (gap ends, hinge, leaf end) for a future "whole door" target; tools/data.py ignores it.

The canvas is SIZE px; absolute sizes are multiplied by a per-plan pixel scale PX in [1, SIZE / 640] (1 == a finely
detailed drawing, SIZE / 640 == a coarse plan blown up); lines stay 1 px.

WHAT is drawn and how often is not decided here: docs/adr/0028 holds the rules and the recipe of the set (every
share), this file reproduces them. The command line only says where to write, how many plans and with which seed --
there is no rule or recipe parameter. To change the set: change the ADR, then the constants and the code here.

    python tools/synth_plans.py data/train --n 10000 --seed 1 [--preview preview --preview-n 24]

Output: <out>/images/*.png, <out>/instances_synth.json (COCO).
"""
import argparse
import glob
import json
import math
import os
import random
import re

import cv2
import numpy as np

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # no Pillow: Hershey fonts only
    Image = None

# ... the recipe: every share below mirrors docs/adr/0028 ("The recipe of the set"); nothing is set from the command
# line. "0 == off" in the notes below is the history of a share, not a switch .....................................
SIZE = 1024  # canvas side
PX = 1.0  # per-plan pixel scale of the absolute sizes (line widths stay 1 px): random in
#            [1, SIZE / 640] -- 1 == a finely detailed drawing, SIZE / 640 == a 640 plan blown up
MIX_STYLES = 0.4  # share of plans whose inner walls have their own style (mostly hollow)
P_DOOR_TEXT = 0.6  # share of plans with room labels lying over door swings (each door then 0.35)
P_TTF = 0.65  # share of plans whose text is drawn with a real (TrueType / OpenType) font instead of OpenCV Hershey
P_SIDELIGHT = 0.3  # share of outer doors with narrow windows right next to them (sidelights)
P_DOOR2_SWEEP = 0.5  # share of partially open double doors drawn with the whole sweep back to the gap centre
P_TIGHT = 0.6  # v19: share of plans drawn over (almost) the whole frame, as real plans are cropped (real labels:
# the plan spans 87% of the frame side in the median, over 90% in 41% of the images; v18 synthetic: 70%, 1%) --
# without them the model never sees a wall as long as the frame and cuts long real walls short
# v26: the margins as on real plans (sides 0-4% / 4-10% / 10-20% / >20% of the long side: real 33 / 27 / 32 / 8%,
# v25 16 / 27 / 36 / 21%, v26 32 / 28 / 29 / 11: real plans hug the frame more, and long walls near the edge came
# out short). P_TIGHT 0.55 -> 0.6, the tight margin 1-5% -> 1-2.5%, short side 0.6-1 -> 0.85-1, loose sides 0.6-1 -> 0.7-1
TIGHT_MARGIN = (0.01, 0.025)  # margin of a tight plan, share of the frame
TIGHT_SHORT = (0.85, 1.0)  # the short side of a tight plan, share of the frame
LOOSE_MARGIN = (0.06, 0.16)  # margin of the other plans, share of the frame
LOOSE_SIDE = (0.7, 1.0)  # their sides, share of the frame inside the margins
P_THICK = 0.2  # v24: share of plans with thick outer walls, 14..26 px x PX (up to 0.04 of the side); real labels: p99
# thickness 0.035 of the side and 0.55% thick AND long walls, synthetic v20: p99 0.020 and none -- such walls got cut
ROBE_TEXT = ["ROBE", "LINEN", "W.I.R.", "CUPBOARD", "CL", "WARDROBE", "PANTRY", "BIR", "ROBE/LINEN", "LIN"]
# v27 (docs/adr/0007): real furniture / fixtures cut from hand-labelled real plans (tools/stamps_furniture.py), pasted as
# unlabelled background instead of a procedural symbol in P_FURN_STAMP of the pieces; a folder that is not there (a
# clone without the internal sets) is skipped with one line of warning: procedural pieces only
FURN_DIR = "stamps_furniture_internal"
P_FURN_STAMP = 0.5
FURN_SCALE = (1.2, 1.9)  # stamps come from 640 px plans, the canvas is 1024 (x PX): about 1.6 x
_FURN = None
# v25: share of the outline corners cut by a chamfer (0.45 and at least one per plan up to v24: 19% of the walls and
# windows were tilted, while real plans are drawn along the axes and the model learnt the right-angle corner poorly)
P_CHAMFER = 0.15
# v29: share of plans with a short corridor ending in an empty passage between two door swings (add_hall_passage);
# 0 == off, the output then is byte-identical to v28
P_HALL = 0.35
# v29: share of plans with technical-drawing dimensions (dimensions(): chains in tiers, extension lines, axis bubbles,
# leaders); 0 == the single top / right dimension line of v28 and before
P_DIMS = 0.6
# v29: share of plans whose rooms have their own floor tones (floor_fills(): the tone changes in the door gaps)
P_FLOOR = 0.4
# v30: share of the outer walls with an empty (unlabelled) gap, as inner walls have; 0 == none, as up to v29
P_EMPTY_OUTER = 0.0
# v30 (docs/adr/0008): pillars never hollow -- a square outline is a furniture box (unlabelled); False == as up to v29
PILLARS_FILLED = True
# v41 (docs/adr/0028 R16): share of plans with a row of free-standing pillars -- equal filled squares on one line with
# nothing between them, each a wall of its own; v40d2 put a wall between two such pillars of a real carport
P_PILLAR_ROW = 0.35
# v41 (docs/adr/0028 R17): the thickest wall, px on the canvas, a group of walls may have to be drawn "hollow" (an empty
# outline). No draughtsman leaves a thick long wall empty; v40 drew hollow walls up to 36 px thick
HOLLOW_T_MAX = 8
# v41 (docs/adr/0028 R18): share of plans with unlabelled outlined strips glued along the face of a filled wall (a
# shelf, a counter, a closet rod): an empty outline pressed to a filled wall is never a wall
P_WALL_STRIP = 0.4
# v41 (docs/adr/0028 R19): share of plans drawn as a sheet that does not fill the frame -- its edge, its shadow and
# the clips on it against a background; v40d2 found walls along the edges of photographed and scanned sheets
P_SHEET = 0.3
# v41 (docs/adr/0028 R20): share of plans drawn as a small picture blown up -- a Gaussian blur of 1..2.5 px or a
# downscale to 0.3..0.5 with JPEG and back. v40d2 lost a quarter of the windows there, a wall over half of the lost
P_SOFT = 0.25
# v37 (docs/adr/0017): share of plans with "hollow-piers" walls (outlined, filled at the junctions and the jambs, as
# on many real plans that v36 missed); 0 == none, as up to v36
P_PIERS = 0.25
# v38 (docs/adr/0022): share of plans with tiled floors -- a grey grid on a white / light floor right up to the walls
# (wet rooms, kitchens, dining), as on example5 of the viewer pool, where the tiles cost 4-7 walls; 0 == none
P_TILES = 0.3
# v38 (docs/adr/0023): share of plans whose door jambs are drawn as small outlined WHITE blocks across the wall line
# (door frames, as on example4 of the viewer pool); 0 == none
P_JAMBS = 0.3
# v38 (docs/adr/0024): share of plans with clutter pressed to the walls -- room names set against a wall face
# (touching it, cut by the wall), furniture flush in rooms down to closet size (example4: the word "Closet" on the
# closet wall costs the closet door and wall, the bath fixtures the bath wall); 0 == as up to v37
P_CLUTTER = 0.3
# v39 (docs/adr/0025): share of NORMAL (not dense) plans with closets -- a strip 18..45 px (x PX) deep cut off a room
# by an inner wall of the plan's own thickness, split into 1..3 cells (closet, bath, storage), each cell with a door in
# its front mostly; up to v38 only the dense plans (thin walls) had small rooms; 0 == none
P_CLOSETS = 0.5
# v40 (docs/adr/0028): furniture drawn by the rules of real drawings (furnish()): one-pixel lines at any scale, real
# pieces thinned to one pixel; a closed outline that no wall and no door zone cuts; at a wall it stands at the wall's
# FACE; where it stands follows its kind; never narrower than two wall thicknesses; a fill is rare, light and
# outlined, lighter than the walls; floors lighter than the walls. The walls' look is chosen before anything is drawn
# under them (the filled furniture of v30..v39, any tone up to wall-dark, is gone)
_WLOOK = None  # the walls' look of the current plan -- fill tones, ink, median and largest thickness
# v30: as many empty unlabelled gaps as labelled ones (balance_empty()); False == as up to v29
GAP_BALANCE = True
# v30 (docs/adr/0008): look-alikes -- unlabelled drawings that resemble a class -- counted per plan (_LOOK, filled by
# every place that draws one; counting draws no random numbers) and, with LOOK_BALANCE, topped up to the number of
# labelled objects of that class (balance_lookalikes())
LOOK_BALANCE = True
# v32: share of plans with a garage front (add_garage_front()); 0 == none, as up to v31
P_GARAGE = 0.35
GARAGE_T = 7  # px (x PX): the thinnest wall on which a line along a face is not a line along the axis
# v34: share of plans with a solid thin patio / porch outline outside the plan (distract()); 0 == none
P_PATIO = 0.3
# v36 (docs/adr/0016): share of DENSE plans -- many small rooms (subdivide(): 8..30 instead of up to 4), thin walls
# (outer 4..9 px, inner from 2.5), openings scaled down by _DK; 0 == none, the output then is as up to v35
P_DENSE = 0.4
_CLUTTER = False  # the current plan has clutter against the walls (P_CLUTTER)
_DK = 1.0  # scale of the opening lengths of the current plan: 1 == as ever, 0.45..0.7 on a dense plan
_LOOK = {}


def _look(cls, n=1):
    _LOOK[cls] = _LOOK.get(cls, 0) + n


# v30: negative pieces (tools/neg_review.py cut) pasted in P_NEG of the plans; a folder that is not there is skipped
NEG_DIR = "negatives_internal/pool_v28s3/pieces"
# v35 (docs/adr/0008): classes whose negative pieces are left out ("wall": the pieces a checkpoint took for a wall are
# mostly pairs of thin lines -- which is also how a thin partition is drawn)
NEG_SKIP = ("wall",)
P_NEG = 0.5
_NEG = None
P_BOUNDARY = 0.0  # open-plan dashed boundaries as "opening" -- off (not decided whether they are openings)
CATS = ["wall", "window", "door", "door2", "opening", "door-s", "door-f"]
# wall fills, one per plan (inner walls their own in MIX_STYLES of the plans); every wall label carries its "style"
# (docs/adr/0007: "grey" without an outline is new in v27, "grey-framed" is the "grey" of v26 and before)
WALL_STYLES = ["solid", "grey", "grey-framed", "hollow", "hatched"]
ROOM_NAMES = ["Kitchen", "Living room", "Bedroom", "Bath", "WC", "Hall", "Dining", "Store", "Closet", "Office",
              "Foyer", "Laundry", "Master bedroom", "Bedroom 2", "Entry", "Pantry", "Garage", "Study"]


# ... geometry ..........................................................................................

def unit(v):
    n = math.hypot(v[0], v[1])
    return (v[0] / n, v[1] / n) if n else (0.0, 0.0)


def seg_rect(p0, p1, t, e0=0.0, e1=0.0, a=None, b=None, n0=None, n1=None):
    """4 corners of the rectangle along p0->p1: along-axis [a, b] (default: [-e0, len + e1]),
    normal-axis [n0, n1] (default: [-t/2, t/2])"""
    u = unit((p1[0] - p0[0], p1[1] - p0[1]))
    n = (-u[1], u[0])
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    a = -e0 if a is None else a
    b = ln + e1 if b is None else b
    n0 = -t / 2 if n0 is None else n0
    n1 = t / 2 if n1 is None else n1
    pts = []
    for s, q in ((a, n0), (b, n0), (b, n1), (a, n1)):
        pts.append((p0[0] + u[0] * s + n[0] * q, p0[1] + u[1] * s + n[1] * q))
    return pts


def at(p0, p1, s, q=0.0):
    u = unit((p1[0] - p0[0], p1[1] - p0[1]))
    return p0[0] + u[0] * s - u[1] * q, p0[1] + u[1] * s + u[0] * q


def is_tilted(p0, p1):
    return abs(p1[0] - p0[0]) > 1 and abs(p1[1] - p0[1]) > 1


class Wall:
    def __init__(self, p0, p1, t, e0=0.0, e1=0.0, outer=False):
        self.p0, self.p1, self.t, self.e0, self.e1, self.outer = p0, p1, t, e0, e1, outer
        self.len = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        self.cuts = []  # (a, b, kind, side, hinge) along the wall, kind in window/door/door2
        self.blocked = []  # (a, b): junctions with other walls, no opening there
        self.pillar = False

    def free(self, a, b, margin):
        if a < margin or b > self.len - margin:
            return False
        return all(b + margin <= c[0] or a >= c[1] + margin for c in self.cuts + self.blocked)

    def free_edges(self, a, b, edge, gap):
        """like free(), but the distance to other cuts may be as small as gap (piers between openings)"""
        if a < edge or b > self.len - edge:
            return False
        return all(b + gap <= c[0] or a >= c[1] + gap for c in self.cuts) and \
            all(b + edge <= c[0] or a >= c[1] + edge for c in self.blocked)

    def project(self, p):
        """-> (along, distance) of point p to this wall's axis"""
        u = unit((self.p1[0] - self.p0[0], self.p1[1] - self.p0[1]))
        dx, dy = p[0] - self.p0[0], p[1] - self.p0[1]
        return dx * u[0] + dy * u[1], abs(-dx * u[1] + dy * u[0])


def block_junctions(walls):
    """an opening never sits on the spot where another wall joins (as on real plans)"""
    for wl in walls:
        for other in walls:
            if other is wl:
                continue
            for p in (other.p0, other.p1):
                s, d = wl.project(p)
                if d < wl.t / 2 + other.t and -other.t <= s <= wl.len + other.t:
                    wl.blocked.append((s - other.t / 2 - 2, s + other.t / 2 + 2))


# ... plan layout ........................................................................................

def outer_polygon(x0, y0, x1, y1, rnd):
    """clockwise polygon (image coords) of a rectangle with chamfered corners and an optional bay;
    returns the points and the "straight" spans of every side usable for inner walls"""
    w, h = x1 - x0, y1 - y0
    ch = {}
    for corner in ("tl", "tr", "br", "bl"):
        if rnd.random() < P_CHAMFER:
            big = rnd.random() < 0.3
            c = rnd.uniform(0.25, 0.45) * min(w, h) if big else rnd.uniform(0.08, 0.2) * min(w, h)
            ang = rnd.choice([45, 45, 45, 30, 60])
            ch[corner] = (c, c * math.tan(math.radians(ang)))  # (along x, along y)
    for k, (cx, cy) in list(ch.items()):  # keep the polygon valid
        ch[k] = (min(cx, w * 0.45), min(cy, h * 0.45))
    g = lambda k: ch.get(k, (0.0, 0.0))  # noqa: E731
    top = [(x0 + g("tl")[0], y0), (x1 - g("tr")[0], y0)]
    right = [(x1, y0 + g("tr")[1]), (x1, y1 - g("br")[1])]
    bottom = [(x1 - g("br")[0], y1), (x0 + g("bl")[0], y1)]
    left = [(x0, y1 - g("bl")[1]), (x0, y0 + g("tl")[1])]
    sides = {"top": top, "right": right, "bottom": bottom, "left": left}
    bay = None
    if rnd.random() < 0.4:  # bay: a trapezoid sticking out of the middle of one side
        side = rnd.choice(list(sides))
        a, b = sides[side]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        if ln > 120:
            bw = rnd.uniform(0.3, 0.6) * ln
            s0 = rnd.uniform(0.15 * ln, ln - bw - 0.15 * ln)
            depth = rnd.uniform(0.25, 0.45) * bw
            ang = math.radians(rnd.choice([45, 45, 60]))
            k = depth / math.tan(ang)
            # clockwise polygon in image coords: at()'s positive normal points inside, so outside is -depth
            pa, pb = at(a, b, s0), at(a, b, s0 + bw)
            qa, qb = at(a, b, s0 + k, -depth), at(a, b, s0 + bw - k, -depth)
            bay = (side, s0, s0 + bw)
            sides[side] = [a, pa, qa, qb, pb, b]
    pts = []
    for side in ("top", "right", "bottom", "left"):
        pts += sides[side]
    clean = [pts[0]]  # drop duplicates (zero chamfer)
    for p in pts[1:] + [pts[0]]:
        if math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) > 1.5:
            clean.append(p)
    if math.hypot(clean[-1][0] - clean[0][0], clean[-1][1] - clean[0][1]) < 1.5:
        clean.pop()
    straight = {"top": (top[0][0], top[1][0]), "bottom": (bottom[1][0], bottom[0][0]),
                "left": (left[1][1], left[0][1]), "right": (right[0][1], right[1][1])}
    if bay:  # inner walls must not end in the bay opening
        side, s0, s1 = bay
        a = sides[side][0]
        if side in ("top", "bottom"):
            lo, hi = sorted((at(sides[side][0], sides[side][-1], s0)[0], at(sides[side][0], sides[side][-1], s1)[0]))
            straight[side] = (straight[side], (lo, hi))
        else:
            lo, hi = sorted((at(sides[side][0], sides[side][-1], s0)[1], at(sides[side][0], sides[side][-1], s1)[1]))
            straight[side] = (straight[side], (lo, hi))
    return clean, straight


def _span(v):
    """straight span of a side, optionally with a forbidden (bay) interval"""
    if isinstance(v[0], tuple):
        return v[0], v[1]
    return v, None


def pick_coord(span_a, span_b, margin, rnd, tries=20):
    (a0, a1), bad_a = _span(span_a)
    (b0, b1), bad_b = _span(span_b)
    lo, hi = max(a0, b0) + margin, min(a1, b1) - margin
    for _ in range(tries):
        if hi <= lo:
            return None
        v = rnd.uniform(lo, hi)
        if any(bad and bad[0] - margin < v < bad[1] + margin for bad in (bad_a, bad_b)):
            continue
        return v
    return None


def miter_ext(prev_p, p, next_p, t):
    """extension of both walls at vertex p so that their outer corners meet (miter)"""
    u0 = unit((p[0] - prev_p[0], p[1] - prev_p[1]))
    u1 = unit((next_p[0] - p[0], next_p[1] - p[1]))
    cos = max(-1.0, min(1.0, u0[0] * u1[0] + u0[1] * u1[1]))
    phi = math.acos(cos)  # turn angle
    return t / 2 * math.tan(phi / 2)


def subdivide(rooms, walls, poly, box, t_in, t_out, rnd):
    """v36: split the rooms further, the biggest first, until there are 8..30 of them or nothing splits: a wall
    across a room, T-joined at both ends; 1 in 5 is a stub from one side only (the room stays one). A wall ending
    on the plan's bounding box must end on the outline itself (not in a chamfer, not across a bay)."""
    x0, y0, x1, y1 = box
    target, side_min = rnd.randint(8, 30), rnd.uniform(26, 44)
    dead = set()

    def end_ok(q):
        on_box = min(abs(q[0] - x0), abs(q[0] - x1), abs(q[1] - y0), abs(q[1] - y1)) < 1e-6
        d = cv2.pointPolygonTest(np.array(poly, np.float32), (float(q[0]), float(q[1])), True)
        return abs(d) <= 1.5 if on_box else d > 1.5

    def ext(q):  # how far a wall end reaches into the wall it joins
        on_box = min(abs(q[0] - x0), abs(q[0] - x1), abs(q[1] - y0), abs(q[1] - y1)) < 1e-6
        return (t_out if on_box else t_in) / 2

    for _ in range(300):
        live = [r for r in rooms if r not in dead]
        if len(rooms) >= target or not live:
            break
        live.sort(key=lambda r: -(r[2] - r[0]) * (r[3] - r[1]))
        r = live[0] if rnd.random() < 0.6 else rnd.choice(live[:3])
        rx0, ry0, rx1, ry1 = r
        rw, rh = rx1 - rx0, ry1 - ry0
        vert = rw > rh * rnd.uniform(0.8, 1.25)  # a wall across the longer side, mostly
        span = rw if vert else rh
        if span < 2 * side_min:
            dead.add(r)
            continue
        for _try in range(6):  # a wall that would end in a chamfer or across a bay: another place
            c = (rx0 if vert else ry0) + rnd.uniform(side_min, span - side_min)
            a, b = ((c, ry0), (c, ry1)) if vert else ((rx0, c), (rx1, c))
            if end_ok(a) and end_ok(b):
                break
        else:
            dead.add(r)
            continue
        # a stub: the wall stops in the room, which stays one -- only in a room already small (a stub across the
        # biggest room would end its splitting and leave a hall with all the small rooms in one corner)
        if rw * rh < 9 * side_min * side_min and rnd.random() < 0.3:
            k = rnd.uniform(0.25, 0.6)
            if rnd.random() < 0.5:
                b = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
                walls.append(Wall(a, b, t_in, ext(a), 0.0))
            else:
                a = (b[0] + (a[0] - b[0]) * k, b[1] + (a[1] - b[1]) * k)
                walls.append(Wall(a, b, t_in, 0.0, ext(b)))
            dead.add(r)
            continue
        walls.append(Wall(a, b, t_in, ext(a), ext(b)))
        rooms.remove(r)
        rooms += [(rx0, ry0, c, ry1), (c, ry0, rx1, ry1)] if vert else [(rx0, ry0, rx1, c), (rx0, c, rx1, ry1)]


def make_plan(rnd, dense=False):
    if rnd.random() < P_TIGHT:  # the long side spans 0.9..0.98 of the frame
        m = rnd.uniform(*TIGHT_MARGIN) * SIZE
        long_, short_ = rnd.uniform(0.92, 1.0) * (SIZE - 2 * m), rnd.uniform(*TIGHT_SHORT) * (SIZE - 2 * m)
        w, h = (long_, short_) if rnd.random() < 0.5 else (short_, long_)
    else:
        m = rnd.uniform(*LOOSE_MARGIN) * SIZE
        w = rnd.uniform(*LOOSE_SIDE) * (SIZE - 2 * m)
        h = rnd.uniform(*LOOSE_SIDE) * (SIZE - 2 * m)
    x0 = rnd.uniform(m, SIZE - m - w)
    y0 = rnd.uniform(m, SIZE - m - h)
    x1, y1 = x0 + w, y0 + h
    if dense:  # thin walls all over: a big drawing of a whole floor, seen small
        t_out = rnd.uniform(4, 9)  # in canvas pixels: PX is below 1 on a dense plan
        t_in = max(2.5, t_out * rnd.uniform(0.5, 0.8))
    elif rnd.random() < P_THICK:  # thick outer walls, inner ones much thinner (as on real plans)
        t_out = rnd.uniform(14, 26) * PX
        t_in = max(3.0 * PX, t_out * rnd.uniform(0.25, 0.6))
    else:
        t_out = rnd.uniform(4, 13) * PX
        t_in = max(3.0 * PX, t_out * rnd.uniform(0.45, 0.8))
    poly, straight = outer_polygon(x0, y0, x1, y1, rnd)
    walls = []
    n = len(poly)
    for i in range(n):
        p_prev, p, q, q_next = poly[i - 1], poly[i], poly[(i + 1) % n], poly[(i + 2) % n]
        walls.append(Wall(p, q, t_out, miter_ext(p_prev, p, q, t_out), miter_ext(p, q, q_next, t_out), outer=True))
    # inner walls: one full-height vertical, then partial horizontals on both sides
    rooms = []
    vx = pick_coord(straight["top"], straight["bottom"], 0.25 * w * 0.5 + 20, rnd)
    if vx is not None and rnd.random() < 0.9:
        walls.append(Wall((vx, y0), (vx, y1), t_in, t_out / 2, t_out / 2))
        for xa, xb, side in ((x0, vx, "left"), (vx, x1, "right")):
            if rnd.random() < 0.75:
                hy = pick_coord(straight[side], straight[side], 40, rnd)
                if hy is not None:
                    if side == "left":
                        walls.append(Wall((xa, hy), (xb, hy), t_in, t_out / 2, t_in / 2))
                    else:
                        walls.append(Wall((xa, hy), (xb, hy), t_in, t_in / 2, t_out / 2))
                    rooms += [(xa, y0, xb, hy), (xa, hy, xb, y1)]
                    continue
            rooms.append((xa, y0, xb, y1))
    else:
        rooms.append((x0, y0, x1, y1))
    if dense:
        subdivide(rooms, walls, poly, (x0, y0, x1, y1), t_in, t_out, rnd)
    elif P_CLOSETS and rnd.random() < P_CLOSETS:  # no random number drawn when off
        add_closets(rooms, walls, poly, (x0, y0, x1, y1), t_in, t_out, rnd)
    # inner 45-degree corner walls (closets, cut corners) inside a room: 135-degree junctions with straight walls
    for (rx0, ry0, rx1, ry1) in list(rooms):
        if rnd.random() < 0.3 and min(rx1 - rx0, ry1 - ry0) > 120:
            c = rnd.uniform(0.2, 0.4) * min(rx1 - rx0, ry1 - ry0)
            cx, cy = rnd.choice([(rx0, ry0, ), (rx1, ry0), (rx1, ry1), (rx0, ry1)])
            sx = 1 if cx == rx0 else -1
            sy = 1 if cy == ry0 else -1
            p, q = (cx + sx * c, cy), (cx, cy + sy * c)
            if inside(poly, p, 3) and inside(poly, q, 3):
                walls.append(Wall(p, q, t_in, t_in / 2, t_in / 2))
    return poly, walls, rooms, t_out


def add_closets(rooms, walls, poly, box, t_in, t_out, rnd):
    """v39 (docs/adr/0025): closets in a normal plan -- in 1..2 rooms a strip along one side, 18..45 px (x PX) deep,
    cut off by a full wall of the inner thickness (T-joined at both ends), split by 0..2 short walls into cells; every
    cell becomes a room. A door, sliding door or double door is put into a cell's front wall in 85% of the cells
    (place_openings() then goes around it). A wall ending on the plan's bounding box must end on the outline itself."""
    x0, y0, x1, y1 = box
    pg = np.array(poly, np.float32)

    def end_ok(q):
        on_box = min(abs(q[0] - x0), abs(q[0] - x1), abs(q[1] - y0), abs(q[1] - y1)) < 1e-6
        d = cv2.pointPolygonTest(pg, (float(q[0]), float(q[1])), True)
        return abs(d) <= 1.5 if on_box else d > 1.5

    def ext(q):
        on_box = min(abs(q[0] - x0), abs(q[0] - x1), abs(q[1] - y0), abs(q[1] - y1)) < 1e-6
        return (t_out if on_box else t_in) / 2

    S = SIZE * _DK
    cand = list(rooms)
    rnd.shuffle(cand)
    n_made, n_want = 0, rnd.choice([1, 1, 2])
    for r in cand:
        if n_made >= n_want:
            break
        rx0, ry0, rx1, ry1 = r
        side = rnd.choice(["top", "bottom", "left", "right"])
        vert = side in ("left", "right")  # the front wall runs vertically
        span, across = (ry1 - ry0, rx1 - rx0) if vert else (rx1 - rx0, ry1 - ry0)
        d = rnd.uniform(18, 45) * PX
        if span < 50 * PX or across < d + 60 * PX:
            continue
        c = {"left": rx0 + d, "right": rx1 - d, "top": ry0 + d, "bottom": ry1 - d}[side]
        a, b = ((c, ry0), (c, ry1)) if vert else ((rx0, c), (rx1, c))
        if not (end_ok(a) and end_ok(b)):
            continue
        front = Wall(a, b, t_in, ext(a), ext(b))
        # the cells: 1..3 along the strip, each at least 25 px (x PX) long
        k = rnd.choice([1, 2, 2, 3])
        while k > 1 and span / k < 25 * PX:
            k -= 1
        cuts = sorted(rnd.uniform(0.25, 0.75) * span / k + i * span / k for i in range(1, k)) if k > 1 else []
        cuts = [min(max(v, 25 * PX), span - 25 * PX) for v in cuts]
        edge = {"left": rx0, "right": rx1, "top": ry0, "bottom": ry1}[side]
        lo = ry0 if vert else rx0
        bounds = [0.0] + cuts + [span]
        for v in cuts:  # a divider from the room side to the front wall
            q0, q1 = ((edge, lo + v), (c, lo + v)) if vert else ((lo + v, edge), (lo + v, c))
            if not end_ok(q0):
                continue
            walls.append(Wall(q0, q1, t_in, ext(q0), t_in / 2))
        rooms.remove(r)
        rest = {"left": (c, ry0, rx1, ry1), "right": (rx0, ry0, c, ry1),
                "top": (rx0, c, rx1, ry1), "bottom": (rx0, ry0, rx1, c)}[side]
        rooms.append(rest)
        cl, ch = min(edge, c), max(edge, c)
        for s0, s1 in zip(bounds, bounds[1:]):
            rooms.append((cl, lo + s0, ch, lo + s1) if vert else (lo + s0, cl, lo + s1, ch))
            if rnd.random() < 0.85:  # the cell's door, inside the cell, clear of the junctions
                m = t_in + 3
                kind = rnd.choices(["door", "door-s", "door2"], [0.6, 0.25, 0.15])[0]
                L = min(rnd.uniform(0.025, 0.06) * S * (1.6 if kind != "door" else 1.0), s1 - s0 - 2 * m)
                if L >= 10 * PX:
                    at = rnd.uniform(s0 + m, s1 - m - L)
                    if kind == "door-s":
                        front.cuts.append((at, at + L, kind, 0, rnd.choice([0, 0, 1, 2])))
                    else:
                        front.cuts.append((at, at + L, kind, rnd.choice([-1, 1]), rnd.choice([0, 1])))
        walls.append(front)
        n_made += 1


def inside(poly, p, margin):
    return cv2.pointPolygonTest(np.array(poly, np.float32), (float(p[0]), float(p[1])), True) > margin


# ... openings ...........................................................................................

def place_openings(walls, rnd):
    block_junctions(walls)
    S = SIZE * _DK  # the lengths of the openings: shares of the frame, smaller on a dense plan (v36)
    for wl in walls:
        if wl.len < 3 * wl.t + 12:
            continue
        tilted = is_tilted(wl.p0, wl.p1)
        tries = 0
        n_win = 0
        if wl.outer:
            n_win = rnd.choice([0, 1, 1, 2, 3]) if not tilted else rnd.choice([0, 1, 1, 2])
        for _ in range(n_win):
            for tries in range(10):
                # small windows (6..22 px) more often, on tilted walls too
                L = rnd.uniform(0.035, 0.17) * S if rnd.random() < 0.75 else rnd.uniform(6, 22) * PX
                a = rnd.uniform(0, wl.len - L)
                if wl.free(a, a + L, wl.t + 3):
                    wl.cuts.append((a, a + L, "window"))
                    # pier -- a short, almost square piece of wall between two windows
                    if rnd.random() < 0.35:
                        pier = rnd.uniform(0.7, 1.8) * wl.t
                        L2 = rnd.uniform(0.035, 0.12) * S if rnd.random() < 0.6 else rnd.uniform(6, 22) * PX
                        a2 = a + L + pier
                        if wl.free_edges(a2, a2 + L2, wl.t + 3, gap=pier * 0.9):
                            wl.cuts.append((a2, a2 + L2, "window"))
                    break
        p_door = 0.15 if wl.outer else 0.75
        if tilted and wl.outer:
            p_door *= 1.5
        elif tilted:  # short inner corner walls: a door would eat almost all of the wall
            p_door = 0.25 if wl.len > 0.2 * S else 0.0
        if rnd.random() < p_door:
            # door2 often and small too, 40% of them bi-fold
            # (hinge field == 2); 30% of single doors small (16..29 px)
            double = rnd.random() < 0.35
            for tries in range(10):
                if double:
                    L = rnd.uniform(0.055, 0.15) * S
                    hinge = 2 if rnd.random() < 0.25 else 0
                else:
                    L = rnd.uniform(0.025, 0.045) * S if rnd.random() < 0.3 else rnd.uniform(0.045, 0.08) * S
                    hinge = rnd.choice([0, 1])
                # partially open swing doors (single 35%, double 50%): the opening angle (20..70
                # degrees) and "no arc" (30%) are packed into the hinge field, see door_code()
                if hinge != 2 and rnd.random() < (0.5 if double else 0.35):
                    mode = 1 if rnd.random() < 0.3 else 0
                    if double and mode == 0 and rnd.random() < P_DOOR2_SWEEP:
                        mode = rnd.choice([2, 3])
                    hinge += 100 * rnd.randint(20, 70) + 10000 * mode
                if wl.len - L <= 0:
                    continue
                a = rnd.uniform(0, wl.len - L)
                if wl.free(a, a + L, wl.t + 3):
                    kind = "door2" if double else "door"
                    side = rnd.choice([-1, 1])
                    wl.cuts.append((a, a + L, kind, side, hinge))
                    # sidelights: narrow windows right next to an (entry) door, through a narrow pier
                    if (wl.outer or rnd.random() < 0.1) and rnd.random() < P_SIDELIGHT:
                        pier = rnd.uniform(0.3, 1.0) * wl.t
                        lw_ = max(6 * PX, rnd.uniform(0.25, 0.5) * L)
                        sides = [-1, 1] if rnd.random() < 0.6 else [rnd.choice([-1, 1])]
                        for sgn in sides:
                            s0 = a - pier - lw_ if sgn < 0 else a + L + pier
                            if wl.free_edges(s0, s0 + lw_, wl.t + 3, gap=pier * 0.9):
                                wl.cuts.append((s0, s0 + lw_, "window"))
                    # a second double door through a narrow pier (French doors in a row): a
                    # partially open door2 next to another one is still two door2, not a folding door
                    if double and hinge != 2 and rnd.random() < 0.4:
                        pier = rnd.uniform(0.6, 1.6) * wl.t
                        a2 = a + L + pier
                        h2 = hinge if hinge >= 100 else hinge + 100 * rnd.randint(25, 60)
                        if wl.free_edges(a2, a2 + L, wl.t + 3, gap=pier * 0.9):
                            wl.cuts.append((a2, a2 + L, "door2", side, h2))
                    break
        # opening = dashed doorless passage, mostly in inner walls
        # an EMPTY passage -- the wall just stops, nothing is drawn in the gap, NOT annotated (docs/adr/0001: only a
        # dashed line in a gap is "opening"). Placed before the dashed openings so the inner walls still have room.
        # v30 (d0a981...jpg): an empty gap in an OUTER wall was never drawn, so every outer gap was a window or a door
        p_empty = P_EMPTY_OUTER if wl.outer else (0.45 if not tilted else 0.15)
        if rnd.random() < p_empty:
            for tries in range(10):
                L = rnd.uniform(0.045, 0.2) * S
                if wl.len - L <= 0:
                    continue
                a = rnd.uniform(0, wl.len - L)
                if wl.free(a, a + L, wl.t + 3):
                    wl.cuts.append((a, a + L, "empty", 0, 0))
                    break
        p_open = 0.15 if wl.outer else (0.75 if not tilted else 0.35)
        for k in range(2):  # a second opening on the same wall sometimes
            if rnd.random() >= (p_open if k == 0 else 0.3 * p_open):
                break
            for tries in range(10):
                L = rnd.uniform(0.035, 0.13) * S
                if wl.len - L <= 0:
                    continue
                a = rnd.uniform(0, wl.len - L)
                if wl.free(a, a + L, wl.t + 3):
                    wl.cuts.append((a, a + L, "opening", 0, 0))
                    break
        # door-s (sliding / pocket), mostly in inner walls (closets, robes), sometimes outer (patio
        # doors -- exactly where the model confuses them with windows); hinge field = drawing style 0/1/2
        # v18: ~3x more often (real labels: 1 door-s per 9 windows; v17 synthetic: 1 per 26); inner walls get long
        # wardrobe / linen sliders (style 3: 2..4 leaves + a ROBE / LINEN label next to them)
        p_slide = 0.2 if wl.outer else (0.45 if not tilted else 0.1)
        if rnd.random() < p_slide:
            robe = not wl.outer and not tilted and rnd.random() < 0.45
            for tries in range(10):
                L = rnd.uniform(0.1, 0.3) * S if robe else rnd.uniform(0.055, 0.2) * S
                if wl.len - L <= 0:
                    continue
                a = rnd.uniform(0, wl.len - L)
                if wl.free(a, a + L, wl.t + 3):
                    wl.cuts.append((a, a + L, "door-s", 0, 3 if robe else rnd.choice([0, 0, 1, 2])))
                    break
        wl.cuts = [c if len(c) == 5 else c + (0, 0) for c in wl.cuts]
        wl.cuts.sort()
    # open-plan boundaries -- an inner straight wall without other openings and without walls
    # joining it in the middle becomes a dashed line across the room (hinge field 1 = boundary style), annotated as
    # "opening" over its whole length between the walls it joins
    n_open = 0
    for wl in walls:
        if n_open >= 2 or wl.outer or wl.pillar or is_tilted(wl.p0, wl.p1) or wl.cuts or wl.len < 0.15 * S:
            continue
        a, b = wl.t * 0.6, wl.len - wl.t * 0.6
        if any(c0 < b and c1 > a for c0, c1 in wl.blocked if c0 > wl.t * 1.5 and c1 < wl.len - wl.t * 1.5):
            continue
        # OFF by default (P_BOUNDARY = 0): not decided whether an open-plan boundary is an "opening".
        if rnd.random() < P_BOUNDARY:
            wl.cuts = [(a, b, "opening", 0, 1)]
            n_open += 1


def add_garage_front(walls, rnd):
    """v32 (docs/adr/0012, 2.jpeg): a garage front -- 1..3 wide bays in an outer wall with short piers between them,
    in each bay one thin line along a wall face (the overhead door), or nothing. NOT annotated: v31s3m found windows
    there. Told from a window by the shape: a bay is wider than any window (>= 0.18 of the side against <= 0.17), its
    line runs along a face, a window's single line along the axis. Runs before place_openings(), so the windows and
    doors go around it. The hinge field of the "empty" cut: 2 / 3 = the door line on the +/- face, 0 = no line."""
    block_junctions(walls)  # no bay over the spot where an inner wall joins
    # v34: thick walls only, bays from 0.08 of the side. The real bays (2.jpeg, 3.jpeg) are 0.09-0.12 wide -- window
    # size -- so the width cannot tell them from a window; the line on a FACE can, against a window's line on the axis,
    # and only where the wall is thick enough to show which of the two it is
    cand = [w for w in walls if w.outer and not is_tilted(w.p0, w.p1) and w.len > 0.25 * SIZE and w.t >= GARAGE_T * PX]
    rnd.shuffle(cand)
    done = False
    for wl in cand:
        for tries in range(8):
            n = rnd.choice([1, 2, 2, 3])
            L = rnd.uniform(0.08, 0.3) * SIZE
            pier = rnd.uniform(0.6, 2.5) * wl.t
            total = n * L + (n - 1) * pier
            if total > wl.len - 2 * (wl.t + 6):
                continue
            a = rnd.uniform(wl.t + 6, wl.len - total - wl.t - 6)
            if not wl.free(a, a + total, wl.t + 3):
                continue
            line = rnd.choice([2, 2, 3, 3, 2, 3, 0])  # one look for the whole front
            for k in range(n):
                a0 = a + k * (L + pier)
                wl.cuts.append((a0, a0 + L, "empty", 0, line))
            done = True
            break
        if done:
            break
    for w in walls:  # place_openings() finds the junctions itself
        w.blocked = []
    return done


def balance_empty(walls, rnd):
    """v30 (docs/adr/0008): as many EMPTY (unlabelled) gaps as labelled ones, outer and inner walls apart -- up to v29
    one empty gap per ~20 labelled, none in outer walls, so any gap read as a window or a door. Their lengths are
    drawn from the labelled gaps of the same group; they get no symbol, only what the floor tones and thresholds give
    them (floor_fills: an inner empty gap may get a threshold line, an outer one never -- a line in an outer gap is
    a window)."""
    for outer in (True, False):
        group = [w for w in walls if w.outer == outer and not w.pillar and w.len >= 3 * w.t + 12]
        lens = [c[1] - c[0] for w in group for c in w.cuts if c[2] != "empty"]
        need = len(lens) - sum(1 for w in group for c in w.cuts if c[2] == "empty")
        for _ in range(max(0, need) * 6):
            if need <= 0 or not group:
                break
            wl = rnd.choice(group)
            L = rnd.choice(lens) * rnd.uniform(0.8, 1.2)
            if wl.len - L <= 2 * (wl.t + 3):
                continue
            a = rnd.uniform(0, wl.len - L)
            if wl.free(a, a + L, wl.t + 3):
                # v34 (docs/adr/0012): with garage fronts on, 3 in 10 of the empty gaps of thick outer walls carry the
                # door line on a face too -- the bays of a front alone were a handful against thousands of windows
                line = 0
                if P_GARAGE and outer and wl.t >= GARAGE_T * PX and rnd.random() < 0.3:
                    line = rnd.choice([2, 3])
                wl.cuts.append((a, a + L, "empty", 0, line))
                wl.cuts.sort()
                need -= 1


def _ray_hit(p, d, wl):
    """-> distance along unit direction d from p to the axis of wall wl (extended by its thickness), or None"""
    q, r = wl.p0, (wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1])
    den = d[0] * r[1] - d[1] * r[0]
    if abs(den) < 1e-9:
        return None
    w = (q[0] - p[0], q[1] - p[1])
    t = (w[0] * r[1] - w[1] * r[0]) / den
    s = (w[0] * d[1] - w[1] * d[0]) / den * wl.len
    return t if t > 1 and -wl.t <= s <= wl.len + wl.t else None


def add_hall_passage(walls, poly, rnd):
    """v29 (docs/adr/0007, avito4): a short corridor ending in an EMPTY passage (not annotated), with door swings right
    at its jambs. Two new walls run from an inner wall to the next parallel wall; the gap between them in the first wall
    stays open; each corridor wall carries a door next to the passage, swinging into the corridor. Without it a gap
    between two swings never occurs (0 of 1 511 empty passages in 2 000 plans) and the model puts a door there."""
    cand = [w for w in walls if not w.outer and not w.pillar and not is_tilted(w.p0, w.p1) and w.len > 0.25 * SIZE]
    rnd.shuffle(cand)
    for W in cand:
        for tries in range(6):
            L = rnd.uniform(0.07, 0.14) * SIZE  # the passage = the corridor width between the wall faces
            tj = W.t
            a = rnd.uniform(tj, W.len - L - tj)
            if not W.free(a - tj, a + L + tj, W.t + 3):
                continue
            sgn = rnd.choice([-1, 1])  # corridor side of W
            u = unit((W.p1[0] - W.p0[0], W.p1[1] - W.p0[1]))
            d = (-u[1] * sgn, u[0] * sgn)
            ends = []
            for s in (a - tj / 2, a + L + tj / 2):
                base = at(W.p0, W.p1, s)
                hits = [(t, X) for X in walls if X is not W and not X.pillar for t in [_ray_hit(base, d, X)] if t]
                if not hits:
                    break
                t, X = min(hits, key=lambda h: h[0])
                ends.append((base, t, X))
            if len(ends) < 2 or ends[0][2] is not ends[1][2]:
                continue
            X = ends[0][2]
            uX = unit((X.p1[0] - X.p0[0], X.p1[1] - X.p0[1]))
            D = min(e[1] for e in ends)
            if abs(uX[0] * u[0] + uX[1] * u[1]) < 0.99 or not (1.3 * L < D < 0.7 * SIZE):
                continue
            sx = [X.project(at(W.p0, W.p1, s, sgn * D))[0] for s in (a - tj / 2, a + L + tj / 2)]
            if not all(X.free(s - tj, s + tj, 0) for s in sx):  # never land on a gap of X
                continue
            # nothing else in the corridor: other walls (not W, not X) and every gap / swing
            busy = np.zeros((SIZE, SIZE), np.uint8)
            for wl in walls:
                if wl is not W and wl is not X:
                    cv2.fillPoly(busy, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
                for c0, c1, kind, side, hinge in wl.cuts:
                    pp = door_geom(wl, c0, c1, kind, side, hinge)[0] if kind in ("door", "door2") else \
                        seg_rect(wl.p0, wl.p1, wl.t, a=c0, b=c1)
                    cv2.fillPoly(busy, [ipoly(pp)], 1)
            n0, n1 = sorted((sgn * (W.t / 2 + 2), sgn * (D - X.t / 2 - 2)))
            corridor = seg_rect(W.p0, W.p1, 0, a=a - tj - 2, b=a + L + tj + 2, n0=n0, n1=n1)
            m = np.zeros_like(busy)
            cv2.fillPoly(m, [ipoly(corridor)], 1)
            if (m & busy).any() or not all(inside(poly, p, 2) for p in corridor):
                continue
            with_door = [rnd.random() < 0.85, rnd.random() < 0.85]
            if not any(with_door):
                with_door[rnd.randint(0, 1)] = True
            js = []
            for k, (base, t, _) in enumerate(ends):
                j = Wall(base, (base[0] + d[0] * D, base[1] + d[1] * D), tj, W.t / 2, X.t / 2)
                # the door: next to the passage, swinging into the corridor (towards +u from the first wall, -u from
                # the second); at most 0.48 of the corridor deep, so two facing swings never overlap
                Ld = rnd.uniform(0.35, 0.48) * L
                c0 = W.t / 2 + rnd.uniform(0.3, 1.2) * tj
                if with_door[k] and c0 + Ld < D - X.t / 2 - tj:
                    j.cuts.append((c0, c0 + Ld, "door", -sgn if k == 0 else sgn, rnd.choice([0, 1])))
                js.append(j)
            if not any(j.cuts for j in js):
                continue
            W.cuts.append((a, a + L, "empty", 0, 0))
            W.cuts.sort()
            walls.extend(js)
            return True
    return False


def add_small_walls(walls, rooms, poly, rnd):
    """tiny wall pieces: free-standing pillars (squares, sometimes turned) and
    short stubs sticking out of walls. Added after the openings, never on a door swing or an opening."""
    busy = np.zeros((SIZE, SIZE), np.uint8)
    for wl in walls:
        for a, b, kind, side, hinge in wl.cuts:
            if kind in ("door", "door2"):
                pp, _, _ = door_geom(wl, a, b, kind, side, hinge)
            else:
                pp = seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b)
            cv2.fillPoly(busy, [ipoly(pp)], 1)
    for wl in walls:  # other walls: a pillar or a stub must not touch them (a stub only grows from its parent)
        cv2.fillPoly(busy, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
    busy = cv2.dilate(busy, np.ones((9, 9), np.uint8))
    t_ref = max(w.t for w in walls)

    def ok(rect):
        m = np.zeros_like(busy)
        cv2.fillPoly(m, [ipoly(rect)], 1)
        return not (m & busy).any() and all(inside(poly, p, 2) for p in rect)

    def mark(rect):
        cv2.fillPoly(busy, [ipoly(rect)], 1)

    # pillars: in a row or alone, inside rooms, away from the walls
    if rnd.random() < 0.45:
        size = rnd.uniform(max(5.0 * PX, 0.6 * t_ref), max(8.0 * PX, 2.2 * t_ref))
        ang = rnd.choice([0, 0, 0, 45, 30, 60])
        u = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
        for _ in range(rnd.randint(1, 5)):
            rx0, ry0, rx1, ry1 = rnd.choice(rooms)
            if rx1 - rx0 < 4 * size + 40 * PX or ry1 - ry0 < 4 * size + 40 * PX:
                continue
            c = (rnd.uniform(rx0 + 20 * PX + size, rx1 - 20 * PX - size), rnd.uniform(ry0 + 20 * PX + size, ry1 - 20 * PX - size))
            p0 = (c[0] - u[0] * size / 2, c[1] - u[1] * size / 2)
            p1 = (c[0] + u[0] * size / 2, c[1] + u[1] * size / 2)
            pl = Wall(p0, p1, size)
            pl.pillar = True
            rect = seg_rect(p0, p1, size)
            if ok(rect):
                walls.append(pl)
                mark(rect)
    # v41 (docs/adr/0028 R16): a row of 2..5 equal pillars on a horizontal or a vertical line, 5..20 sizes apart, the
    # strip between them free of walls and openings; inside the outline or outside it (a porch, a carport)
    if rnd.random() < P_PILLAR_ROW:
        size = rnd.uniform(max(5.0 * PX, 0.6 * t_ref), max(8.0 * PX, 1.6 * t_ref))
        edge = 12 + size
        for _ in range(20):
            n = rnd.randint(2, 5)
            step = rnd.uniform(5, 20) * size
            span = (n - 1) * step
            if span > SIZE - 2 * edge:
                continue
            a, b = rnd.uniform(edge, SIZE - edge - span), rnd.uniform(edge, SIZE - edge)
            horiz = rnd.random() < 0.5
            cs = [(a + k * step, b) if horiz else (b, a + k * step) for k in range(n)]
            u = (1, 0) if horiz else (0, 1)
            ends = [((c[0] - u[0] * size / 2, c[1] - u[1] * size / 2), (c[0] + u[0] * size / 2, c[1] + u[1] * size / 2))
                    for c in cs]
            strip = np.zeros_like(busy)
            cv2.fillPoly(strip, [ipoly(seg_rect(ends[0][0], ends[-1][1], size))], 1)
            if (strip & busy).any() or len({inside(poly, c, 0) for c in cs}) != 1:
                continue
            for p0, p1 in ends:
                pl = Wall(p0, p1, size)
                pl.pillar = True
                walls.append(pl)
                mark(seg_rect(p0, p1, size))
            break
    # stubs: a short piece of wall (1..3.5 thicknesses) sticking out of a wall into the room
    for _ in range(rnd.randint(0, 4)):
        parent = rnd.choice(walls)
        if parent.len < 4 * parent.t + 20 * PX:
            continue
        s = rnd.uniform(parent.t * 2, parent.len - parent.t * 2)
        t = max(3.0 * PX, parent.t * rnd.uniform(0.5, 1.0))
        if not parent.free(s - t, s + t, 0):
            continue
        ln = max(9.0 * PX, rnd.uniform(1.0, 3.5) * t)
        for sgn in (1, -1) if rnd.random() < 0.5 else (-1, 1):
            base = at(parent.p0, parent.p1, s, sgn * parent.t / 2)
            tip = at(parent.p0, parent.p1, s, sgn * (parent.t / 2 + ln))
            rect = seg_rect(base, tip, t)
            if ok(seg_rect(base, tip, t, a=6)):  # the part off the parent wall (its dilated mask is busy)
                walls.append(Wall(base, tip, t, e0=parent.t / 2))
                mark(rect)
                break


# ... drawing ............................................................................................

def ipoly(pts):
    return np.round(np.array(pts, np.float64)).astype(np.int32)


# ... text: OpenCV Hershey or a real font, one per plan ...................................................

FONT_DIRS = [os.environ.get("SYNTH_FONT_DIR", ""), "/usr/share/fonts", "/usr/local/share/fonts",
             os.path.expanduser("~/.fonts"), "C:/Windows/Fonts"]
# Latin text faces only (no symbols, dingbats, emoji, non-Latin scripts, hairline / italic cuts)
FONT_OK = re.compile(r"(dejavu|liberation|lato|nimbus|c059|p052|urwbookman|urwgothic|notosans-|notoserif-|notomono|"
                     r"arial|times|verdana|tahoma|georgia|calibri|cour|segoeui|consola|ocr)", re.I)
FONT_BAD = re.compile(r"(italic|oblique|bdita|hairline|thin|symbol|emoji|cjk|georgian|d050000l|webdings|wingding)", re.I)
_FONTS = None
_FONT_CACHE = {}
TEXT_FONT = None  # per plan: None == Hershey, otherwise a font file path
# v31 (___41): technical notes in a slanted (italic) hand and in Cyrillic -- the strokes of a slanted line of text run
# like hatching, and v30s3 e010 called such lines walls. Per plan, in P_SLANT / P_CYR of the plans; 0 == as up to v30
P_SLANT = 0.35
P_CYR = 0.3
TEXT_SLANT = 0.0  # per plan: shear of every text (0 == upright)
TEXT_CYR = False  # per plan: every text in Cyrillic letters (a TrueType face with Cyrillic)
# faces with Cyrillic glyphs among FONT_OK
FONT_CYR = re.compile(r"(dejavu|liberation|arial|times|verdana|tahoma|georgia|calibri|cour|segoeui|consola|notosans-|"
                      r"notoserif-)", re.I)
_LAT = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
_CYR = "\u0430\u0431\u0446\u0434\u0435\u0444\u0433\u0445\u0438\u0439\u043a\u043b\u043c\u043d\u043e\u043f" \
       "\u044f\u0440\u0441\u0442\u0443\u0432\u0448\u0436\u044b\u0437"
_CYR += _CYR.upper()
_TO_CYR = str.maketrans(_LAT, _CYR)


def _txt(txt):
    """the plan's script: Latin letters turned into Cyrillic ones (a letter-for-letter stand-in, not a translation)"""
    return txt.translate(_TO_CYR) if TEXT_CYR else txt


def font_files():
    global _FONTS
    if _FONTS is None:
        fs = set()
        for d in FONT_DIRS:
            if d and os.path.isdir(d):
                for ext in ("ttf", "otf", "TTF", "OTF"):
                    fs.update(glob.glob(f"{d}/**/*.{ext}", recursive=True))
        _FONTS = sorted(f for f in fs if FONT_OK.search(os.path.basename(f)) and
                        not FONT_BAD.search(os.path.basename(f))) if Image is not None else []
    return _FONTS


def _pil_font(path, size):
    k = (path, size)
    if k not in _FONT_CACHE:
        _FONT_CACHE[k] = ImageFont.truetype(path, size)
    return _FONT_CACHE[k]


def _ttf_size(txt, font, sc, thick):
    """real-font pixel size for a Hershey (font, scale): same cap height"""
    (_, h), _ = cv2.getTextSize("H", font, sc, thick)
    return max(6, int(round(h / 0.72)))


def text_size(txt, font, sc, thick):
    """cv2.getTextSize for the plan's text face"""
    txt = _txt(txt)
    if TEXT_FONT is None:
        return cv2.getTextSize(txt, font, sc, thick)
    f = _pil_font(TEXT_FONT, _ttf_size(txt, font, sc, thick))
    x0, y0, x1, y1 = f.getbbox(txt, anchor="ls", stroke_width=max(0, thick - 1))
    return (x1 - x0, -y0), y1


def put_text(img, txt, org, font, sc, ink, thick, line_type=cv2.LINE_AA):
    """cv2.putText with the plan's text face (org = left end of the baseline, as in OpenCV); slanted by TEXT_SLANT"""
    global TEXT_SLANT
    if TEXT_SLANT:  # drawn upright on a patch, sheared about its baseline, laid over the image
        k = TEXT_SLANT
        (tw, th), base = text_size(txt, font, sc, thick)
        pad = 4 + int(k * (th + base))
        ph, pw = th + base + 8, tw + 2 * pad
        patch = np.full((ph, pw), 255, np.uint8)
        TEXT_SLANT = 0.0
        try:
            put_text(patch, txt, (pad, th + 4), font, sc, 0, thick, line_type)
        finally:
            TEXT_SLANT = k
        m = np.float32([[1, -k, k * (th + 4)], [0, 1, 0]])
        patch = cv2.warpAffine(patch, m, (pw, ph), flags=cv2.INTER_LINEAR, borderValue=255)
        x0, y0 = int(org[0]) - pad, int(org[1]) - th - 4
        a, b = max(0, x0), max(0, y0)
        c, d = min(img.shape[1], x0 + pw), min(img.shape[0], y0 + ph)
        if c > a and d > b:
            pt = patch[b - y0:d - y0, a - x0:c - x0].astype(np.float32) / 255
            reg = img[b:d, a:c]
            reg[...] = np.minimum(reg, (ink + (255 - ink) * pt).astype(np.uint8))  # ink where the text is
        return
    txt = _txt(txt)
    if TEXT_FONT is None:
        cv2.putText(img, txt, org, font, sc, ink, thick, line_type)
        return
    f = _pil_font(TEXT_FONT, _ttf_size(txt, font, sc, thick))
    pil = Image.fromarray(img)
    ImageDraw.Draw(pil).text(org, txt, fill=int(ink), font=f, anchor="ls", stroke_width=max(0, thick - 2),
                             stroke_fill=int(ink))
    img[...] = np.asarray(pil)


# ... furniture stamps: real pieces cut by the hand labels (tools/stamps_furniture.py, docs/adr/0007) ..................

def furniture_stamps():
    """[grey image] of the furniture stamps not rejected by eye"""
    global _FURN
    if _FURN is None:
        _FURN = []
        for d in (FURN_DIR or "").split(","):
            if not os.path.isfile(os.path.join(d, "index.json")):
                continue
            for e in json.load(open(os.path.join(d, "index.json"))):
                if e.get("ok") is False:
                    continue
                im = cv2.imread(os.path.join(d, e["file"]), cv2.IMREAD_GRAYSCALE)
                if im is not None:
                    _FURN.append(im)
                    _FURN_CLS.append(e.get("class"))
    return _FURN


_FURN_CLS = []  # the class of every stamp of furniture_stamps(), same order


def _thin(ink):
    """a boolean ink mask thinned to lines one pixel wide (Zhang-Suen): docs/adr/0028 R1 -- a real piece scaled to
    the canvas has lines of two or three pixels and solid bars, real furniture is drawn in one"""
    im = np.pad(ink.astype(np.uint8), 1)
    while True:
        changed = False
        for step in (0, 1):
            p2, p3, p4, p5 = im[:-2, 1:-1], im[:-2, 2:], im[1:-1, 2:], im[2:, 2:]
            p6, p7, p8, p9 = im[2:, 1:-1], im[2:, :-2], im[1:-1, :-2], im[:-2, :-2]
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            b = sum(n.astype(np.int16) for n in nb)
            a = sum(((nb[i] == 0) & (nb[(i + 1) % 8] == 1)).astype(np.int16) for i in range(8))
            if step == 0:
                c = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else:
                c = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            kill = (im[1:-1, 1:-1] == 1) & (b >= 2) & (b <= 6) & (a == 1) & c
            if kill.any():
                im[1:-1, 1:-1][kill] = 0
                changed = True
        if not changed:
            return im[1:-1, 1:-1] > 0


def furniture_stamp(rnd, ink):
    """docs/adr/0028 R1: a random real piece in any of the 8 orientations, scaled to the canvas, then brought to
    one-pixel lines in the plan's furniture ink; returns it with its class (where a piece stands follows its kind,
    R8)"""
    i = rnd.randrange(len(furniture_stamps()))
    im = np.rot90(_FURN[i], rnd.randint(0, 3))
    if rnd.random() < 0.5:
        im = im[:, ::-1]
    sc = rnd.uniform(*FURN_SCALE) * PX
    h, w = im.shape
    im = cv2.resize(np.ascontiguousarray(im), (max(2, round(w * sc)), max(2, round(h * sc))),
                    interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
    P = np.full(im.shape, 255, np.uint8)
    P[_thin(_line_art(im, sc))] = ink
    return P, _FURN_CLS[i]


def _line_art(im, sc):
    """the lines of a scaled real piece as a mask, for _thin(): what is about as dark as its darkest lines (a lighter
    fill and the scan's texture drop out); of a solid area as dark as the lines (a filled sofa) only the rim stays,
    so that it thins to its outline and not to a scribble; specks go"""
    dark = im[im < 200]
    if dark.size < 8:
        return np.zeros(im.shape, bool)
    ink = (im < min(200.0, float(np.percentile(dark, 10)) + (90 if sc < 1 else 60))).astype(np.uint8)
    k = int(round(max(1.0, sc))) + 2
    solid = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    n, cc, st, _ = cv2.connectedComponentsWithStats(solid, 8)
    for j in range(1, n):
        if min(st[j][2], st[j][3]) >= 4 * k:  # an area, not a bar: a bar thins to one line
            ink[cv2.erode((cc == j).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = 0
    n, cc, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    for j in range(1, n):
        if st[j][4] < 6:
            ink[cc == j] = 0
    return ink > 0


def _wall_weight(im, t):
    """docs/adr/0028: does a pasted piece carry a solid stroke in the weight of the plan's walls (as thick as 0.6 of the
    median wall, two thicknesses long)? Such a piece is a wall drawn unlabelled"""
    k = max(3, int(round(0.6 * t)))
    solid = cv2.morphologyEx((im < 215).astype(np.uint8), cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    n, _, st, _ = cv2.connectedComponentsWithStats(solid, 8)
    return any(max(st[j][2], st[j][3]) >= 2 * t and st[j][4] >= 2 * t * t for j in range(1, n))


def negative_pieces():
    """[grey image] of the negative pieces (tools/neg_review.py cut): real drawing fragments a checkpoint mistook for
    a wall / window / door, confirmed by eye"""
    global _NEG
    if _NEG is None:
        _NEG = []
        for d in (NEG_DIR or "").split(","):
            if os.path.isfile(os.path.join(d, "index.json")):
                for e in json.load(open(os.path.join(d, "index.json"), encoding="utf-8")):
                    im = cv2.imread(os.path.join(d, e["file"]), cv2.IMREAD_GRAYSCALE)
                    seen = "door2" if e["seen_as"] == "door-f" else e["seen_as"]
                    if im is not None and seen not in NEG_SKIP:
                        _NEG.append((im, seen))
    return _NEG


def _wall_zone(walls):
    wm = np.zeros((SIZE, SIZE), np.uint8)
    for wl in walls:
        cv2.fillPoly(wm, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
    # 12 px (x PX) clear of every wall: at 4 px (up to v32) the lines of a pasted piece read as the wall going on
    # (v31s3m e050: walls found on them)
    k = 2 * int(round(12 * PX)) + 1
    return cv2.dilate(wm, np.ones((k, k), np.uint8)) > 0


def paste_negatives(lay, walls, rnd, n=None, cls=None, wm=None):
    """v30 (docs/adr/0008): 1..8 negative pieces (n of class cls) anywhere in the frame, unlabelled, turned by 0 / 90
    / 180 / 270 degrees, never touching a wall (a line running on from a wall end would read as an unlabelled wall)"""
    wm = _wall_zone(walls) if wm is None else wm
    pool = [e for e in negative_pieces() if cls is None or e[1] == cls]
    if not pool:
        return 0
    done = 0
    for _ in range(rnd.randint(1, 8) if n is None else n):
        im, seen = rnd.choice(pool)
        im = np.rot90(im, rnd.randint(0, 3))  # never mirrored: mirrored text does not exist on drawings
        sc = rnd.uniform(0.7, 1.5)
        h, w = im.shape
        im = cv2.resize(np.ascontiguousarray(im), (max(2, round(w * sc)), max(2, round(h * sc))),
                        interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
        h, w = im.shape
        if h >= SIZE or w >= SIZE:
            continue
        if _wall_weight(im, _WLOOK["t_med"]):  # v40 (docs/adr/0028 R15): no unlabelled stroke of a wall's weight
            continue
        for _ in range(10):
            x, y = rnd.randint(0, SIZE - w), rnd.randint(0, SIZE - h)
            ink_ = im < 200  # never on a wall, never on another piece or a piece of furniture
            if not (wm[y:y + h, x:x + w] & ink_).any() and not (cv2.dilate(ink_.astype(np.uint8), np.ones(
                    (9, 9), np.uint8)).astype(bool) & (lay[y:y + h, x:x + w] < 200)).any():
                np.minimum(lay[y:y + h, x:x + w], im, out=lay[y:y + h, x:x + w])
                _look(seen)
                done += 1
                break
    return done


PHANTOM_LEN = {"window": (0.035, 0.17), "door": (0.025, 0.08), "door2": (0.055, 0.15), "door-s": (0.055, 0.2),
               "opening": (0.035, 0.13)}


def phantom(lay, walls, rooms, cls, ink, rnd, wm):
    """a symbol of class cls drawn by its own function on an invisible wall inside a room: a swing, a window frame,
    sliding leaves, a dashed line -- with no wall gap it is not the object (a door or a window is a gap in a wall)"""
    t = rnd.choice([w.t for w in walls if not w.pillar])
    for _ in range(10):
        x0, y0, x1, y1 = rnd.choice(rooms)
        L = rnd.uniform(*PHANTOM_LEN[cls]) * SIZE
        mg = 20 * PX + t
        if rnd.random() < 0.5:
            if x1 - x0 < L + 2 * mg or y1 - y0 < 2 * mg + L:
                continue
            x, y = rnd.uniform(x0 + mg, x1 - mg - L), rnd.uniform(y0 + mg + L, y1 - mg - L)
            p0, p1 = (x, y), (x + L, y)
        else:
            if y1 - y0 < L + 2 * mg or x1 - x0 < 2 * mg + L:
                continue
            x, y = rnd.uniform(x0 + mg + L, x1 - mg - L), rnd.uniform(y0 + mg, y1 - mg - L)
            p0, p1 = (x, y), (x, y + L)
        wl = Wall(p0, p1, t)
        side = rnd.choice([-1, 1])
        hinge = 2 if cls == "door2" and rnd.random() < 0.25 else rnd.choice([0, 1]) if cls == "door" else 0
        foot = door_geom(wl, 0, L, cls, side, hinge)[0] if cls in ("door", "door2") else seg_rect(p0, p1, t)
        m = np.zeros(lay.shape, np.uint8)
        cv2.fillPoly(m, [ipoly(foot)], 1)
        if (m.astype(bool) & wm).any():
            continue
        if cls == "window":
            draw_window(lay, wl, 0, L, ink, rnd, rnd.choices([0, 1, 2], [0.55, 0.3, 0.15])[0])
        elif cls == "door-s":
            draw_sliding(lay, wl, 0, L, rnd.choice([0, 0, 1, 2]), ink, rnd)
        elif cls == "opening":
            draw_opening(lay, wl, 0, L, ink, rnd)
        else:
            draw_door(lay, wl, 0, L, cls, side, hinge, ink, 1)
        _look(cls)
        return True
    return False


def balance_lookalikes(lay, walls, rooms, ink, rnd):
    """v30 (docs/adr/0008): every class gets as many look-alikes as it has labelled objects in the plan: walls from
    the negative pieces seen as walls, the gap classes half from their pieces, half as phantom symbols (phantom())"""
    pos = {}
    for kind, _, _ in annotate(walls):
        k = "door2" if kind == "door-f" else kind
        pos[k] = pos.get(k, 0) + 1
    wm = _wall_zone(walls)
    for cls in CATS:
        if cls == "door-f":
            continue
        need = pos.get(cls, 0) - _LOOK.get(cls, 0)
        if need <= 0:
            continue
        if cls == "wall":
            if NEG_DIR:
                paste_negatives(lay, walls, rnd, min(need, 40), "wall", wm)
            continue
        k = paste_negatives(lay, walls, rnd, need // 2, cls, wm) if NEG_DIR else 0
        for _ in range(need - k):
            if not rooms or not phantom(lay, walls, rooms, cls, ink, rnd, wm):
                break


def cut_class(kind, hinge):
    """the label of a cut. Up to v31 a bi-fold door2 (hinge field 2) was "door-f"; since docs/adr/0010 (2026-12-03) it
    is a door2 like the others -- the drawing stays, the class is one"""
    return kind


def render(walls, rooms, poly, rnd):
    global TEXT_FONT
    fonts = font_files()
    TEXT_FONT = rnd.choice(fonts) if fonts and rnd.random() < P_TTF else None
    global TEXT_SLANT, TEXT_CYR
    TEXT_CYR = bool(P_CYR) and rnd.random() < P_CYR and any(FONT_CYR.search(os.path.basename(f)) for f in fonts)
    if TEXT_CYR:  # Hershey has no Cyrillic: a TrueType face that has it
        TEXT_FONT = rnd.choice([f for f in fonts if FONT_CYR.search(os.path.basename(f))])
    TEXT_SLANT = rnd.uniform(0.18, 0.35) if P_SLANT and rnd.random() < P_SLANT else 0.0
    img = np.full((SIZE, SIZE), 255, np.uint8)
    _LOOK.clear()
    for wl in walls:  # empty gaps: outer ones look like windows, inner ones like doors
        for c in wl.cuts:
            if c[2] == "empty":
                _look("window" if wl.outer else "door")
    wall_mask = np.zeros((SIZE, SIZE), np.uint8)
    gap_mask = np.zeros((SIZE, SIZE), np.uint8)
    for wl in walls:
        cv2.fillPoly(wall_mask, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 255, cv2.LINE_8)
        for a, b, *_ in wl.cuts:
            cv2.fillPoly(gap_mask, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 2, a=a, b=b))], 255, cv2.LINE_8)
    wall_mask[gap_mask > 0] = 0
    # v40 (docs/adr/0028 R7): the walls' look is chosen before anything is drawn under them. Wall styles equally
    # likely; piers, stubs and pillars are walls too and get the style of their wall group. In MIX_STYLES of the plans
    # the inner walls (incl. stubs and pillars) get their own style, mostly hollow (two thin lines next to thick filled
    # outer walls, as on many real drawings)
    global _WLOOK
    style, ink, in_style, parts = _pick_wall_look(wall_mask, walls, rnd)
    tones = [rnd.randint(110, 190) if st in ("grey", "grey-framed") else None for _, st in parts]
    fills = [ink if t is None else t for (m, st), t in zip(parts, tones) if st != "hollow" and m.any()]
    if any(w.pillar for w in walls):
        fills.append(ink)
    ts = [w.t for w in walls if not w.pillar]
    _WLOOK = {"tones": fills, "ink": ink, "t_med": float(np.median(ts)), "t_max": float(max(ts))}
    if P_FLOOR and rnd.random() < P_FLOOR:
        floor_fills(img, walls, rooms, poly, rnd)
    if P_TILES and rnd.random() < P_TILES:  # no random draw while off: plans up to v37 unchanged
        tile_floors(img, rooms, poly, rnd)
    decorate(img, rooms, poly, rnd, max(w.t for w in walls if w.outer) / 2)
    distract(img, rooms, poly, gap_mask, rnd)
    furnish(img, walls, rooms, gap_mask, rnd, poly)
    if rnd.random() < P_WALL_STRIP:
        wall_strips(img, walls, gap_mask, lambda w: style if w.outer else in_style, rnd)
    label_doors(img, walls, gap_mask, poly, rnd)
    for wl in walls:  # the fill of every wall, written into its labels (wall subclasses, docs/adr/0007)
        wl.style = style if wl.outer else in_style
    img[wall_mask > 0] = 255  # decoration never shows through walls
    for (mask, st), tone in zip(parts, tones):
        draw_wall_style(img, mask, st, ink, rnd, walls, tone)
    if PILLARS_FILLED:  # v30 (docs/adr/0008): a hollow pillar is the square outline of a furniture box -- fill it
        for wl in walls:
            if wl.pillar and wl.style == "hollow":
                cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, wl.t))], ink, cv2.LINE_8)
                wl.style = "solid"
    if P_JAMBS and rnd.random() < P_JAMBS:  # no random draw while off: plans up to v37 unchanged
        hollow_jambs(img, walls, ink, rnd)
    # window look, one per plan: frame + 1..2 panes (as before), only two thin lines, or one line; in 30% of the
    # plans the windows are drawn lighter than the walls (light grey thin lines in a dark wall)
    win_style = rnd.choices([0, 1, 2], [0.55, 0.3, 0.15])[0]
    win_ink = rnd.randint(110, 190) if rnd.random() < 0.3 else ink
    lw = 1
    for wl in walls:
        for a, b, kind, side, hinge in wl.cuts:
            if kind == "window":
                draw_window(img, wl, a, b, win_ink, rnd, win_style)
            elif kind == "opening":
                if hinge == 1:  # open-plan boundary
                    draw_boundary(img, wl, a, b, ink, rnd)
                else:
                    draw_opening(img, wl, a, b, ink, rnd)
            elif kind == "door-s":
                draw_sliding(img, wl, a, b, hinge, ink, rnd)
            elif kind == "empty":  # nothing drawn in the gap -- but for the door line of a garage bay
                if hinge in (2, 3):
                    q = (wl.t / 2 - 0.5) * (1 if hinge == 2 else -1)
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, a, q)])[0], ipoly([at(wl.p0, wl.p1, b, q)])[0], ink, 1,
                             cv2.LINE_AA)
            else:
                draw_door(img, wl, a, b, kind, side, hinge, ink, lw)
    if rnd.random() < P_SHEET:
        img = sheet_in_air(img, rnd)
    if rnd.random() < P_SOFT:  # R20; the strength is held back on thin walls: a wall stays 1.5 px or more
        t_med = _WLOOK["t_med"]
        if rnd.random() < 0.5:
            img = cv2.GaussianBlur(img, (0, 0), rnd.uniform(1.0, min(2.5, 1.0 + 0.25 * t_med)))
        else:
            k = rnd.uniform(max(0.3, min(0.5, 1.5 / t_med)), 0.5)
            small = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
            small = cv2.imdecode(cv2.imencode(".jpg", small, [cv2.IMWRITE_JPEG_QUALITY, rnd.randint(40, 75)])[1], 0)
            img = cv2.resize(small, (SIZE, SIZE), interpolation=rnd.choice([cv2.INTER_LINEAR, cv2.INTER_CUBIC]))
    elif rnd.random() < 0.5:
        img = cv2.GaussianBlur(img, (3, 3), rnd.uniform(0.3, 0.8))
    return img


def sheet_in_air(img, rnd):
    """v41 (docs/adr/0028 R19): the drawing as a sheet that does not fill the frame, NOT annotated. The sheet is the
    box of everything drawn plus 6..60 px a side, turned by up to 1.5 degrees; outside it lies a background -- dark
    (a scanner bed, a table), mid-grey, or almost white -- with a slow gradient; a soft shadow of the sheet falls on
    it (always on the almost white one: there the shadow alone shows the sheet). Sometimes dark clips sit on the
    sheet's edge. The long straight edge, the shadow and the clips are what the net took for walls."""
    ys, xs = np.nonzero(img < 250)
    if not len(xs):
        return img
    x0, x1 = xs.min() - rnd.uniform(6, 60), xs.max() + rnd.uniform(6, 60)
    y0, y1 = ys.min() - rnd.uniform(6, 60), ys.max() + rnd.uniform(6, 60)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def mask(deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        pts = [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c)
               for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        m = np.zeros(img.shape, np.uint8)
        cv2.fillPoly(m, [ipoly(pts)], 1, cv2.LINE_8)
        return m, pts

    sheet, pts = mask(rnd.uniform(-1.5, 1.5))
    if (img[sheet == 0] < 250).any():  # the turned sheet would cut the drawing
        sheet, pts = mask(0.0)
    if sheet.all():
        return img
    kind = rnd.choice(["dark", "mid", "light"])
    tone = {"dark": rnd.randint(0, 90), "mid": rnd.randint(110, 200), "light": rnd.randint(232, 250)}[kind]
    g = np.linspace(-1.0, 1.0, SIZE, dtype=np.float32)
    bg = tone + rnd.uniform(-12, 12) * g[None, :] + rnd.uniform(-12, 12) * g[:, None]
    if kind == "light" or rnd.random() < 0.5:
        m = np.float32([[1, 0, rnd.uniform(-12, 12)], [0, 1, rnd.uniform(2, 12)]])
        sh = cv2.warpAffine(sheet * 255, m, (SIZE, SIZE), flags=cv2.INTER_LINEAR, borderValue=0)
        sh = cv2.GaussianBlur(sh, (0, 0), rnd.uniform(4, 14)).astype(np.float32) / 255
        bg = bg * (1 - rnd.uniform(0.15, 0.5) * sh)
    out = np.where(sheet > 0, img, np.clip(bg, 0, 255).astype(np.uint8))
    if rnd.random() < 0.25:  # clips holding the sheet
        for _ in range(rnd.randint(1, 4)):
            k = rnd.randrange(4)
            p, q = pts[k], pts[(k + 1) % 4]
            s = rnd.uniform(0.1, 0.9)
            ex, ey = p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s
            w, h = (rnd.uniform(30, 90), rnd.uniform(18, 50)) if k % 2 == 0 else (rnd.uniform(18, 50), rnd.uniform(30, 90))
            r0, r1 = (int(ex - w / 2), int(ey - h / 2)), (int(ex + w / 2), int(ey + h / 2))
            clip = np.zeros(img.shape, np.uint8)
            cv2.rectangle(clip, r0, r1, 1, -1)
            if (img[(clip > 0) & (sheet > 0)] < 250).any():
                continue
            cv2.rectangle(out, r0, r1, rnd.randint(0, 45), -1)
    _look("wall")
    return out


def _pick_wall_look(wall_mask, walls, rnd):
    """the walls' look of a plan: (style of the outer walls, ink, style of the inner walls, [(mask, style)])"""
    style = rnd.choice(WALL_STYLES)
    ink = rnd.randint(0, 60)
    if P_PIERS and rnd.random() < P_PIERS:  # v37 (docs/adr/0017): no draw at all when off -- v36 plans unchanged
        style = "hollow-piers"
    mix = rnd.random() < MIX_STYLES

    def hollow_ok(outer):  # R17: an empty outline only where no wall of the group is thick
        return all(w.t <= HOLLOW_T_MAX for w in walls if not w.pillar and (outer is None or w.outer == outer))

    if style == "hollow" and not hollow_ok(True if mix else None):
        style = rnd.choice([s for s in WALL_STYLES if s != "hollow"])
    in_style = style
    if mix:
        in_style = "hollow" if rnd.random() < 0.65 else rnd.choice([s for s in WALL_STYLES if s != style])
        if in_style == style or (in_style == "hollow" and not hollow_ok(False)):
            in_style = rnd.choice([s for s in WALL_STYLES if s not in (style, "hollow")])
        outer_mask = np.zeros_like(wall_mask)
        for wl in walls:
            if wl.outer:
                cv2.fillPoly(outer_mask, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 255, cv2.LINE_8)
        outer_mask[wall_mask == 0] = 0
        inner_mask = wall_mask.copy()
        inner_mask[outer_mask > 0] = 0
        return style, ink, in_style, [(outer_mask, style), (inner_mask, in_style)]
    return style, ink, in_style, [(wall_mask, style)]


def pier_mask(walls, rnd):
    """v37 (docs/adr/0017): where a "hollow-piers" wall is filled -- the junctions (covered by two walls or more), the
    jambs of the openings (a block of 0.6..1.6 thicknesses on each side of a cut) and the pillars"""
    cnt = np.zeros((SIZE, SIZE), np.uint8)
    out = np.zeros((SIZE, SIZE), np.uint8)
    jambs = rnd.random() < 0.85
    k = rnd.uniform(0.6, 1.6)
    for wl in walls:
        one = np.zeros_like(cnt)
        cv2.fillPoly(one, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
        cnt += one
        if wl.pillar:
            out[one > 0] = 255
        if not jambs:
            continue
        for a, b, *_ in wl.cuts:
            L = max(2.0, wl.t * k)
            for s0, s1 in ((max(-wl.e0, a - L), a), (b, min(wl.len + wl.e1, b + L))):
                if s1 > s0:
                    cv2.fillPoly(out, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1))], 255, cv2.LINE_8)
    out[cnt > 1] = 255
    return out > 0


def hollow_jambs(img, walls, ink, rnd):
    """v38 (docs/adr/0023): door frames -- at both ends of every door / door2 / door-s gap a block 0.8..1.5 wall
    thicknesses along the wall and 1.0..2.6 across it (centred on the axis, so it may stick out of the wall on both
    sides), white with a 1-px outline in the wall ink, over the wall. One size per plan. The labels stay as they are:
    the wall rectangle is the wall, the parts that stick out are not labelled (they are the door's frame)."""
    k_along, k_across = rnd.uniform(0.8, 1.5), rnd.uniform(1.0, 2.6)
    for wl in walls:
        for a, b, kind, side, hinge in wl.cuts:
            if kind not in ("door", "door2", "door-s"):
                continue
            L, W = max(3.0, wl.t * k_along), max(wl.t, 3.0) * k_across
            for s0, s1 in ((a - L, a), (b, b + L)):
                s0, s1 = max(-wl.e0, s0), min(wl.len + wl.e1, s1)
                if s1 - s0 < 2:
                    continue
                pp = ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1, n0=-W / 2, n1=W / 2))
                cv2.fillPoly(img, [pp], 255, cv2.LINE_8)
                cv2.polylines(img, [pp], True, ink, 1, cv2.LINE_8)


def draw_wall_style(img, mask, style, ink, rnd, walls=(), tone=None):
    """one wall style on one wall mask; tone: the grey of a grey wall, chosen beforehand (render())"""
    inner = mask > 0
    edge = (cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0) & inner
    if style == "hollow-piers":  # v37 (docs/adr/0017): outlined walls, black at the corners and the jambs
        img[edge] = ink
        img[inner & pier_mask(walls, rnd)] = ink
    elif style == "solid":
        img[inner] = ink
    elif style == "grey":  # grey fill, no outline (v27, docs/adr/0007)
        img[inner] = rnd.randint(110, 190) if tone is None else tone
    elif style == "grey-framed":  # grey fill with a dark outline ("grey" up to v26)
        img[inner] = rnd.randint(110, 190) if tone is None else tone
        img[edge] = ink
    elif style == "hollow":
        img[edge] = ink
    else:
        step = max(2, round(rnd.randint(4, 7) * PX))
        yy, xx = np.mgrid[0:SIZE, 0:SIZE]
        hatch = ((xx + (yy if rnd.random() < 0.5 else -yy)) % step) == 0
        img[inner & hatch] = ink
        img[edge] = ink


DOOR_TEXT = ["MUD RM.", "PWD. 2", "PWD.", "STOR.", "BATH", "W.I.C.", "LAUNDRY", "HALL", "FOYER", "CL.", "LINEN",
             "ENS.", "MSTR. BED", "BED 2", "DEN", "GAR.", "PANTRY", "KIT.", "DIN.", "LIV. RM.", "OFFICE", "UTIL."]


def label_doors(img, walls, gap_mask, poly, rnd):
    """room labels in bold / serif capitals with periods ("MUD RM.") and dimensions, lying over door swings as on real
    plans (otherwise a letter over a door looks like a pillar to the model). Not annotated (text is never a wall); erased in the wall gaps; the door leaf and arc are drawn later, on
    top, so the door stays what it is."""
    if rnd.random() >= P_DOOR_TEXT:
        return
    lay = np.full_like(img, 255)
    font = rnd.choice([cv2.FONT_HERSHEY_COMPLEX, cv2.FONT_HERSHEY_TRIPLEX, cv2.FONT_HERSHEY_DUPLEX,
                       cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_COMPLEX_SMALL])
    ink = rnd.randint(0, 90)
    for kind, pp, _ in annotate(walls):
        if kind not in ("door", "door2", "door-f") or rnd.random() >= 0.35:
            continue
        txt = rnd.choice(DOOR_TEXT) if rnd.random() < 0.75 else \
            f"{rnd.randint(4, 24)}'{rnd.randint(0, 11)} x {rnd.randint(4, 24)}'{rnd.randint(0, 11)}"
        sc = rnd.uniform(0.35, 0.65) * PX
        th_px = rnd.choice([1, 1, 2, 2, 3]) if PX > 1.3 else rnd.choice([1, 1, 2])
        (tw, th), _ = text_size(txt, font, sc, th_px)
        x, y, w, h = cv2.boundingRect(ipoly(pp))
        # anchor: some point of the door rectangle; the text starts left of it, so only part of it covers the door
        ax, ay = x + rnd.uniform(0.1, 0.9) * w, y + rnd.uniform(0.2, 1.0) * h
        tx = ax - rnd.uniform(0.3, 1.0) * tw
        if poly is not None and not (inside(poly, (tx, ay - th), 0) and inside(poly, (tx + tw, ay), 0)):
            continue
        put_text(lay, txt, (int(tx), int(ay)), font, sc, ink, th_px, cv2.LINE_AA)
    keep = cv2.dilate(gap_mask, np.ones((3, 3), np.uint8), iterations=max(1, round(2 * PX))) > 0
    lay[keep] = 255
    np.minimum(img, lay, out=img)


def draw_window(img, wl, a, b, ink, rnd, style=0):
    """style 0: the gap rectangle + 1..2 pane lines; 1: two thin lines along the faces only; 2: one line along the
    axis. The jambs (gap ends) belong to the wall either way."""
    t = wl.t
    if style == 1:
        for q in (-t / 2 + t * 0.2, t / 2 - t * 0.2):
            cv2.line(img, ipoly([at(wl.p0, wl.p1, a, q)])[0], ipoly([at(wl.p0, wl.p1, b, q)])[0], ink, 1, cv2.LINE_AA)
        return
    if style == 2:
        cv2.line(img, ipoly([at(wl.p0, wl.p1, a, 0)])[0], ipoly([at(wl.p0, wl.p1, b, 0)])[0], ink, 1, cv2.LINE_AA)
        return
    cv2.polylines(img, [ipoly(seg_rect(wl.p0, wl.p1, t, a=a, b=b))], True, ink, 1, cv2.LINE_AA)
    k = rnd.choice([1, 1, 2])
    for j in range(1, k + 1):
        q = -t / 2 + t * j / (k + 1)
        cv2.line(img, ipoly([at(wl.p0, wl.p1, a, q)])[0], ipoly([at(wl.p0, wl.p1, b, q)])[0], ink, 1, cv2.LINE_AA)


def draw_sliding(img, wl, a, b, style, ink, rnd):
    """door-s as on real plans -- thin leaves staggered across the wall thickness:
    style 0: two leaves (~0.55 of the gap each, overlapping in the middle), 1: four leaves (two pairs meeting in the
    middle), 2: pocket door (one leaf along the middle of the gap), 3: wardrobe / linen sliders (2..4 staggered
    leaves along a long gap, a ROBE / LINEN label next to the gap). Leaves: outlined rectangles, often filled grey;
    jambs: short lines across the wall at both gap ends. v18: thicker leaves, staggered right up to the wall faces --
    the step in the middle is what tells a sliding door from a window, and at 0.22 of a thin wall it was 1..2 px."""
    t, L = wl.t, b - a
    lt = max(1.5 * PX, t * rnd.uniform(0.25, 0.45))
    fill = rnd.randint(140, 215) if rnd.random() < 0.6 else None
    q = (t / 2 - lt / 2) * rnd.uniform(0.6, 1.0)
    if style == 3:
        n = rnd.choice([2, 3, 4])
        w_ = L / n * 1.08
        leaves = [(a + k * (L - w_) / (n - 1), a + k * (L - w_) / (n - 1) + w_, q if k % 2 else -q) for k in range(n)]
        robe_label(img, wl, a, b, rnd)
    elif style == 0:
        leaves = [(a, a + 0.56 * L, -q), (b - 0.56 * L, b, q)]
    elif style == 1:
        leaves = [(a, a + 0.3 * L, -q), (a + 0.22 * L, a + 0.52 * L, q), (b - 0.52 * L, b - 0.22 * L, q),
                  (b - 0.3 * L, b, -q)]
    else:
        leaves = [(a, a + 0.85 * L, 0.0)]
    for s0, s1, q in leaves:
        r = seg_rect(wl.p0, wl.p1, lt, a=s0, b=s1, n0=q - lt / 2, n1=q + lt / 2)
        if fill is not None:
            cv2.fillPoly(img, [ipoly(r)], fill, cv2.LINE_AA)
        cv2.polylines(img, [ipoly(r)], True, ink, 1, cv2.LINE_AA)
    if rnd.random() < 0.6:
        for s in (a, b):
            cv2.line(img, ipoly([at(wl.p0, wl.p1, s, -t / 2)])[0], ipoly([at(wl.p0, wl.p1, s, t / 2)])[0], ink, 1,
                     cv2.LINE_AA)


def robe_label(img, wl, a, b, rnd):
    """ROBE / LINEN / W.I.R. written along the wall next to a wardrobe slider, on one side, off the gap"""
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
    side = rnd.choice([-1, 1])
    off = wl.t / 2 + rnd.uniform(3, 9) * PX + (patch.shape[1] if vertical else patch.shape[0]) / 2
    cx, cy = at(wl.p0, wl.p1, (a + b) / 2, side * off)
    ph, pw = patch.shape
    x0, y0 = int(cx - pw / 2), int(cy - ph / 2)
    if 0 <= x0 and 0 <= y0 and x0 + pw < SIZE and y0 + ph < SIZE:
        np.minimum(img[y0:y0 + ph, x0:x0 + pw], patch, out=img[y0:y0 + ph, x0:x0 + pw])


def draw_boundary(img, wl, a, b, ink, rnd):
    """open-plan boundary as on real plans -- a dashed (or dash-dot) line along the wall axis, or two
    dashed lines along its faces; no wall fill"""
    t = wl.t
    dash, gap = rnd.uniform(4, 9) * PX, rnd.uniform(3, 5) * PX
    dot = rnd.random() < 0.3
    qs = [0.0] if rnd.random() < 0.6 else [-t / 2, t / 2]
    for q in qs:
        s = a
        while s < b:
            e = min(s + dash, b)
            cv2.line(img, ipoly([at(wl.p0, wl.p1, s, q)])[0], ipoly([at(wl.p0, wl.p1, e, q)])[0], ink, 1, cv2.LINE_AA)
            if dot and e + gap / 2 < b:
                pt = ipoly([at(wl.p0, wl.p1, e + gap / 2, q)])[0]
                cv2.circle(img, (int(pt[0]), int(pt[1])), 0, ink, -1)
            s = e + gap


def draw_opening(img, wl, a, b, ink, rnd):
    """doorless passage (docs/adr/0001: a single or double dashed line in a wall gap is an opening, nothing else): ONLY
    dashed -- one dashed line along the wall axis or two along its faces; no solid
    lines (solid lines in a gap are a window), no hatching, no end ticks"""
    t = wl.t
    dash, gap = rnd.uniform(3, 7) * PX, rnd.uniform(2, 4) * PX
    qs = [0.0] if rnd.random() < 0.4 else [-t / 2, t / 2]
    for q in qs:
        s = a + rnd.uniform(0, gap)
        while s < b:
            e = min(s + dash, b)
            cv2.line(img, ipoly([at(wl.p0, wl.p1, s, q)])[0], ipoly([at(wl.p0, wl.p1, e, q)])[0], ink, 1, cv2.LINE_AA)
            s = e + gap


def door_code(hinge):
    """hinge field -> (hinge side or door2 style, opening angle in degrees (90 = fully open), arc mode)
    arc mode: 0 short arc at the leaf tip (the whole sweep when fully open), 1 no arc, 2 the whole sweep back to the
    closed position (a partially open double door then looks like a W touching the wall in the middle), 3 a straight
    line from the leaf tip back to the closed position"""
    ang = (hinge % 10000) // 100
    return hinge % 100, (ang or 90), hinge // 10000


def door_geom(wl, a, b, kind, side, hinge):
    """-> annotation polygon, keypoints, leaves [(hinge point, leaf end, arc points)] (side: +1/-1 = swing normal)"""
    t, L = wl.t, b - a
    leaves = []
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
    hinges = [(a, b)] if kind == "door" and hinge == 0 else [(b, a)] if kind == "door" else [(a, a + L / 2),
                                                                                             (b, b - L / 2)]
    for hs, es in hinges:
        r = abs(es - hs)
        h = at(wl.p0, wl.p1, hs, side * t / 2)
        # f = 0: the leaf at 90 degrees, f = pi/2: closed (along the wall); a partially open leaf stops at pi/2 - th
        tip = at(wl.p0, wl.p1, hs + (es - hs) * math.cos(th), side * (t / 2 + r * math.sin(th)))
        arc = [at(wl.p0, wl.p1, hs + (es - hs) * math.sin(f), side * (t / 2 + r * math.cos(f)))
               for f in np.linspace(math.pi / 2 - th, math.pi / 2, 24)]
        leaves.append((h, tip, arc))
    depth = t / 2 + (L if kind == "door" else L / 2) * math.sin(th)
    n0, n1 = (-t / 2, depth) if side > 0 else (-depth, t / 2)
    poly = seg_rect(wl.p0, wl.p1, t, a=a, b=b, n0=n0, n1=n1)
    kp = {"gap": [at(wl.p0, wl.p1, a), at(wl.p0, wl.p1, b)],
          "hinge": [lf[0] for lf in leaves], "leaf_end": [lf[1] for lf in leaves]}
    return poly, kp, leaves


def draw_door(img, wl, a, b, kind, side, hinge, ink, lw):
    if kind == "door2" and door_code(hinge)[0] == 2:  # bi-fold zigzag
        t, L = wl.t, b - a
        d = 0.18 * L
        # the middle of the W stays off the wall line (folded panels meet in front of the gap), so that a
        # folding door is never "two V's touching the wall" -- that is how two partially open double doors look
        mid = d * (0.45 if (a + b) % 2 < 1 else 0.6)
        depth_k = [0, d, mid, d, 0]
        pts = [at(wl.p0, wl.p1, a + L * k / 4, side * (t / 2 + depth_k[k])) for k in range(5)]
        cv2.polylines(img, [ipoly(pts)], False, ink, lw, cv2.LINE_AA)  # thin, as on the real plans
        if (a * 7) % 10 < 5:  # small hinge knobs at the folds on about half of them (real ones often have them)
            for k in (1, 3):
                cv2.circle(img, tuple(int(round(v)) for v in pts[k]), max(1, int(wl.t * 0.15)), ink, -1, cv2.LINE_AA)
        return
    _, _, leaves = door_geom(wl, a, b, kind, side, hinge)
    _, ang, mode = door_code(hinge)
    for h, tip, arc in leaves:
        cv2.line(img, ipoly([h])[0], ipoly([tip])[0], ink, lw + 1, cv2.LINE_AA)
        if mode == 0:
            # a partially open leaf gets a short arc at its tip (as on real plans), not the whole sweep
            cv2.polylines(img, [ipoly(arc if ang == 90 else arc[:max(4, len(arc) // 3)])], False, ink, lw,
                          cv2.LINE_AA)
        elif mode == 2:
            cv2.polylines(img, [ipoly(arc)], False, ink, lw, cv2.LINE_AA)
        elif mode == 3:
            cv2.line(img, ipoly([tip])[0], ipoly([arc[-1]])[0], ink, lw, cv2.LINE_AA)


def _dashed(img, p, q, ink, dash, gap, rnd, dot=False):
    L = math.dist(p, q)
    if L < 1:
        return
    u = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    s = rnd.uniform(0, gap)
    while s < L:
        e = min(s + dash, L)
        cv2.line(img, (int(round(p[0] + u[0] * s)), int(round(p[1] + u[1] * s))),
                 (int(round(p[0] + u[0] * e)), int(round(p[1] + u[1] * e))), ink, 1, cv2.LINE_AA)
        s = e + gap
        if dot and s < L:  # dash-dot (centre / axis line)
            c = p[0] + u[0] * (s + gap / 2), p[1] + u[1] * (s + gap / 2)
            cv2.circle(img, (int(round(c[0])), int(round(c[1]))), 0, ink, -1)
            s += gap


TITLES = ["GROUND FLOOR PLAN", "FIRST FLOOR PLAN", "FLOOR PLAN", "LEVEL 1", "PLAN 1:100", "UPPER FLOOR",
          "Ground Floor", "Floor Plan", "BASEMENT", "Second Floor"]


def distract(img, rooms, poly, gap_mask, rnd):
    """NOT annotated look-alikes, so that not every dashed line is an opening and not every long line a wall. In rooms: ceiling / beam / axis lines (dashed,
    sometimes double or dash-dot), overhead cabinets (dashed line along a wall), a dashed X; outside the plan: a dashed
    porch / deck outline, a title with a solid underline, a scale bar. Drawn on their own layer and erased in and
    around the wall gaps, so a dashed line never crosses a gap (a dashed line in a gap IS an opening)."""
    lay = np.full_like(img, 255)
    ink = rnd.randint(0, 110)

    def dsh():
        return rnd.uniform(3, 9) * PX, rnd.uniform(2, 5) * PX

    for (x0, y0, x1, y1) in rooms:
        w, h = x1 - x0, y1 - y0
        if w < 30 * PX or h < 30 * PX:
            continue
        m = rnd.uniform(1, 4) * PX
        if rnd.random() < 0.3:  # ceiling / beam / axis line across the room
            d, g = dsh()
            dot = rnd.random() < 0.3
            k = rnd.uniform(0.15, 0.85)
            off = [0.0] if rnd.random() < 0.6 else [0.0, rnd.uniform(3, 9) * PX]
            for o in off:
                if rnd.random() < 0.5:
                    y = y0 + k * h + o
                    _dashed(lay, (x0 + m, y), (x1 - m, y), ink, d, g, rnd, dot)
                else:
                    x = x0 + k * w + o
                    _dashed(lay, (x, y0 + m), (x, y1 - m), ink, d, g, rnd, dot)
            _look("opening", len(off))
        if rnd.random() < 0.2:  # overhead cabinets: a dashed line along one wall at cabinet depth, closed at the ends
            d, g = dsh()
            side = rnd.randint(0, 3)
            dep = rnd.uniform(0.08, 0.18) * (h if side < 2 else w)
            f0, f1 = sorted((rnd.uniform(0.0, 0.4), rnd.uniform(0.6, 1.0)))
            if side < 2:
                y = y0 + dep if side == 0 else y1 - dep
                yw = y0 + m if side == 0 else y1 - m
                xa, xb = x0 + f0 * w, x0 + f1 * w
                for p, q in (((xa, y), (xb, y)), ((xa, yw), (xa, y)), ((xb, yw), (xb, y))):
                    _dashed(lay, p, q, ink, d, g, rnd)
                _look("opening")
            else:
                x = x0 + dep if side == 2 else x1 - dep
                xw = x0 + m if side == 2 else x1 - m
                ya, yb = y0 + f0 * h, y0 + f1 * h
                for p, q in (((x, ya), (x, yb)), ((xw, ya), (x, ya)), ((xw, yb), (x, yb))):
                    _dashed(lay, p, q, ink, d, g, rnd)
            _look("opening")
        if rnd.random() < 0.06:  # dashed X (ceiling feature, void, skylight)
            d, g = dsh()
            ix, iy = rnd.uniform(0.05, 0.3) * w, rnd.uniform(0.05, 0.3) * h
            _dashed(lay, (x0 + ix, y0 + iy), (x1 - ix, y1 - iy), ink, d, g, rnd)
            _dashed(lay, (x1 - ix, y0 + iy), (x0 + ix, y1 - iy), ink, d, g, rnd)
            _look("opening", 2)
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)

    def outside(pts):
        return all(4 < x < SIZE - 4 and 4 < y < SIZE - 4 and not inside(poly, (x, y), -3 * PX) for x, y in pts)

    if rnd.random() < 0.25:  # dashed porch / deck / patio outline outside the plan
        d, g = dsh()
        side = rnd.randint(0, 3)
        dep = rnd.uniform(0.04, 0.1) * SIZE
        if side < 2:
            f0, f1 = sorted((rnd.uniform(bx0, bx1), rnd.uniform(bx0, bx1)))
            y = by0 - dep if side == 0 else by1 + dep
            yb = by0 if side == 0 else by1
            pts = [(f0, yb), (f0, y), (f1, y), (f1, yb)]
        else:
            f0, f1 = sorted((rnd.uniform(by0, by1), rnd.uniform(by0, by1)))
            x = bx0 - dep if side == 2 else bx1 + dep
            xb = bx0 if side == 2 else bx1
            pts = [(xb, f0), (x, f0), (x, f1), (xb, f1)]
        if math.dist(pts[0], pts[3]) > 25 * PX and outside(pts[1:3]):
            for p, q in zip(pts[:-1], pts[1:]):
                _dashed(lay, p, q, ink, d, g, rnd)
            _look("opening")
    if P_PATIO and rnd.random() < P_PATIO:
        # v34 (docs/adr/0013, 2-Bed plan): a patio / porch / terrace outline -- three sides of a rectangle outside the
        # plan in one thin SOLID line, often faint, NOT annotated; next to one of its sides sometimes a second, shorter
        # line a few px away, joined to nothing (the leaf of an outer door lying along it). Two thin parallel lines
        # are how a hollow wall is drawn, but a hollow wall is a closed rectangle: its lines are as long as each other
        # and joined at the ends. v33s3 e040 called such a pair wall-hollow (0.67)
        for tries in range(8):  # a tight plan has room on few sides
            side = rnd.randint(0, 3)
            dep = rnd.uniform(0.04, 0.16) * SIZE
            tone = rnd.randint(150, 238) if rnd.random() < 0.6 else ink
            if side < 2:
                f0, f1 = sorted((rnd.uniform(bx0, bx1), rnd.uniform(bx0, bx1)))
                y, yb = (by0 - dep, by0) if side == 0 else (by1 + dep, by1)
                pts = [(f0, yb), (f0, y), (f1, y), (f1, yb)]
            else:
                f0, f1 = sorted((rnd.uniform(by0, by1), rnd.uniform(by0, by1)))
                x, xb = (bx0 - dep, bx0) if side == 2 else (bx1 + dep, bx1)
                pts = [(xb, f0), (x, f0), (x, f1), (xb, f1)]
            if not (math.dist(pts[0], pts[3]) > 30 * PX and outside(pts[1:3])):
                continue
            if True:
                for p_, q_ in zip(pts[:-1], pts[1:]):
                    cv2.line(lay, ipoly([p_])[0], ipoly([q_])[0], tone, 1, cv2.LINE_AA)
                _look("wall")
                if rnd.random() < 0.5:  # the loose parallel line, inside the outline, along one of its three sides
                    k = rnd.randint(0, 2)
                    (ax, ay), (bx, by) = pts[k], pts[k + 1]
                    ln = math.dist((ax, ay), (bx, by))
                    ux, uy = (bx - ax) / ln, (by - ay) / ln
                    cx, cy = (pts[0][0] + pts[3][0] + pts[1][0] + pts[2][0]) / 4, (pts[0][1] + pts[3][1] + pts[1][1] +
                                                                                  pts[2][1]) / 4
                    nx, ny = -uy, ux
                    if (cx - ax) * nx + (cy - ay) * ny < 0:
                        nx, ny = -nx, -ny
                    gap = rnd.uniform(4, 11) * PX
                    t0 = rnd.uniform(0.0, 0.5) * ln
                    t1 = t0 + rnd.uniform(0.25, 0.6) * ln
                    if t1 < ln - 3 * PX and gap < 0.5 * dep:
                        a_ = (ax + ux * t0 + nx * gap, ay + uy * t0 + ny * gap)
                        b_ = (ax + ux * t1 + nx * gap, ay + uy * t1 + ny * gap)
                        cv2.line(lay, ipoly([a_])[0], ipoly([b_])[0], tone if rnd.random() < 0.5 else ink, 1,
                                 cv2.LINE_AA)
            break
    if rnd.random() < 0.35:  # title with a solid underline (single or double), above or below the plan
        font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_COMPLEX])
        sc = rnd.uniform(0.45, 0.8) * PX
        txt = rnd.choice(TITLES)
        (tw, th), _ = text_size(txt, font, sc, 1)
        x = rnd.uniform(4, max(5, SIZE - tw - 8))
        below = rnd.random() < 0.6
        y = by1 + th + rnd.uniform(8, 30) * PX if below else by0 - rnd.uniform(10, 30) * PX
        u = y + rnd.uniform(3, 6) * PX
        ext = rnd.uniform(0, 30) * PX
        if outside([(x, y - th), (x + tw, y - th), (x - ext, u + 4 * PX), (x + tw + ext, u + 4 * PX)]):
            put_text(lay, txt, (int(x), int(y)), font, sc, ink, 1 + (rnd.random() < 0.3), cv2.LINE_AA)
            for k in range(1 if rnd.random() < 0.7 else 2):
                yy = int(round(u + k * 3 * PX))
                cv2.line(lay, (int(x - ext), yy), (int(x + tw + ext), yy), ink, 1 + (rnd.random() < 0.3), cv2.LINE_AA)
                _look("wall")
    if rnd.random() < 0.15:  # scale bar: a long thin line with ticks and numbers
        L = rnd.uniform(0.15, 0.35) * SIZE
        x, y = rnd.uniform(8, SIZE - L - 8), (by1 + rnd.uniform(15, 50) * PX) if rnd.random() < 0.5 else \
            (by0 - rnd.uniform(15, 50) * PX)
        if outside([(x, y - 8 * PX), (x + L, y + 8 * PX)]):
            cv2.line(lay, (int(x), int(y)), (int(x + L), int(y)), ink, 1, cv2.LINE_AA)
            _look("wall")
            n = rnd.randint(2, 5)
            for k in range(n + 1):
                xx = int(x + L * k / n)
                cv2.line(lay, (xx, int(y - 4 * PX)), (xx, int(y)), ink, 1, cv2.LINE_AA)
                put_text(lay, str(k * rnd.choice([1, 2, 5])), (xx - 3, int(y + 12 * PX)), cv2.FONT_HERSHEY_PLAIN,
                            0.7 * PX, ink, 1, cv2.LINE_AA)
    keep_out = cv2.dilate(gap_mask, np.ones((3, 3), np.uint8), iterations=max(2, round(3 * PX))) > 0
    lay[keep_out] = 255
    np.minimum(img, lay, out=img)


# ... furniture, fixtures, stairs, text ............................................................

FURN = ["bath", "toilet", "sink", "shower", "stove", "counter", "bed", "wardrobe", "sofa", "table", "stairs",
        "fireplace", "washer", "desk",
        # things people keep at home for no particular reason
        "plant", "tv", "lamp", "fridge", "appliance", "armchair", "nightstand", "coffee", "rug", "piano", "bin"]
FURN_W = [1.0, 1.2, 1.2, 0.8, 0.8, 1.0, 1.0, 1.0, 0.9, 1.0, 0.5, 0.3, 0.5, 0.6,
          1.3, 0.9, 1.0, 0.8, 1.0, 0.9, 0.8, 0.6, 0.4, 0.2, 0.5]
NOTES = ["CL", "W/D", "REF", "DW", "UP", "DN", "WIC", "PANTRY", "LINEN", "A/C", "W/H", "OPEN TO BELOW", "LAUNDRY",
         "STOR", "BENCH", "DESK", "F.P.", "COATS", "OVEN", "MW"]


def _symbol(kind, w, h, ink, rnd):
    """canonical patch h x w (back of the object at the top, against the wall), white 255, lines in ink"""
    P = np.full((max(3, int(h)), max(3, int(w))), 255, np.uint8)
    h, w = P.shape
    lw = 1

    def R(x0, y0, x1, y1):
        cv2.rectangle(P, (int(x0), int(y0)), (int(x1), int(y1)), ink, lw, cv2.LINE_AA)

    def E(cx, cy, rx, ry):
        cv2.ellipse(P, (int(cx), int(cy)), (max(1, int(rx)), max(1, int(ry))), 0, 0, 360, ink, lw, cv2.LINE_AA)

    def Ln(x0, y0, x1, y1):
        cv2.line(P, (int(x0), int(y0)), (int(x1), int(y1)), ink, lw, cv2.LINE_AA)

    if kind == "bath":
        R(0, 0, w - 1, h - 1)
        i = 0.12 * min(w, h)
        if rnd.random() < 0.5:
            R(i, i, w - 1 - i, h - 1 - i)
        else:
            E(w / 2, h / 2, w / 2 - i, h / 2 - i)
        cv2.circle(P, (int(w * 0.15), int(h / 2)), max(1, int(0.05 * min(w, h))), ink, lw, cv2.LINE_AA)
    elif kind == "toilet":
        R(0.15 * w, 0, 0.85 * w, 0.28 * h)
        E(w / 2, 0.62 * h, 0.36 * w, 0.36 * h)
    elif kind == "sink":
        R(0, 0, w - 1, h - 1)
        E(w / 2, h / 2 + 1, 0.35 * w, 0.32 * h)
        cv2.circle(P, (int(w / 2), int(0.12 * h)), 1, ink, -1)
    elif kind == "shower":
        R(0, 0, w - 1, h - 1)
        if rnd.random() < 0.5:
            Ln(0, 0, w - 1, h - 1)
            Ln(w - 1, 0, 0, h - 1)
        cv2.circle(P, (int(w / 2), int(h / 2)), max(1, int(0.08 * min(w, h))), ink, lw, cv2.LINE_AA)
    elif kind == "stove":
        R(0, 0, w - 1, h - 1)
        for fx in (0.28, 0.72):
            for fy in (0.3, 0.72):
                cv2.circle(P, (int(fx * w), int(fy * h)), max(1, int(0.15 * min(w, h))), ink, lw, cv2.LINE_AA)
    elif kind == "counter":
        R(0, 0, w - 1, h - 1)
        if rnd.random() < 0.6:  # a sink in the counter
            sw = min(0.3 * w, 2.2 * h)
            x0 = rnd.uniform(0.1 * w, w - sw - 0.1 * w)
            R(x0, 0.15 * h, x0 + sw, 0.85 * h)
            if rnd.random() < 0.5:
                Ln(x0 + sw / 2, 0.15 * h, x0 + sw / 2, 0.85 * h)
    elif kind == "bed":
        R(0, 0, w - 1, h - 1)
        n = 1 if w < 0.75 * h else 2
        for k in range(n):
            px0 = w * (0.08 + k * 0.5) if n == 2 else 0.15 * w
            R(px0, 0.05 * h, px0 + (0.34 * w if n == 2 else 0.7 * w), 0.2 * h)
        Ln(0, 0.32 * h, w - 1, 0.32 * h)
        if rnd.random() < 0.5:
            Ln(0, 0.32 * h, w - 1, 0.6 * h)
    elif kind == "wardrobe":
        R(0, 0, w - 1, h - 1)
        Ln(0, h / 2, w - 1, h / 2)
        for k in range(rnd.randint(3, 8)):
            x = w * (k + 1) / 10
            Ln(x - 0.05 * h, h * 0.3, x + 0.05 * h, h * 0.7)
    elif kind == "sofa":
        R(0, 0, w - 1, h - 1)
        Ln(0, 0.3 * h, w - 1, 0.3 * h)
        Ln(0.15 * w, 0.3 * h, 0.15 * w, h - 1)
        Ln(0.85 * w, 0.3 * h, 0.85 * w, h - 1)
        for k in (1, 2):
            Ln(0.15 * w + k * 0.7 * w / 3, 0.3 * h, 0.15 * w + k * 0.7 * w / 3, h - 1)
    elif kind == "table":
        cw, chh = 0.18 * w, 0.18 * h
        if rnd.random() < 0.5:
            R(0.22 * w, 0.22 * h, 0.78 * w, 0.78 * h)
        else:
            E(w / 2, h / 2, 0.28 * w, 0.28 * h)
        for cx, cy in ((0.5, 0.08), (0.5, 0.92), (0.08, 0.5), (0.92, 0.5)):
            R(cx * w - cw / 2, cy * h - chh / 2, cx * w + cw / 2, cy * h + chh / 2)
    elif kind == "stairs":
        R(0, 0, w - 1, h - 1)
        n = rnd.randint(7, 15)
        for k in range(1, n):
            Ln(0, h * k / n, w - 1, h * k / n)
        Ln(w / 2, 0.9 * h, w / 2, 0.15 * h)
        Ln(w / 2, 0.15 * h, w / 2 - 0.12 * w, 0.28 * h)
        Ln(w / 2, 0.15 * h, w / 2 + 0.12 * w, 0.28 * h)
        if rnd.random() < 0.4:  # cut line of the flight
            Ln(0, 0.55 * h, w - 1, 0.45 * h)
    elif kind == "fireplace":
        R(0, 0, w - 1, h - 1)
        cv2.polylines(P, [np.array([[0.2 * w, 0], [0.3 * w, 0.7 * h], [0.7 * w, 0.7 * h], [0.8 * w, 0]],
                                   np.int32)], False, ink, lw, cv2.LINE_AA)
    elif kind == "washer":
        R(0, 0, w - 1, h - 1)
        cv2.circle(P, (int(w / 2), int(h / 2)), max(1, int(0.32 * min(w, h))), ink, lw, cv2.LINE_AA)
    elif kind == "desk":
        R(0, 0, w - 1, h - 1)
        R(0.35 * w, 0.75 * h, 0.65 * w, h - 1)
    elif kind == "plant":  # ficus in a pot: a pot circle and leaves around it
        c, r = (w / 2, h / 2), 0.45 * min(w, h)
        cv2.circle(P, (int(c[0]), int(c[1])), max(1, int(0.35 * r)), ink, lw, cv2.LINE_AA)
        for k in range(rnd.randint(5, 9)):
            a = 2 * math.pi * k / 9 + rnd.uniform(-0.3, 0.3)
            tip = (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
            mid = (c[0] + 0.6 * r * math.cos(a + 0.25), c[1] + 0.6 * r * math.sin(a + 0.25))
            cv2.polylines(P, [np.array([c, mid, tip], np.int32)], False, ink, lw, cv2.LINE_AA)
            cv2.ellipse(P, (int(tip[0]), int(tip[1])), (max(1, int(0.18 * r)), max(1, int(0.08 * r))),
                        math.degrees(a), 0, 360, ink, lw, cv2.LINE_AA)
    elif kind == "tv":  # a thin screen on a low cabinet
        R(0, 0.45 * h, w - 1, h - 1)
        R(0.15 * w, 0.05 * h, 0.85 * w, 0.3 * h)
    elif kind == "lamp":  # floor lamp: concentric circles, sometimes a cross
        c = (int(w / 2), int(h / 2))
        cv2.circle(P, c, max(1, int(0.45 * min(w, h))), ink, lw, cv2.LINE_AA)
        cv2.circle(P, c, max(1, int(0.15 * min(w, h))), ink, lw, cv2.LINE_AA)
        if rnd.random() < 0.5:
            Ln(0.1 * w, h / 2, 0.9 * w, h / 2)
            Ln(w / 2, 0.1 * h, w / 2, 0.9 * h)
    elif kind == "fridge":
        R(0, 0, w - 1, h - 1)
        if rnd.random() < 0.5:
            Ln(0, 0, w - 1, h - 1)
        else:
            Ln(0, 0.85 * h, w - 1, 0.85 * h)
    elif kind == "appliance":  # dishwasher / microwave / oven / coffee machine: a box with a mark
        R(0, 0, w - 1, h - 1)
        m = rnd.randint(0, 2)
        if m == 0:
            Ln(0, 0, w - 1, h - 1)
            Ln(w - 1, 0, 0, h - 1)
        elif m == 1:
            R(0.2 * w, 0.25 * h, 0.8 * w, 0.75 * h)
        else:
            cv2.circle(P, (int(w / 2), int(h / 2)), max(1, int(0.25 * min(w, h))), ink, lw, cv2.LINE_AA)
    elif kind == "armchair":
        R(0, 0, w - 1, h - 1)
        Ln(0, 0.3 * h, w - 1, 0.3 * h)
        Ln(0.2 * w, 0.3 * h, 0.2 * w, h - 1)
        Ln(0.8 * w, 0.3 * h, 0.8 * w, h - 1)
    elif kind == "nightstand":
        R(0, 0, w - 1, h - 1)
        if rnd.random() < 0.6:
            cv2.circle(P, (int(w / 2), int(h / 2)), max(1, int(0.3 * min(w, h))), ink, lw, cv2.LINE_AA)
    elif kind == "coffee":  # coffee table, round or square
        if rnd.random() < 0.5:
            E(w / 2, h / 2, 0.45 * w, 0.45 * h)
        else:
            R(0.05 * w, 0.05 * h, 0.95 * w, 0.95 * h)
    elif kind == "rug":
        R(0, 0, w - 1, h - 1)
        if rnd.random() < 0.5:
            R(0.08 * w, 0.08 * h, 0.92 * w, 0.92 * h)
    elif kind == "piano":
        R(0, 0, w - 1, h - 1)
        for k in range(1, 12):
            Ln(w * k / 12, 0.65 * h, w * k / 12, h - 1)
    elif kind == "bin":
        cv2.circle(P, (int(w / 2), int(h / 2)), max(1, int(0.45 * min(w, h))), ink, lw, cv2.LINE_AA)
    return P


_FURN_SIZE = {  # (along the wall, depth) in plan pixels at PX = 1 (a 640 plan, ~45 px per 1 m)
    "bath": (75, 34), "toilet": (20, 30), "sink": (24, 20), "shower": (40, 40), "stove": (30, 28),
    "counter": (120, 28), "bed": (70, 90), "wardrobe": (80, 26), "sofa": (95, 38), "table": (70, 70),
    "stairs": (45, 130), "fireplace": (40, 20), "washer": (28, 28), "desk": (60, 30),
    "plant": (22, 22), "tv": (60, 14), "lamp": (16, 16), "fridge": (32, 30), "appliance": (26, 24),
    "armchair": (34, 34), "nightstand": (18, 18), "coffee": (40, 26), "rug": (110, 75), "piano": (60, 26),
    "bin": (10, 10)}


# docs/adr/0028 R8: where a piece stands follows its kind -- the shares measured on the labelled real plans. Off every
# wall (the rest stand with the back on a wall); and, of those on a wall, in a corner
_OFF_WALL = {"armchair": 0.82, "sofa": 0.67, "l-sofa": 0.40, "bed": 0.22, "bed1": 0.10, "toilet": 0.27, "stove": 0.17,
             "basin": 0.66, "sink": 0.05, "bath": 0.07, "shower": 0.02, "stairs": 0.06, "table": 0.6, "plant": 0.3,
             "lamp": 0.6, "coffee": 0.8, "rug": 0.8, "bin": 0.3, "desk": 0.3, "piano": 0.3}
_CORNER = {"bath": 0.80, "shower": 0.87, "sink": 0.38, "bed1": 0.50, "stairs": 0.69, "l-sofa": 0.17, "toilet": 0.10,
           "wardrobe": 0.30, "fridge": 0.30}
_STAMP_KIND = {"sofa1": "armchair", "sofa2": "sofa", "sofa3": "sofa", "l-sofa": "l-sofa", "bed": "bed1", "bed2": "bed",
               "toilet": "toilet", "stove": "stove", "sink": "basin", "vanity": "sink", "bathtub": "bath",
               "shower": "shower", "stair": "stairs"}


def _off_walls(wz, X, Y, pw, ph, side, reach):
    """docs/adr/0028 R4: the nearest place of a patch that no wall covers -- away from the wall at its back first, then
    along it (a corner); None when there is none within reach px"""
    H, W = wz.shape
    nx, ny = ((0, 1), (0, -1), (1, 0), (-1, 0))[side]
    tx, ty = (1, 0) if side < 2 else (0, 1)
    for da in sorted(range(-reach, reach + 1), key=abs):
        for dn in range(reach + 1):
            x, y = X + nx * dn + tx * da, Y + ny * dn + ty * da
            if x < 0 or y < 0 or x + pw > W or y + ph > H:
                continue
            if not wz[y:y + ph, x:x + pw].any():
                return x, y
    return None


def furnish(img, walls, rooms, gap_mask, rnd, poly=None):
    """v40 (docs/adr/0028): furniture and fixtures by the rules of real drawings, NOT annotated.
    R1 lines of one pixel at any scale (a real piece is thinned to one pixel after scaling); R2 a fill is rare (a
    quarter of the plans, under half of their pieces), light, lighter than every wall tone by 40 levels, under the
    piece's own dark lines; R3 / R12 a piece is a closed outline that nothing cuts: one that would reach into the zone
    of a door, a window or a door frame is not placed; R4 no wall is painted over a piece: at a wall it stands at the
    wall's FACE, 0..4 px off it (R9); R8 where it stands follows its kind (_OFF_WALL, _CORNER); R10 its short side is
    at least two median wall thicknesses of the plan; R11 its ink is lighter than the walls' ink in 70% of the plans
    and the walls' ink otherwise. With them, unlabelled as well: notes (CL, W/D, REF, dimensions in feet), the negative
    pieces and the look-alikes of every class."""
    lay = np.full_like(img, 255)
    w_ink, tones, t_med, t_max = _WLOOK["ink"], _WLOOK["tones"], _WLOOK["t_med"], _WLOOK["t_max"]
    ink = rnd.randint(max(60, w_ink + 40), 170) if rnd.random() < 0.7 else w_ink
    fill_lo = max([130, ink + 40] + [t + 40 for t in tones])
    fill_tone = rnd.randint(fill_lo, 235) if fill_lo <= 235 and rnd.random() < 0.25 else None
    fill = np.zeros(img.shape, bool)
    busy = np.zeros(img.shape, np.uint8)
    dens = rnd.choice([0.0, 0.8, 1.4, 2.2, 3.0])
    wz = np.zeros(img.shape, np.uint8)  # everything a wall is painted over
    for wl in walls:
        cv2.fillPoly(wz, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
    wz = cv2.dilate(wz, np.ones((3, 3), np.uint8))
    swings = np.zeros(img.shape, np.uint8)
    keep = gap_mask.copy()
    for kind, pp, _ in annotate(walls):
        if kind in ("door", "door2", "door-f", "door-s", "opening"):
            cv2.fillPoly(swings, [ipoly(pp)], 1, cv2.LINE_8)
        if kind != "wall":
            cv2.fillPoly(keep, [ipoly(pp)], 255, cv2.LINE_8)
    swings = cv2.dilate(swings, np.ones((3, 3), np.uint8), iterations=max(1, round(2 * PX)))
    keep = (cv2.dilate(keep, np.ones((3, 3), np.uint8), iterations=max(2, round(3 * PX))) > 0) | (swings > 0)
    k = 2 * int(round(1.6 * t_max)) + 1  # a door frame (hollow_jambs()) sticks out of the wall by up to 1.3 thicknesses
    zone = keep | (cv2.dilate(gap_mask, np.ones((k, k), np.uint8)) > 0)
    reach = int(t_max) + 3
    for (x0, y0, x1, y1) in rooms:
        rw, rh = x1 - x0, y1 - y0
        if rw < (14 if _CLUTTER else 30) * PX or rh < (14 if _CLUTTER else 30) * PX:
            continue
        for _ in range(int(dens * rnd.uniform(1, 4))):
            if FURN_DIR and furniture_stamps() and rnd.random() < P_FURN_STAMP:
                P, cls = furniture_stamp(rnd, ink)
                kind = _STAMP_KIND.get(cls, "table")
                depth, along = P.shape
            else:
                kind = rnd.choices(FURN, FURN_W)[0]
                along, depth = _FURN_SIZE[kind]
                sc = PX * rnd.uniform(0.75, 1.3)
                along, depth = along * sc * rnd.uniform(0.85, 1.15), depth * sc
                P = None
            if min(along, depth) < max(8, 2 * t_med):  # R10
                continue
            side = rnd.randint(0, 3)  # back against: 0 top, 1 bottom, 2 left, 3 right wall
            span, room_depth = (rw, rh) if side < 2 else (rh, rw)
            if along > 0.9 * span or depth > 0.6 * room_depth:
                continue
            off_wall = rnd.random() < _OFF_WALL.get(kind, 0.1)
            corner = not off_wall and rnd.random() < _CORNER.get(kind, 0.05)
            pos = rnd.choice([0.0, span - along]) if corner else rnd.uniform(0, span - along)
            off = rnd.uniform(0.15, 0.6) * (room_depth - depth) if off_wall else 0.0
            gap = 0 if off_wall else rnd.choice([0, 0, 1, 1, 1, 2, 3, 4])
            if P is None:
                P = _symbol(kind, along, depth, ink, rnd)
            P = {0: P, 1: np.rot90(P, 2), 2: np.rot90(P, 1), 3: np.rot90(P, 3)}[side]
            ph, pw = P.shape
            X, Y = {0: (x0 + pos, y0 + off), 1: (x0 + pos, y1 - off - ph), 2: (x0 + off, y0 + pos),
                    3: (x1 - off - pw, y0 + pos)}[side]
            at_ = _off_walls(wz, int(X), int(Y), pw, ph, side, reach)  # R4
            if at_ is None:
                continue
            nx, ny = ((0, 1), (0, -1), (1, 0), (-1, 0))[side]
            X, Y = at_[0] + nx * gap, at_[1] + ny * gap
            if X < 0 or Y < 0 or X + pw > SIZE or Y + ph > SIZE or busy[Y:Y + ph, X:X + pw].any():
                continue
            if zone[Y:Y + ph, X:X + pw].any() or wz[Y:Y + ph, X:X + pw].any():  # R3, R12
                continue
            if poly is not None and not all(inside(poly, c, 2 * PX) for c in
                                            ((X, Y), (X + pw, Y), (X, Y + ph), (X + pw, Y + ph))):
                continue
            busy[max(0, Y - 3):Y + ph + 3, max(0, X - 3):X + pw + 3] = 1
            np.minimum(lay[Y:Y + ph, X:X + pw], P, out=lay[Y:Y + ph, X:X + pw])
            _look("wall")
            if fill_tone is not None and rnd.random() < 0.45:  # R2: the silhouette, under the piece's own lines
                sil = np.zeros(P.shape, np.uint8)
                cs, _ = cv2.findContours((P < 200).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                cv2.drawContours(sil, cs, -1, 1, -1)
                inner = cv2.erode(sil, np.ones((5, 5), np.uint8)) > 0
                if (inner & (P < 200)).sum() > 0.03 * max(1, inner.sum()):  # no inner lines: filled, it is a pillar
                    fill[Y:Y + ph, X:X + pw] |= sil > 0
        if rnd.random() < 0.5 * dens:  # notes / dimensions in feet
            font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_PLAIN, cv2.FONT_HERSHEY_COMPLEX_SMALL])
            txt = rnd.choice(NOTES) if rnd.random() < 0.6 else \
                f"{rnd.randint(6, 24)}'{rnd.randint(0, 11)}\" x {rnd.randint(6, 24)}'{rnd.randint(0, 11)}\""
            sc = rnd.uniform(0.3, 0.5) * PX
            (tw, th), _ = text_size(txt, font, sc, 1)
            inset = 9 * PX
            if tw < rw - 2 * inset:
                tx = x0 + inset + rnd.uniform(0, rw - 2 * inset - tw)
                ty = y0 + inset + th + rnd.uniform(0, max(1, rh - 2 * inset - th))
                if poly is not None and not (inside(poly, (tx, ty - th), 0) and inside(poly, (tx + tw, ty), 0)):
                    continue
                put_text(lay, txt, (int(tx), int(ty)), font, sc, ink, 1, cv2.LINE_AA)
    if NEG_DIR and negative_pieces() and rnd.random() < P_NEG:
        paste_negatives(lay, walls, rnd)
    if LOOK_BALANCE:
        balance_lookalikes(lay, walls, rooms, ink, rnd)
    lay[keep] = 255
    if fill_tone is not None:
        img[fill & ~keep] = fill_tone
    np.minimum(img, lay, out=img)


def wall_strips(img, walls, gap_mask, style_of, rnd):
    """v41 (docs/adr/0028 R18): 1..4 outlined strips, NOT annotated, each glued along one face of a filled wall: 0.8..2
    wall thicknesses deep, 3..12 depths long, empty, with a cross in every cell (shelves) or with a line along the
    middle (a rod). Never at a hollow or a hollow-piers wall, never over a gap, a door swing, another wall or
    anything already drawn. The wall, drawn later, covers the side that lies on its face."""
    cand = [w for w in walls if not w.pillar and not is_tilted(w.p0, w.p1) and w.len >= 40 * PX
            and style_of(w) not in ("hollow", "hollow-piers")]
    if not cand:
        return
    forbid = (gap_mask > 0).astype(np.uint8)
    for wl in walls:
        cv2.fillPoly(forbid, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
    for kind, pp, _ in annotate(walls):
        if kind in ("door", "door2", "door-f", "door-s", "opening"):
            cv2.fillPoly(forbid, [ipoly(pp)], 1, cv2.LINE_8)
    forbid = cv2.dilate(forbid, np.ones((3, 3), np.uint8))
    col = rnd.randint(_WLOOK["ink"], 170)
    need = rnd.randint(1, 4)
    for _ in range(need * 8):
        if need <= 0:
            break
        wl = rnd.choice(cand)
        d = max(4.0, rnd.uniform(0.8, 2.0) * wl.t)
        ln = rnd.uniform(3, 12) * d
        if ln > wl.len - 2 * wl.t:
            continue
        a = rnd.uniform(wl.t, wl.len - wl.t - ln)
        sgn = rnd.choice([1, -1])
        h = wl.t / 2
        n0, n1 = sorted((sgn * h, sgn * (h + d)))
        t0, t1 = sorted((sgn * (h + 2), sgn * (h + d)))
        rect = ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=a + ln, n0=n0, n1=n1))
        if rect.min() < 2 or rect.max() > SIZE - 3:
            continue
        m = np.zeros_like(forbid)
        cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=a + ln, n0=t0, n1=t1))], 1, cv2.LINE_8)
        v = img[m > 0]
        if (m & forbid).any() or v.size == 0 or int(v.max()) - int(v.min()) > 25:
            continue
        cv2.polylines(img, [rect], True, col, 1, cv2.LINE_AA)
        inner = rnd.choice(["empty", "cross", "rod"])
        if inner == "rod":
            q = sgn * (h + d / 2)
            cv2.line(img, ipoly([at(wl.p0, wl.p1, a, q)])[0], ipoly([at(wl.p0, wl.p1, a + ln, q)])[0], col, 1,
                     cv2.LINE_AA)
        elif inner == "cross":
            k = max(1, round(ln / d))
            for i in range(k):
                s0, s1 = a + ln * i / k, a + ln * (i + 1) / k
                for qa, qb in ((n0, n1), (n1, n0)):
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, qa)])[0], ipoly([at(wl.p0, wl.p1, s1, qb)])[0], col, 1,
                             cv2.LINE_AA)
                if i:
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, n0)])[0], ipoly([at(wl.p0, wl.p1, s0, n1)])[0], col, 1,
                             cv2.LINE_AA)
        forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
        _look("wall")
        need -= 1


def tile_floors(img, rooms, poly, rnd):
    """v38 (docs/adr/0022): tiled floors, NOT annotated -- in 30..70% of the rooms (at least one) a grid of 1-px grey
    lines, 6..16 px apart (x PX), on a white or light floor, from wall to wall: the walls are drawn later, on top, so
    the grid ends right at them. The grid tone 150..220 reaches the grey of the "grey" walls (110..190) -- the
    confusion example5 shows. One grid per plan; some rooms get a diagonal one."""
    plan = np.zeros_like(img)
    cv2.fillPoly(plan, [ipoly(poly)], 1)
    st = rnd.uniform(6, 16) * PX
    ink = rnd.randint(150, 220)
    share = rnd.uniform(0.3, 0.7)
    picked = [r for r in rooms if rnd.random() < share] or [rnd.choice(rooms)]
    for (x0, y0, x1, y1) in picked:
        m = np.zeros_like(img)
        cv2.rectangle(m, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), 1, -1)
        m &= plan
        floor = rnd.randint(238, 255)
        img[m > 0] = np.maximum(img[m > 0], floor) if rnd.random() < 0.5 else floor
        grid = np.zeros_like(img)
        if rnd.random() < 0.8:
            for x in np.arange(x0 + rnd.uniform(0, st), x1, st):
                cv2.line(grid, (int(x), int(y0)), (int(x), int(y1)), 1, 1)
            for y in np.arange(y0 + rnd.uniform(0, st), y1, st):
                cv2.line(grid, (int(x0), int(y)), (int(x1), int(y)), 1, 1)
        else:  # diagonal tiles
            d = st * 1.41
            for c in np.arange(x0 - (y1 - y0), x1, d):
                cv2.line(grid, (int(c), int(y0)), (int(c + (y1 - y0)), int(y1)), 1, 1)
                cv2.line(grid, (int(c), int(y1)), (int(c + (y1 - y0)), int(y0)), 1, 1)
        img[(grid > 0) & (m > 0)] = ink


def floor_fills(img, walls, rooms, poly, rnd):
    """v29 (docs/adr/0007, plan9_): room floors in their own light tones, NOT annotated. The rooms run along the wall
    axes, so the tone changes right in the door gaps, on the wall axis -- one edge along the gap, exactly the "one line"
    window look; v28 (no real plans) found windows at every such threshold. Some rooms get a faint tile grid, some door
    gaps a drawn threshold line along the axis (both belong to the door: its label covers the gap)."""
    plan = np.zeros_like(img)
    cv2.fillPoly(plan, [ipoly(poly)], 1)
    # v40 (docs/adr/0028 R14): a floor is lighter than every wall tone of its plan by 40 levels
    lo = min(248, max(_WLOOK["tones"] + [0]) + 40)
    if rnd.random() < 0.4:  # the whole plan on a tone, the rooms on others
        img[plan > 0] = rnd.randint(max(228, lo), 250)
    for (x0, y0, x1, y1) in rooms:
        if rnd.random() < 0.25:
            continue
        m = np.zeros_like(img)
        cv2.rectangle(m, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), 1, -1)
        m &= plan
        tone = rnd.randint(max(185, lo), 248)
        img[m > 0] = tone
        if rnd.random() < 0.2:  # tiles: a faint grid a little darker than the floor
            st, ink = rnd.uniform(7, 16) * PX, max(0, tone - rnd.randint(12, 40))
            grid = np.zeros_like(img)
            for x in np.arange(x0, x1, st):
                cv2.line(grid, (int(x), int(y0)), (int(x), int(y1)), 1, 1)
            for y in np.arange(y0, y1, st):
                cv2.line(grid, (int(x0), int(y)), (int(x1), int(y)), 1, 1)
            img[(grid > 0) & (m > 0)] = ink
    if rnd.random() < 0.3:  # threshold lines along the axis of door gaps
        ink = rnd.randint(90, 200)
        for wl in walls:
            for a, b, kind, side, hinge in wl.cuts:
                gap = kind in ("door", "door2") or GAP_BALANCE and kind == "empty" and not wl.outer
                if gap and rnd.random() < 0.6:
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, a)])[0], ipoly([at(wl.p0, wl.p1, b)])[0], ink, 1, cv2.LINE_AA)
                    _look("window")


def decorate(img, rooms, poly, rnd, face=0.0):
    """not annotated: room names, areas, furniture, dimension lines"""
    font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_PLAIN,
                       cv2.FONT_HERSHEY_COMPLEX_SMALL])
    g = rnd.randint(0, 120)
    for (x0, y0, x1, y1) in rooms:
        cx, cy = (x0 + x1) / 2 + rnd.uniform(-20, 20) * PX, (y0 + y1) / 2 + rnd.uniform(-20, 20) * PX
        if rnd.random() < 0.8:
            sc = rnd.uniform(0.3, 0.55) * PX
            txt = rnd.choice(ROOM_NAMES)
            (tw, th), _ = text_size(txt, font, sc, 1)
            at_wall = _CLUTTER and rnd.random() < 0.6
            if at_wall:  # v38 (docs/adr/0024): the name pressed to one wall face; the wall drawn later cuts it there
                sc = rnd.uniform(0.4, 0.8) * PX
                (tw, th), _ = text_size(txt, font, sc, 1)
                f = face * rnd.uniform(0.3, 1.0) + rnd.uniform(0, 2)  # from the wall axis to the text edge
                side = rnd.randint(0, 3)
                if side == 0:
                    cy = y0 + f + th
                elif side == 1:
                    cy = y1 - f
                elif side == 2:
                    cx = x0 + f + tw / 2
                else:
                    cx = x1 - f - tw / 2
            put_text(img, txt, (int(cx - tw / 2), int(cy)), font, sc, g, 1, cv2.LINE_AA)
            if not at_wall and rnd.random() < 0.6:
                put_text(img, f"{rnd.uniform(2, 30):.1f}" + rnd.choice([" m2", "", " sq.m"]),
                            (int(cx - tw / 2), int(cy + th + 6 * PX)), font, sc * 0.8, g, 1, cv2.LINE_AA)
        for _ in range(rnd.randint(0, 3)):  # furniture: boxes and circles away from the walls
            fw, fh = rnd.uniform(12, 50) * PX, rnd.uniform(12, 50) * PX
            if x1 - x0 < fw + 30 * PX or y1 - y0 < fh + 30 * PX:
                continue
            fx, fy = rnd.uniform(x0 + 15 * PX, x1 - 15 * PX - fw), rnd.uniform(y0 + 15 * PX, y1 - 15 * PX - fh)
            if not (inside(poly, (fx, fy), 15 * PX) and inside(poly, (fx + fw, fy + fh), 15 * PX)):
                continue
            col = rnd.randint(60, 170)
            if rnd.random() < 0.7:
                cv2.rectangle(img, (int(fx), int(fy)), (int(fx + fw), int(fy + fh)), col, 1, cv2.LINE_AA)
                _look("wall")
                if rnd.random() < 0.5:
                    cv2.line(img, (int(fx), int(fy)), (int(fx + fw), int(fy + fh)), col, 1, cv2.LINE_AA)
            else:
                cv2.circle(img, (int(fx + fw / 2), int(fy + fh / 2)), int(min(fw, fh) / 2), col, 1, cv2.LINE_AA)
    if P_DIMS:
        if rnd.random() < P_DIMS:
            dimensions(img, poly, g, rnd, face)
    elif rnd.random() < 0.5:  # dimension lines along the bounding box (up to v28)
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
        off = rnd.uniform(14, 28) * PX
        for p, q in (((bx0, by0 - off), (bx1, by0 - off)), ((bx1 + off, by0), (bx1 + off, by1))):
            if 2 < p[0] < SIZE - 2 and 2 < p[1] < SIZE - 2 and 2 < q[0] < SIZE - 2 and 2 < q[1] < SIZE - 2:
                cv2.line(img, ipoly([p])[0], ipoly([q])[0], g, 1, cv2.LINE_AA)
                _look("wall")
                for e in (p, q):
                    k = 4 * PX
                    cv2.line(img, (int(e[0] - k), int(e[1] + k)), (int(e[0] + k), int(e[1] - k)), g, 1, cv2.LINE_AA)
                mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                put_text(img, f"{rnd.uniform(3, 15):.2f}", (int(mid[0] - 12 * PX), int(mid[1] - 3 * PX)),
                            cv2.FONT_HERSHEY_PLAIN, 0.8 * PX, g, 1, cv2.LINE_AA)


NOTE_WORDS = ["brick", "wall", "partition", "mm", "plaster", "concrete", "block", "insulation", "load-bearing", "slab",
              "thickness", "existing", "new", "gypsum", "board", "masonry", "cement", "mortar", "condition", "good"]


def _dim_text(rnd, unit_):
    v = rnd.uniform(0.6, 12)
    if unit_ == "mm":
        return str(int(v * 100) * 10)
    if unit_ == "m":
        return f"{v:.2f}"
    return f"{int(v * 3.28)}'-{rnd.randint(0, 11)}\""


def dimensions(img, poly, ink, rnd, face=0.0):
    """v29 (docs/adr/0007, ___41): technical-drawing annotation around the plan, NOT annotated -- dimension chains on
    1..4 sides in 1..3 tiers (two parallel thin lines with ticks look exactly like a hollow wall), extension lines from
    the chains towards the plan, axis lines with lettered / numbered bubbles, leader lines to blocks of notes. All
    outside the bounding box of the plan (the walls are drawn later anyway), partly off the frame where the margin is
    narrow, as on cropped real plans."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
    tick = rnd.choice(["slash", "slash", "dot", "arrow", "bar"])
    ext = rnd.random() < 0.6  # extension lines at every tick of the outer tier
    run_on = rnd.random() < 0.6  # chains running a little past their end ticks
    fsc = rnd.uniform(0.35, 0.6) * PX
    font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_PLAIN, cv2.FONT_HERSHEY_COMPLEX_SMALL])
    unit_ = rnd.choice(["mm", "m", "ft"])
    q = 3.5 * PX  # tick size
    sides = [k for k in range(4) if rnd.random() < 0.6] or [rnd.randrange(4)]
    for k in sides:  # 0 top, 1 right, 2 bottom, 3 left; a = along the side, n = outwards from the bounding box
        horiz = k in (0, 2)
        lo, hi = (bx0, bx1) if horiz else (by0, by1)
        base = (by0, bx1, by1, bx0)[k]
        out = -1 if k in (0, 3) else 1

        def pt(a, n):
            return (a, base + out * n) if horiz else (base + out * n, a)

        # the inner chain: corners of the outline near this side + a few random points
        verts = [p[0] if horiz else p[1] for p in poly if abs((p[1] if horiz else p[0]) - base) < 0.3 * (hi - lo)]
        cand = sorted([lo, hi] + [v for v in verts if lo + 15 * PX < v < hi - 15 * PX] +
                      [rnd.uniform(lo, hi) for _ in range(rnd.randint(0, 4))])
        inner = [cand[0]]
        for v in cand[1:]:
            if v - inner[-1] > 12 * PX:
                inner.append(v)
        if hi - inner[-1] > 1e-6:
            inner[-1] = hi
        tiers = [inner]
        if rnd.random() < 0.7:
            tiers.append([lo, hi])
        if rnd.random() < 0.25 and len(inner) > 3:
            tiers.append(sorted(rnd.sample(inner, 3)))
        # `face`: half the thickness of the outer walls. The outline runs along the wall AXES, so everything here is
        # measured from the outer FACE: up to v32 a chain 8 px from the axis lay inside a thick wall -- hidden by the
        # wall, but showing in its gaps as a line along the gap, which is a window (v31s3m e050: windows there)
        # ... and the numbers stand between the plan and the first chain on two of the four sides: room for them
        off = face + text_size("0", font, fsc, 1)[0][1] + 4 + rnd.uniform(8, 30) * PX
        step = rnd.uniform(8, 18) * PX
        far = off + step * (len(tiers) - 1)
        for ti, ts in enumerate(tiers):
            n = off + step * ti
            over = rnd.uniform(3, 8) * PX if run_on else 0
            cv2.line(img, ipoly([pt(ts[0] - over, n)])[0], ipoly([pt(ts[-1] + over, n)])[0], ink, 1, cv2.LINE_AA)
            _look("wall")
            for a in ts:
                c = pt(a, n)
                if tick == "slash":
                    cv2.line(img, (int(c[0] - q), int(c[1] + q)), (int(c[0] + q), int(c[1] - q)), ink,
                             2 if PX > 1.3 else 1, cv2.LINE_AA)
                elif tick == "dot":
                    cv2.circle(img, ipoly([c])[0], max(1, int(1.6 * PX)), ink, -1, cv2.LINE_AA)
                elif tick == "bar":
                    cv2.line(img, ipoly([pt(a, n - q)])[0], ipoly([pt(a, n + q)])[0], ink, 1, cv2.LINE_AA)
                else:  # arrows both ways
                    for sg in (-1, 1):
                        for sn in (-0.6, 0.6):
                            cv2.line(img, ipoly([c])[0], ipoly([pt(a + sg * 2 * q, n + sn * q)])[0], ink, 1,
                                     cv2.LINE_AA)
                if ext and (ti == len(tiers) - 1 or a in (ts[0], ts[-1])):
                    g0 = face + rnd.uniform(2, 8) * PX
                    cv2.line(img, ipoly([pt(a, g0)])[0], ipoly([pt(a, n + 3 * PX)])[0], ink, 1,
                             cv2.LINE_AA)
            for a0, a1 in zip(ts, ts[1:]):  # the numbers: above a horizontal chain, turned along a vertical one
                txt = _dim_text(rnd, unit_)
                # measured in the face it is drawn with (text_size: the plan's font; cv2: the turned Hershey patch) --
                # measured in Hershey and drawn in a wider TrueType face, the text ran over the walls (up to v32)
                (tw, th), _ = text_size(txt, font, fsc, 1) if horiz else cv2.getTextSize(txt, font, fsc, 1)
                if a1 - a0 < tw + 4:
                    continue
                m = (a0 + a1) / 2
                if horiz:
                    put_text(img, txt, (int(m - tw / 2), int(base + out * n - 3 * PX)), font, fsc, ink, 1)
                    continue
                t = np.full((th + 6, tw + 2), 255, np.uint8)
                cv2.putText(t, txt, (1, th + 1), font, fsc, 0, 1, cv2.LINE_AA)
                t = np.maximum(cv2.rotate(t, cv2.ROTATE_90_COUNTERCLOCKWISE), ink).astype(np.uint8)
                x, y = int(base + out * n - 3 * PX - t.shape[1]), int(m - t.shape[0] / 2)
                if x >= 0 and y >= 0 and x + t.shape[1] < SIZE and y + t.shape[0] < SIZE:
                    reg = img[y:y + t.shape[0], x:x + t.shape[1]]
                    np.minimum(reg, t, out=reg)
        if rnd.random() < 0.35:  # axis lines with bubbles beyond the chains
            r = rnd.uniform(7, 12) * PX
            labels = "ABCDEFGH" if rnd.random() < 0.5 else "12345678"
            picked = [a for a in inner if rnd.random() < 0.7][:len(labels)]
            for i, a in enumerate(picked):
                e = far + rnd.uniform(8, 20) * PX
                p0, p1 = pt(a, face + rnd.uniform(2, 6) * PX), pt(a, e)
                if rnd.random() < 0.5:
                    _dashed(img, p0, p1, ink, 9 * PX, 3 * PX, rnd, dot=True)
                    _look("opening")
                else:
                    cv2.line(img, ipoly([p0])[0], ipoly([p1])[0], ink, 1, cv2.LINE_AA)
                    _look("wall")
                c = pt(a, e + r)
                cv2.circle(img, ipoly([c])[0], int(r), ink, 1, cv2.LINE_AA)
                (tw, th), _ = cv2.getTextSize(labels[i], font, fsc * 1.2, 1)
                cv2.putText(img, labels[i], (int(c[0] - tw / 2), int(c[1] + th / 2)), font, fsc * 1.2, ink, 1,
                            cv2.LINE_AA)
    for _ in range(rnd.randint(1, 4) if rnd.random() < 0.3 else 0):  # leader lines to blocks of notes
        k = rnd.randrange(4)
        a = rnd.uniform(*((bx0, bx1) if k in (0, 2) else (by0, by1)))
        f2 = face + 2
        p0 = [(a, by0 - f2), (bx1 + f2, a), (a, by1 + f2), (bx0 - f2, a)][k]
        ang = math.radians(rnd.uniform(20, 70))
        dx, dy = rnd.choice([-1, 1]) * math.cos(ang), rnd.choice([-1, 1]) * math.sin(ang)
        if k == 0:
            dy = -abs(dy)
        elif k == 2:
            dy = abs(dy)
        elif k == 1:
            dx = abs(dx)
        else:
            dx = -abs(dx)
        ln = rnd.uniform(40, 160) * PX
        p1 = (p0[0] + dx * ln, p0[1] + dy * ln)
        cv2.line(img, ipoly([p0])[0], ipoly([p1])[0], ink, 1, cv2.LINE_AA)
        _look("wall")
        if rnd.random() < 0.5:
            cv2.circle(img, ipoly([p0])[0], max(1, int(1.5 * PX)), ink, -1, cv2.LINE_AA)
        notes = [" ".join(rnd.choice(NOTE_WORDS) for _ in range(rnd.randint(3, 7))) for _ in range(rnd.randint(1, 3))]
        sc = fsc * rnd.uniform(0.7, 1.0)
        tw = max(text_size(t, font, sc, 1)[0][0] for t in notes) + int(TEXT_SLANT * 12 * PX)
        th = text_size("Ag", font, sc, 1)[0][1] + 3 * PX
        x = int(p1[0] if dx > 0 else p1[0] - tw)
        cv2.line(img, ipoly([p1])[0], (int(p1[0] + (tw if dx > 0 else -tw)), int(p1[1])), ink, 1, cv2.LINE_AA)
        for i, t in enumerate(notes):
            put_text(img, t, (x, int(p1[1] - 3 * PX - (len(notes) - 1 - i) * th)), font, sc, ink, 1)


# ... annotation .........................................................................................

def annotate(walls):
    anns = []
    for wl in walls:
        pieces, s = [], -wl.e0
        for a, b, *_ in wl.cuts:
            pieces.append((s, a))
            s = b
        pieces.append((s, wl.len + wl.e1))
        for a, b in pieces:
            if b - a > 3:
                anns.append(("wall", seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b), {"style": getattr(wl, "style", None)}))
        for a, b, kind, side, hinge in wl.cuts:
            if kind == "empty":  # an empty passage is not annotated
                continue
            if kind in ("window", "opening", "door-s"):  # door-s = the wall gap, like a window
                anns.append((kind, seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b), None))
            else:
                poly, kp, _ = door_geom(wl, a, b, kind, side, hinge)
                # a bi-fold "door2" (hinge field 2) is annotated as "door-f"
                anns.append((cut_class(kind, hinge), poly, kp))
    return anns


def clip_ok(poly):
    p = np.array(poly)
    return (p >= 0).all() and (p <= SIZE - 1).all()


def generate(out, n, seed, preview=None, preview_n=24):
    rnd = random.Random(seed)
    os.makedirs(f"{out}/images", exist_ok=True)
    coco = {"images": [], "annotations": [], "categories": [{"id": i, "name": c} for i, c in enumerate(CATS)]}
    n_tilted = 0
    for d, what in ((FURN_DIR, "real furniture pieces"), (NEG_DIR, "negative pieces")):
        if not os.path.isfile(os.path.join(d, "index.json")):
            print(f"warning: {d} is not there -- the set is drawn without the {what}, not by the recipe of docs/adr/0028")
    global PX, _DK, _CLUTTER
    for i in range(n):
        PX = rnd.uniform(1.0, SIZE / 640)
        dense = bool(P_DENSE) and rnd.random() < P_DENSE  # no random number drawn when off
        _DK = rnd.uniform(0.45, 0.7) if dense else 1.0
        if dense:
            PX = _DK  # the absolute sizes (furniture, pillars, text) shrink with the rooms
        _CLUTTER = bool(P_CLUTTER) and rnd.random() < P_CLUTTER  # no random number drawn when off
        while True:  # a plan sticking out of the image would be drawn but not annotated: draw another one
            poly, walls, rooms, _ = make_plan(rnd, dense)
            if P_GARAGE and rnd.random() < P_GARAGE:
                add_garage_front(walls, rnd)
            place_openings(walls, rnd)
            if GAP_BALANCE:
                balance_empty(walls, rnd)
            if P_HALL and rnd.random() < P_HALL:
                add_hall_passage(walls, poly, rnd)
            add_small_walls(walls, rooms, poly, rnd)
            if all(clip_ok(pp) for _, pp, _ in annotate(walls)):
                break
        img = render(walls, rooms, poly, rnd)
        fn = f"synth_{seed}_{i:05d}.png"
        cv2.imwrite(f"{out}/images/{fn}", img)
        coco["images"].append({"id": i, "file_name": fn, "width": SIZE, "height": SIZE})
        for kind, pp, kp in annotate(walls):
            if not clip_ok(pp):
                continue
            arr = np.array(pp, np.float32)
            x, y, w, h = cv2.boundingRect(np.round(arr).astype(np.int32))
            a = {"id": len(coco["annotations"]), "image_id": i, "category_id": CATS.index(kind),
                 "segmentation": [[round(float(v), 2) for v in arr.reshape(-1)]], "bbox": [x, y, w, h],
                 "area": float(cv2.contourArea(arr)), "iscrowd": 0}
            if kind == "wall":
                a["style"] = kp["style"]
            elif kp:
                a["door_kp"] = {k: [[round(c, 2) for c in pt] for pt in v] for k, v in kp.items()}
            coco["annotations"].append(a)
            ang = cv2.minAreaRect(arr)[2] % 90
            n_tilted += kind in ("wall", "window") and min(ang, 90 - ang) > 5
    json.dump(coco, open(f"{out}/instances_synth.json", "w"))
    print(f"{n} plans, {len(coco['annotations'])} objects ({n_tilted} tilted walls/windows) -> {out}")
    if preview:
        write_preview(out, coco, preview, preview_n)


COL = {"wall": (255, 120, 0), "window": (255, 0, 255), "door": (0, 200, 255), "door2": (0, 0, 255),
       "opening": (0, 200, 0), "door-s": (0, 160, 0), "door-f": (160, 0, 160)}


def write_preview(out, coco, pdir, k):
    """image | the same with filled annotations (class colours), door hinges as red dots"""
    os.makedirs(pdir, exist_ok=True)
    by = {}
    for a in coco["annotations"]:
        by.setdefault(a["image_id"], []).append(a)
    for im in coco["images"][:k]:
        g = cv2.imread(f"{out}/images/{im['file_name']}", cv2.IMREAD_COLOR)
        ov = g.copy()
        for a in by.get(im["id"], []):
            name = CATS[a["category_id"]]
            p = np.round(np.array(a["segmentation"][0]).reshape(-1, 2)).astype(np.int32)
            cv2.fillPoly(ov, [p], COL[name])
        mix = cv2.addWeighted(g, 0.4, ov, 0.6, 0)
        for a in by.get(im["id"], []):
            for h in a.get("door_kp", {}).get("hinge", []):
                cv2.circle(mix, (int(h[0]), int(h[1])), 3, (0, 0, 220), -1)
        cv2.imwrite(f"{pdir}/{os.path.splitext(im['file_name'])[0]}.jpg", np.hstack([g, mix]),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(f"preview: {min(k, len(coco['images']))} -> {pdir}")


def main():
    ap = argparse.ArgumentParser(description="synthetic floor plans by the rules and the recipe of docs/adr/0028; "
                                             "there is no rule or recipe parameter")
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=400)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--preview")
    ap.add_argument("--preview-n", type=int, default=24)
    a = ap.parse_args()
    generate(a.out, a.n, a.seed, a.preview, a.preview_n)


if __name__ == "__main__":
    main()
