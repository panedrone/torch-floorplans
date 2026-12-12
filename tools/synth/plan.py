"""
=== panedrone: part of the synthetic plan generator (tools/synth_plans.py) -- the plan itself: the outline, the walls and their junctions, jogs, bays, closets, piers, garage fronts, loggias, passages; where the openings go.

Not a module of its own: tools/synth_plans.py runs every part of tools/synth/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

CLEAR_DEPTH = 0.6  # docs/adr/0006 R54: the clearance before a passage, this share of its length deep ...


CLEAR_MIN = 1.6  # ... at least this many wall thicknesses ...


CLEAR_MAX = 0.05  # ... at most this share of the sheet


P_JOG = 0.4  # R70: plans with walls that jog -- the part of an inner wall past its last junction moved aside ...


JOG_N = (1, 2)  # ... in this many inner walls ...


JOG_OFF = (1.0, 3.0)  # ... by this many of its thicknesses, a piece across joining the old line to the new one ...


JOG_END = 2  # ... its far end this many thicknesses (the larger of the two walls) off the ends of the wall it joins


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


# v25: share of the outline corners cut by a chamfer (0.45 and at least one per plan up to v24: 19% of the walls and
# windows were tilted, while real plans are drawn along the axes and the model learnt the right-angle corner poorly)
P_CHAMFER = 0.15


# v29: share of plans with a short corridor ending in an empty passage between two door swings (add_hall_passage);
# 0 == off, the output then is byte-identical to v28
P_HALL = 0.35


# docs/adr/0006 R26: large-scale plans -- share of the normal plans, their pixel scale, outer wall, inner / outer
P_GRAND = 0.15


# docs/adr/0006 R27: the share of square sheets; the others have the long side SIZE and this aspect, either way
P_SQUARE = 0.33


ASPECT = (1.2, 1.8)


GRAND_PX = (1.8, 2.6)


GRAND_T_OUT = (25, 45)


GRAND_T_IN = (0.3, 0.6)


P_PILLAR_ROW = 0.35


CLOSET_CLEAR = 2.5  # docs/adr/0006 R25: a closet strip's depth face to face, in thicknesses of the thicker wall
CLOSET_CELL = 0.25  # the plan's spec, closet strips: a closet cell at most this share of the sheet long
CORRIDOR_MIN = 0.07  # R25 (2026-12-12): any other room or corridor at least this share of the sheet wide face to face


# docs/adr/0006 R32: share of plans with lone piers at junctions -- doorless passages (dashed or empty) coming up to a
# junction from two or more of its arms, so the junction stands alone; JPIER_N junctions a plan, the stub left on an
# arm JPIER_STUB wall thicknesses beyond the face of the crossing wall, JPIER_DASHED of the passages dashed
P_JPIER = 0.8


JPIER_N = (2, 5)


JPIER_STUB = (0.3, 1.5)


JPIER_DASHED = 0.75


# R32 amended: JPIER_THICK of the T junctions whose three arms all open become a pier JPIER_THICK_T times the
# thicker of its walls (2.jpeg: about 3), its stubs then JPIER_STUB pier thicknesses
JPIER_THICK = 0.7


JPIER_THICK_T = (1.6, 3.2)


# R32 amended (the author, 2026-12-05: "a corner may be two small walls"): JPIER_L of the T piers lose one run of the
# crossing wall at the joining wall's face -- an L of two short walls, each ending at a passage
JPIER_L = 0.6


# R32 amended (the author, 2026-12-05: "any asymmetry"): JPIER_LONG of the stubs JPIER_LONG_STUB thicknesses long;
# the joining piece of a thick pier in half of them JPIER_THICK_TJ times the thicker wall (else as the crossing
# piece); each piece in JPIER_SHIFT of the piers off its wall's axis, up to flush with one face of the thin wall
JPIER_LONG = 0.25


JPIER_LONG_STUB = (1.5, 5.0)


JPIER_THICK_TJ = (1.0, 3.2)


JPIER_SHIFT = 0.5


# v39 (docs/adr/0006): share of NORMAL (not dense) plans with closets -- a strip 18..45 px (x PX) deep cut off a room
# by an inner wall of the plan's own thickness, split into 1..3 cells (closet, bath, storage), each cell with a door in
# its front mostly; up to v38 only the dense plans (thin walls) had small rooms; 0 == none
P_CLOSETS = 0.5


# v30: as many empty unlabelled gaps as labelled ones (balance_empty()); False == as up to v29
GAP_BALANCE = True
GAP_BALANCE_TRIES = 240  # tries a missing empty gap gets: 6 (up to 2026-12-10) left 0.6 of the labelled in inner walls;
# 60 left 0.71 of them in the thick walls of the plans of window type 4 (2026-12-10)


# v32: share of plans with a garage front (add_garage_front()); 0 == none, as up to v31
P_GARAGE = 0.35


GARAGE_T = 7  # px (x PX): the thinnest wall on which a line along a face is not a line along the axis


# docs/adr/0006 R56: thin lines at the edge of a gap are no window
P_LOGGIA = 0.35  # plans with a loggia: a long empty gap of an outer wall with an edge ...


LOGGIA_WALLS = (1, 2)  # ... in this many outer walls ...


LOGGIA_LEN = (0.4, 0.9)  # ... this share of the longest run free of junctions and gaps


EDGE_T_MIN = 7  # px (x PX, never under 7 px: the dense plans' PX is below 1): only walls this thick get an edge




EDGE_STICK_K = (1, 3)  # the stick: 1-3 hair lines 1 px apart along a face, unlabelled ...


EDGE_SOLID = 0.35  # ... or, in this share, a solid stroke of the walls' ink along the face, labelled wall ...


EDGE_SOLID_W = (0.25, 0.5)  # ... this share of the thickness ...


EDGE_SOLID_MIN = 4.0  # ... this wide (px) at least


# v36 (docs/adr/0006): share of DENSE plans -- many small rooms (subdivide(): 8..30 instead of up to 4), thin walls
# (outer 4..9 px, inner from 2.5), openings scaled down by _DK; 0 == none, the output then is as up to v35
P_DENSE = 0.4


_JOGS = []  # R70: (the strip a jog moved into another room, a point of that room) of the current plan


class Wall:
    def __init__(self, p0, p1, t, e0=0.0, e1=0.0, outer=False):
        self.p0, self.p1, self.t, self.e0, self.e1, self.outer = p0, p1, t, e0, e1, outer
        self.len = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        self.cuts = []  # (a, b, kind, side, hinge) along the wall, kind in window/door/door2
        self.blocked = []  # (a, b): junctions with other walls, no opening there
        self.closed = []  # (a, b): a closet's walls and the wall behind its strip, no gap there (add_closets())
        self.pillar = False

    def free(self, a, b, margin):
        if a < margin or b > self.len - margin:
            return False
        return all(b + margin <= c[0] or a >= c[1] + margin for c in self.cuts + self.blocked + self.closed)

    def free_runs(self, margin):
        """the stretches of the wall where free(a, b, margin) holds for any [a, b] inside them"""
        runs, s0 = [], margin
        for c in sorted(list(self.cuts) + [tuple(x) for x in self.blocked + self.closed]):
            if c[0] - margin > s0:
                runs.append((s0, c[0] - margin))
            s0 = max(s0, c[1] + margin)
        if self.len - margin > s0:
            runs.append((s0, self.len - margin))
        return runs

    def free_edges(self, a, b, edge, gap):
        """like free(), but the distance to other cuts may be as small as gap (piers between openings)"""
        if a < edge or b > self.len - edge:
            return False
        return all(b + gap <= c[0] or a >= c[1] + gap for c in self.cuts) and \
            all(b + edge <= c[0] or a >= c[1] + edge for c in self.blocked + self.closed)

    def project(self, p):
        """-> (along, distance) of point p to this wall's axis"""
        u = unit((self.p1[0] - self.p0[0], self.p1[1] - self.p0[1]))
        dx, dy = p[0] - self.p0[0], p[1] - self.p0[1]
        return dx * u[0] + dy * u[1], abs(-dx * u[1] + dy * u[0])


def win_len_t(wl, rnd):
    """R84: a window's gap, a number of thicknesses of its wall drawn from the real deciles (straight between them)"""
    u = rnd.random() * (len(WIN_LEN_T) - 1)
    i = min(int(u), len(WIN_LEN_T) - 2)
    return (WIN_LEN_T[i] + (u - i) * (WIN_LEN_T[i + 1] - WIN_LEN_T[i])) * wl.t


def win_len(L, wl):
    """R79: a window's gap at least WIN_MIN_T thicknesses of its wall long"""
    return max(L, WIN_MIN_T * wl.t)


def flush_window(wl, L, rnd):
    """R52: a window of length L with one end at the face of a wall meeting wl (a joint of wl.blocked: a corner or a
    joined partition), the other end and the rest kept as Wall.free() keeps them -> (a, b) or None"""
    m = wl.t + 3
    spots = []
    for j0, j1 in wl.blocked:
        spots += [(j1 - 1.5, 1), (j0 + 1.5, -1)]  # the faces of the joint (block_junctions() adds 2 px a side)
    rnd.shuffle(spots)
    for f, d in spots:
        a, b = (f, f + L) if d > 0 else (f - L, f)
        if a < -0.5 or b > wl.len + 0.5 or (d > 0 and b > wl.len - m) or (d < 0 and a < m):
            continue
        if all(b + m <= c[0] or a >= c[1] + m for c in wl.cuts) and all(
                (d > 0 and abs(c[1] - 2 - f) < 1) or (d < 0 and abs(c[0] + 2 - f) < 1) or b + m <= c[0] or
                a >= c[1] + m for c in wl.blocked):
            return max(a, 0.0), min(b, wl.len)
    return None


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


def make_plan(rnd, dense=False, thick=False):
    if rnd.random() < P_TIGHT:  # the long side spans 0.9..0.98 of the frame
        m = rnd.uniform(*TIGHT_MARGIN) * min(CW, CH)
        k_long, k_short = rnd.uniform(0.92, 1.0), rnd.uniform(*TIGHT_SHORT)
        kw, kh = (k_long, k_short) if rnd.random() < 0.5 else (k_short, k_long)
        w, h = kw * (CW - 2 * m), kh * (CH - 2 * m)
    else:
        m = rnd.uniform(*LOOSE_MARGIN) * min(CW, CH)
        w = rnd.uniform(*LOOSE_SIDE) * (CW - 2 * m)
        h = rnd.uniform(*LOOSE_SIDE) * (CH - 2 * m)
    x0 = rnd.uniform(m, CW - m - w)
    y0 = rnd.uniform(m, CH - m - h)
    x1, y1 = x0 + w, y0 + h
    if dense:  # thin walls all over: a big drawing of a whole floor, seen small
        t_out = rnd.uniform(4, 9)  # in canvas pixels: PX is below 1 on a dense plan
        t_in = max(2.5, t_out * rnd.uniform(0.5, 0.8))
    elif _GRAND:  # R26: a large-scale plan, its walls in canvas pixels
        t_out = rnd.uniform(*GRAND_T_OUT)
        t_in = max(10.0, t_out * rnd.uniform(*GRAND_T_IN))
    elif thick or rnd.random() < P_THICK:  # thick outer walls, inner ones much thinner (as on real plans); always
        # under the windows of type 4: a sill and a reveal take room (spec_simulator_windows, 2026-12-10)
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
    keep = (CLOSET_CLEAR + 1) * max(t_in, t_out)  # R25: an inner wall never glued to a parallel outer one
    vx = pick_coord(straight["top"], straight["bottom"], max(0.25 * w * 0.5 + 20, keep), rnd)
    if vx is not None and rnd.random() < 0.9:
        walls.append(Wall((vx, y0), (vx, y1), t_in, t_out / 2, t_out / 2))
        for xa, xb, side in ((x0, vx, "left"), (vx, x1, "right")):
            if rnd.random() < 0.75:
                hy = pick_coord(straight[side], straight[side], max(40, keep), rnd)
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
    """v39 (docs/adr/0006): closets in a normal plan -- in 1..2 rooms a strip along one side, 18..45 px (x PX) deep,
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
        # R25: at least 2.5 thicknesses of the thicker wall face to face -- two labelled walls never run glued
        d_min = CLOSET_CLEAR * max(t_in, t_out) + (t_in + t_out) / 2
        d = rnd.uniform(max(18 * PX, d_min), max(45 * PX, 1.25 * d_min))
        if span < 50 * PX or across < d + max(60 * PX, d_min):  # R25: the rest of the room clear too
            continue
        c = {"left": rx0 + d, "right": rx1 - d, "top": ry0 + d, "bottom": ry1 - d}[side]
        a, b = ((c, ry0), (c, ry1)) if vert else ((rx0, c), (rx1, c))
        if not (end_ok(a) and end_ok(b)):
            continue
        front = Wall(a, b, t_in, ext(a), ext(b))
        # the cells: 1..3 along the strip, each at least 25 px (x PX) long
        k = max(rnd.choice([1, 2, 2, 3]), math.ceil(span / (CLOSET_CELL * S)))  # a row of closets, no corridor
        keep_end = max(25 * PX, d_min)  # R25: a divider never glued to a wall across the strip's ends
        while k > 1 and (span / k < 25 * PX or span < 2 * keep_end):
            k -= 1
        cuts = sorted(rnd.uniform(0.25, 0.75) * span / k + i * span / k for i in range(1, k)) if k > 1 else []
        cuts = [min(max(v, keep_end), span - keep_end) for v in cuts]
        edge = {"left": rx0, "right": rx1, "top": ry0, "bottom": ry1}[side]
        lo = ry0 if vert else rx0
        bounds = [0.0] + cuts + [span]
        for v in cuts:  # a divider from the room side to the front wall
            q0, q1 = ((edge, lo + v), (c, lo + v)) if vert else ((lo + v, edge), (lo + v, c))
            if not end_ok(q0):
                continue
            walls.append(Wall(q0, q1, t_in, ext(q0), t_in / 2))
            walls[-1].closet = True  # R25: a closet's walls may stand closer than a room's
            walls[-1].closed = [(-1e9, 1e9)]  # entered from its front only: no gap in a divider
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
                        front.cuts.append((at, at + L, kind, 0, 0))
                    else:
                        front.cuts.append((at, at + L, kind, rnd.choice([-1, 1]), rnd.choice([0, 1])))
        front.closet = True
        front.closed = [(-1e9, 1e9)]  # no gap but its cells' doors, cut above
        for w in walls:  # the wall behind the strip: no gap along it (a closet is entered from its front)
            if w is not front and not getattr(w, "closet", False):
                for i0, i1 in room_runs(w, [(cl, lo, ch, lo + span) if vert else (lo, cl, lo + span, ch)]):
                    w.closed.append((i0, i1))
        walls.append(front)
        n_made += 1


def inside(poly, p, margin):
    return cv2.pointPolygonTest(np.array(poly, np.float32), (float(p[0]), float(p[1])), True) > margin


# ... openings ...........................................................................................

def junction_piers(walls, rnd, S):
    """docs/adr/0006 R32: a junction left alone between doorless passages. At JPIER_N junctions of inner walls, two
    or more of the junction's arms get a passage (dashed "opening" or unlabelled "empty") that starts a short stub
    beyond the face of the crossing wall; the junction stands as a lone pier. Its labels are the walls' own pieces,
    one rectangle a wall (annotate()), never a cross-shaped polygon. Runs right after block_junctions(), so the other
    openings go around these."""
    junctions = []
    for wl in walls:
        if wl.pillar or wl.outer:
            continue
        for other in walls:
            if other is wl or other.pillar or other.outer:
                continue
            for end, p in enumerate((other.p0, other.p1)):
                s, d = wl.project(p)
                if not (d < wl.t / 2 + other.t and -other.t <= s <= wl.len + other.t):
                    continue
                arms = [(other, 0.0 if end == 0 else other.len, 1 if end == 0 else -1, wl.t)]
                for dr in (-1, 1):  # the crossing wall's arms that run on from the junction
                    if (wl.len - s if dr > 0 else s) > 3 * wl.t + 12:
                        arms.append((wl, s, dr, other.t))
                if len(arms) >= 2:
                    junctions.append(arms)
    rnd.shuffle(junctions)
    for arms in junctions[:rnd.randint(*JPIER_N)]:
        if not all(any(x is W for x in walls) for W, *_ in arms):
            continue  # a wall of it was split by a thick pier already
        joining, crossing = arms[0][0], arms[-1][0]
        p_j = joining.p0 if arms[0][2] > 0 else joining.p1
        # a thick pier: a T whose three arms all open, no other wall ending there (a + of two T's stays thin)
        thick = (len(arms) == 3 and rnd.random() < JPIER_THICK and not any(
            x is not joining and not x.pillar and min(math.hypot(q[0] - p_j[0], q[1] - p_j[1]) for q in (x.p0, x.p1))
            < 2 * max(joining.t, crossing.t) for x in walls))
        base = max(joining.t, crossing.t)
        Pc = Pj = dj = dc = 0.0
        if thick:  # the crossing piece and the joining piece: thicknesses of their own, each off its wall's axis
            Pc = base * rnd.uniform(*JPIER_THICK_T)
            Pj = Pc if rnd.random() < 0.5 else base * rnd.uniform(*JPIER_THICK_TJ)
            for which, P_, t_ in (("j", Pj, joining.t), ("c", Pc, crossing.t)):
                d = 0.0
                if rnd.random() < JPIER_SHIFT:  # half of the shifts flush with one face of the thin wall
                    d = (P_ - t_) / 2 * (rnd.choice([-1, 1]) if rnd.random() < 0.5 else rnd.uniform(-1, 1))
                if which == "j":
                    dj = d
                else:
                    dc = d
        # a corner of two short walls: one run of the crossing wall opens right at the joining wall's face
        bare = rnd.choice(arms[1:]) if len(arms) == 3 and rnd.random() < JPIER_L else None
        arms = arms[:]
        rnd.shuffle(arms)
        k = len(arms) if thick or bare else rnd.randint(2, len(arms))
        added = []
        for arm in arms:
            W, s0, dr, jt = arm
            if len(added) == k:
                break
            m = W.t + 3
            for _ in range(6):
                L = rnd.uniform(0.035, 0.13) * S
                u = rnd.uniform(*(JPIER_LONG_STUB if rnd.random() < JPIER_LONG else JPIER_STUB))
                if W is joining:  # past the near face of the crossing piece (shifted by dc towards the arm)
                    near, own = ((Pc / 2 + dc) if thick else jt / 2), (Pj if thick else W.t)
                else:  # past the side of the joining piece (shifted by dj along the crossing wall)
                    near, own = ((Pj / 2 + dj * dr) if thick else jt / 2), (Pc if thick else W.t)
                stub = near + 1 if arm is bare else near + u * own  # 1 px: the gap does not eat the joining side
                a, b = (s0 + stub, s0 + stub + L) if dr > 0 else (s0 - stub - L, s0 - stub)
                if a < (0.0 if dr > 0 else m) or b > (W.len if dr < 0 else W.len - m):
                    continue
                if not all(b + m <= c[0] or a >= c[1] + m for c in W.cuts):
                    continue
                jz = max(jt, Pc, Pj)
                if not all(b + m <= c0 or a >= c1 + m for c0, c1 in W.blocked if c1 < s0 - jz or c0 > s0 + jz):
                    continue
                cut = (a, b, "opening" if rnd.random() < JPIER_DASHED else "empty", 0, 0)
                W.cuts.append(cut)
                added.append((W, cut, s0, dr))
                break
        if len(added) < (k if thick or bare else 2):  # one passage alone leaves no lone pier: taken back
            for W, cut, *_ in added:
                W.cuts.remove(cut)
            continue
        for W, *_ in added:
            W.cuts.sort()  # annotate() walks the cuts in order; a short wall is not sorted by place_openings()
        if thick:
            saved = walls[:]
            piers = _thicken_pier(walls, added, joining, crossing, Pc, Pj, dc, dj)
            if any(_glued_pier(walls, pw) for pw in piers):  # R25 holds for a pier too: taken back whole
                walls[:] = saved
                for W, cut, *_ in added:
                    W.cuts.remove(cut)


def _glued_pier(walls, pw):
    """docs/adr/0006 R25 for a pier piece: no labelled wall parallel to it, face to face closer than CLOSET_CLEAR
    thicknesses of the thicker, along more than two thicknesses (a piece under two of its thicknesses long is a
    pillar to the audit and is left alone)"""
    c, u, L, t = _frame(pw)
    if L < 2 * t:
        return False
    n = np.float64([-u[1], u[0]])
    for x in walls:
        if x is pw or (x.pillar and x.blocked != [(-1e9, 1e9)]):
            continue
        cx, ux, lx, tx = _frame(x)
        if lx < 2 * tx or abs(float(u @ ux)) < 0.996:
            continue
        d = cx - c
        along, across = float(d @ u), abs(float(d @ n))
        T = max(t, tx)
        overlap = min(L / 2, along + lx / 2) - max(-L / 2, along - lx / 2)
        if overlap > 2 * T and across > 0.5 * min(t, tx) and across - (t + tx) / 2 < CLOSET_CLEAR * T:
            return True
    return False


def _split_wall(walls, W, cuts_at):
    """W replaced by its pieces between the along-positions cuts_at (each at the edge of a cut of W): every piece a
    Wall of its own with its cuts and blocked spans shifted; the first keeps e0, the last e1"""
    u = unit((W.p1[0] - W.p0[0], W.p1[1] - W.p0[1]))
    bounds = [0.0] + sorted(cuts_at) + [W.len]
    pieces = []
    for i, (s, e) in enumerate(zip(bounds, bounds[1:])):
        p = (W.p0[0] + u[0] * s, W.p0[1] + u[1] * s)
        q = (W.p0[0] + u[0] * e, W.p0[1] + u[1] * e)
        w = Wall(p, q, W.t, W.e0 if i == 0 else 0.0, W.e1 if i == len(bounds) - 2 else 0.0, W.outer)
        w.cuts = [(c[0] - s, c[1] - s) + tuple(c[2:]) for c in W.cuts if c[0] >= s - 1e-6 and c[1] <= e + 1e-6]
        w.blocked = [(c0 - s, c1 - s) for c0, c1 in W.blocked]
        w.closed = [(c0 - s, c1 - s) for c0, c1 in W.closed]
        w.bal_empty = {(a - s, b - s) for a, b in getattr(W, "bal_empty", ()) if a >= s - 1e-6 and b <= e + 1e-6}
        w.bal_slide = {(a - s, b - s) for a, b in getattr(W, "bal_slide", ()) if a >= s - 1e-6 and b <= e + 1e-6}
        w.closet = getattr(W, "closet", False)
        pieces.append(w)
    k = next(i for i, x in enumerate(walls) if x is W)
    walls[k:k + 1] = pieces
    return pieces, bounds


def _thicken_pier(walls, added, joining, crossing, Pc, Pj, dc, dj):
    """docs/adr/0006 R32: the pieces of a lone T between its three passages become a pier -- the crossing wall's
    piece between its two passages, Pc thick and moved dc off its axis towards the joining arm, and the joining
    wall's piece from its passage to the far face of the crossing piece, Pj thick and moved dj along the crossing
    wall; each stays one rectangle labelled as a wall, as every junction is labelled (the joining one to the far
    face)"""
    cj, dr_j = next((c, dr) for W, c, _, dr in added if W is joining)
    uj = unit((joining.p1[0] - joining.p0[0], joining.p1[1] - joining.p0[1]))
    v = uj if dr_j > 0 else (-uj[0], -uj[1])  # from the junction along the joining arm
    uc = unit((crossing.p1[0] - crossing.p0[0], crossing.p1[1] - crossing.p0[1]))
    at_start = dr_j > 0  # the joining wall's arm runs from p0: the pier is at its start
    pieces, _ = _split_wall(walls, joining, [cj[0]] if at_start else [cj[1]])
    jp = pieces[0] if at_start else pieces[-1]
    if at_start:
        jp.e0 = Pc / 2 - dc
    else:
        jp.e1 = Pc / 2 - dc
    _shifted(jp, (uc[0] * dj, uc[1] * dj))
    cc = sorted(c for W, c, *_ in added if W is crossing)
    pieces, _ = _split_wall(walls, crossing, [cc[0][1], cc[1][0]])
    cp = pieces[1]
    _shifted(cp, (v[0] * dc, v[1] * dc))
    for pw, P_ in ((jp, Pj), (cp, Pc)):
        pw.t, pw.pillar, pw.blocked = P_, True, [(-1e9, 1e9)]
    return jp, cp


def add_jogs(walls, poly, rnd):
    """docs/adr/0006 R70: JOG_N straight inner walls get a jog -- cut in the last stretch past the last junction, the
    part beyond moved JOG_OFF thicknesses aside, a piece across from the old line to the new one; the far end stays
    on the wall it joins (JOG_END off its ends and off its other junctions) or free. The strip moved into the other
    room is kept in _JOGS for render(). Runs before the openings (no cuts yet) -> how many were made"""
    cand = [w for w in walls if not w.outer and not w.pillar and not is_tilted(w.p0, w.p1) and not w.cuts
            and w.len > 6 * w.t]
    rnd.shuffle(cand)
    need, done = rnd.randint(*JOG_N), 0
    for W in cand:
        if done >= need:
            break
        if not any(x is W for x in walls):
            continue
        if rnd.random() < 0.5:  # the jog near either end
            W.p0, W.p1, W.e0, W.e1 = W.p1, W.p0, W.e1, W.e0
        t, L = W.t, W.len
        u = unit((W.p1[0] - W.p0[0], W.p1[1] - W.p0[1]))
        nrm = (-u[1], u[0])

        def along_across(p):
            dx, dy = p[0] - W.p0[0], p[1] - W.p0[1]
            return dx * u[0] + dy * u[1], dx * nrm[0] + dy * nrm[1]

        js = []  # the junctions along W: the ends of other walls on it, the walls crossing it
        for o in walls:
            if o is W:
                continue
            (s0, d0), (s1, d1) = along_across(o.p0), along_across(o.p1)
            for s_, d_ in ((s0, d0), (s1, d1)):
                if abs(d_) < t / 2 + o.t and -o.t <= s_ <= L + o.t:
                    js.append(s_)
            if d0 * d1 < 0:
                s_ = s0 + (s1 - s0) * d0 / (d0 - d1)
                if -o.t <= s_ <= L + o.t:
                    js.append(s_)
        last = max([s_ for s_ in js if s_ < L - t] + [0.0])
        lo, hi = last + 1.5 * max(t, 4.0), L - 1.5 * max(t, 4.0)
        if hi - lo < t:
            continue
        cut = rnd.uniform(lo, hi)
        off = rnd.uniform(*JOG_OFF) * t * rnd.choice([1, -1])
        n = (nrm[0] * off, nrm[1] * off)
        c = (W.p0[0] + u[0] * cut, W.p0[1] + u[1] * cut)
        c2, q1 = (c[0] + n[0], c[1] + n[1]), (W.p1[0] + n[0], W.p1[1] + n[1])
        X = None  # the wall the far end joins
        for o in walls:
            if o is W:
                continue
            s_, d_ = o.project(W.p1)
            if d_ < o.t / 2 + 1 and -1 <= s_ <= o.len + 1:
                X = o
                break
        if X is None and W.e1 > 0:  # a corner with no wall to slide along: leave it
            continue
        if X is not None:
            if is_tilted(X.p0, X.p1) or abs(unit((X.p1[0] - X.p0[0], X.p1[1] - X.p0[1]))[0] * u[0]
                                            + unit((X.p1[0] - X.p0[0], X.p1[1] - X.p0[1]))[1] * u[1]) > 0.01:
                continue
            m = JOG_END * max(t, X.t)
            sq, dq = X.project(q1)
            if dq > X.t / 2 + 1 or not m <= sq <= X.len - m:
                continue
            others = [X.project(p)[0] for o in walls if o is not W and o is not X for p in (o.p0, o.p1)
                      if X.project(p)[1] < X.t / 2 + o.t]
            if any(abs(sq - s_) < m for s_ in others):
                continue
        if not (inside(poly, c2, t) and inside(poly, q1, 0 if X is not None and X.outer else t)):
            continue
        part1 = Wall(W.p0, c, t, W.e0, t / 2)
        conn = Wall(c, c2, t, t / 2, t / 2)
        part2 = Wall(c2, q1, t, t / 2, W.e1)
        rest = [o for o in walls if o is not W and o is not X]
        if any(_boxes_meet(_rect_box(pw), _rect_box(o)) for pw in (conn, part2) for o in rest):
            continue
        k = next(i for i, x in enumerate(walls) if x is W)
        walls[k:k + 1] = [part1, conn, part2]
        if _glued_pier(walls, part2) or _glued_pier(walls, conn):
            walls[k:k + 3] = [W]
            continue
        sgn = 1 if off > 0 else -1  # the strip between the lines, the room it now belongs to past the old face
        mid = (cut + L) / 2
        _JOGS.append(([c, W.p1, q1, c2], (W.p0[0] + u[0] * mid - nrm[0] * sgn * (t / 2 + 2),
                                          W.p0[1] + u[1] * mid - nrm[1] * sgn * (t / 2 + 2))))
        done += 1
    return done


P_DOOR_T = 0.7  # two doors at a joining wall (spec_simulator_double_doors): share of the plans (was 0.4) ...
DOOR_T_JOINTS = 0.5  # ... of the joints of an inner wall there (was 0.3) ...
DOOR_T_OFF = (0.3, 1.0)  # ... each door this share of the thickness off the joining wall's face


def doors_at_joint(walls, rnd, S):
    """the negative of a double door (spec_simulator_double_doors): two single doors on both sides of a wall that
    joins an inner wall, hinged at their far jambs, swinging to the side of the joining wall, the arcs meeting at it"""
    for wl in walls:
        if wl.outer or wl.pillar or is_tilted(wl.p0, wl.p1):
            continue
        for other in walls:
            if other is wl or rnd.random() >= DOOR_T_JOINTS or getattr(other, "hall", False):
                continue  # a corridor wall (add_hall_passage()): its doors are its own, its joints swing into it
            for p, q in ((other.p0, other.p1), (other.p1, other.p0)):
                s, d = wl.project(p)
                if d >= wl.t / 2 + other.t or not 0 <= s <= wl.len:
                    continue
                _, dq = wl.project(q)
                side = 1 if (at(wl.p0, wl.p1, s, 1)[0] - at(wl.p0, wl.p1, s, 0)[0]) * (q[0] - p[0]) + \
                    (at(wl.p0, wl.p1, s, 1)[1] - at(wl.p0, wl.p1, s, 0)[1]) * (q[1] - p[1]) > 0 else -1
                L = rnd.uniform(0.025, 0.045) * S if rnd.random() < 0.3 else rnd.uniform(0.045, 0.08) * S
                g = other.t / 2 + rnd.uniform(*DOOR_T_OFF) * wl.t
                left, right = (s - g - L, s - g), (s + g, s + g + L)
                edge = wl.t + 3  # off the wall's ends, the other cuts and the other joints; the own joint between them
                if all(a >= edge and b <= wl.len - edge and
                       all(b + edge <= c[0] or a >= c[1] + edge for c in wl.cuts) and
                       all(b + edge <= c[0] or a >= c[1] + edge for c in wl.blocked if not c[0] <= s <= c[1])
                       for a, b in (left, right)):
                    wl.cuts.append((left[0], left[1], "door", side, 0))  # hinged at the far jamb a
                    wl.cuts.append((right[0], right[1], "door", side, 1))  # hinged at the far jamb b
                break


P_DOOR_PIER = 0.5  # two doors through a pier (spec_simulator_double_doors): share of the plans ...
DOOR_PIER_WALLS = 0.3  # ... of the inner walls with room for them there ...
DOOR_PIER = (0.3, 1.0)  # ... the pier this share of the thickness


def doors_by_pier(walls, rnd, S):
    """two close single doors in one inner wall through a short pier, hinged at the far jambs, the arcs on one side
    meeting over the pier: two doors, never a double one (spec_simulator_double_doors)"""
    for wl in walls:
        if wl.outer or wl.pillar or is_tilted(wl.p0, wl.p1) or rnd.random() >= DOOR_PIER_WALLS:
            continue
        L = rnd.uniform(0.025, 0.045) * S if rnd.random() < 0.3 else rnd.uniform(0.045, 0.08) * S
        pier = rnd.uniform(*DOOR_PIER) * wl.t
        span = 2 * L + pier
        if wl.len - span <= 0:
            continue
        a = rnd.uniform(0, wl.len - span)
        if wl.free(a, a + span, wl.t + 3):
            side = rnd.choice([-1, 1])
            wl.cuts.append((a, a + L, "door", side, 0))  # hinged at the far jamb a
            wl.cuts.append((a + L + pier, a + span, "door", side, 1))  # hinged at the far jamb b


def place_openings(walls, rnd):
    block_junctions(walls)
    S = SIZE * _DK  # the lengths of the openings: shares of the frame, smaller on a dense plan (v36)
    if P_JPIER and rnd.random() < P_JPIER:  # R32; no random number drawn when off
        junction_piers(walls, rnd, S)
    if rnd.random() < P_DOOR_T:  # two doors at a joining wall, before the others take the room
        doors_at_joint(walls, rnd, S)
    if rnd.random() < P_DOOR_PIER:  # two doors through a pier
        doors_by_pier(walls, rnd, S)
    for wl in walls:
        if wl.len < 3 * wl.t + 12:
            continue
        tilted = is_tilted(wl.p0, wl.p1)
        tries = 0
        n_win = 0
        if wl.outer:
            n_win = rnd.choice([0, 1, 1, 2, 3]) if not tilted else rnd.choice([0, 1, 1, 2])
            n_win *= wl.t >= WIN_EDGES_T  # R82: the dice drawn all the same, no window in a wall too thin
        for _ in range(n_win):
            flush = bool(P_WIN_FLUSH) and rnd.random() < P_WIN_FLUSH  # R52: one end at a joint's face, every try
            for tries in range(10):
                L = win_len_t(wl, rnd)  # R84
                if L >= wl.len:
                    continue  # R84: drawn again
                a = rnd.uniform(0, wl.len - L)
                fl = flush_window(wl, L, rnd) if flush else None  # R52
                if fl:
                    a, L = fl[0], fl[1] - fl[0]
                if fl or wl.free(a, a + L, wl.t + 3):
                    wl.cuts.append((a, a + L, "window"))
                    if P_WIN_DOOR and rnd.random() < P_WIN_DOOR:  # R52: a balcony door by the window
                        post = max(1.5, rnd.uniform(*WIN_DOOR_POST) * wl.t)
                        Ld = rnd.uniform(0.025, 0.045) * S if rnd.random() < 0.3 else rnd.uniform(0.045, 0.08) * S
                        for sgn in rnd.sample([-1, 1], 2):
                            s0 = a - post - Ld if sgn < 0 else a + L + post
                            if wl.free_edges(s0, s0 + Ld, wl.t + 3, gap=post * 0.9):
                                wl.cuts.append((s0, s0 + Ld, "door", rnd.choice([-1, 1]), rnd.choice([0, 1])))
                                break
                    # pier -- a short, almost square piece of wall between two windows
                    if rnd.random() < PIER_WIN:  # R69
                        more = rnd.choice(WIN_ROW_N) - 1 if rnd.random() < P_WIN_ROW else 1  # R86: a row
                        a2 = a + L
                        for _ in range(more):
                            pier = rnd.uniform(*PIER_WIN_LEN) * wl.t
                            L2 = win_len_t(wl, rnd)  # R84
                            a2 += pier
                            if not wl.free_edges(a2, a2 + L2, wl.t + 3, gap=pier * 0.9):
                                break
                            wl.cuts.append((a2, a2 + L2, "window"))
                            a2 += L2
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
                    if (wl.outer or rnd.random() < 0.1) and rnd.random() < P_SIDELIGHT and wl.t >= WIN_EDGES_T:
                        pier = rnd.uniform(0.3, 1.0) * wl.t
                        lw_ = win_len(max(6 * PX, rnd.uniform(0.25, 0.5) * L), wl)  # R79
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
        # In the inner walls only: an outer wall has none but a loggia's front and a garage front (no hole to the
        # street, the plan's spec)
        if not wl.outer and rnd.random() < (0.45 if not tilted else 0.15):
            for tries in range(10):
                L = rnd.uniform(0.045, 0.2) * S
                if wl.len - L <= 0:
                    continue
                a = rnd.uniform(0, wl.len - L)
                if wl.free(a, a + L, wl.t + 3):
                    wl.cuts.append((a, a + L, "empty", 0, 0))
                    break
        p_open = 0.75 if not tilted else 0.35
        for k in range(0 if wl.outer else 2):  # none outside (no hole to the street); a second one sometimes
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
        # door-s (sliding / pocket) in the inner walls (closets, robes; the outer ones, patio doors, a tenth of them,
        # come from balance_sliders()); hinge field = drawing style 0/1/2; inner walls get long wardrobe / linen
        # sliders (style 3: 2..4 leaves + a ROBE / LINEN label next to them)
        if not wl.outer and rnd.random() < (0.45 if not tilted else 0.1):
            robe = not tilted and rnd.random() < P_ROBE
            for tries in range(10):
                L = rnd.uniform(*ROBE_LEN) * S if robe else rnd.uniform(*SLIDE_LEN) * S
                if wl.len - L <= 0:
                    continue
                a = rnd.uniform(0, wl.len - L)
                if wl.free(a, a + L, wl.t + 3):
                    wl.cuts.append((a, a + L, "door-s", 0, 3 if robe else 0))
                    break
        wl.cuts = [c if len(c) == 5 else c + (0, 0) for c in wl.cuts]
        wl.cuts.sort()


def room_runs(wl, rooms):
    """the stretches of wl, along it, that bound one of the rooms (x0, y0, x1, y1): the wall's axis on a side of the
    room, within its thickness of it; a tilted wall bounds none"""
    if is_tilted(wl.p0, wl.p1):
        return []
    u = unit((wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1]))
    out = []
    for x0, y0, x1, y1 in rooms:
        for ea, eb in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))):
            d = (ea[0] - wl.p0[0], ea[1] - wl.p0[1])
            if abs((eb[0] - ea[0]) * u[1] - (eb[1] - ea[1]) * u[0]) > 1e-6 or abs(d[0] * u[1] - d[1] * u[0]) > wl.t:
                continue  # a side across the wall, or off its axis
            sa, sb = sorted((d[0] * u[0] + d[1] * u[1], (eb[0] - wl.p0[0]) * u[0] + (eb[1] - wl.p0[1]) * u[1]))
            if sb > 0 and sa < wl.len:
                out.append((sa, sb))
    return out


def clearance_free(walls, wl, a, b, slides=True):
    """R54 (2026-12-12): the clearance of the passage [a, b] of wl on both faces meets no other wall and no swing of a
    door, beyond a few pixels (R31's measure); slides: nor the clearance of another sliding door (an added sliding
    door, the sliding doors' spec)"""
    d = wl.t / 2 + min(max(CLEAR_MIN * wl.t, CLEAR_DEPTH * (b - a)), CLEAR_MAX * SIZE)
    box = np.float32(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=-d, n1=d)).reshape(-1, 2)
    x0, y0 = np.floor(box.min(0)).astype(int) - 1
    x1, y1 = np.ceil(box.max(0)).astype(int) + 1
    off = np.float32([x0, y0])
    m = np.zeros((y1 - y0 + 1, x1 - x0 + 1), np.uint8)
    cv2.fillPoly(m, [np.round(box - off).astype(np.int32)], 1)
    other = np.zeros_like(m)
    for o in walls:
        if o is not wl:
            cv2.fillPoly(other, [np.round(np.float32(seg_rect(o.p0, o.p1, o.t, o.e0, o.e1)) - off).astype(np.int32)], 1)
        for c in o.cuts:
            if c[2] in ("door", "door2"):
                sw = np.float32(door_geom(o, c[0], c[1], c[2], c[3], c[4])[0]).reshape(-1, 2)
            elif slides and c[2] == "door-s" and not (o is wl and c[0] == a):
                e = o.t / 2 + min(max(CLEAR_MIN * o.t, CLEAR_DEPTH * (c[1] - c[0])), CLEAR_MAX * SIZE)
                sw = np.float32(seg_rect(o.p0, o.p1, o.t, a=c[0], b=c[1], n0=-e, n1=e)).reshape(-1, 2)
            else:
                continue
            cv2.fillPoly(other, [np.round(sw - off).astype(np.int32)], 1)
    own = np.zeros_like(m)
    cv2.fillPoly(own, [np.round(np.float32(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1)) - off).astype(np.int32)], 1)
    hit = int(((m > 0) & (other > 0) & (own == 0)).sum())
    return hit <= max(4, 0.05 * int(m.sum()))


def balance_sliders(walls, rooms, rnd):
    """spec_simulator_sliding_doors, how many and where: after place_openings(), sliding doors added at free places
    of the walls till the plan has SLIDE_PER_WIN of them a window, SLIDE_OUTER of them in the outer walls; those
    place_openings() put count; a side whose walls have no room gets fewer (the outer walls never take what the inner
    ones have no room for). A door: as long as a window of the plan (SLIDE_WIN_LEN of it), in a free
    stretch of a wall it fits in, drawn at random; an inner one first in a wall of the SLIDE_SMALL of the rooms
    smallest by area (the way into a closet), in any inner wall where none of them has room"""
    by_area = sorted(rooms, key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
    small = by_area[:max(1, round(SLIDE_SMALL * len(by_area)))] if by_area else []
    kinds = [(w.outer, c[2]) for w in walls for c in w.cuts]
    wins = [c[1] - c[0] for w in walls for c in w.cuts if c[2] == "window"]  # the lengths of the plan's windows
    n = round(SLIDE_PER_WIN * len(wins))
    n_out = sum(rnd.random() < SLIDE_OUTER for _ in range(n))  # each door outside by the share: a tenth of a set
    for outer, want in ((False, n - n_out), (True, n_out)):
        need = want - kinds.count((outer, "door-s"))
        tries = SLIDE_CLEAR_TRIES * max(0, need)
        while need > 0:
            L = max(10 * PX, rnd.choice(wins) * rnd.uniform(*SLIDE_WIN_LEN))  # as long as a window of the plan
            spans = [(wl, r) for wl in walls if wl.outer == outer and wl.len >= 3 * wl.t + 12
                     for r in ((r0, min(r1, wl.len - wl.t - 3)) for r0, r1 in wl.free_runs(wl.t + 3))
                     if r[1] - r[0] >= L]  # a block of a junction past the wall's end ends no run
            if not outer:  # a closet first: the stretch of the free run along a small room's side
                near = [(wl, (max(r[0], i0), min(r[1], i1))) for wl, r in spans for i0, i1 in room_runs(wl, small)
                        if min(r[1], i1) - max(r[0], i0) >= L]
                spans = near or spans
            if not spans:
                break  # no wall of this side has room for one
            wl, (r0, r1) = rnd.choice(spans)
            robe = not outer and not is_tilted(wl.p0, wl.p1) and rnd.random() < P_ROBE
            a = rnd.uniform(r0, r1 - L)
            if not clearance_free(walls, wl, a, a + L):
                tries -= 1  # its clearance blocked: another place, a few times, then fewer doors
                if tries <= 0:
                    break
                continue
            wl.cuts.append((a, a + L, "door-s", 0, 3 if robe else 0))
            wl.cuts.sort()
            if not hasattr(wl, "bal_slide"):
                wl.bal_slide = set()
            wl.bal_slide.add((a, a + L))  # trim_sliders() may take it back
            need -= 1


def trim_sliders(walls, scale, key):
    """spec_simulator_sliding_doors, how many and where (2026-12-12): counted against the windows left. The windows
    that became wall in thin walls (thin_windows()) left the sliding doors added for them in surplus; the added ones
    become wall again till the plan has SLIDE_PER_WIN of them a window left, each door outside by the share
    SLIDE_OUTER again, those of walls under WIN_THIN_T px at the network's input (the drawing x scale) first; the dice
    from key, the same in every pass; -> how many"""
    n = round(SLIDE_PER_WIN * sum(c[2] == "window" for w in walls for c in w.cuts))
    dice = random.Random(f"{key}:slide:out")  # each door left outside by the share, as balance_sliders() sends them
    n_out = sum(dice.random() < SLIDE_OUTER for _ in range(n))
    dropped = 0
    for outer, want in ((False, n - n_out), (True, n_out)):
        group = [w for w in walls if w.outer == outer]
        surplus = sum(c[2] == "door-s" for w in group for c in w.cuts) - want
        cand = [(w, c) for w in group for c in w.cuts
                if c[2] == "door-s" and (c[0], c[1]) in getattr(w, "bal_slide", ())]
        if surplus <= 0 or not cand:
            continue
        random.Random(f"{key}:slide:{int(outer)}").shuffle(cand)
        cand.sort(key=lambda wc: wc[0].t * scale >= WIN_THIN_T)  # the thin walls first, shuffled within
        for w, c in cand[:surplus]:
            w.cuts = [x for x in w.cuts if x is not c]
            w.bal_slide.discard((c[0], c[1]))
            dropped += 1
    return dropped


def add_garage_front(walls, rnd):
    """v32 (docs/adr/0006, 2.jpeg): a garage front -- 1..3 wide bays in an outer wall with short piers between them,
    in each bay one thin line along a wall face (the overhead door). NOT annotated: v31s3m found windows
    there. Told from a window by the shape: a bay is wider than any window (>= 0.18 of the side against <= 0.17), its
    line runs along a face, a window's single line along the axis. Runs before place_openings(), so the windows and
    doors go around it. The hinge field of the "empty" cut: 2 / 3 = the door line on the +/- face."""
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
            line = rnd.choice([2, 3])  # one look for the whole front; never none (no hole to the street, 2026-12-12)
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


def edge_spec(wl, rnd):
    """R56: the edge of an empty gap of wl -> (side, hinge) fields of its cut: (k, 4 | 5) a stick of k hair lines on
    the +/- face, unlabelled; (w, 6 | 7) a solid stroke w px wide on the +/- face, labelled wall"""
    f = rnd.choice([0, 1])
    if rnd.random() < EDGE_SOLID:
        w = max(EDGE_SOLID_MIN, rnd.uniform(*EDGE_SOLID_W) * wl.t)
        if w <= wl.t - 2:
            return round(w, 2), 6 + f
    return rnd.randint(*EDGE_STICK_K), 4 + f


def edge_band(wl, side, hinge):
    """R56: (n0, n1) of the solid stroke of an empty cut with hinge 6 / 7 across wl"""
    h = wl.t / 2
    return (h - side, h) if hinge == 6 else (-h, -h + side)


def add_loggias(walls, rnd):
    """R56: a loggia -- in LOGGIA_WALLS outer walls EDGE_T_MIN thick or more one long empty gap, LOGGIA_LEN of the
    longest run free of junctions and other gaps (the margin of Wall.free()), with an edge (edge_spec()). Runs before
    place_openings(), after the garage front -> how many were cut"""
    block_junctions(walls)
    cand = [w for w in walls if w.outer and not w.pillar and not is_tilted(w.p0, w.p1)
            and w.t >= EDGE_T_MIN * max(1.0, PX)
            and w.len > 0.15 * SIZE]
    rnd.shuffle(cand)
    need, done = rnd.randint(*LOGGIA_WALLS), 0
    for wl in cand:
        if done >= need:
            break
        m = wl.t + 3
        stops = sorted([(c[0], c[1]) for c in wl.cuts] + list(wl.blocked))
        runs, s = [], m
        for c0, c1 in stops:
            runs.append((s, c0 - m))
            s = max(s, c1 + m)
        runs.append((s, wl.len - m))
        s0, s1 = max(runs, key=lambda r: r[1] - r[0])
        if s1 - s0 < 0.08 * SIZE:
            continue
        L = rnd.uniform(*LOGGIA_LEN) * (s1 - s0)
        a = rnd.uniform(s0, s1 - L)
        side, hinge = edge_spec(wl, rnd)
        wl.cuts.append((a, a + L, "empty", side, hinge))
        wl.cuts.sort(key=lambda c: c[0])
        done += 1
    for w in walls:  # place_openings() finds the junctions itself
        w.blocked = []
    return done


def balance_empty(walls, rnd):
    """v30 (docs/adr/0007): as many EMPTY (unlabelled) gaps as labelled ones in the inner walls -- up to v29 one empty
    gap per ~20 labelled, so any gap read as a window or a door; none in the outer walls (the plan's spec, no hole to
    the street, 2026-12-12). Their lengths are drawn from the labelled gaps of the inner walls; they get no symbol,
    only what the floor tones and thresholds give them (floor_fills: an empty gap may get a threshold line)."""
    group = [w for w in walls if not w.outer and not w.pillar and w.len >= 3 * w.t + 12]
    lens = [c[1] - c[0] for w in group for c in w.cuts if c[2] != "empty"]
    need = len(lens) - sum(1 for w in group for c in w.cuts if c[2] == "empty")
    for _ in range(max(0, need) * GAP_BALANCE_TRIES):
        if need <= 0 or not group:
            break
        wl = rnd.choice(group)
        L = rnd.choice(lens) * rnd.uniform(0.8, 1.2)
        if wl.len - L <= 2 * (wl.t + 3):
            continue
        a = rnd.uniform(0, wl.len - L)
        if wl.free(a, a + L, wl.t + 3):
            wl.cuts.append((a, a + L, "empty", 0, 0))
            wl.cuts.sort()
            if not hasattr(wl, "bal_empty"):
                wl.bal_empty = set()
            wl.bal_empty.add((a, a + L))  # trim_empty() may take it back
            need -= 1


def trim_empty(walls, key):
    """0007, the walls' recipe (2026-12-10): never more empty gaps than labelled ones in the inner walls (none in the
    outer ones). The windows that become wall at the sheet's scale (thin_windows()) left empty gaps in surplus;
    the gaps balance_empty() added become wall again, as many as the surplus; the dice from key, the same in every
    pass; -> how many"""
    n = 0
    group = [w for w in walls if not w.outer and not w.pillar]
    surplus = sum(1 if c[2] == "empty" else -1 for w in group for c in w.cuts)
    cand = [(w, c) for w in group for c in w.cuts
            if c[2] == "empty" and (c[0], c[1]) in getattr(w, "bal_empty", ())]
    if surplus <= 0 or not cand:
        return n
    random.Random(f"{key}:0").shuffle(cand)
    for w, c in cand[:surplus]:
        w.cuts = [x for x in w.cuts if x is not c]
        w.bal_empty.discard((c[0], c[1]))
        n += 1
    return n


def add_hall_passage(walls, poly, rnd):
    """v29 (docs/adr/0001, avito4): a short corridor ending in an EMPTY passage (not annotated), with door swings right
    at its jambs. Two new walls run from an inner wall to the next parallel wall; the gap between them in the first wall
    stays open; each corridor wall carries a door next to the passage, swinging into the corridor. Without it a gap
    between two swings never occurs (0 of 1 511 empty passages in 2 000 plans) and the model puts a door there."""
    cand = [w for w in walls if not w.outer and not w.pillar and not is_tilted(w.p0, w.p1) and w.len > 0.25 * SIZE]
    rnd.shuffle(cand)
    for W in cand:
        for tries in range(6):
            L = rnd.uniform(0.07, 0.14) * SIZE  # the passage = the corridor width between the wall faces
            tj = W.t
            # where it fits: a stretch free of the gaps (2026-12-12: drawn blind on the whole wall, after the doors were
            # placed, a passage was made in 1 plan of 120 against P_HALL)
            room = [(s0 + tj, s1 - L - tj) for s0, s1 in W.free_runs(W.t + 3) if s1 - s0 >= L + 2 * tj]
            if not room:
                break
            a = rnd.uniform(*rnd.choice(room))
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
            # R25: a corridor wall never runs glued to a wall outside the corridor -- CLOSET_CLEAR thicknesses clear
            others = np.zeros_like(busy)
            for wl in walls:
                if wl is not W and wl is not X:
                    cv2.fillPoly(others, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
            clear = CLOSET_CLEAR * max([tj] + [wl.t for wl in walls if not wl.pillar])
            band = np.zeros_like(busy)
            for base, _, _ in ends:
                cv2.fillPoly(band, [ipoly(seg_rect(base, (base[0] + d[0] * D, base[1] + d[1] * D), tj + 2 * clear,
                                                   a=W.t / 2 + 2, b=D - X.t / 2 - 2))], 1)
            if (band & others).any():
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
            # nothing else in the corridor afterwards either: it is drawn before the other openings (2026-12-12)
            X.blocked.append((min(sx) - tj, max(sx) + tj))
            for j in js:
                j.blocked.append((-1e9, 1e9))
                j.hall = True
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
    t_ref = max(w.t for w in walls)
    k = 2 * int(round(max(4, 1.5 * t_ref))) + 1  # R25: a stub or a pillar never runs glued to another wall
    busy = cv2.dilate(busy, np.ones((k, k), np.uint8))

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
    # v41 (docs/adr/0006 R16): a row of 2..5 equal pillars on a horizontal or a vertical line, 5..20 sizes apart, the
    # strip between them free of walls and openings; inside the outline or outside it (a porch, a carport)
    if rnd.random() < P_PILLAR_ROW:
        size = rnd.uniform(max(5.0 * PX, 0.6 * t_ref), max(8.0 * PX, 1.6 * t_ref))
        edge = 12 + size
        for _ in range(20):
            n = rnd.randint(2, 5)
            step = rnd.uniform(5, 20) * size
            span = (n - 1) * step
            horiz = rnd.random() < 0.5
            la, lb = (CW, CH) if horiz else (CH, CW)  # R27: inside the frame
            if span > la - 2 * edge:
                continue
            a, b = rnd.uniform(edge, la - edge - span), rnd.uniform(edge, lb - edge)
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


def passage_clearance(walls):
    """R54: the clearance before every sliding door, opening and empty passage, on both faces of its wall -- as long
    as the gap, CLEAR_DEPTH of its length deep (at least CLEAR_MIN thicknesses, at most CLEAR_MAX of the sheet) -> mask"""
    m = np.zeros((SIZE, SIZE), np.uint8)
    for wl in walls:
        for a, b, kind, *_ in wl.cuts:
            if kind in ("door-s", "opening", "empty"):
                d = wl.t / 2 + min(max(CLEAR_MIN * wl.t, CLEAR_DEPTH * (b - a)), CLEAR_MAX * SIZE)
                cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=-d, n1=d))], 1, cv2.LINE_8)
    return m


def unglue(walls):
    """docs/adr/0006 R25: of two labelled parallel walls closer than CLOSET_CLEAR thicknesses of the thicker (a closet's
    wall) or CORRIDOR_MIN of the sheet (any other: a room, a corridor a person walks; 2026-12-12), face to
    face, along more than two thicknesses -- not on the two sides of a crossing wall -- the shorter one that is not an
    outer wall is left out with its openings; two outer walls stay. Pillars are left alone"""
    changed = True
    while changed:
        changed = False
        live = [w for w in walls if not w.pillar]
        fr = [_frame(w) for w in live]
        for i in range(len(live)):
            ci, ui, li, ti = fr[i]
            for j in range(i + 1, len(live)):
                cj, uj, lj, tj = fr[j]
                if abs(float(ui @ uj)) < 0.996:
                    continue
                n = np.float64([-ui[1], ui[0]])
                d = cj - ci
                along, off = float(d @ ui), float(d @ n)
                across = abs(off)
                t = max(ti, tj)
                if across < 0.5 * min(ti, tj):  # one line: pieces of a wall, a wall going on
                    continue
                s0, s1 = max(-li / 2, along - lj / 2), min(li / 2, along + lj / 2)
                closet = getattr(live[i], "closet", False) or getattr(live[j], "closet", False)
                apart = CLOSET_CLEAR * t if closet else max(CLOSET_CLEAR * t, CORRIDOR_MIN * SIZE * _DK)  # a person walks
                if s1 - s0 <= 2 * t or across - (ti + tj) / 2 >= apart:  # two thicknesses: no joint of two
                    continue
                mid = ci + n * (off / 2)  # the strip between them: across a crossing wall it is wall
                pts = [mid + ui * s for s in np.linspace(s0, s1, 12)]
                others = [w for w in walls if w is not live[i] and w is not live[j]]
                if sum(any(_inside(w, pt) for w in others) for pt in pts) > len(pts) / 2:
                    continue
                cand = [w for w in (live[i], live[j]) if not w.outer]
                if not cand:
                    continue
                walls.remove(min(cand, key=lambda w: w.len))
                changed = True
                break
            if changed:
                break


def clear_sweeps(walls):
    """docs/adr/0006 R31: a door whose box covers another wall beyond its own jambs (more than 4 px and a twentieth of
    the box) is not drawn -- its cut is taken back, the wall stays whole; R54 (2026-12-12): so is a sliding door, an
    opening or an empty passage whose clearance meets another wall or a door's swing (clearance_free()); a garage
    bay's gap and a loggia's front (an empty gap with a line or an edge) are no passages"""
    for wl in walls:
        keep = []
        for c in wl.cuts:
            a, b, kind, side, hinge = c
            if kind in ("window", "opening", "door-s", "empty"):
                keep.append(c)
                continue
            box = np.float32(door_geom(wl, a, b, kind, side, hinge)[0]).reshape(-1, 2)
            x0, y0 = np.floor(box.min(0)).astype(int) - 1
            x1, y1 = np.ceil(box.max(0)).astype(int) + 1
            w_, h_ = x1 - x0 + 1, y1 - y0 + 1
            off = np.float32([x0, y0])
            m_box = np.zeros((h_, w_), np.uint8)
            cv2.fillPoly(m_box, [np.round(box - off).astype(np.int32)], 1)
            own = np.zeros_like(m_box)
            cv2.fillPoly(own, [np.round(np.float32(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1)) - off).astype(np.int32)], 1)
            other = np.zeros_like(m_box)
            for o in walls:
                if o is not wl:
                    cv2.fillPoly(other, [np.round(np.float32(seg_rect(o.p0, o.p1, o.t, o.e0, o.e1)) - off).astype(np.int32)], 1)
            hit = int(((m_box > 0) & (other > 0) & (own == 0)).sum())
            if hit > max(4, 0.05 * int(m_box.sum())):
                continue
            keep.append(c)
        wl.cuts = keep
    for wl in walls:  # R54 (2026-12-12): a passage blocked by a wall or a swing is not made, its wall whole
        wl.cuts = [c for c in wl.cuts if c[2] not in ("door-s", "opening", "empty") or (c[2] == "empty" and c[4])
                   or clearance_free(walls, wl, c[0], c[1], slides=False)]  # c[4] of an empty gap: a garage, a loggia
