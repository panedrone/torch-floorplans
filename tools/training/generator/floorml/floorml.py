"""FloorML, a floor plan markup language, as it was before it became the log of a placed plan (docs/adr/0096,
docs/specs/spec_floorml.md: the log's writer and reader are not written): its reader, its rules and its writer.
Nothing here throws a plan and no build asks this file. The schema: floorml.xsd; the drawing: floorml_draw.py.

Units are thicknesses of the inner wall. A room is a polygon, its points clockwise, cut out of its parent; what is left
of the parent is the parent. Its walls are the polygon's segments: segment 1 runs from point 1 to point 2. The
language asks no entry of a room (the author, 2026-12-27: a room with no door is the writer's matter; ~~a room
without an entry is an error, <entry wall= offset= length=>~~, docs/adr/0085): a door is a gap of a wall as any other.
A closet (a toilet, a wardrobe, a pantry) is an element of its own: tiny, nothing inside (~~a house without one is an
error~~, docs/adr/0088). A builtin (a wardrobe in the wall) is no room either: shallow, nothing inside. Into a closet, a bath and a
builtin one passage at most: a closet's a door, a double door or a slider, a bath's a door or a slider, a builtin's a
slider nearly its whole length; their other inner walls are solid.
The walls are then cut into stretches at every corner and joint; each knows the rooms on its two sides (first:
on the left hand, second: on the right hand of one walking it), and a <wall> fills it: solid, gap, solid ... to its
very end. A door's opens="first" or "second": into which of the two rooms. A stretch with no <wall> is solid. A solid
piece at the end of a stretch may be 0 long: the gap stands flush against the wall beside. The small walls stand after
the <wall>s: <pillar at="x,y" size="2" turn="45"/>, a filled square on its own in a room or on the street, and
<stub from="x,y" to="x,y" share="0.7"/>, a short piece from the middle line of a wall into a room, share of its wall
thick; before them <pier at="x,y" thick="2.4" stem="1.8" shift="0.4" slide="-0.3"/>, the joint of three inner walls
between its three doorless passages made thick: the piece of the wall that runs on `thick`, moved `shift` towards the
joining wall, the joining wall's piece `stem`, moved `slide` along the other. A wall may jog: two square corners one
after another turning opposite ways, the piece across between them 1-3 long.
The drawing is made from the XML alone.
<style> says how everything looks, once a plan: no wall and no gap has a look of its own.
"""
import math
import xml.etree.ElementTree as ET

import cv2
import numpy as np

# The lengths below are written for a plan whose single door is DOOR thicknesses of its inner wall wide. A plan may be
# thrown for another door (the author, 2026-12-27: the proportions of the small things to the big ones as the layout
# by steps had them, docs/adr/0086): Plan.kd is its door's share of DOOR, and what is measured by the door -- the
# gaps, the closets, the wardrobes, the lane -- is that share of the numbers here; the rooms and the house's corners
# by Plan.kr, the house's share of the house these numbers were written for. What is measured by the wall stays.
DOOR = 6.5
OPEN_LEN, EMPTY_LEN = (0.035, 0.4), (0.045, 0.2)  # on a sheet: an opening and an empty passage, shares of its long side
OPEN_THICK = 3.0  # ... an opening this many thicknesses of the inner wall at least
LEAST = {"window": 12.0, "slider": 20.0, "opening": 20.0}  # ... a gap this many px of the network's input at least
SLIDER = (0.5, 3.0)  # a slider, in widths of the plan's single door (docs/adr/0080)
LANE = 7.5  # nothing left of a room is narrower than this
# a slider: 0.5-3 widths of a single door (the author, 2026-12-27, docs/adr/0080), a wardrobe's too (BUILTIN_LONG less 4)
KINDS = {"door": (6, 7), "double_door": (10, 12), "slider": (3, 19), "opening": (8, 14), "gap": (6, 10)}
SIZES = {"bedroom": (24, 38), "living": (30, 48), "kitchen": (22, 34), "study": (20, 28), "bath": (15, 20),
         "hall": (42, 62), "closet": (10, 14)}
BUILTIN_DEEP, BUILTIN_LONG, BUILTIN_OPEN = (6, 7), (14, 23), 0.7  # deep, long; the slider's least share of it
NOT_ROOMS = ("closet", "builtin")
SMALL = NOT_ROOMS + ("bath",)  # the small rooms: one passage at most into each, from a room that is none of them
SMALL_MAY = {"closet": {"door", "double_door", "slider"}, "bath": {"door", "slider"}, "builtin": {"slider"}}
OUT = 2.5  # the outer wall's thickness, the most a style may give it
PIER = 0.5  # the least wall left between a gap and the face of a wall met slantwise; a square corner holds a gap flush
STUB = 0.3  # a solid piece of a wall is this long at least; at the end of a stretch it may be 0 long too: the gap
# stands flush against the wall beside
AROUND = 9  # paper round the house: the leaves that open to the street, the pillars of a porch
PILLAR = (0.6, 5.5)  # a pillar's side
TURNS = (0, 30, 45, 60)  # degrees a pillar may be turned
OFF = 4.0  # no pillar and no stub nearer than this to the middle line of a wall (a stub: but its own)
SHARE = (0.5, 1.0)  # a stub's thickness, of its wall's
STUB_LONG = (1.0, 3.5)  # ... and how far it stands out of the wall's face, in its own thicknesses
NEAR = 3.0  # no corner nearer to a wall than this, but on it
JOG = (1.0, 3.0)  # but at a jog: the piece across of a wall that steps aside is this long (JOG_OFF of the layout by steps)
PIER_T, PIER_STEM = (1.6, 3.2), (1.0, 3.2)  # a thick pier: its piece of the wall that runs on, of the joining wall
PIER_STUB = 5.0  # ... its passages begin no farther than this many of its thicknesses past its faces
SHARP = 40  # degrees: no corner of a room is sharper
MOUTH = 3  # paper before a passage no leaf of another door swings over
SWING = ("door", "double_door")
STREET = {"window", "door", "double_door", "slider"}  # what an outer wall may hold
INSIDE = {"window", "door", "double_door", "slider", "opening", "gap"}
R = 2  # cells a unit: the map of which room a place belongs to
TOP = "floor-plan"  # the element a plan is written as (the author, 2026-12-27; ~~plan~~)
EPS = 0.01  # two places nearer than this are one

# the look of a plan: the elements of <style>, their attributes; numbers "lo hi", words, a brush "*" (the drawing knows
# them); an attribute in brackets may be left out. inner-fill, inner-tone: the inner walls' own fill and grey, as the
# layout by steps gives them in MIX_STYLES of its plans (the author, 2026-12-27: "a drawing had two kinds of walls,
# the capital ones and the secondary ones"); left out, the inner walls are filled as the outer ones
STYLE = {"walls": {"outer": "1 2.5", "fill": ("solid", "grey", "grey-framed"), "ink": "0 60", "[tone]": "110 210",
                   "[inner-fill]": ("solid", "grey", "grey-framed"), "[inner-tone]": "110 210"},
         "windows": {"brush": "*", "[profile]": "0 999", "[ink]": "0 160"},
         "doors": {"leaf": ("line", "hollow"), "single": ("sector45", "arc90", "stick45"),
                   "double": ("sector45", "arc90", "stick45", "fold"), "swing": ("solid", "dashed"),
                   "sill": ("none", "one", "two")},
         "sliders": {"outer": "*", "inner": "*", "[profile]": "0 999"},
         "openings": {"dash": "1 20", "gap": "1 20"}}


class PlanError(Exception):
    pass


# ---- geometry

def segments(pts):
    return [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]


def unit(p, q):
    d = math.hypot(q[0] - p[0], q[1] - p[1])
    return ((q[0] - p[0]) / d, (q[1] - p[1]) / d), d


def area(pts):
    """Above zero: clockwise as seen on the drawing (y down)."""
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in segments(pts)) / 2


def dist(p, a, b):
    """From a point to a segment."""
    (ux, uy), d = unit(a, b)
    s = min(max((p[0] - a[0]) * ux + (p[1] - a[1]) * uy, 0.0), d)
    return math.hypot(p[0] - a[0] - s * ux, p[1] - a[1] - s * uy)


def dists(P, A, B):
    """Every point of P to every segment A-B -> [points, segments]."""
    d = B - A
    s = np.clip(((P[:, None] - A) * d).sum(2) / (d * d).sum(1), 0, 1)
    return np.hypot(*np.moveaxis(P[:, None] - A - s[..., None] * d, 2, 0))


def crosses(a, b, c, d):
    """The two segments cross, not merely touch."""
    x, y = b[0] - a[0], b[1] - a[1]  # how far c and d stand off the line a-b, then a and b off c-d
    n = math.hypot(x, y)
    s1, s2 = (x * (c[1] - a[1]) - y * (c[0] - a[0])) / n, (x * (d[1] - a[1]) - y * (d[0] - a[0])) / n
    if not s1 * s2 < 0:
        return False
    x, y = d[0] - c[0], d[1] - c[1]
    n = math.hypot(x, y)
    s3, s4 = (x * (a[1] - c[1]) - y * (a[0] - c[0])) / n, (x * (b[1] - c[1]) - y * (b[0] - c[0])) / n
    return s3 * s4 < 0 and min(abs(s1), abs(s2), abs(s3), abs(s4)) > EPS


def lengths(A, B):
    """The segments' lengths, each as unit() reckons it."""
    return np.array([math.hypot(x, y) for x, y in (B - A).tolist()])


def cross_any(P, A, B, L):
    """Any wall of the polygon P crosses any of the segments A-B, L long: crosses(), all the pairs at once."""
    Q = np.roll(P, -1, 0)
    d, e = (Q - P)[:, None], (B - A)[None]
    n = lengths(P, Q)[:, None]
    PA, PB, AP, AQ = A[None] - P[:, None], B[None] - P[:, None], P[:, None] - A[None], Q[:, None] - A[None]
    s1 = (d[..., 0] * PA[..., 1] - d[..., 1] * PA[..., 0]) / n
    s2 = (d[..., 0] * PB[..., 1] - d[..., 1] * PB[..., 0]) / n
    s3 = (e[..., 0] * AP[..., 1] - e[..., 1] * AP[..., 0]) / L[None]
    s4 = (e[..., 0] * AQ[..., 1] - e[..., 1] * AQ[..., 0]) / L[None]
    least = np.minimum(np.minimum(np.abs(s1), np.abs(s2)), np.minimum(np.abs(s3), np.abs(s4)))
    return bool(((s1 * s2 < 0) & (s3 * s4 < 0) & (least > EPS)).any())


def inside(pts, X, Y):
    """Even-odd: which of the places are within the polygon."""
    m = np.zeros(np.broadcast(X, Y).shape, bool)
    for (x0, y0), (x1, y1) in segments(pts):
        if y0 != y1:
            m ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
    return m


def over(a, b):
    """Two convex figures share more than an edge."""
    for f in (a, b):
        for p, q in segments(f):
            n = (p[1] - q[1], q[0] - p[0])
            A, B = [v[0] * n[0] + v[1] * n[1] for v in a], [v[0] * n[0] + v[1] * n[1] for v in b]
            if max(A) <= min(B) + 1e-6 or max(B) <= min(A) + 1e-6:
                return False
    return True


def clean(pts):
    """No point twice, none in the middle of a straight wall."""
    pts = [(round(x, 3) + 0.0, round(y, 3) + 0.0) for x, y in pts]
    k = 0
    while k < len(pts) and len(pts) > 2:
        a, b, c = pts[k - 1], pts[k], pts[(k + 1) % len(pts)]
        if a == b or a == c or dist(b, a, c) < EPS:
            pts.pop(k)
            k = max(0, k - 2)
        else:
            k += 1
    return pts


def square(theta):
    return abs(theta - math.pi / 2) < 0.02


def line_off(p, a, b):
    """From a point to the whole line through a and b."""
    (ux, uy), _ = unit(a, b)
    return abs((p[0] - a[0]) * uy - (p[1] - a[1]) * ux)


def pillar_box(x, y, size, turn):
    """A pillar's four corners."""
    c, s = math.cos(math.radians(turn)) * size / 2, math.sin(math.radians(turn)) * size / 2
    return [(x - c + s, y - s - c), (x + c + s, y + s - c), (x + c - s, y + s + c), (x - c - s, y - s + c)]


def stub_box(p, q, face, t):
    """A stub's four corners: from the face of its wall, `face` off p, to q, t thick."""
    (ux, uy), _ = unit(p, q)
    a, h = (p[0] + ux * face, p[1] + uy * face), t / 2
    return [(a[0] + uy * h, a[1] - ux * h), (q[0] + uy * h, q[1] - ux * h), (q[0] - uy * h, q[1] + ux * h),
            (a[0] - uy * h, a[1] + ux * h)]


def middle(f):
    """A figure's middle and how far it reaches from it."""
    c = (sum(p[0] for p in f) / len(f), sum(p[1] for p in f) / len(f))
    return c, max(math.dist(c, p) for p in f)


def leaf(kind, n):
    return n if kind == "door" else n / 2 if kind == "double_door" else 0


class Gap:
    """A gap in a wall: from p along u, it begins at `at` and is n long; the side it opens to: 1 the right hand, -1 the
    left; the side of the street (0: none); a single door hung at its far end."""

    def __init__(self, p, u, at, n, kind, to, end=False, street=0):
        self.p, self.u, self.at, self.n, self.kind, self.to, self.end, self.street = p, u, at, n, kind, to, end, street
        self.outer = street != 0
        self.wall = None  # the stretch it is cut in

    def point(self, s, q=0.0):
        return self.p[0] + s * self.u[0] - q * self.u[1], self.p[1] + s * self.u[1] + q * self.u[0]

    def box(self, lo, hi, more=0.0):
        """The gap's length (more: longer both ways) by lo..hi across the wall, from its middle line."""
        before, after = more if isinstance(more, tuple) else (more, more)
        a, b = self.at - before, self.at + self.n + after
        return [self.point(a, lo), self.point(b, lo), self.point(b, hi), self.point(a, hi)]

    def front(self, side, deep, more=0.0):
        return self.box(0, deep, more) if side > 0 else self.box(-deep, 0, more)

    def reach(self):
        """How far from the wall's middle line a leaf gets: it hangs on the wall's face."""
        return leaf(self.kind, self.n) + (OUT if self.outer else 1.0) / 2

    def swing(self):
        return self.front(self.to, self.reach() + 0.1, 0.1) if self.kind in SWING else None

    def hits(self, o):
        a, b = self.swing(), o.swing()
        return bool(a and b and over(a, b) or a and o.kind != "window" and over(a, o.box(-MOUTH, MOUTH))
                    or b and self.kind != "window" and over(b, self.box(-MOUTH, MOUTH)))


class Room:
    def __init__(self, name, pts, parent=None):
        self.name, self.pts, self.parent = name, pts, parent
        self.kids = []


class Stretch:
    """A piece of a wall free for gaps: from p along u, at .. at + n; the rooms on its left and right hand, None for
    the street."""

    def __init__(self, p, u, at, n, a, b):
        self.p, self.u, self.at, self.n, self.a, self.b, self.phrase = p, u, at, n, a, b, None
        self.ends = [None, None]  # the corner it begins at, the one it ends at
        self.outer = a is None or b is None
        self.street = -1 if a is None else 1 if b is None else 0

    def names(self):
        return tuple(r.name if r else "street" for r in (self.a, self.b))

    def small(self):
        """The closet, the bath or the builtin on a side of an inner wall, or None"""
        return None if self.outer else next((r for r in (self.a, self.b) if r.name in SMALL), None)

    def may(self):
        """The kinds the rooms on the two sides allow."""
        small = [n for n in self.names() if n in SMALL]
        if self.outer:
            return set() if "builtin" in small else {"window"} if small else STREET
        return INSIDE if not small else SMALL_MAY[small[0]] if len(small) == 1 else set()


def ball(lane):
    """-> (the ball of the lane on the map of cells, how far it stays from the tip of a corner of 75 degrees and
    more)"""
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(lane * R) | 1,) * 2), 0.65 * lane / 2 + 0.75


def lanes_ok(m, lane=LANE):
    """What is left of a room is one piece, and a ball of the lane rolls all over it, but for the tips of its
    corners."""
    ys, xs = np.nonzero(m)
    if not len(ys):
        return False
    b, tip = ball(lane)
    m = np.pad(m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 2 * R).astype(np.uint8)
    core = cv2.erode(m, b)
    if cv2.connectedComponents(core, connectivity=4)[0] != 2:
        return False
    far = cv2.distanceTransform(1 - cv2.dilate(core, b), cv2.DIST_L2, 5)
    return float((far * m).max()) <= tip * R


def span(lo, hi, k):
    """the whole numbers lo .. hi of these rules at the share k -> (lo, hi), 1 at least"""
    lo = max(1, round(lo * k))
    return lo, max(lo, round(hi * k))


class Plan:
    """The rules of the language; the generator and the reader both go through add() and fill()."""

    def __init__(self, pts, door=DOOR):
        # door: the plan's single door, in thicknesses of its inner wall (<floor-plan door=>, DOOR where left out)
        self.door, self.kd = door, door / DOOR
        self.kr = self.kd  # the rooms' share
        self.lane = round(LANE * self.kd, 3)
        self.around, self.px = AROUND, None  # of the sheet, in units: its paper round the house; a px of the network's input
        # the sheet's walls are thick enough (can()): the outer and the inner ones for a sliding door, the inner ones
        # for a window
        self.slides, self.inner_windows = (True, True), True
        self.out = OUT  # the outer walls' thickness the gaps are thrown for: the sheet's own, or the most
        d = round(door, 3)
        self.kinds = {"door": (d, d), "double_door": (round(2 * d, 3),) * 2,
                      "slider": (round(SLIDER[0] * d, 1), round(SLIDER[1] * d, 1)),
                      **{k: tuple(round(v * self.kd, 1) for v in KINDS[k]) for k in ("opening", "gap")}}
        self.win_min = 0  # a window's least length by the sheet (on_sheet())
        # by the sheet: its inner walls hold an opening's two lines; its outer and its inner walls are thin at the
        # network's input (a window thrown into a thin wall is kept in P_WIN_THIN)
        self.opens, self.thin = True, (False, False)
        self.apart = NEAR  # a jog's piece across stands this far off the walls beside it at least, middle to middle
        self.house = Room("house", pts)
        self.rooms, self.gaps, self.walls = [self.house], [], []
        self.pillars, self.stubs = [], []  # (x, y, size, turn); (from, to, share)
        self.piers, self.pier_figs = [], []  # (the joint, thick, stem, shift, slide); their two boxes
        self.style = None  # {element of STYLE: {attribute: its words}}, and "variant"
        self.figure(pts)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        if min(xs) != 0 or min(ys) != 0:
            raise PlanError("a house begins at 0,0")
        self.w, self.h = max(xs), max(ys)
        self.X = (np.arange(math.ceil(self.w * R)) + 0.5 + 0.013)[None, :] / R  # off every line of whole points
        self.Y = (np.arange(math.ceil(self.h * R)) + 0.5 + 0.007)[:, None] / R
        self.own = np.where(inside(pts, self.X, self.Y), 0, -1)
        self.A, self.B = (np.array(v, float) for v in zip(*segments(pts)))
        self.L = lengths(self.A, self.B)
        if not lanes_ok(self.own == 0, self.lane):
            raise PlanError("the house has a crack")

    @staticmethod
    def figure(pts):
        S, bad = segments(pts), PlanError("a room is a polygon, its points clockwise, no wall of it shorter than its "
                                          "corners need")
        if len(pts) < 3 or any(math.dist(p, q) < JOG[0] - EPS for p, q in S) or area(pts) <= 0 or clean(pts) != pts:
            raise bad
        k, U = len(pts), [unit(p, q) for p, q in S]
        dot = lambda i, j: U[i % k][0][0] * U[j % k][0][0] + U[i % k][0][1] * U[j % k][0][1]
        # the piece across of a jog: short, a square corner at either end, the wall going on the way it went
        jog = [math.dist(*S[i]) < NEAR and abs(dot(i - 1, i)) < 0.02 and abs(dot(i, i + 1)) < 0.02
               and dot(i - 1, i + 1) > 0 for i in range(k)]
        if any(math.dist(*S[i]) < NEAR and not jog[i] for i in range(k)):
            raise bad
        if any(crosses(*a, *b) for i, a in enumerate(S) for b in S[i + 1:]):
            raise PlanError("a room's walls cross")
        for i, p in enumerate(pts):
            for j in range(k):
                if jog[i] and j == (i + 1) % k or jog[i - 1] and j == (i - 2) % k:
                    continue  # the two parts of a jogged wall stand as near as its piece across is long
                if j not in (i, (i - 1) % k):  # dist(p, *S[j]), the wall's direction reckoned once
                    a, ((ux, uy), d) = S[j][0], U[j]
                    s = min(max((p[0] - a[0]) * ux + (p[1] - a[1]) * uy, 0.0), d)
                    if math.hypot(p[0] - a[0] - s * ux, p[1] - a[1] - s * uy) < NEAR:
                        raise PlanError("a room's walls touch")
        for i in range(k):
            u, v = U[i - 1][0], U[i][0]
            if -u[0] * v[0] - u[1] * v[1] > math.cos(math.radians(SHARP)):
                raise PlanError(f"a room's corner is sharper than {SHARP} degrees")

    def on_sheet(self, around, px, long, open_least=0.0):
        """The sheet the gaps are thrown for: its paper round the house, a px of the network's input and its long
        side, in units. The lengths the layout by steps measures by the sheet and by the px of the input: an opening
        OPEN_LEN and an empty passage EMPTY_LEN of the sheet's side, a gap of a kind LEAST px at least (GAP_MIN).
        open_least: the shortest opening that holds the dashes of the sheet (open_fits() of the generator)."""
        self.around, self.px = around, px
        d = self.door
        up = lambda v: math.ceil(v * px * 10) / 10
        kinds = {"door": (d, d), "double_door": (round(2 * d, 3),) * 2,
                 "slider": (max(round(SLIDER[0] * d, 1), up(LEAST["slider"])), round(SLIDER[1] * d, 1)),
                 "opening": (max(OPEN_THICK, round(OPEN_LEN[0] * long, 1), up(LEAST["opening"]), open_least),
                             round(OPEN_LEN[1] * long, 1)),
                 "gap": tuple(round(v * long, 1) for v in EMPTY_LEN)}
        self.kinds = {k: (lo, max(lo, hi)) for k, (lo, hi) in kinds.items()}
        self.win_min = math.ceil(LEAST["window"] * px)

    def cells(self, pts):
        """-> (the part of the map round the polygon, which of its cells are within)"""
        xs, ys = [p[0] * R for p in pts], [p[1] * R for p in pts]
        z = (slice(max(0, math.floor(min(ys)) - 1), max(0, math.ceil(max(ys)) + 1)),
             slice(max(0, math.floor(min(xs)) - 1), max(0, math.ceil(max(xs)) + 1)))
        return z, inside(pts, self.X[:, z[1]], self.Y[z[0]])

    def owned(self, pts, i, slack=0):
        """The whole figure is of room i (slack: cells forgiven, for a slanted wall's rounding)."""
        if min(min(p) for p in pts) < -EPS or max(p[0] for p in pts) > self.w + EPS \
                or max(p[1] for p in pts) > self.h + EPS:
            return False
        z, m = self.cells(pts)
        return int((self.own[z][m] != i).sum()) <= slack

    def on_house(self, p, q):
        return any(max(dist(p, a, b), dist(q, a, b)) < EPS for a, b in segments(self.house.pts))

    @staticmethod
    def corner(theta, half, other):
        """How far along a wall the face of another one reaches, met at the angle theta; PIER more where they meet
        slantwise: a gap stands flush against a square corner alone (FLUSH_P of the layout by steps)."""
        return max(0.0, (other + half * math.cos(theta)) / math.sin(theta)) + (0.0 if square(theta) else PIER)

    def add(self, parent, name, pts):
        if parent.name in NOT_ROOMS:
            raise PlanError(f"nothing goes into a {parent.name}")
        self.figure(pts)
        r, p = Room(name, pts, parent), self.rooms.index(parent)
        w, h = (max(v) - min(v) for v in zip(*pts))
        if name == "builtin" and (len(pts) != 4 or min(w, h) > span(*BUILTIN_DEEP, self.kd)[1] + EPS):
            raise PlanError("a builtin is shallow")
        if name == "closet" and max(w, h) > span(*SIZES[name], self.kd)[1] + EPS:
            raise PlanError("a closet is tiny")
        P = np.array(pts, float)
        A, B = P, np.roll(P, -1, 0)
        d1, d2 = dists(P, self.A, self.B), dists(self.A, A, B)
        if ((d1 > EPS) & (d1 < NEAR)).any() or ((d2 > EPS) & (d2 < NEAR)).any():
            raise PlanError(f"a corner of {name} stands beside a wall, not on it")
        if not self.owned(pts, p, 3) or cross_any(P, self.A, self.B, self.L):
            raise PlanError(f"room {name} is not inside {parent.name}")
        PA, PB = (np.array(v, float) for v in zip(*segments(parent.pts)))
        mids = np.concatenate([(A * (4 - k) + B * k) / 4 for k in (1, 2, 3)])
        if dists(mids, PA, PB).min() > EPS:
            raise PlanError(f"room {name} touches no wall of {parent.name}")
        z, m = self.cells(pts)
        left = self.own == p
        left[z] &= ~m
        if not lanes_ok(left, self.lane):
            raise PlanError(f"room {name} leaves a crack of {parent.name}")
        parent.kids.append(r)
        self.rooms.append(r)
        self.own[z][m] = len(self.rooms) - 1
        self.A, self.B = np.concatenate([self.A, A]), np.concatenate([self.B, B])
        self.L = np.concatenate([self.L, lengths(A, B)])
        return r

    def owner(self, p):
        for r in reversed(self.rooms):  # a room always stands after its parent: the last one is the deepest
            if inside(r.pts, np.float64(p[0]), np.float64(p[1])):
                return r
        return None

    def stretches(self):
        """The rooms are in: every wall cut at every corner that stands on it."""
        corners = sorted({p for r in self.rooms for p in r.pts})
        same = lambda p: next(c for c in corners if math.dist(c, p) < EPS)  # one place, one point
        pieces = set()
        for r in self.rooms:
            for a, b in segments(r.pts):
                on = {same(c) for c in corners if dist(c, a, b) < EPS}
                on = sorted(on, key=lambda c: math.dist(c, a))
                pieces |= {tuple(sorted(v)) for v in zip(on, on[1:])}
        sides = {}
        for a, b in sorted(pieces):
            u, d = unit(a, b)
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            sides[a, b] = [self.owner((m[0] - q * u[1], m[1] + q * u[0])) for q in (-0.3, 0.3)]
        self.pieces = sides
        half = lambda v: OUT / 2 if None in sides[v] else 0.5
        self.solid = self.raster()
        self.walls = []
        for (a, b), (l, r) in sides.items():
            u, d = unit(a, b)
            ends = []
            for c, v in ((a, u), (b, (-u[0], -u[1]))):
                more = PIER
                for w in sides:
                    if c in w and w != (a, b):
                        o = unit(c, w[1] if w[0] == c else w[0])[0]
                        t = math.acos(max(-1.0, min(1.0, v[0] * o[0] + v[1] * o[1])))
                        if t < math.pi - 0.02:
                            more = max(more, self.corner(t, half((a, b)), half(w)))
                ends.append(more)
            w = Stretch(a, u, ends[0], d - ends[1] - ends[0], l, r)
            w.plan = self
            w.ends = [a, b]
            self.walls.append(w)
        for w in self.walls:  # to the thousandth: a gap flush against the wall's end leaves no sliver of it
            w.at, w.n = round(w.at, 3), round(w.n, 3)
        self.walls = [w for w in self.walls if w.n >= 4 and w.may()]

    def runs(self):
        """The inner walls whole: the pieces of one straight line that touch, as (from, to)."""
        out = []
        for a, b in (k for k, v in self.pieces.items() if None not in v):  # sorted: a run grows at its end alone
            for w in out:
                if w[1] == a and dist(a, w[0], b) < EPS:
                    w[1] = b
                    break
            else:
                out.append([a, b])
        return out

    def raster(self):
        """The walls at their thickest, 4 cells a unit, 9 units of street round them."""
        return np.array(walls(self, 4, 36, gaps=False)) > 0

    def free(self, g):
        """No wall under a leaf's swing."""
        q = self.swept(g)
        if q:
            m = np.zeros(self.solid.shape, np.uint8)
            cv2.fillPoly(m, [np.floor(np.array(q) * 4 + 36).astype(np.int32)], 1)
            if (self.solid & (m > 0)).any() or any(over(q, f) for two in self.pier_figs for f in two):
                raise PlanError(f"a {g.kind} opens into a wall")

    @staticmethod
    def swept(g):
        """The paper a leaf sweeps, a little more -> its four corners, or None for what does not swing"""
        if not g.swing():
            return None
        h = (OUT if g.outer else 1.0) / 2 + 0.3
        q = g.front(g.to, g.reach() + 0.3)
        k = h if g.to > 0 else -h
        return [g.point(g.at + 0.1, k), g.point(g.at + g.n - 0.1, k), q[2 if g.to > 0 else 1], q[3 if g.to > 0 else 0]]

    def figure_free(self, f, own=None):
        """A small wall stands free: the figure f whole in one room, no closet, or on the street within AROUND of
        the house; OFF from the middle line of every wall (own: but the line a stub stands on, from, to); before
        no gap; apart from the small walls there already."""
        c = (sum(p[0] for p in f) / len(f), sum(p[1] for p in f) / len(f))
        if min(min(p) for p in f) < 2 - AROUND or max(p[0] for p in f) > self.w + AROUND - 2 \
                or max(p[1] for p in f) > self.h + AROUND - 2:
            return False
        r = self.owner(c) if 0 <= c[0] <= self.w and 0 <= c[1] <= self.h else None
        z, m = self.cells(f)
        if r is None:
            if own or (self.own[z][m] >= 0).any():
                return False
        elif r.name in NOT_ROOMS or int((self.own[z][m] != self.rooms.index(r)).sum()) > 1:
            return False
        A, B = self.A, self.B
        if own:  # the walls on the stub's own line aside
            keep = np.array([max(line_off(a, *own), line_off(b, *own)) > EPS for a, b in zip(A.tolist(), B.tolist())])
            A, B = A[keep], B[keep]
        if len(A) and dists(np.array(list(f) + [c], float), A, B).min() < OFF:
            return False
        for g in self.gaps:
            deep = g.reach() + 1.5
            if over(f, g.box(-deep, deep, 1.5) if g.kind in SWING else g.box(-MOUTH - 1, MOUTH + 1, 1.5)):
                return False
        far = max(math.dist(c, p) for p in f)
        return all(math.dist(c, o) >= far + reach + 2 for o, reach in self.small())

    def small(self):
        """The small walls there already -> [(middle, how far it reaches from it)]"""
        out = [((x, y), size * 0.7072) for x, y, size, _ in self.pillars]
        for p, q, _ in self.stubs:
            out.append((((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), math.dist(p, q) / 2 + 0.5))
        for two in self.pier_figs:
            out += [middle(f) for f in two]
        return out

    def tee(self, c):
        """A joint of three inner walls, two of them in one line and the third square to it -> (the joint as the
        walls have it, the way the joining wall goes from it, the way of the wall that runs on), or None"""
        arms = [v for v in self.pieces if min(math.dist(c, v[0]), math.dist(c, v[1])) < EPS]
        if len(arms) != 3 or any(None in self.pieces[v] for v in arms):
            return None
        c = next(p for p in arms[0] if math.dist(c, p) < EPS)
        us = [unit(c, b if a == c else a)[0] for a, b in arms]
        for k in range(3):
            a, b = (us[j] for j in range(3) if j != k)
            if abs(a[0] * b[0] + a[1] * b[1] + 1) < 1e-6 and abs(us[k][0] * a[0] + us[k][1] * a[1]) < 0.02:
                return c, us[k], max(a, b)
        return None

    def passage(self, c, v):
        """How far from the joint c, going v along a wall, its first gap begins, a doorless one -> or None"""
        for w in self.walls:
            for k in (0, 1):
                if w.ends[k] == c and abs(w.u[0] * (1 - 2 * k) - v[0]) + abs(w.u[1] * (1 - 2 * k) - v[1]) < EPS:
                    ph = (w.phrase or [])[::1 - 2 * k]
                    if len(ph) < 3 or ph[1][0] not in ("opening", "gap"):
                        return None
                    return (w.at if k == 0 else math.dist(w.p, c) - w.at - w.n) + ph[0][1]
        return None

    def pier_shape(self, c):
        """-> (the joint, the joining wall's way, the other's, how far the passages begin: up the joining wall,
        against the other's way, along it), or None"""
        t = self.tee(c)
        if t is None:
            return None
        c, uj, uc = t
        far = [self.passage(c, v) for v in (uj, (-uc[0], -uc[1]), uc)]
        return None if None in far else (c, uj, uc, *far)

    def pier_walls(self, c, thick, stem, shift, slide):
        """A pier as the two walls it is drawn by -> (from, to, thickness) of the piece of the wall that runs on,
        of the joining wall's (from the far face of the first); and where the thin walls end at it: on the wall
        that runs on (from, to), up the joining wall"""
        c, uj, uc, sj, sa, sb = self.pier_shape(c)
        at = lambda s, q: (c[0] + uc[0] * s + uj[0] * q, c[1] + uc[1] * s + uj[1] * q)
        return ((at(-sa, shift), at(sb, shift), thick), (at(slide, shift - thick / 2), at(slide, sj), stem),
                (at(-sa, 0), at(sb, 0)), at(0, sj))

    def pier(self, c, thick, stem, shift=0.0, slide=0.0):
        """The joint c between its three passages made thick: the piece of the wall that runs on `thick`, moved
        `shift` towards the joining wall; the joining wall's piece `stem`, moved `slide` along the other."""
        got = self.pier_shape(c)
        if got is None or any(math.dist(got[0], p[0]) < EPS for p in self.piers):
            raise PlanError("a pier stands at a joint of three inner walls, a doorless passage up each of them")
        c, uj, uc, sj, sa, sb = got
        if not PIER_T[0] - EPS <= thick <= PIER_T[1] + EPS or not PIER_STEM[0] - EPS <= stem <= PIER_STEM[1] + EPS \
                or abs(shift) > (thick - 1) / 2 + EPS or abs(slide) > (stem - 1) / 2 + EPS:
            raise PlanError(f"a pier is {PIER_T[0]}-{PIER_T[1]} thick, its stem {PIER_STEM[0]}-{PIER_STEM[1]}, "
                            f"neither moved off a face of its wall")
        past = (sj - thick / 2 - shift, sa - stem / 2 + slide, sb - stem / 2 - slide)
        if min(past) < -EPS or past[0] > PIER_STUB * stem + EPS or max(past[1:]) > PIER_STUB * thick + EPS:
            raise PlanError(f"a passage begins past the pier's faces, no farther than {PIER_STUB:g} of its thicknesses")
        at = lambda s, q: (c[0] + uc[0] * s + uj[0] * q, c[1] + uc[1] * s + uj[1] * q)
        lo, hi = shift - thick / 2, shift + thick / 2
        two = ([at(-sa, lo), at(sb, lo), at(sb, hi), at(-sa, hi)],
               [at(slide - stem / 2, lo), at(slide + stem / 2, lo), at(slide + stem / 2, sj), at(slide - stem / 2, sj)])
        lines = ((c, at(1, 0)), (c, at(0, 1)))  # the walls on its own two lines aside
        keep = np.array([all(max(line_off(a, *v), line_off(b, *v)) > EPS for v in lines)
                         for a, b in zip(self.A.tolist(), self.B.tolist())])
        if keep.any() and dists(np.array(two[0] + two[1], float), self.A[keep], self.B[keep]).min() < NEAR \
                or any(over(f, q) for f in two for q in map(self.swept, self.gaps) if q) \
                or any(math.dist(m, o) < far + reach + 2 for m, far in map(middle, two) for o, reach in self.small()):
            raise PlanError("a pier stands free of the other walls, the leaves and the small walls")
        self.piers.append((c, thick, stem, shift, slide))
        self.pier_figs.append(two)

    def pillar(self, x, y, size, turn=0):
        if not PILLAR[0] - EPS <= size <= PILLAR[1] + EPS or turn not in TURNS:
            raise PlanError(f"a pillar is {PILLAR[0]}-{PILLAR[1]} wide, turned by one of {TURNS}")
        if not self.figure_free(pillar_box(x, y, size, turn)):
            raise PlanError("a pillar stands free in a room or on the street, off the walls and the gaps")
        self.pillars.append((x, y, size, turn))

    def stub_wall(self, p):
        """The wall a stub stands on -> (its ends, its thickness), or None"""
        for (a, b), v in self.pieces.items():
            if dist(p, a, b) < EPS:
                return (a, b), OUT if None in v else 1.0
        return None

    def stub(self, p, q, share):
        """From p on the middle line of a wall straight out to q, share of the wall thick."""
        on = self.stub_wall(p)
        if on is None or not SHARE[0] - EPS <= share <= SHARE[1] + EPS or math.dist(p, q) < EPS:
            raise PlanError("a stub stands on a wall, half of it to the whole of it thick")
        (a, b), t = on
        u, (v, d) = unit(a, b)[0], unit(p, q)
        long = (d - t / 2) / (share * t)
        if abs(u[0] * v[0] + u[1] * v[1]) > 0.02 or not STUB_LONG[0] - 0.05 <= long <= STUB_LONG[1] + 0.05:
            raise PlanError(f"a stub runs straight out of its wall, {STUB_LONG[0]}-{STUB_LONG[1]} of its thickness")
        if not self.figure_free(stub_box(p, q, t / 2, share * t), (a, b)):
            raise PlanError("a stub stands free in a room, off the other walls and the gaps")
        self.stubs.append((p, q, share))

    def gap(self, w, at, n, kind, to, end):
        """A gap of the stretch w, by the rules for one alone -> it"""
        if kind not in w.may():
            raise PlanError(f"no {kind} between {' and '.join(w.names())}")
        g = Gap(w.p, w.u, at, n, kind, to, end, w.street)
        g.wall = w
        r = w.small()
        if r is not None and r.name == "builtin":
            long = max(max(v) - min(v) for v in zip(*r.pts))
            ends = (g.point(at), g.point(at + n))
            side = max((math.dist(p, q) for p, q in segments(r.pts) if max(dist(v, p, q) for v in ends) < 2 * EPS),
                       default=0)
            if side < long - EPS or n < BUILTIN_OPEN * long - EPS:
                raise PlanError("a builtin opens by a slider along its length")
        self.free(g)
        return g

    def fill(self, w, phrase):
        """phrase: (kind, length, side, hung at the far end) one after another, the solid pieces too. A place along
        the wall is reckoned to the thousandth: the same gap wherever the pieces before it end."""
        if abs(sum(p[1] for p in phrase) - w.n) > EPS:
            raise PlanError("the phrase is not as long as its wall")
        at, new = w.at, []
        for i, (kind, n, to, end) in enumerate(phrase):
            if (kind == "solid") != (i % 2 == 0):
                raise PlanError("solid and gap go by turns")
            if n < 1 - EPS and not (kind == "solid" and (n >= STUB - EPS or i in (0, len(phrase) - 1) and abs(n) < EPS)):
                raise PlanError(f"a gap is 1 long at least, a solid piece {STUB}, or nothing at the wall's end")
            if kind != "solid":
                g = self.gap(w, at, n, kind, to, end)
                if any(g.hits(o) for o in self.gaps + new):
                    raise PlanError(f"a {kind} gets into another door")
                if w.small() and (new or any(o.wall.small() is w.small() for o in self.gaps)):
                    raise PlanError(f"a {w.small().name} has one passage at most")
                new.append(g)
            at = round(at + n, 3)
        if len(phrase) % 2 == 0:
            raise PlanError("a wall ends solid")
        self.gaps += new
        w.phrase = phrase


# ---- text

def num(v):
    return f"{round(v, 3):g}"


def write(plan):
    top = ET.Element(TOP)
    if plan.door != DOOR:
        top.set("door", num(plan.door))

    def put(up, r):
        e = ET.SubElement(up, r.name if r.name in NOT_ROOMS or r.parent is None else "room")
        if e.tag == "room":
            e.set("name", r.name)
        e.set("points", " ".join(f"{num(x)},{num(y)}" for x, y in r.pts))
        for k in r.kids:
            put(e, k)
    if plan.style:
        e = ET.SubElement(top, "style", variant=plan.style["variant"])
        for name in STYLE:
            ET.SubElement(e, name, plan.style[name])
    put(top, plan.house)
    for i, w in enumerate(plan.walls):
        if w.phrase:
            a, b = w.names()
            e = ET.SubElement(top, "wall", n=str(i + 1), first=a, second=b, length=num(w.n))
            for kind, n, to, end in w.phrase:
                q = ET.SubElement(e, kind, length=num(n))
                if to:
                    q.set("opens", "second" if to > 0 else "first")
                if end:
                    q.set("hinge", "end")
    for c, thick, stem, shift, slide in plan.piers:
        e = ET.SubElement(top, "pier", at=f"{num(c[0])},{num(c[1])}", thick=num(thick), stem=num(stem))
        for name, v in (("shift", shift), ("slide", slide)):
            if v:
                e.set(name, num(v))
    for x, y, size, turn in plan.pillars:
        e = ET.SubElement(top, "pillar", at=f"{num(x)},{num(y)}", size=num(size))
        if turn:
            e.set("turn", str(turn))
    for a, b, share in plan.stubs:
        ET.SubElement(top, "stub", {"from": f"{num(a[0])},{num(a[1])}", "to": f"{num(b[0])},{num(b[1])}",
                                    "share": num(share)})
    ET.indent(top)
    return ET.tostring(top, encoding="unicode")


def attr(e, name, make=str):
    try:
        return make(e.attrib[name])
    except (KeyError, ValueError):
        raise PlanError(f"<{e.tag}> has no good {name}") from None


def read_hinge(e, kind):
    v = e.get("hinge", "start")
    if v not in ("start", "end") or v == "end" and kind != "door":
        raise PlanError(f"no such hinge: {v} of a {kind}")
    return v == "end"


def read_points(e, name="points"):
    def make(s):
        pts = [tuple(float(v) for v in p.split(",")) for p in s.split()]
        if any(len(p) != 2 or not all(map(math.isfinite, p)) for p in pts):
            raise ValueError(s)
        return pts
    return attr(e, name, make)


def read_point(e, name):
    pts = read_points(e, name)
    if len(pts) != 1:
        raise PlanError(f"<{e.tag}> has no good {name}")
    return pts[0]


def read_room(plan, p, e):
    if e.tag not in ("room",) + NOT_ROOMS:
        raise PlanError(f"no such element: <{e.tag}>")
    r = plan.add(p, attr(e, "name") if e.tag == "room" else e.tag, read_points(e))
    for k in e:
        read_room(plan, r, k)


def read_wall(plan, e):
    i = attr(e, "n", int)
    if not 1 <= i <= len(plan.walls):
        raise PlanError(f"no wall {i}")
    w = plan.walls[i - 1]
    if w.phrase:
        raise PlanError(f"wall {i} is filled twice")
    if w.names() != (attr(e, "first"), attr(e, "second")) or abs(w.n - attr(e, "length", float)) > EPS:
        raise PlanError(f"wall {i} is {' and '.join(w.names())}, {num(w.n)} long")
    phrase = []
    for q in e:
        to = {"first": -1, "second": 1, None: 0}.get(q.get("opens"))
        if to is None or (q.tag in SWING) != bool(to):
            raise PlanError(f"<{q.tag}> opens nowhere, or should not")
        phrase.append((q.tag, attr(q, "length", float), to, read_hinge(q, q.tag)))
    plan.fill(w, phrase)


def read_style(e):
    out = {"variant": str(attr(e, "variant", int))}
    if sorted(q.tag for q in e) != sorted(STYLE):
        raise PlanError(f"a style has {', '.join(STYLE)}, one of each")
    for q in e:
        rules = STYLE[q.tag]
        for name, rule in rules.items():
            v = q.get(name.strip("[]"))
            if v is None and name[0] == "[":
                continue
            if isinstance(rule, tuple):
                good = v in rule
            elif rule == "*":
                good = bool(v)
            else:
                lo, hi = map(float, rule.split())
                good = lo <= attr(q, name.strip("[]"), float) <= hi
            if not good:
                raise PlanError(f"<{q.tag}> has no good {name.strip('[]')}")
        extra = set(q.attrib) - {n.strip("[]") for n in rules}
        if extra:
            raise PlanError(f"<{q.tag}> has no {', '.join(sorted(extra))}")
        out[q.tag] = dict(q.attrib)
    return out


def read(text, styled=True):
    """styled off: a plan as thrown, its look not thrown yet"""
    try:
        top = ET.fromstring(text)
    except ET.ParseError as e:
        raise PlanError(f"not XML: {e}") from None
    house = top.find("house")
    if top.tag != TOP or house is None:
        raise PlanError(f"the text is a <{TOP}> with a house")
    door = attr(top, "door", float) if "door" in top.attrib else DOOR
    if not 1 <= door <= 40:
        raise PlanError("a door is 1-40 thicknesses of the inner wall wide")
    plan = Plan(read_points(house), door)
    for k in house:
        read_room(plan, plan.house, k)
    # ~~a house has a closet at least~~ (2026-12-28, docs/adr/0088: closets in P_CLOSETS of the plans, as the layout by
    # steps has them)
    plan.stretches()
    for e in top.findall("wall"):
        read_wall(plan, e)
    for e in top.findall("pier"):
        plan.pier(read_point(e, "at"), attr(e, "thick", float), attr(e, "stem", float),
                  *(attr(e, name, float) if name in e.attrib else 0.0 for name in ("shift", "slide")))
    for e in top.findall("pillar"):
        plan.pillar(*read_point(e, "at"), attr(e, "size", float), attr(e, "turn", int) if "turn" in e.attrib else 0)
    for e in top.findall("stub"):
        plan.stub(read_point(e, "from"), read_point(e, "to"), attr(e, "share", float))
    look = top.find("style")
    if look is None and styled:
        raise PlanError("a plan has a style")
    plan.style = None if look is None else read_style(look)
    return plan


# ---- random

def ends(pts, k, a, b):
    """The points a and b away from corner k, back along the wall before it and on along the wall after it."""
    p, c, q = pts[k - 1], pts[k], pts[(k + 1) % len(pts)]
    (ux, uy), (vx, vy) = unit(c, p)[0], unit(c, q)[0]
    if k % 2 == 0:  # a along x, b along y, whichever wall comes first
        a, b = b, a
    return (c[0] + ux * a, c[1] + uy * a), (c[0] + vx * b, c[1] + vy * b)


def entered(gaps, r):
    """The room has an entry: a door or a passage in a wall of it; a closet's, a bath's or a builtin's own entry is
    none for the room it leads from."""
    small = r.name in SMALL
    return any(g.kind != "window" and r in (g.wall.a, g.wall.b) and (small or g.wall.small() is None) for g in gaps)


def band(pts, t):
    """The wall round a polygon, t thick: a figure a segment, their corners mitred."""
    S, rims = segments(pts), []
    for side in (-t / 2, t / 2):
        rim = []
        for k in range(len(pts)):
            (ux, uy), (vx, vy) = unit(*S[k - 1])[0], unit(*S[k])[0]
            c = side / (1 + ux * vx + uy * vy)  # the two normals' sum, as long as the corner needs
            rim.append((pts[k][0] - (uy + vy) * c, pts[k][1] + (ux + vx) * c))
        rims.append(rim)
    k = len(pts)
    return [[rims[0][i], rims[0][(i + 1) % k], rims[1][(i + 1) % k], rims[1][i]] for i in range(k)]


def paint(m, f, s, pad, v):
    """A figure on the mask: the pixels whose centres are within, so a gap takes off just what the wall put there."""
    q = [(x * s + pad, y * s + pad) for x, y in f]
    xs, ys = [p[0] for p in q], [p[1] for p in q]
    x0, y0 = max(0, math.floor(min(xs))), max(0, math.floor(min(ys)))
    z = m[y0:math.ceil(max(ys)) + 1, x0:math.ceil(max(xs)) + 1]
    z[inside(q, np.arange(x0, x0 + z.shape[1])[None, :] + 0.4999, np.arange(y0, y0 + z.shape[0])[:, None] + 0.4999)] = v


def walls(plan, s, pad, gaps=True, out=OUT):
    """gaps: True, False or "inner": which of them are cut"""
    m = np.zeros((math.ceil(plan.h * s + 2 * pad), math.ceil(plan.w * s + 2 * pad)), np.uint8)
    for r in plan.rooms[1:] + [plan.house]:
        for f in band(r.pts, out if r.parent is None else 1.0):
            paint(m, f, s, pad, 255)
    for g in plan.gaps:
        if gaps is True or gaps and not g.outer:
            t = (out if g.outer else 1.0) / 2 + (0 if min(map(abs, g.u)) < 1e-9 else 0.001)
            paint(m, g.box(-t, t), s, pad, 0)
    return m


def check(plan):
    """By the pixels: with the gaps shut as many closed areas as rooms, and the street; by the walls: every room has
    an entry (the generator's rule: the language asks none)."""
    m = (walls(plan, 4, 12, False) == 0).astype(np.uint8)
    return cv2.connectedComponents(m, connectivity=4)[0] - 1 == len(plan.rooms) + 1 \
        and all(entered(plan.gaps, r) for r in plan.rooms)
