# the order of a plan (spec_simulator_plan, "The order of a plan", v101.5): the sheet, the house, the walls with the
# small rooms, the gaps, what fills them, the free space -- each step places only into what the steps before left
# free, nothing is taken back after

GAPS_MAX = 5  # R101: a wall holds at most this many gaps, the empty passages and every window of a row counted ...
GAPS_SOLID_LEN = 1 / 3  # ... a wall this share of the frame long or longer ...
GAPS_SOLID = 0.3  # ... is solid in this share of the cases
# the gaps a wall is dealt, 0..5 (R101): outer walls that hold a window, outer walls that do not (thin), inner walls;
# one more than v101.4's walls held (a third find no room), over five five
GAPS_N_W = {"outer": (0.0, 0.14, 0.26, 0.24, 0.18, 0.18),
            "thin": (0.33, 0.37, 0.2, 0.08, 0.02, 0.0),
            "inner": (0.0, 0.09, 0.23, 0.23, 0.18, 0.27)}
WIN_WALLS_MIN = 2  # windows on this many outer walls of a plan at least (the author, 2026-12-17, docs/adr/0041: "plans
# without windows are forbidden; gaps may not fall to some walls, but never to all at once")
EMPTY_A_WALL = 1  # empty passages a wall at most: no wall chopped into dashes (the author, 2026-12-17, docs/adr/0040)
GAP_TRIES = 12  # tries a gap gets for a place where it fits; none fits: the gap is not made
# the passages from the rooms (the author, 2026-12-18: "the support is the room, not the wall"): every room reached --
# from any room to any other and out of the house; what goes into a passage a coin that falls more often on the kind
# the plan holds fewest of, so that over the set every kind in a wall comes out alike (the windows apart)
PASS_KINDS = {"outer": ("door", "door2", "door-s", "garage"),  # no opening outside; an empty outer gap a window's twin;
              # "garage": the gate's one line, drawn with no label (the author, 2026-12-31, docs/adr/0109)
              "inner": ("door", "door2", "door-s", "opening", "empty", "garage"),
              "tilted": ("door", "door-s", "opening", "empty"),
              "small": ("door", "door2", "door-s")}  # a small room's one gap (the author: strictly one)
# the author, 2026-12-22: a room left closed is tried again, any kind its wall's table allows ("anything goes": every
# gap is an entrance), this many rounds more; the plan drawn again only when none fits even so (rooms_reached())
PASS_ROUNDS = 3
# the author, 2026-12-22: those rounds may go one gap past a wall's count (R101), a solid wall's too -- in the closed
# rooms half the stretches lay in walls whose count was spent, a solid wall by them in most
PASS_OVER = 1
PASS_W = {"door": 1.0, "door2": 0.45, "door-s": 1.0, "opening": 1.0, "empty": 1.0, "garage": 1.0}  # the kinds' base
# weights (the same: the coin alone evens them out within a plan, the base what never fits as often); the double
# door's 0.45 (the author, 2026-12-24): a third of all the swing doors over the set double, two thirds single --
# measured 0.339 and 0.315 on two sets of 300 plans with the label boxes kept apart (label_free()); ~~0.65~~ before
# them (0.338, 0.321), 0.34-0.37 at ~~1.0~~
PASS_PULL = 2  # the coin: a kind's weight its base over (1 + as many of it on the plan) to this power
P_PASS_MORE = 0.5  # a pair of rooms already reached one from the other: one more passage between them in this share
P_PASS_OUT = 0.3  # ... a room and the outside
P_WIN_INNER = 0.1  # inner walls with a window (the author, 2026-12-18: courtyards, galleries, verandas, porches,
# annexes, rooms watched through glass)
FIRE_CLEAR = 0.6  # the clearance before a fireplace: this share of its width deep ...
FIRE_CLEAR_T = 1.6  # ... this many thicknesses of its wall at least (the author, 2026-12-15)
DOOR_LEN = (0.025, 0.125)  # a door's gap, a share of the sheet: the widest as the largest real doors (measured
# 2026-12-31 on the author's word, docs/adr/0116; 0.08 until then) ...
DOOR2_LEN = (0.055, 0.15)  # ... a double door's
_DOOR_W = None  # the plan's one width of a single door, a share of SIZE * _DK, set once a plan by _one_plan() (the
# author, 2026-12-23: "the width of a single door is one a drawing"): thrown in DOOR_LEN by its own dice, whatever
# the walls (the author, 2026-12-24, after v195: "tying the door's size to the wall's thickness failed -- big doors in
# thin walls all over, and the other way round"; ~~DOOR_T thicknesses of its inner walls~~, v193-v195, docs/adr/0062);
# None: each door its own
DOOR_ONE_A_PLAN = True  # True: every door of a plan _DOOR_W wide, a double door two of it, doors in thick walls too
# (v190-v191, v193-); ~~False (v192, 2026-12-24): each door thrown in DOOR_LEN / DOOR2_LEN, at least 2 / 3 thicknesses
# of its wall, as v178 -- the test whether the one width cost v190 and v191 their real poly AP50 (0.516 and 0.506
# against v178's 0.544)~~; the step windows, the tiles and the cabinets measure by _DOOR_W either way
# ~~DOOR_T = 6.0: the single door's gap, this many thicknesses of the plan's inner walls (docs/adr/0062: 1062 doors of
# 317 drawings, median 6.00)~~ withdrawn by the author, 2026-12-24, after v195 (above)
GAP_MIN = {"window": (1.0, 12.0), "door": (0.0 if DOOR_ONE_A_PLAN else 2.0, 14.0), "door-s": (0.0, 20.0),  # door-s
           # ~~1.8~~ thicknesses: a slider is measured by the plan's door (the author, 2026-12-27, docs/adr/0080)
           "door2": (0.0 if DOOR_ONE_A_PLAN else 3.0, 22.0),
           "opening": (3.0, 20.0)}  # door 0.0 / door2 0.0 thicknesses under DOOR_ONE_A_PLAN (the author, 2026-12-23,
# his crops: a door stands in a thick wall too, its width the plan's one)  # a gap of each kind at least this many thicknesses of its wall and this many px
# long at the network's input -- the real labels' narrowest (the lowest hundredth of 3248 gaps measured along the wall
# that goes on beside them, a picture over 1024 shrunk to 1024; the author, 2026-12-22: no gap narrower than its wall)
DOOR_INK = 2  # px a door's lines reach past its box (the leaf's width, the anti-aliasing): kept off the others too
GAP_RUN = 0.5  # a gap at a cross wall: in this share across the whole stretch between two cross walls where free
# a passage right against a cross wall (the author, 2026-12-18: "an instance set in a corner, not between two piers"),
# as often as on the real plans (sliders 326, openings 281: a slider at a cross wall 43%, an opening 69%; the doors
# about a fifth)
FLUSH_P = {"door": 0.2, "door2": 0.2, "door-s": 0.43, "opening": 0.69, "empty": 0.4, "garage": 0.0}


class Room:
    """what is taken on the drawing, one list a kind: the walls, the swings of the doors, the clearances of the gaps
    (R54), the fireplaces with the clearance before them -- a new thing is measured against them in its own box"""

    def __init__(self, walls):
        self.walls, self.swings, self.clears, self.fires = walls, [], {}, []
        self._lab = {}  # the turned boxes of the labelled gaps, reckoned once (label_box())
        self._bbs = {}  # a polygon's points and box, reckoned once (hits() runs thousands of times a plan)

    def _pts(self, key, pp):
        """-> (points float32, (x0, y0, x1, y1)) of pp, kept under key with pp itself (an id reused is not mistaken)"""
        got = self._bbs.get(key)
        if got is None or got[0] is not pp:
            p = np.float32(pp).reshape(-1, 2)
            got = self._bbs[key] = (pp, p, _pts_box(p))
        return got[1], got[2]

    def _wall_pts(self, o):
        key = ("wall", id(o), o.p0, o.p1, o.t, o.e0, o.e1)
        got = self._bbs.get(key)
        if got is None or got[0] is not o:
            p = np.float32(seg_rect(o.p0, o.p1, o.t, o.e0, o.e1)).reshape(-1, 2)
            got = self._bbs[key] = (o, p, _pts_box(p))
        return got[1], got[2]

    @staticmethod
    def _local(box, pad=1):
        b = np.float32(box).reshape(-1, 2)
        x0, y0 = np.floor(b.min(0)).astype(int) - pad
        x1, y1 = np.ceil(b.max(0)).astype(int) + pad
        return np.float32([x0, y0]), (y1 - y0 + 1, x1 - x0 + 1), (x0, y0, x1, y1)

    @staticmethod
    def _meets(bb, pp):
        p = np.float32(pp).reshape(-1, 2)
        return not (p[:, 0].max() < bb[0] or p[:, 0].min() > bb[2] or p[:, 1].max() < bb[1] or p[:, 1].min() > bb[3])

    @staticmethod
    def _over(bb, b):
        """_meets() by the two boxes"""
        return not (b[2] < bb[0] or b[0] > bb[2] or b[3] < bb[1] or b[1] > bb[3])

    def hits(self, box, own, skip=None, grow=0):
        """-> (pixels of box over walls joined to own, over walls apart from it, over swings, clearances of other
        gaps than skip and fireplaces -- the box grown by grow px for these, its ink's width) -- own's body left out"""
        off, shape, bb = self._local(box, 1 + grow)
        bx0, by0, bx1, by1 = (int(v) for v in bb)  # plain numbers: a numpy scalar compares many times slower
        m, own_m = np.zeros(shape, np.uint8), np.zeros(shape, np.uint8)
        cv2.fillPoly(m, [np.round(np.float32(box).reshape(-1, 2) - off).astype(np.int32)], 1)
        mg = cv2.dilate(m, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8)) if grow else m
        cv2.fillPoly(own_m, [np.round(np.float32(seg_rect(own.p0, own.p1, own.t, own.e0, own.e1)) - off)
                             .astype(np.int32)], 1)
        free = (m > 0) & (own_m == 0)
        joined, apart, taken = np.zeros_like(m), np.zeros_like(m), np.zeros_like(m)
        for o in self.walls:
            if o is own:
                continue
            r, (x0, y0, x1, y1) = self._wall_pts(o)
            if not (x1 < bx0 or x0 > bx1 or y1 < by0 or y0 > by1):  # _over(), inline: it runs a million times a set
                cv2.fillPoly(joined if _joined(own, o) else apart, [np.round(r - off).astype(np.int32)], 1)
        others = [(("s", id(pp)), pp) for pp in self.swings + self.fires] + \
                 [(("c", k), c) for k, c in self.clears.items() if k != skip]
        for key, pp in others:
            p, (x0, y0, x1, y1) = self._pts(key, pp)
            if not (x1 < bx0 or x0 > bx1 or y1 < by0 or y0 > by1):
                cv2.fillPoly(taken, [np.round(p - off).astype(np.int32)], 1)
        return int(np.count_nonzero(free & (joined > 0))), int(np.count_nonzero(free & (apart > 0))), \
            int(np.count_nonzero((mg > 0) & (own_m == 0) & (taken > 0))), int(np.count_nonzero(m))


def _pts_box(p):
    """the box of points p (float32) as plain floats, exactly their values (hits() compares them by the million)"""
    return (float(p[:, 0].min()), float(p[:, 1].min()), float(p[:, 0].max()), float(p[:, 1].max()))


def clear_box(wl, a, b):
    """R54: the clearance of the gap [a, b] of wl, both faces"""
    d = wl.t / 2 + min(max(CLEAR_MIN * wl.t, CLEAR_DEPTH * (b - a)), CLEAR_MAX * SIZE)
    return seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=-d, n1=d)


def clear_ok(room, wl, a, b, skip=None):
    """R54: the clearance of a passage meets no wall joined to wl beyond a few pixels (R31's measure), no other wall,
    swing or fireplace beyond 4 px"""
    joined, apart, taken, area = room.hits(clear_box(wl, a, b), wl, skip, DOOR_INK)  # a door's ink past its box
    return joined <= max(4, 0.05 * area) and apart <= 4 and taken <= 4


LABEL_OVER = 0.0  # px: two labelled gaps' straight boxes in the turned drawing overlap by no more, touching allowed (the author,
# 2026-12-24: "see that they do not get into one another by the bounding boxes"; 26 pairs of doors in 7 plans of 40
# did, nearly all in turned plans, two doors on both sides of a wall or at one corner, their marks apart)
_TURN = [0.0]  # the plan's turn in degrees (R91), set by _one_plan_try() before any gap is cut


def gap_label(wl, a, b, kind, side, hinge):
    """the label polygon of a gap as render's labels() makes it, or None: a window or a gap with no label"""
    if kind in ("door", "door2"):
        return door_label(wl, a, b, kind, side, hinge)
    if kind == "door-s" and SLIDE_DRAWN:
        if (a, b) in getattr(wl, "slide", {}) or (a, b) not in getattr(wl, "slide_max", {}):
            return slide_label(wl, a, b)
        out, off = wl.slide_max[(a, b)]  # not drawn yet: its leaves at the most (slide_ok())
        ga, gb = gap_run(wl, a, b, DOOR_GRIP)
        return seg_rect(wl.p0, wl.p1, wl.t + 2 * off, a=ga - out, b=gb + out)
    if kind == "opening" and OPEN_DRAWN:
        return opening_label(wl, a, b)
    if kind == "empty" and hinge == GAP_LINE:
        return gap_line_label(wl, a, b, side)
    return None


def turned_box(poly):
    """the straight box of a polygon in the drawing turned by _TURN (cv2.getRotationMatrix2D's sense) -> x0, y0, x1, y1;
    the shift and the scale after it move every box alike"""
    th = math.radians(_TURN[0])
    c, s = math.cos(th), math.sin(th)
    p = np.float64(poly).reshape(-1, 2)
    x, y = c * p[:, 0] + s * p[:, 1], -s * p[:, 0] + c * p[:, 1]
    return float(x.min()), float(y.min()), float(x.max()), float(y.max())


def boxes_over(p, q):
    """two turned boxes overlap by more than LABEL_OVER both ways"""
    return min(p[2], q[2]) - max(p[0], q[0]) > LABEL_OVER and min(p[3], q[3]) - max(p[1], q[1]) > LABEL_OVER


def label_free(room, wl, a, b, kind, side, hinge, more=()):
    """a gap's label meets no labelled gap's cut so far by its turned straight box (LABEL_OVER); the gap's own place
    on wl left out. Reckoned with the gap cut in wl (and the cuts `more` of wl, a pair placed together): a label's grip
    of the wall at a jamb (R102) reaches as far as the next gap's half-pier, so the labels on wl are those of the wall
    as it will stand"""
    new = (a, b, kind, side, hinge)
    keep = wl.cuts
    wl.cuts = sorted([c for c in keep if not (c[0] < b and c[1] > a)] + [new] + list(more))
    try:
        poly = gap_label(wl, *new)
        if poly is None:
            return True
        box = turned_box(poly)
        for o in [wl] + [o for o in room.walls if o is not wl]:
            for c in o.cuts:
                if c == new:
                    continue
                key = (id(o), o.p0, o.p1, o.t, c) + ((tuple(o.cuts),) if o is wl else ())
                if key not in room._lab:
                    q = gap_label(o, *c)
                    room._lab[key] = turned_box(q) if q is not None else None
                if room._lab[key] is not None and boxes_over(box, room._lab[key]):
                    return False
        return True
    finally:
        wl.cuts = keep


def door_ok(room, wl, a, b, kind, side, hinge, skip):
    """R31, R54: a door's box covers no other wall beyond its jambs (4 px and a twentieth of the box), no swing, no
    clearance of another gap, no fireplace beyond 4 px; inside the sheet"""
    if not gap_wide(kind, b - a, wl.t):  # GAP_MIN, every door's way (2026-12-22)
        return False
    box = door_geom(wl, a, b, kind, side, hinge)[0]
    if not clip_ok(box):
        return False
    joined, apart, taken, area = room.hits(box, wl, skip, DOOR_INK)
    return joined + apart <= max(4, 0.05 * area) and taken <= 4 and label_free(room, wl, a, b, kind, side, hinge)


def cap_ok(wl, k=1):
    """R101: k gaps more leave the wall within its count"""
    return len(wl.cuts) + k <= max(wl.nmax, 0)


def win_fit(wl):
    """what a window in wl holds at the sheet's scale (the step before): -> the band of the plan's look (n0, n1, k),
    or None -- the wall cannot hold it and gets no window ("One look a plan", 3)"""
    return window_in(wl, _WINLOOK)  # "One look a plan", 3: the plan's look reckoned at the sheet's scale, in this wall


def door_look(rnd, double):
    """the hinge field of a swing door: the hinge, door2's bi-fold (2), a part open with its angle and arc mode
    (door_code())"""
    if DOOR_BRUSHES:  # the author, 2026-12-24: one of the brushes
        return door_brush(rnd, double)
    if double:
        hinge = 2 if rnd.random() < 0.25 else 0
    else:
        hinge = rnd.choice([0, 1])
    if DOORS_V101:  # the author, 2026-12-24
        return door_v101(rnd, double, hinge)
    if hinge != 2:  # the leaf at 90 by the coin P_DOOR_90, else even from DOOR_ANG's least to its most (the author,
        # 2026-12-22; ~~0.35 of the
        # single doors and 0.5 of the double ones 20-70 degrees, the rest 90~~); the arc as before: a part open one may
        # have none, a double one the sweeps back to the middle; from 90 on the whole sweep
        ang = 90 if rnd.random() < P_DOOR_90 else rnd.randint(*DOOR_ANG)  # a coin, then even (2026-12-22)
        mode = 0
        if ang < 90:
            mode = 1 if rnd.random() < 0.3 else 0
            if double and mode == 0 and rnd.random() < P_DOOR2_SWEEP:
                mode = rnd.choice([2, 3])
        hinge += 100 * ang + 100000 * mode
    if double and rnd.random() < P_DOOR2_APART:  # leaves that do not meet (2026-12-19), swing and folding alike
        hinge += 1000000 * rnd.randint(*DOOR2_APART)
    return hinge


SWING_EVEN = True  # the author, 2026-12-28: the one entry of a small room and a door from the street swing in and
# out alike by the plan's count -- the side the plan holds fewer of is tried first, the other where the leaf has no
# room there; off: either side first by the dice (the doors between two rooms always so: neither side is "in")


def swing_first(swung, into):
    """the side a door is tried on first by the plan's count of the doors that swing in and out (swung), `into` the
    side of its wall that is "in" -> the side, or None: as many of either, the dice say"""
    if not SWING_EVEN or swung["in"] == swung["out"]:
        return None
    return into if swung["in"] < swung["out"] else -into


def try_door(room, wl, a, b, kind, rnd, gid, sides=None, first=None):
    """a swing door into the gap [a, b] where its box fits, either side tried, `first` before the other -> the cut or
    None"""
    hinge = door_look(rnd, kind == "door2")
    order = sides or rnd.sample([-1, 1], 2)
    if first in order:
        order = [first] + [s for s in order if s != first]
    for side in order:
        if door_ok(room, wl, a, b, kind, side, hinge, gid):
            room.swings.append(door_geom(wl, a, b, kind, side, hinge)[0])
            return a, b, kind, side, hinge
    return None


def small_rooms(walls, cells):
    """the small rooms (step 3): every wall along a side of a cell holds no gap there but the cell's own (its front)"""
    for (x0, y0, x1, y1), front, _, _ in cells:
        for wl in walls:
            if wl is front or wl.pillar:
                continue
            for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1))):
                s0, d0 = wl.project(p)
                s1, d1 = wl.project(q)
                if max(d0, d1) <= wl.t / 2 + 1 and min(s0, s1) < wl.len and max(s0, s1) > 0:
                    wl.blocked.append((min(s0, s1) - wl.t, max(s0, s1) + wl.t))


def deal_counts(walls, rnd):
    """R101: every wall its count of gaps -- a long one solid in GAPS_SOLID of the cases, the others by GAPS_N_W"""
    frame = max(CW, CH)
    for wl in walls:
        kind = "inner" if not wl.outer else "outer" if win_fit(wl) and wl.t * _TSCALE >= WIN_THIN_T else "thin"
        if wl.pillar or wl.len < 3 * wl.t + 12:
            wl.nmax = 0
        elif wl.len >= GAPS_SOLID_LEN * frame:  # a long wall: solid, or one gap at least
            wl.nmax = 0 if rnd.random() < GAPS_SOLID else rnd.choices(range(1, GAPS_MAX + 1), GAPS_N_W[kind][1:])[0]
        else:
            wl.nmax = rnd.choices(range(GAPS_MAX + 1), GAPS_N_W[kind])[0]


def starts(wl, L, m):
    """the places a gap L long may start at in wl, off its ends, joints, other gaps and fireplaces by m -> [(lo, hi)]"""
    lo, out = m, []
    for c0, c1 in sorted([(c[0], c[1]) for c in wl.cuts] + list(wl.blocked) + [(f[0], f[1]) for f in wl.fires]):
        if c0 - m - L >= lo:
            out.append((lo, c0 - m - L))
        lo = max(lo, c1 + m)
    if wl.len - m - L >= lo:
        out.append((lo, wl.len - m - L))
    return out


def end_joints(wl, walls):
    """the cross walls wl's own ends meet (wl.blocked holds only the walls joining it along its length): each as a
    joint (s0, s1) along wl, its face where block_junctions() puts one, 2 px past it"""
    out = []
    for end, p in ((0, wl.p0), (1, wl.p1)):
        for other in walls:
            if other is wl or other.pillar:
                continue
            s, d = other.project(p)
            if d < other.t / 2 + wl.t and -wl.t <= s <= other.len + wl.t:
                h = other.t / 2 + 2
                out.append((-h, h) if end == 0 else (wl.len - h, wl.len + h))
                break
    return out


def flush_gap(wl, L, rnd, room, within):
    """a passage against a cross wall (FLUSH_P): with GAP_RUN the whole free stretch between two joints of wl.blocked
    (a corner or a joined wall) where its length is one a gap may have, else an end at a joint's face, L long, the
    other end kept off the rest by wl.t + 3 as place() keeps it; inside within (s0, s1), the stretch of the two rooms
    it joins; its clearance free (R54) -> (a, b) or None"""
    w0, w1 = within[0] - 3, within[1] + 3
    S, m = SIZE * _DK, wl.t + 3
    taken = sorted([(c[0], c[1]) for c in wl.cuts] + [(f[0], f[1]) for f in wl.fires])
    joints = sorted(wl.blocked + end_joints(wl, room.walls))
    if rnd.random() < GAP_RUN:
        runs = []
        for (p0, p1), (q0, q1) in zip(joints, joints[1:]):
            a, b = max(p1 - 1.5, 0.0), min(q0 + 1.5, wl.len)
            if min(slide_range(S)[0], OPEN_LEN[0] * S) <= b - a <= max(slide_range(S)[1], OPEN_LEN[1] * S) and \
                    all(b + m <= c0 or a >= c1 + m for c0, c1 in taken):
                runs.append((a, b))
        rnd.shuffle(runs)
        for a, b in runs:
            if w0 <= a and b <= w1 and clear_ok(room, wl, a, b):
                return a, b
    spots = []
    for j0, j1 in joints:
        spots += [(j1 - 1.5, 1), (j0 + 1.5, -1)]  # the faces of the joint (block_junctions() adds 2 px a side)
    rnd.shuffle(spots)
    for f, d in spots:
        a, b = (f, f + L) if d > 0 else (f - L, f)
        if a < -0.5 or b > wl.len + 0.5 or a < w0 or b > w1:
            continue
        a, b = max(a, 0.0), min(b, wl.len)
        if all(b + m <= c0 or a >= c1 + m for c0, c1 in taken) and all(
                (d > 0 and abs(j1 - 2 - f) < 1) or (d < 0 and abs(j0 + 2 - f) < 1) or b + m <= j0 or a >= j1 + m
                for j0, j1 in joints) and clear_ok(room, wl, a, b):
            return a, b
    return None


# the author, 2026-12-29, on a real drawing and a count on a hundred of them (docs/adr/0102): openings from post to
# post, in a chain -- a stretch of an inner wall left as posts, a dashed line from each to the next and no wall
# between them. The share of the plans, the count of a chain and the post's length are the assistant's, provisional
P_OPEN_CHAIN = 0.5  # plans that try a chain of openings, one a plan (a wall for it found in 0.44 of them) ...
OPEN_CHAIN_N = (2, 3)  # ... of this many openings, within the wall's count (R101) ...
OPEN_CHAIN_POST = (1.0, 2.5)  # ... a post between two of them this many thicknesses of its wall long
OPEN_CHAIN_JOINT = 6.0  # a cross wall the chain goes through is a post too, up to this many thicknesses long


def open_chain(walls, rnd, room):
    """docs/adr/0102: one chain of openings a plan. An inner wall is walked from one of its joints (a cross wall, the
    wall's own end): an opening runs from the joint's face to a post -- a piece of the wall OPEN_CHAIN_POST thicknesses
    long -- or, where no further opening fits before it, to the face of the next joint, which stands as the post; the
    next opening starts past the post. Every opening by the openings' own rules: its length (OPEN_LEN), its dashes
    (open_fits()), its clearance (R54), its label apart from the others'; the chain stops at the first that fails and
    is cut only with OPEN_CHAIN_N[0] openings at least -> (wall, its chain's cuts) or None"""
    S = SIZE * _DK
    lo, hi = OPEN_LEN[0] * S, OPEN_LEN[1] * S
    cands = [wl for wl in walls if not (wl.outer or wl.pillar or wl.small) and cap_ok(wl, OPEN_CHAIN_N[0])]
    rnd.shuffle(cands)
    for wl in cands[:GAP_TRIES]:
        n = min(rnd.randint(*OPEN_CHAIN_N), max(wl.nmax, 0) - len(wl.cuts))
        m = wl.t + 3
        taken = sorted([(c[0], c[1]) for c in wl.cuts] + [(f[0], f[1]) for f in wl.fires])
        joints = sorted(wl.blocked + end_joints(wl, room.walls))
        if len(joints) < 2:
            continue
        chain, k = [], rnd.randrange(len(joints) - 1)
        for (p0, p1), (q0, q1) in zip(joints[k:], joints[k + 1:]):
            if chain and p1 - p0 > OPEN_CHAIN_JOINT * wl.t:  # a joint too long for a post
                break
            pos, r1, whole = max(p1 - 1.5, 0.0), min(q0 + 1.5, wl.len), True
            if r1 <= pos:  # two cross walls side by side: one post
                continue
            while len(chain) < n:
                L, post = rnd.uniform(lo, hi), rnd.uniform(*OPEN_CHAIN_POST) * wl.t
                b = r1 if r1 - pos < L + post + lo else pos + L  # no room for one more before the joint: up to it
                cut = (pos, b, "opening", 0, 0)
                if not (lo <= b - pos <= hi and open_fits(b - pos, wl.t)
                        and all(b + m <= c0 or pos >= c1 + m for c0, c1 in taken)
                        and clear_ok(room, wl, pos, b) and label_free(room, wl, *cut, more=chain)):
                    whole = False
                    break
                chain.append(cut)
                if b == r1:
                    break
                pos = b + post
            else:
                whole = False  # the chain has its count
            if not whole:
                break
        if len(chain) < OPEN_CHAIN_N[0]:
            continue
        for c in chain:
            room.clears[(id(wl), round(c[0], 3))] = clear_box(wl, c[0], c[1])
        wl.cuts = sorted(wl.cuts + chain)
        wl.chain = {"cuts": chain, "face": None}  # a line by a face keeps its face along the chain (open_face())
        return wl, chain
    return None


def place(wl, L, rnd, room, need_clear, within=None):
    """a place for a gap L long in wl, drawn evenly over where it fits (starts()), inside within (s0, s1) when given;
    with need_clear its clearance free (R54) -> a or None"""
    spans = starts(wl, L, wl.t + 3)
    if within:
        spans = [(max(lo, within[0]), min(hi, within[1] - L)) for lo, hi in spans]
        spans = [(lo, hi) for lo, hi in spans if hi >= lo]
    total = sum(hi - lo for lo, hi in spans)
    for _ in range(GAP_TRIES if spans else 0):
        u = rnd.uniform(0, total)
        for lo, hi in spans:
            if u <= hi - lo:
                a = lo + u
                break
            u -= hi - lo
        else:
            a = spans[-1][1]
        if not need_clear or clear_ok(room, wl, a, a + L):
            return a
    return None


def row_of_windows(wl, a, L, rnd):
    """R69, R86, posts (2026-12-15): the windows after the first at a, through piers or posts -> their (a, b)"""
    posts = rnd.random() < P_WIN_POSTS
    more = rnd.randint(*WIN_POSTS_N) - 1 if posts else (rnd.choice(WIN_ROW_N) - 1 if rnd.random() < P_WIN_ROW else 1)
    out, a2 = [], a + L
    S = SIZE * _DK
    for _ in range(more):
        if not cap_ok(wl, len(out) + 2):
            break
        if posts:
            pier, L2 = max(WIN_POST_MIN, rnd.uniform(*WIN_POST_LEN) * wl.t), L
        else:
            pier, L2 = rnd.uniform(*PIER_WIN_LEN) * wl.t, win_len(gap_len(wl, rnd, S), wl)
        a2 += pier
        taken = wl.cuts + [(x, y) for x, y in out]
        if a2 + L2 > wl.len - wl.t - 3 or not all(a2 + L2 + pier * 0.9 <= c[0] or a2 >= c[1] + pier * 0.9
                                                   for c in taken if c[1] <= a or c[0] >= a + L) or \
                not all(a2 + L2 + wl.t + 3 <= c[0] or a2 >= c[1] + wl.t + 3 for c in wl.blocked + wl.fires):
            break
        out.append((a2, a2 + L2))
        a2 += L2
    return out


def put_window(wl, rnd, room, S):
    """a window in wl where it fits, with its shapes (a row, R69; a balcony door by it, R52) -> the windows cut"""
    for _t in range(GAP_TRIES):  # the window's place; none: the window is not made
        L = win_len(gap_len(wl, rnd, S), wl)  # R100, R79
        a = place(wl, L, rnd, room, False)
        if a is None:
            continue
        flush = flush_window(wl, L, rnd) if bool(P_WIN_FLUSH) and rnd.random() < P_WIN_FLUSH else None
        if flush:  # R52
            a, L = flush[0], flush[1] - flush[0]
        wl.cuts.append((a, a + L, "window", 0, 0))
        n = 1
        if cap_ok(wl) and rnd.random() < PIER_WIN:  # R69: a row
            for x, y in row_of_windows(wl, a, L, rnd):
                wl.cuts.append((x, y, "window", 0, 0))
                n += 1
        elif wl.outer and cap_ok(wl) and P_WIN_DOOR and rnd.random() < P_WIN_DOOR:  # R52: a balcony door
            post = max(1.5, rnd.uniform(*WIN_DOOR_POST) * wl.t)
            Ld = door_w(rnd, S)
            for sgn in rnd.sample([-1, 1], 2):
                s0 = a - post - Ld if sgn < 0 else a + L + post
                if wl.free_edges(s0, s0 + Ld, wl.t + 3, gap=post * 0.9):
                    cut = try_door(room, wl, s0, s0 + Ld, "door", rnd, None)
                    if cut:
                        wl.cuts.append(cut)
                        break
        wl.cuts.sort()
        return n
    return 0


def make_windows(walls, rnd, room, tally):
    """step 5, after the passages: the windows -- out of "one entrance at least", in the count of every other kind
    (the author, 2026-12-18: "we show the network everything and alike; no laws of how often windows come against
    doors"): cut one at a time in a wall drawn among those that hold the plan's look (the outer walls, P_WIN_INNER of
    the inner ones, one each; a thin wall's window kept in P_WIN_THIN), until ~~the plan holds as many windows as it
    holds of a passage kind on average~~ the walls hold no more (2026-12-19); WIN_WALLS_MIN outer walls with a window at
    least"""
    S = SIZE * _DK
    # ~~as many windows as the plan holds of a passage kind on average~~ (2026-12-19, the author: 2.4 windows a plan
    # against 35 walls taught the network that everything is a wall; v101.26 drew 3.7, the real plans hold 7.9): the
    # windows as many as the walls hold (lost with the rollback to v101.35, back 2026-12-20 on the author's word)
    cand = [wl for wl in walls if not wl.small and not wl.pillar and wl.nmax and win_fit(wl)
            and (wl.outer or rnd.random() < P_WIN_INNER)]
    n, fails = 0, 0
    while cand and fails < 4 * len(cand):
        wl = rnd.choice(cand)
        if not cap_ok(wl) or (wl.t * _TSCALE < WIN_THIN_T and rnd.random() >= P_WIN_THIN):
            fails += 1
            continue
        got = put_window(wl, rnd, room, S)
        n += got
        fails += not got
        if got and not wl.outer:
            cand.remove(wl)  # an inner wall one window (a row)
    def kept(w):  # a window of w that "One look a plan", 3 keeps (plan_windows(): R66's frame has its wall)
        band = win_fit(w)
        return bool(band) and bool(_sunk_room(w, sorted(c[:2] for c in w.cuts if c[2] == "window"), _WINLOOK, band))

    have = {id(w) for w in walls if w.outer and not w.bay and kept(w)}
    cand = [w for w in walls if w.outer and not w.small and not w.pillar and id(w) not in have and win_fit(w)]
    rnd.shuffle(cand)
    for wl in cand:  # WIN_WALLS_MIN: a wall the dice left without a window takes one, thin and solid ones too
        if len(have) >= WIN_WALLS_MIN:
            break
        for j in range(2 * GAP_TRIES):  # the second half of the tries ever shorter, down to R79's least
            L = win_len(gap_len(wl, rnd, S) * (0.8 ** max(0, j - GAP_TRIES)), wl)  # R79
            a = place(wl, L, rnd, room, False)
            if a is not None:
                cut = (a, a + L, "window", 0, 0)
                wl.cuts = sorted(wl.cuts + [cut])
                if kept(wl):
                    have.add(id(wl))
                    break
                wl.cuts.remove(cut)
    for wl in cand:  # no room left: a window in an empty gap of the wall (a loggia's; not a gate's), the rest wall
        if len(have) >= WIN_WALLS_MIN:
            break
        if id(wl) in have:
            continue
        for c in [c for c in wl.cuts if c[2] == "empty" and c[4] != GAP_LINE and c[1] - c[0] >= 2 * wl.t]:
            L = min(c[1] - c[0], win_len(gap_len(wl, rnd, S), wl))
            a = c[0] + (c[1] - c[0] - L) / 2
            was = wl.cuts
            wl.cuts = sorted([x for x in wl.cuts if x is not c] + [(a, a + L, "window", 0, 0)])
            if kept(wl):
                have.add(id(wl))
                break
            wl.cuts = was




def room_spans(walls, r):
    """a room's stretches of outer wall: [(wall, s0, s1)], s along the wall, two thicknesses long at least; a small room
    (_CELLS) none (the author, 2026-12-22: "no big outer room without windows")"""
    if tuple(round(v, 3) for v in r) in {tuple(round(v, 3) for v in c[0]) for c in _CELLS}:
        return []
    x0, y0, x1, y1 = r
    pts = [(x0 + (x1 - x0) * u / 40, y) for u in range(41) for y in (y0, y1)] + \
          [(x, y0 + (y1 - y0) * u / 40) for u in range(41) for x in (x0, x1)]
    X, Y = np.array([q[0] for q in pts], np.float64), np.array([q[1] for q in pts], np.float64)
    out = []
    for wl in walls:
        if not wl.outer or wl.pillar:
            continue
        # wl.project() of every point at once: the same operations in the same order, so the same numbers
        u = unit((wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1]))
        dx, dy = X - wl.p0[0], Y - wl.p0[1]
        sv, d = dx * u[0] + dy * u[1], np.abs((-dx) * u[1] + dy * u[0])
        ss = sv[(d <= wl.t / 2 + 3) & (0 <= sv) & (sv <= wl.len)]
        if ss.size and bare_room(wl, float(ss.min()), float(ss.max())):
            out.append((wl, float(ss.min()), float(ss.max())))
    return out


def bare_room(wl, s0, s1):
    """the smallest window, off the wall's joints and fireplaces as starts() keeps it, fits between s0 and s1 of the
    wall with no gap cut in it: a room that touches an outer wall by less is not an outer room (2026-12-22)"""
    L, m = win_len(0.0, wl), wl.t + 3
    lo = max(m, s0)
    for c0, c1 in sorted(list(wl.blocked) + [(f[0], f[1]) for f in wl.fires]):
        if min(c0 - m, s1) - L >= lo:
            return True
        lo = max(lo, c1 + m)
    return min(wl.len - m, s1) - L >= lo


def room_lit(spans):
    """a window cut in one of the room's stretches of outer wall"""
    return any(c[2] == "window" and c[0] < s1 and c[1] > s0 for wl, s0, s1 in spans for c in wl.cuts)


def light_rooms(walls, rooms, rnd, room):
    """after the gaps: a big room on an outer wall that the dice left without a window takes one in its stretch of
    outer wall, a thin wall too, as WIN_WALLS_MIN's walls do (the author, 2026-12-22); none fits -- the plan is drawn
    again (sheet.py, rooms_lit())"""
    S = SIZE * _DK
    for r in rooms:
        spans = room_spans(walls, r)
        if not spans or room_lit(spans):
            continue
        spans = [x for x in spans if win_fit(x[0])]
        rnd.shuffle(spans)
        done = False
        for wl, s0, s1 in spans:
            for j in range(2 * GAP_TRIES):  # the second half of the tries ever shorter, down to R79's least
                L = win_len(gap_len(wl, rnd, S) * (0.8 ** max(0, j - GAP_TRIES)), wl)
                if L > s1 - s0:
                    continue
                a = place(wl, L, rnd, room, False, within=(s0, s1))
                if a is None:
                    continue
                cut = (a, a + L, "window", 0, 0)
                wl.cuts = sorted(wl.cuts + [cut])
                band = win_fit(wl)
                if band and _sunk_room(wl, sorted(c[:2] for c in wl.cuts if c[2] == "window"), _WINLOOK, band):
                    done = True
                    break
                wl.cuts.remove(cut)
            if done:
                break


_SWUNG = {"in": 0, "out": 0}  # the plan's count of the small rooms' entries and the street doors that swing in, out


def pass_kind(c):
    """the kind a cut counts as among the passages (PASS_W), or None: a window, a gap not filled"""
    if c[2] == "empty":
        return "garage" if c[4] == GAP_LINE else "empty"
    return c[2] if c[2] in PASS_W else None


def coin(kinds, tally, rnd):
    """the kinds of a passage in the order the coin draws them: each by its base weight over (1 + as many of it on
    the plan) ** PASS_PULL, drawn without return -- the next one tried where the one before does not fit"""
    w = {k: PASS_W[k] / (1 + tally[k]) ** PASS_PULL for k in kinds}
    out = []
    while w:
        k = rnd.choices(list(w), list(w.values()))[0]
        out.append(k)
        del w[k]
    return out


def door_w(rnd, S):
    """a single door's gap: the plan's one width (_DOOR_W), else thrown in DOOR_LEN"""
    return _DOOR_W * S if DOOR_ONE_A_PLAN and _DOOR_W is not None else rnd.uniform(*DOOR_LEN) * S


def pass_len(kind, wl, rnd, S):
    """a passage's length: a door's and a double door's by their laws, the garage gate's by its own, the rest by
    R100's one law"""
    if kind == "door":
        return door_w(rnd, S)
    if kind == "door2":  # two single doors (the author, 2026-12-23: "the same rules for the double ones")
        return 2 * _DOOR_W * S if DOOR_ONE_A_PLAN and _DOOR_W is not None else rnd.uniform(*DOOR2_LEN) * S
    if kind == "garage":
        return rnd.uniform(*GARAGE_LEN) * S
    return gap_len(wl, rnd, S)


def gap_wide(kind, L, t):
    """GAP_MIN: a gap of kind L long in a wall t thick (the drawing's px) no narrower than the real ones"""
    k, px = GAP_MIN[kind]
    return L >= k * t - 1e-9 and L * _TSCALE >= px - 1e-9


def gate_wall(wl):
    """a wall thick enough for the garage gate (GARAGE_MIN_T)"""
    return wl.t * _TSCALE >= GARAGE_MIN_T - 1e-9


def pass_fits(kind, wl, a, b, rnd, S):
    """the gap [a, b] holds kind: its length, a slider three thicknesses of its wall long and a brush for it (ADR
    0043), an opening's dashes, one empty passage or one gate a wall (EMPTY_A_WALL), the gate's own length"""
    L = b - a
    if kind == "door":  # the plan's one width: a gap of another length (pressed into a corner) holds no door
        return abs(L - _DOOR_W * S) <= 1e-6 if DOOR_ONE_A_PLAN and _DOOR_W is not None else DOOR_LEN[0] * S <= L <= DOOR_LEN[1] * S
    if kind == "door2":
        return abs(L - 2 * _DOOR_W * S) <= 1e-6 if DOOR_ONE_A_PLAN and _DOOR_W is not None else DOOR2_LEN[0] * S <= L <= DOOR2_LEN[1] * S
    if kind == "door-s":
        return slide_len_ok(L, S) and slide_ok(wl, a, b, rnd)  # docs/adr/0080
    if kind == "opening":
        return open_fits(L, wl.t)
    if sum(c[2] == "empty" for c in wl.cuts) >= EMPTY_A_WALL:
        return False
    if kind == "garage":
        return GARAGE_LEN[0] * S <= L <= GARAGE_LEN[1] * S
    return True


def try_pass(wl, s0, s1, group, rnd, room, tally):
    """a passage in the stretch [s0, s1] of wl: the kinds by the coin, each where it fits (its length, its place,
    its clearance kept, R54; a door where its leaf swings free) -> the cut or None"""
    S = SIZE * _DK
    kinds = [k for k in PASS_KINDS[group] if k != "garage" or gate_wall(wl)]
    for kind in coin(kinds, tally, rnd):
        lit = kind == "door" and rnd.random() < P_SIDELIGHT and win_fit(wl)  # docs/adr/0122
        for _ in range(GAP_TRIES):
            if not cap_ok(wl):
                return None
            L = pass_len(kind, wl, rnd, S)
            if L > s1 - s0:
                continue
            lights = sidelight_place(wl, L, rnd, room, (s0, s1)) if lit else None  # the door and its windows as one
            lit = lights and lit  # no room once: a plain door
            got = (lights[0], lights[0] + L) if lights else \
                flush_gap(wl, L, rnd, room, (s0, s1)) if rnd.random() < FLUSH_P[kind] else None
            if got:
                a, b = got
            else:
                a = place(wl, L, rnd, room, True, (s0, s1))
                if a is None:
                    continue
                b = a + L
            if not pass_fits(kind, wl, a, b, rnd, S):
                continue
            gid = (id(wl), round(a, 3))
            if kind in ("door", "door2"):
                # a door from the street: the house is on the wall's right hand (the outline runs clockwise)
                cut = try_door(room, wl, a, b, kind, rnd, gid, first=swing_first(_SWUNG, 1) if wl.outer else None)
                if cut is None:
                    continue
                if wl.outer:
                    _SWUNG["in" if cut[3] > 0 else "out"] += 1
            elif kind == "garage":  # the gate's line, anywhere across the wall from face to face (an empty cut)
                cut = (a, b, "empty", round(rnd.uniform(-1.0, 1.0), 3), GAP_LINE)
            elif kind == "door-s":
                cut = (a, b, "door-s", 0, 3 if group == "inner" and rnd.random() < 0.45 else 0)  # a wardrobe's
            else:
                cut = (a, b, kind, 0, 0)
            if not label_free(room, wl, *cut):  # the label boxes apart (the author, 2026-12-24)
                continue
            room.clears[gid] = clear_box(wl, a, b)
            wl.cuts = sorted(wl.cuts + [cut])
            n0 = sum(c[2] == "door2" for c in wl.cuts)
            if lights:
                wl.cuts = sorted(wl.cuts + [(x, y, "window", 0, 0) for x, y in lights[1]])
            elif kind == "door2" and cut[4] % 100 != 2 and rnd.random() < 0.4:
                french_pair(wl, cut, rnd, room)
            tally[kind] += 1 + (sum(c[2] == "door2" for c in wl.cuts) - n0)  # the pair a double door brought
            return cut
    return None


def room_map(walls):
    """the rooms: the inside split by every wall drawn whole -> (labels, the outside's label, the parts' sizes)"""
    m = np.zeros((SIZE + 64, SIZE + 64), np.uint8)
    for wl in walls:
        cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 2, a=-wl.e0, b=wl.len + wl.e1))], 1)
    n, lab = cv2.connectedComponents((m == 0).astype(np.uint8), connectivity=4)
    return lab, int(lab[0, 0]), np.bincount(lab.ravel(), minlength=n)


def sides(wl, s, lab, out_, sizes):
    """the rooms (or the outside) on the two faces of wl at s -> (l, r); None for a sliver of a few px"""
    res = []
    for sg in (-1, 1):
        px, py = at(wl.p0, wl.p1, s, sg * (wl.t / 2 + 3))
        xi, yi = int(round(px)), int(round(py))
        v = int(lab[yi, xi]) if 0 <= yi < lab.shape[0] and 0 <= xi < lab.shape[1] else out_
        res.append(v if v == out_ or sizes[v] > 400 else None)
    return tuple(res)


def rooms_reached(walls):
    """every room has an entrance: a gap that is not a window on its edge, into another room or outside, whatever
    (the author, 2026-12-22: "no room without an entrance, ever"; 2026-12-24: "the rooms need not be linked to one
    another, a room must have at least one entrance, and that is all" -- ~~every room reached from the outside~~, no
    door to the street needed, a plan may be a second floor or a half-basement): make_passages() cuts a passage where
    it fits, a room none fits stays closed -- the plan is then drawn again (_one_plan_try())"""
    lab, out_, sizes = room_map(walls)
    entered = set()
    for wl in walls:
        for c in wl.cuts:
            if c[2] != "window":
                entered.update(sides(wl, (c[0] + c[1]) / 2, lab, out_, sizes))
    return all(v in entered for v in range(1, len(sizes)) if v != out_ and sizes[v] > 400)

def stretches(walls, lab, out_, sizes, solid=False):
    """every stretch of a wall between two rooms, or a room and the outside, two thicknesses long at least ->
    [(wl, s0, s1, (ra, rb))]; solid: R101's solid walls too (PASS_OVER)"""
    out, step = [], 2.0
    for wl in walls:
        if wl.pillar or wl.small or not (wl.nmax or solid):  # a small room's front: its cells' gaps only; R101's solid walls
            continue
        run = None
        for x in [i * step for i in range(int(wl.len / step) + 1)] + [None]:
            key = None
            if x is not None:
                l, r = sides(wl, x, lab, out_, sizes)
                key = (min(l, r), max(l, r)) if l is not None and r is not None and l != r else None
            if run and key == run[0]:
                run[2] = x
                continue
            if run and run[2] - run[1] >= 2 * wl.t:
                out.append((wl, run[1], min(run[2] + step, wl.len), run[0]))
            run = [key, x, x] if key else None
    return out


def make_passages(walls, cells, rnd, room):
    """step 5, from the rooms (the author, 2026-12-18): the small rooms' one gap each filled; then every room reached
    -- the stretches of wall between two rooms (a room and the outside) in a random order, a passage cut where the
    two are not reached one from the other yet; then one more between a pair in P_PASS_MORE (P_PASS_OUT out of the
    house). What goes in: the coin (coin()), so that the plan holds every kind alike"""
    tally = dict.fromkeys(PASS_W, 0)
    for wl in walls:
        for c in wl.cuts:
            k = pass_kind(c)
            if k:
                tally[k] += 1
    S = SIZE * _DK
    _SWUNG.update({"in": 0, "out": 0})
    for wl, a, b, _, gid in cells:  # a small room's gap: strictly one of its kinds, or an empty passage
        L, cut = b - a, None
        box = next((c[0] for c in _CELLS if c[1] is wl and c[2] - 1e-6 <= a and b <= c[3] + 1e-6), None)
        u = unit((wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1]))
        into = 0 if box is None else \
            1 if ((box[1] + box[3]) / 2 - wl.p0[1]) * u[0] - ((box[0] + box[2]) / 2 - wl.p0[0]) * u[1] > 0 else -1
        for kind in coin(PASS_KINDS["small"], tally, rnd):
            if kind == "door-s":
                if slide_len_ok(L, S) \
                        and slide_ok(wl, a, b, rnd) and label_free(room, wl, a, b, "door-s", 0, 0):
                    cut = (a, b, "door-s", 0, 0)
            else:
                cut = try_door(room, wl, a, b, kind, rnd, gid, first=swing_first(_SWUNG, into) if into else None)
                if cut and into:
                    _SWUNG["in" if cut[3] == into else "out"] += 1
            if cut:
                tally[kind] += 1
                break
        if cut is None:
            tally["empty"] += 1
        wl.cuts = sorted([c for c in wl.cuts if not (c[2] == "gap" and abs(c[0] - a) < 1e-6)]
                         + [cut or (a, b, "empty", 0, 0)])
    lab, out_, sizes = room_map(walls)
    parent = {}

    def find(x):
        while parent.get(x, x) != x:
            x = parent[x]
        return x

    for wl in walls:  # what step 4's shapes and the small rooms joined already
        for c in wl.cuts:
            if c[2] != "window":
                l, r = sides(wl, (c[0] + c[1]) / 2, lab, out_, sizes)
                if l is not None and r is not None:
                    parent[find(l)] = find(r)
    links = stretches(walls, lab, out_, sizes)
    rnd.shuffle(links)
    for wl, s0, s1, (ra, rb) in links:  # every room reached
        group = "outer" if wl.outer else "tilted" if is_tilted(wl.p0, wl.p1) else "inner"
        if find(ra) != find(rb) and try_pass(wl, s0, s1, group, rnd, room, tally):
            parent[find(ra)] = find(rb)
    every = stretches(walls, lab, out_, sizes, solid=True)
    for _ in range(PASS_ROUNDS):  # a room still closed: tried again, any kind, past the wall's count (PASS_OVER)
        left = [ln for ln in every if find(ln[3][0]) != find(ln[3][1])]
        if not left:
            break
        rnd.shuffle(left)
        for wl, s0, s1, (ra, rb) in left:
            if find(ra) == find(rb):
                continue
            group = "outer" if wl.outer else "tilted" if is_tilted(wl.p0, wl.p1) else "inner"
            nmax = wl.nmax
            wl.nmax = max(nmax, min(len(wl.cuts) + 1, max(nmax, 0) + PASS_OVER))
            if try_pass(wl, s0, s1, group, rnd, room, tally):
                parent[find(ra)] = find(rb)
            else:
                wl.nmax = nmax
    # ~~a door from the street, past the count (the author, 2026-12-22)~~ withdrawn by the author, 2026-12-24: "a plan
    # may be a second floor or a half-basement"
    pairs = {}
    for ln in links:
        pairs.setdefault(ln[3], []).append(ln)
    for key, lns in pairs.items():  # the more passages
        if rnd.random() < (P_PASS_OUT if out_ in key else P_PASS_MORE):
            wl, s0, s1, _ = rnd.choice(lns)
            group = "outer" if wl.outer else "tilted" if is_tilted(wl.p0, wl.p1) else "inner"
            try_pass(wl, s0, s1, group, rnd, room, tally)
    return tally


def sidelight_size(wl, L, rnd):
    """the pier and the length of the narrow windows right next to a door L wide in wl, and the jambs they stand at:
    both in P_SIDELIGHT_TWO, else the hinge's or the arc's alike (docs/adr/0122) -> (pier, length, sides)"""
    pier = rnd.uniform(0.3, 1.0) * wl.t
    lw_ = win_len(max(6 * PX, rnd.uniform(0.25, 0.5) * L), wl)  # R79
    return pier, lw_, (-1, 1) if rnd.random() < P_SIDELIGHT_TWO else (rnd.choice([-1, 1]),)


def sidelight_place(wl, L, rnd, room, within):
    """a place in wl for a door L wide together with its narrow windows (docs/adr/0122), where two find no room two
    of the least size, then one; the wall's count dealt by R101 may be passed, its GAPS_MAX not; the door's own
    clearance free (R54) -> (the door's a, the windows [(a, b)]) or None"""
    pier, lw_, sides = sidelight_size(wl, L, rnd)
    least = 0.3 * wl.t, win_len(0.0, wl)
    ways = [(sides, pier, lw_), (sides, *least)] + ([((rnd.choice([-1, 1]),), *least)] if len(sides) > 1 else [])
    for sides, pier, lw_ in ways:
        if len(wl.cuts) + 1 + len(sides) > GAPS_MAX:
            continue
        before = pier + lw_ if -1 in sides else 0.0
        for _ in range(6):
            s = place(wl, L + len(sides) * (pier + lw_), rnd, room, False, within)
            if s is None:
                break
            a = s + before
            if clear_ok(room, wl, a, a + L):
                return a, [(a - pier - lw_, a - pier) if sgn < 0 else (a + L + pier, a + L + pier + lw_) for sgn in sides]
    return None


def sidelights(wl, cut, rnd):
    """narrow windows right next to a door already cut, where the wall has the room (walls_brush.py; a plan places
    them with the door, sidelight_place())"""
    a, b = cut[:2]
    if not win_fit(wl):
        return
    pier, lw_, sides = sidelight_size(wl, b - a, rnd)
    for sgn in sides:
        s0 = a - pier - lw_ if sgn < 0 else b + pier
        if cap_ok(wl, 2) and wl.free_edges(s0, s0 + lw_, wl.t + 3, gap=pier * 0.9):
            wl.cuts.append((s0, s0 + lw_, "window", 0, 0))
            wl.cuts.sort()


def french_pair(wl, cut, rnd, room):
    """a second double door through a narrow pier (French doors in a row): a part open door2 next to another one is
    still two door2, not a folding door"""
    a, b, kind, side, hinge = cut
    pier = rnd.uniform(0.6, 1.6) * wl.t
    a2 = b + pier
    h2 = hinge if hinge >= 100 else door_brush(rnd, True, fold=False)  # ~~25-60 degrees with a short arc~~ (the author,
    # 2026-12-27: the arc short of the wall, bare paper under the middle of the label): a brush as any double door
    if cap_ok(wl, 2) and wl.free_edges(a2, a2 + b - a, wl.t + 3, gap=pier * 0.9) and \
            door_ok(room, wl, a2, a2 + b - a, "door2", side, h2, None):
        room.swings.append(door_geom(wl, a2, a2 + b - a, "door2", side, h2)[0])
        wl.cuts.append((a2, a2 + b - a, "door2", side, h2))
        wl.cuts.sort()


def plan_scale(walls, rnd):
    """step 1's scale, R28: drawn as sheet_scale() draws it, the doors' median taken from their law (no door is cut
    yet); raised until every outer wall holds the look of the plan's windows (window_scale()), never past the objects'
    limits (R81)"""
    S = SIZE * _DK
    f = sheet_scale(walls, rnd, door=0.055 * S)
    ceil = max(f, reach_scale(walls))
    global _HAIR, _TSCALE
    _HAIR, _TSCALE = hair_of(f), f * min(1.0, NET_SIDE / (_LT * f))
    # the least scale at which each outer wall holds the look; past the network's input the paper gains nothing (R94)
    need = max([window_scale(wl.t, _WINLOOK, _NET_CAP) or 0.0 for wl in walls if wl.outer and not wl.pillar] + [0.0])
    return min(max(f, need), ceil)


def fire_clear(wl, f):
    """the clearance before a fireplace: as wide as it, FIRE_CLEAR of its width deep, FIRE_CLEAR_T thicknesses of its
    wall at least, from its room face"""
    a, b, n_far, n_room = _fire_extent(wl, f)
    d = max(FIRE_CLEAR * (b - a), FIRE_CLEAR_T * wl.t)
    sd = 1 if n_room > n_far else -1
    return seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=min(n_room, n_room + sd * d), n1=max(n_room, n_room + sd * d))


def fire_clearance(walls):
    """the clearances before the fireplaces -> mask (step 6: no furniture there)"""
    m = np.zeros((SIZE, SIZE), np.uint8)
    for wl in walls:
        for f in wl.fires:
            cv2.fillPoly(m, [ipoly(fire_clear(wl, f))], 1, cv2.LINE_8)
    return m


def cell_gaps(walls, rnd, room):
    """step 4 for the small rooms: every cell exactly one gap in its front wall, inside the cell, clear of the
    junctions -> the gaps to fill"""
    S, out = SIZE * _DK, []
    for rect, front, s0, s1 in _CELLS:
        m = front.t + 3
        L = min(rnd.uniform(0.025, 0.09) * S, s1 - s0 - 2 * m)
        if L < 10 * PX:
            continue
        for _ in range(GAP_TRIES):
            a = rnd.uniform(s0 + m, s1 - m - L)
            if front.free(a, a + L, 0):
                gid = (id(front), round(a, 3))
                front.cuts.append((a, a + L, "gap", 0, 0))
                front.cuts.sort()
                out.append((front, a, a + L, "small", gid))
                break
    return out


def make_plan_gaps(walls, poly, rnd, room, loggia, rooms=()):
    """step 4 and step 5 of a plan: the joints and the small rooms blocked, every wall's count dealt (R101), the shapes
    that come whole (a corridor's passage, a garage front, loggias, lone piers at junctions, two doors at a joint or
    through a pier), the other gaps, then what fills them"""
    global _ROOM
    _ROOM = room
    for wl in walls:
        for f in wl.fires:
            room.fires += [fire_label(wl, f), fire_clear(wl, f)]
    block_junctions(walls)
    for wl in walls:
        wl.blocked += [(f[0] - 2, f[1] + 2) for f in wl.fires]
    small_rooms(walls, _CELLS)
    deal_counts(walls, rnd)
    bay_windows(walls)  # docs/adr/0117
    fronts = {id(c[1]) for c in _CELLS}
    for wl in walls:
        if id(wl) in fronts:
            wl.nmax, wl.small = sum(1 for c in _CELLS if c[1] is wl), True
    cells = cell_gaps(walls, rnd, room)
    light_rooms(walls, rooms, rnd, room)  # every big outer room its window first, the doors and passages round it
    # (the author, 2026-12-22: cut after the gaps it found its stretch taken in 2 of 3 cases, the plan drawn again)
    S = SIZE * _DK
    if P_HALL and rnd.random() < P_HALL:
        add_hall_passage(walls, poly, rnd)
    if loggia:
        add_loggias(walls, rnd)
    if P_JPIER and rnd.random() < P_JPIER:  # R32; no random number drawn when off
        junction_piers(walls, rnd, S)
    if P_OPEN_CHAIN and OPEN_DRAWN and rnd.random() < P_OPEN_CHAIN:  # docs/adr/0102; no random number drawn when off
        open_chain(walls, rnd, room)
    if rnd.random() < P_DOOR_T:  # two doors at a joining wall
        doors_at_joint(walls, rnd, S)
    if rnd.random() < P_DOOR_PIER:  # two doors through a pier
        doors_by_pier(walls, rnd, S)
    make_windows(walls, rnd, room, make_passages(walls, cells, rnd, room))
    edge_gaps(walls, rnd, loggia)



def edge_gaps(walls, rnd, loggia):
    """step 5 for the empty gaps of thick outer walls: R56's edge in EDGE_GAPS of them in the plans with a loggia; v34
    (docs/adr/0006): with garage fronts on, 3 in 10 carry the door line on a face -- the bays of a front alone were a
    handful against thousands of windows"""
    if GAP_BARE:  # nothing drawn in an empty gap (plan.py)
        return
    for wl in walls:
        if not wl.outer:
            continue
        for i, c in enumerate(wl.cuts):
            if c[2] != "empty" or c[3] or c[4]:
                continue
            if loggia and wl.t >= EDGE_T_MIN * max(1.0, PX) and rnd.random() < EDGE_GAPS:  # R56
                wl.cuts[i] = c[:3] + edge_spec(wl, rnd)
