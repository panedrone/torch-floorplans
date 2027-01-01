"""
=== panedrone: walls, not plans -- the generator of the author's ADR of 2026-12-23 (kept outside the repository for
now): the network is taught instances, not house plans.

One drawing on a canvas of 1024 x 1024: a pair of wall brushes thrown evenly over the tables' thicknesses (the outer
wall, the partition), every wall one of the two by a coin. The drawing starts at a joint -- a corner, a T or a cross --
several vectors at once; a vector runs from its point to the edge of the drawing (or the wall it meets), or ends by a
turn onto another vector or a fork into branches, and branches off its middle; turns and branches at 90, 45 or 135
degrees. Small closets stand at the walls, their walls labelled `wall`, one entrance at least on any side. Some walls
stay blank, the others get piers and gaps of random lengths along them, a random instance in each gap; one instance
at least on every drawing. Lengths go in
the scale of the outer wall. Nothing is fitted, nothing drawn again.

A house on every drawing (P_HOUSE; the author, 2026-12-23, after v182 e090 lost the closing walls of the rooms on the real
drawings): a closed outline of outer walls of any shape -- a union of cells of a grid whose widths and heights are
thrown evenly, some convex corners cut at 45 degrees, the whole turned by 45 at times -- and branches into the house,
one branch off the ring and the rest off it (the author: "one branch for the whole ring is enough, and then let it
branch"), each running straight until it meets a wall ("until it meets a wall", none left hanging in the air; "the
child vectors straight, not turning", ~~turns and forks on the way~~), its branches' points remembered and drawn one at
random after it, until they run out; one to CLOSETS closets, inside the outline (the author: "the small closets in the
snake too, as we already do"); every closed room one entrance at least. The three passes: house().

draw(seed) -> (image HxW uint8 grey, [(class, [ring Kx2 float, x y px])]). The walls, the windows, the doors, the
sliding doors and the openings are drawn and labelled by the plan generator's own brushes (tools/training/generator/walls/walls_brush.py; the
author, 2026-12-23: "move the real brushes"); ~~simplified brushes: a window the faces and a middle line, a door one
leaf and its arc~~ (2026-12-23, v179 e010: val_real 2.30 against v178's 1.24).
"""
import math
import random

import cv2
import numpy as np

SIZE, MARGIN = 1024, 12
T_RANGE = (4, 46)  # the tables' wall thicknesses at the network's input (tools/training/generator/windows/window_brushes.py WB.TS)
WIN_T_MAX = 19  # tools/training/generator/windows/windows.py WINDOW_TABLES, 960 px and more: no window in a wall over 19 px
TURNS = (90, 90, 90, 45, 135)  # degrees of a turn or a branch (the author: not only right angles; shares not his)
GAP = {"window": (50, 160), "door": (45, 80), "door2": (90, 140), "door-s": (70, 130), "opening": (50, 110),
       "empty": (50, 110)}  # x K; an empty gap only in a partition, one a wall (the plan generator's PASS_KINDS, EMPTY_A_WALL)
ENTRY = ("door", "door2", "door-s", "opening")
KINDS = {"wall", "window", "door", "door2", "door-s", "opening"}  # the labels a drawing gives
P_BLANK = 0.35  # the share of walls left blank
DEPTH = 4  # vectors grown from vectors at most
P_HOUSE = 1.0  # drawings that are a house: a closed outline and branches into it (the author, 2026-12-23: "only the
# houses", ~~0.5~~ -- the snakes' walls hang in the air and end at the canvas's edge, which no real plan has)
CELL = (90, 450)  # a grid cell's side of a house's outline: from this x K to this many px, thrown evenly
P_CHAMFER = 0.15  # convex corners of a house cut at 45 degrees
PIER = (25, 70)  # x K: a pier of the outline's snake (the author: "as many instances as can be in the outer outline")
P_MARK = 0.25  # an outline's pier that is a branch's point, remembered for the second pass
BRANCH_PTS = 2  # a branch's own points: from none to this many
BRANCH_MAX = 60  # walls of a house's branches at most (the points run out long before)
LEN_BIN = 50  # px: the bins of the walls' lengths in the statistics (Stats)
PULL = 2  # the statistics' pull on the coins (Stats)
CLOSETS = 3  # a house's closets: from one to this many (the author, 2026-12-23: "the small closets, not forgotten?")
P_TILT = 0.2  # houses turned by 45 degrees (as the walls drawings' start, layout())
P_SLANT = 0.1  # a house's branches at 45 or 135 degrees, the others square (a slanted wall across a whole house
# reads as no plan; the share not the author's)


class Wall:
    """a wall along u from p0: the points p0 + s u, s in [a, b]; n its normal; joints: s of every junction on it"""

    def __init__(self, p0, ang, a, b, t):
        self.p0, self.ang, self.a, self.b, self.t = np.array(p0, float), ang, a, b, t
        self.u = np.array([math.cos(ang), math.sin(ang)])
        self.n = np.array([-self.u[1], self.u[0]])
        self.joints = []

    def at(self, s, v=0.0):
        return self.p0 + s * self.u + v * self.n

    def quad(self, a, b):
        h = self.t / 2
        return [self.at(a, -h), self.at(b, -h), self.at(b, h), self.at(a, h)]


def _ray_box(p, u, m):
    """how far from p along u to m px off the canvas's edge"""
    best = 1e9
    for k in (0, 1):
        if abs(u[k]) > 1e-9:
            for lim in (m, SIZE - m):
                s = (lim - p[k]) / u[k]
                if s > 1e-6 and m - 1e-6 <= (p + s * u)[1 - k] <= SIZE - m + 1e-6:
                    best = min(best, s)
    return best


def _cross(p, u, o):
    """where the ray p + s u crosses the centre line of the wall o: (s along the ray, s along o) or None"""
    den = u[0] * o.u[1] - u[1] * o.u[0]
    if abs(den) < 1e-9:
        return None
    w = o.p0 - p
    s = (w[0] * o.u[1] - w[1] * o.u[0]) / den
    r = (w[0] * u[1] - w[1] * u[0]) / den
    return (s, r) if o.a - 1 <= r <= o.b + 1 else None


class Stats:
    """what came out of the drawings so far, every drawing added after it is drawn (the author, 2026-12-23: "after one
    drawing is done, a third pass updates the statistics of what came out, for it to go into the whole"): the
    instances of every kind, the stretches of wall between two joints by LEN_BIN px; the coins of the next drawings
    weigh a kind or a cell's side by 1 over (1 + its count over the mean) to the PULL power, as the plan generator's
    passages do (tools/training/generator/common/order.py PASS_PULL) -- what there is least of comes most often"""

    def __init__(self):
        self.kinds, self.lens = {}, {}

    def add(self, d, anns):
        for k in [k for k, _ in anns if k != "wall"] + [g[3] for g in d.gaps if g[3] == "empty"]:  # an empty gap
            self.kinds[k] = self.kinds.get(k, 0) + 1  # has no label: counted as cut
        for w in d.walls:
            j = sorted({round(x, 1) for x in w.joints if w.a - 1 <= x <= w.b + 1} | {w.a + w.t / 2, w.b - w.t / 2})
            for L in np.diff(j):
                if L > 1:
                    b = int(L // LEN_BIN)
                    self.lens[b] = self.lens.get(b, 0) + 1

    @staticmethod
    def _w(counts, keys):
        mean = max(1e-9, sum(counts.get(k, 0) for k in keys) / len(keys))
        return [1.0 / (1.0 + counts.get(k, 0) / mean) ** PULL for k in keys]

    def kind(self, rnd, kinds):
        return rnd.choices(kinds, self._w(self.kinds, kinds))[0]

    def side(self, rnd, lo, hi):
        """a cell's side in [lo, hi]: its bin by the coin, evenly within it"""
        bins = list(range(int(lo // LEN_BIN), int(hi // LEN_BIN) + 1))
        b = rnd.choices(bins, self._w(self.lens, bins))[0]
        return rnd.uniform(max(lo, b * LEN_BIN), min(hi, (b + 1) * LEN_BIN))


class Drawing:
    def __init__(self, rnd, stats=None):
        self.rnd, self.stats = rnd, stats
        self.T_out = rnd.randint(*T_RANGE)  # the pair, evenly over the tables' range
        self.T_in = rnd.randint(T_RANGE[0], self.T_out)
        self.K = self.T_out / 12
        self.m = MARGIN + self.T_out  # the walls' ends and faces inside the canvas
        self.walls, self.closets, self.gaps = [], [], []
        self.poly = None  # a house's outline
        self.ring = []

    def pick(self):
        return self.T_out if self.rnd.random() < 0.5 else self.T_in  # every wall outer or partition

    def turn(self):
        return math.radians(self.rnd.choice(TURNS))

    def free(self, p, u, L):
        """no wall on top of or right beside another"""
        for o in self.walls:
            if abs(u[0] * o.u[1] - u[1] * o.u[0]) < 0.2:
                lo, hi = sorted((np.dot(p - o.p0, o.u), np.dot(p + L * u - o.p0, o.u)))
                if abs(np.dot(p - o.p0, o.n)) < 40 * self.K and lo < o.b and o.a < hi:
                    return False
        return True

    def grow(self, p, ang, depth, parent=None):
        rnd, K = self.rnd, self.K
        u = np.array([math.cos(ang), math.sin(ang)])
        end = _ray_box(p, u, self.m)
        for o in self.walls:
            x = None if o is parent else _cross(p, u, o)
            if x and 2 < x[0] < end:
                end = x[0]
        if end < 80 * K or not self.free(p, u, end):
            return None
        how = rnd.choice(("edge", "turn", "fork")) if depth < DEPTH and end > 240 * K else "edge"
        stop = end if how == "edge" else rnd.uniform(120 * K, end - 80 * K)
        w = Wall(p, ang, 0.0, stop, self.pick())
        self.walls.append(w)
        if parent is not None:
            parent.joints.append(float(np.dot(p - parent.p0, parent.u)))
            w.joints.append(0.0)
        if how != "edge":  # a turn onto another vector, or a fork into two
            q, kids = w.at(stop), []
            for e in ((rnd.choice((-1, 1)),) if how == "turn" else (-1, 1)):
                k = self.grow(q, ang + e * self.turn(), depth + 1, w)
                if k is not None:
                    kids.append(k)
            w.b += max((k.t for k in kids), default=0) / 2  # the end covers the joint
            for k in kids:
                k.a -= w.t / 2
        for _ in range(rnd.randint(0, max(1, round(stop / (300 * K))))):  # branches off the middle: T or cross
            if stop < 200 * K or depth >= DEPTH:
                break
            s, a = rnd.uniform(60 * K, stop - 60 * K), self.turn()
            for e in rnd.choice(((1,), (-1,), (1, -1))):
                self.grow(w.at(s), ang + a if e > 0 else ang + math.pi + a, depth + 1, w)
        return w

    def layout(self):
        rnd = self.rnd
        e = max(150.0, 100 * self.K)  # the start far enough from the edges for every vector of it to grow
        p = np.array([rnd.uniform(e, SIZE - e), rnd.uniform(e, SIZE - e)])
        a0 = rnd.choice((0, math.pi / 2)) + (math.radians(45) if rnd.random() < 0.2 else 0)
        start = rnd.choice(("corner", "T", "cross"))  # the start is a joint, several vectors at once
        b = self.turn()
        angs = {"corner": [a0, a0 + b], "T": [a0, a0 + math.pi, a0 + b],
                "cross": [a0, a0 + math.pi, a0 + b, a0 + b + math.pi]}[start]
        first = [w for w in (self.grow(p, a, 0) for a in angs) if w is not None]
        for w in first:
            w.a -= max((o.t for o in first if o is not w), default=0) / 2
            w.joints.append(0.0)
        for _ in range(rnd.randint(0, 2)):
            self.closet()
        for w in self.walls:  # every crossing a joint: no gap over a junction
            for o in self.walls:
                x = None if o is w else _cross(w.p0, w.u, o)
                if x and w.a - 1 <= x[0] <= w.b + 1:
                    w.joints.append(x[0])

    def outline(self):
        """a house's outline: the cells of a grid grown from one, with no holes and no two cells touching at a corner
        alone -> its corners in px, clockwise on the picture"""
        rnd, K = self.rnd, self.K
        tilt = rnd.random() < P_TILT
        room = (SIZE - 2 * self.m) / (math.sqrt(2) if tilt else 1)
        lo = CELL[0] * K
        if lo > room:
            return None

        def sides():  # the house across: from half the canvas to all of it, cut into cells of even sides
            span, out = rnd.uniform(max(lo, room / 2), room), []
            while span - sum(out) >= 2 * lo:
                out.append(self.stats.side(rnd, lo, min(CELL[1], span - sum(out) - lo)) if self.stats else
                           rnd.uniform(lo, min(CELL[1], span - sum(out) - lo)))
            out.append(span - sum(out))
            return out
        xs, ys = sides(), sides()
        nx, ny = len(xs), len(ys)
        cells = {(rnd.randrange(nx), rnd.randrange(ny))}
        n_cells = rnd.randint(max(1, (2 * nx * ny) // 3), nx * ny)
        while len(cells) < n_cells:
            i, j = rnd.choice(sorted(cells))
            di, dj = rnd.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
            if 0 <= i + di < nx and 0 <= j + dj < ny:
                cells.add((i + di, j + dj))
        while True:  # no hole, no pinch
            m = np.zeros((ny + 2, nx + 2), np.uint8)
            for i, j in cells:
                m[j + 1, i + 1] = 1
            outside = m.copy()
            cv2.floodFill(outside, None, (0, 0), 2)
            more = {(i - 1, j - 1) for j in range(1, ny + 1) for i in range(1, nx + 1) if outside[j, i] == 0}
            for j in range(ny + 1):
                for i in range(nx + 1):
                    a, b, c, d = m[j, i], m[j, i + 1], m[j + 1, i], m[j + 1, i + 1]
                    if a == d and b == c and a != b:
                        more.add((i - 1, j - 1) if not a and 0 < i and 0 < j else
                                 (i, j - 1) if not b and i < nx and 0 < j else
                                 (i - 1, j) if not c and 0 < i and j < ny else (i, j))
            more = {c for c in more if 0 <= c[0] < nx and 0 <= c[1] < ny} - cells
            if not more:
                break
            cells |= more
        nxt = {}  # the outline's edges, clockwise on the picture (y down)
        for i, j in cells:
            if (i, j - 1) not in cells:
                nxt[(i, j)] = (i + 1, j)
            if (i + 1, j) not in cells:
                nxt[(i + 1, j)] = (i + 1, j + 1)
            if (i, j + 1) not in cells:
                nxt[(i + 1, j + 1)] = (i, j + 1)
            if (i - 1, j) not in cells:
                nxt[(i, j + 1)] = (i, j)
        v0 = min(nxt)
        loop, v = [v0], nxt[v0]
        while v != v0:
            loop.append(v)
            v = nxt[v]
        X, Y = np.concatenate([[0], np.cumsum(xs)]), np.concatenate([[0], np.cumsum(ys)])
        pts = [np.array([X[i], Y[j]]) for i, j in loop]
        pts = [p for k, p in enumerate(pts)  # the corners alone
               if abs(np.cross(p - pts[k - 1], pts[(k + 1) % len(pts)] - p)) > 1e-6]
        out = []
        for k, p in enumerate(pts):  # some convex corners cut at 45
            a, b = pts[k - 1], pts[(k + 1) % len(pts)]
            la, lb = np.linalg.norm(p - a), np.linalg.norm(b - p)
            c_max = min(la, lb) / 3
            if np.cross(p - a, b - p) > 0 and c_max >= 40 * K and rnd.random() < P_CHAMFER:
                c = rnd.uniform(40 * K, c_max)
                out += [p + (a - p) / la * c, p + (b - p) / lb * c]
            else:
                out.append(p)
        pts = np.array(out)
        span = pts.max(0) - pts.min(0)
        pts = pts - pts.min(0) - span / 2
        if tilt:
            r = math.radians(45)
            pts = pts @ np.array([[math.cos(r), math.sin(r)], [-math.sin(r), math.cos(r)]])
        half = (pts.max(0) - pts.min(0)) / 2
        lo_c, hi_c = self.m + half, SIZE - self.m - half
        if (lo_c > hi_c).any():
            return None
        return pts + np.array([rnd.uniform(lo_c[0], hi_c[0]), rnd.uniform(lo_c[1], hi_c[1])]) - \
            (pts.max(0) + pts.min(0)) / 2

    def inside(self, q):
        return cv2.pointPolygonTest(self.poly.astype(np.float32), (float(q[0]), float(q[1])), False) > 0

    def house(self):
        """the author, 2026-12-23: "draw the outline first, remember where the branches fell; the task is to draw as
        many instances as can be in the outer outline; in a second pass go from a remembered branch until you run into
        a place someone already holds, do not 'look for' a wall": first the outline's outer walls and along every one
        of them the snake -- gap after gap, short piers between -- a pier marked by the coin as a branch's point and
        remembered, nothing drawn from it yet; then the closets; then from one remembered point (the next where it
        fails) a wall into the house straight, step by step to a wall (march()); its branches' points remembered, and
        when it is done one of all the points fallen so far at random, drawn the same way, until they run out"""
        rnd, K = self.rnd, self.K
        pts = self.outline()
        if pts is None:
            return False
        self.poly = pts
        t = self.T_out
        n = len(pts)
        for k in range(n):
            p, q = pts[k], pts[(k + 1) % n]
            L = float(np.linalg.norm(q - p))
            w = Wall(p, math.atan2(*(q - p)[::-1]), -t / 2, L + t / 2, t)
            w.joints += [0.0, L]
            self.walls.append(w)
        self.ring = list(self.walls)
        marks = []
        for w in self.ring:  # the first pass: the outline's snake, the branches' points remembered
            marks += self.snake(w)
        want_c, got_c = rnd.randint(1, CLOSETS), 0  # the closets, at the outline's piers
        for _ in range(30 * want_c):
            got_c += self.closet()
            if got_c >= want_c:
                break
        marks = [(w, x) for w, x in marks
                 if not any(cl[1] is w and cl[2] - w.t <= x <= cl[3] + w.t for cl in self.closets)]
        rnd.shuffle(marks)
        spare = [m for w in self.ring for m in self.free_points(w, 3)]  # the other piers, where every point fails
        rnd.shuffle(spare)
        marks += spare
        self.occ = self.occupancy()
        pool = []
        for par, x in marks:  # the second pass: one point of the ring, the next where it fails (the author: "from one
            ws = self.march(par, x, 1)  # point, but if it fails there, from the next")
            if ws:
                par.joints.append(x)
                pool = [(w, y) for w in ws for _, y in self.free_points(w, rnd.randint(1, BRANCH_PTS))]
                break
        made = 0
        while pool and made < BRANCH_MAX:  # the author, 2026-12-23: the child vectors straight, their branches
            par, x = pool.pop(rnd.randrange(len(pool)))  # remembered, not drawn at once; when a vector is done, one of
            for e in rnd.choice(((1,), (-1,), (1, -1))):  # the points fallen so far at random, until they run out
                ws = self.march(par, x, e)
                if ws:
                    par.joints.append(x)
                    made += 1
                    pool += [(w, y) for w in ws for _, y in self.free_points(w, rnd.randint(0, BRANCH_PTS))]
        return True

    def snake(self, w):
        """an outer wall's gaps one after another, as many as fit, piers PIER x K between; a pier a branch's point by
        the coin (P_MARK), wide enough for the branch's T -> [(w, s)] the points remembered"""
        rnd, K = self.rnd, self.K
        marks, x = [], w.t + 4 + rnd.uniform(0, PIER[1]) * K
        L = w.b - w.t / 2
        while True:
            kind = self.coin(self.kinds(w))
            g = rnd.uniform(*GAP[kind]) * K
            if x + g > L - w.t - 4:
                break
            if self.try_gap(w, x, g, kind, 4):
                x += g
            if rnd.random() < P_MARK:  # this pier a branch's point
                wide = self.T_out + rnd.uniform(*PIER) * K * 2
                if x + wide < L - w.t:
                    marks.append((w, x + wide / 2))
                x += wide
                continue
            x += rnd.uniform(*PIER) * K
        return marks

    def free_points(self, w, k):
        """k points on w away from its joints and gaps, for branches"""
        rnd, K, out = self.rnd, self.K, []
        for _ in range(20 * k):
            if len(out) >= k:
                break
            if w.b - w.a < 100 * K:
                break
            x = rnd.uniform(w.a + 40 * K, w.b - 40 * K)
            if all(abs(x - j) > 40 * K for j in w.joints + [y for _, y in out]) and \
                    all(g[0] is not w or g[2] < x - self.T_out or g[1] > x + self.T_out for g in self.gaps):
                out.append((w, x))
        return out

    def occupancy(self):
        """the canvas's places taken: every wall's id + 1 where it stands, -1 under a gap's sweep"""
        occ = np.zeros((SIZE, SIZE), np.int32)
        for i, w in enumerate(self.walls):
            cv2.fillPoly(occ, [np.round(np.array(w.quad(w.a, w.b))).astype(np.int32)], i + 1)
        for w, a, b, kind, side, _ in self.gaps:
            cv2.fillPoly(occ, [np.round(np.array(self.swing(w, a, b, kind, side))).astype(np.int32)], -1)
        return occ

    def march(self, par, x, e):
        """a wall from par at x, on side e (into the house off the outline), straight, step by step until it meets a
        wall (the author, 2026-12-23: "bring the walls to the outline or at least to some wall"), on through it to the
        far face -> [the wall], or None: no wall reached -- nothing drawn"""
        rnd, K = self.rnd, self.K
        a = math.radians(90 if rnd.random() >= P_SLANT else rnd.choice((45, 135)))
        ang = par.ang + a if e > 0 else par.ang + math.pi + a
        if par in self.ring:  # into the house
            u = np.array([math.cos(ang), math.sin(ang)])
            if not self.inside(par.at(x) + u * (par.t / 2 + 2)):
                ang += math.pi - 2 * a if a != math.pi / 2 else math.pi
        u = np.array([math.cos(ang), math.sin(ang)])
        n = np.array([-u[1], u[0]])
        t = self.pick()
        p = par.at(x)
        sin = abs(u[0] * par.u[1] - u[1] * par.u[0])
        d0 = par.t / 2 / sin + t / 2 * math.sqrt(max(0.0, 1 - sin * sin)) / sin + 1
        ds = np.arange(d0, 2 * SIZE, 1.0)
        vs = np.linspace(-t / 2, t / 2, max(2, int(t) + 1))
        q = p[None, None, :] + ds[:, None, None] * u + vs[None, :, None] * n
        xy = np.round(q).astype(np.int64)
        inside = ((xy >= 0) & (xy < SIZE)).all(-1)
        val = np.where(inside, self.occ[np.clip(xy[..., 1], 0, SIZE - 1), np.clip(xy[..., 0], 0, SIZE - 1)], -2)
        hit = np.nonzero((val != 0).any(1))[0]
        if not len(hit):
            return None
        i = int(hit[0])
        if (val[i] > 0).any() and not (val[i] < 0).any():  # a wall met, not at a gap of it: on to its far face
            oid = int(np.bincount(val[i][val[i] > 0]).argmax())
            o = self.walls[oid - 1]
            j = i
            while j + 1 < len(ds) and (val[j + 1] == oid).any():
                j += 1
            end = ds[j]
            r = float(np.dot(p + end * u - o.p0, o.u))
            if end - d0 < 40 * K or any(abs(r - y) < 30 * K for y in o.joints) or not self.free(p, u, end):
                return None  # too short, at a junction, or right beside another wall
            w = Wall(p, ang, -(d0 - 1), end, t)
            w.joints += [0.0, end]
            o.joints.append(r)
            self.walls.append(w)
            cv2.fillPoly(self.occ, [np.round(np.array(w.quad(w.a, w.b))).astype(np.int32)], len(self.walls))
            return [w]
        return None  # a gap, a door's sweep or the edge in the way: no wall from here (the author, 2026-12-23: the
        # vectors "straight, not turning"; ~~a turn before it, square, at most TURNS_MAX~~)

    def closet(self):
        """a small box on one side of a wall, its walls along and across it"""
        rnd, K = self.rnd, self.K
        s = rnd.choice(self.walls)
        wd, dp = rnd.uniform(80, 140) * K, rnd.uniform(70, 120) * K  # room for a door
        if s.b - s.a < wd + 40 * K:
            return False
        x, side = rnd.uniform(s.a + 20 * K, s.b - 20 * K - wd), rnd.choice((-1, 1))
        corners = [s.at(x), s.at(x + wd), s.at(x, side * dp), s.at(x + wd, side * dp)]
        if not all(self.m < c[0] < SIZE - self.m and self.m < c[1] < SIZE - self.m for c in corners):
            return False
        if any(g[0] is s and g[1] < x + wd + s.t and g[2] > x - s.t for g in self.gaps):
            return False  # not over a gap of its wall
        if self.poly is not None and not all(self.inside(c) for c in corners[2:]):
            return False  # a house's closet inside it
        if not (self.free(s.at(x), s.n * side, dp) and self.free(s.at(x + wd), s.n * side, dp) and
                self.free(s.at(x, side * dp), s.u, wd)):
            return False
        t, na = self.pick(), math.atan2(side * s.n[1], side * s.n[0])
        if not self.clear(s, [s.at(x - t, side * (s.t / 2 + 1)), s.at(x + wd + t, side * (s.t / 2 + 1)),
                              s.at(x + wd + t, side * (dp + t)), s.at(x - t, side * (dp + t))]):
            return False  # no other wall through the box or right by it
        walls = [Wall(s.at(x), na, 0.0, dp, t), Wall(s.at(x + wd), na, 0.0, dp, t),
                 Wall(s.at(x, side * dp), s.ang, -t / 2, wd + t / 2, t)]
        for w in walls[:2]:
            w.a -= s.t / 2
            w.joints += [0.0, dp]
            s.joints.append(float(np.dot(w.p0 - s.p0, s.u)))
        walls[2].joints += [0.0, wd]
        self.walls += walls
        self.closets.append((walls, s, x, x + wd))
        return True

    def swing(self, w, a, b, kind, side):
        h = w.t / 2
        if kind not in ("door", "door2"):
            return w.quad(a, b)
        L = b - a if kind == "door" else (b - a) / 2
        far = side * (h + L)
        past = math.sin(math.radians(110 - 90)) * L  # a leaf open wider than 90 lies past its jamb (DOOR_OPEN of the
        a, b = a - past, b + past  # doors, 110 at most); a single door's either jamb, its hinge not thrown yet
        return [w.at(a, -side * h), w.at(b, -side * h), w.at(b, far), w.at(a, far)]

    def clear(self, w, poly):
        """no other wall under a door's swing, no other gap's zone or sweep under it (the author, 2026-12-23: "when the
        instances of a child wall are drawn, keep their zones off what is drawn already"), nothing past the canvas"""
        pts = np.array(poly)
        if pts.min() < 0 or pts.max() > SIZE:
            return False
        lo, hi = np.floor(pts.min(0)).astype(int), np.ceil(pts.max(0)).astype(int) + 1
        m = np.zeros((hi[1] - lo[1], hi[0] - lo[0]), np.uint8)
        cv2.fillPoly(m, [np.round(pts - lo).astype(np.int32)], 1)
        o = np.zeros_like(m)
        for v in self.walls:
            if v is not w:
                cv2.fillPoly(o, [np.round(np.array(v.quad(v.a, v.b)) - lo).astype(np.int32)], 1)
        for v, a, b, kind, side, _ in self.gaps:
            cv2.fillPoly(o, [np.round(np.array(self.swing(v, a, b, kind, side)) - lo).astype(np.int32)], 1)
        return not (m & o).any()

    def coin(self, kinds):
        """a gap's kind: alike, or by the statistics of the drawings before"""
        return self.stats.kind(self.rnd, kinds) if self.stats else self.rnd.choice(kinds)

    def kinds(self, w):
        """the kinds a gap of w may be: no window in a wall over WIN_T_MAX, an empty gap only in a partition and one a
        wall"""
        empty = w.t != self.T_out and not any(g[0] is w and g[3] == "empty" for g in self.gaps)
        return [k for k in GAP if (k != "window" or w.t <= WIN_T_MAX) and (k != "empty" or empty)]

    def try_gap(self, w, x, L, kind, pad):
        side = self.rnd.choice((-1, 1))
        K = self.K
        if all(j < x - w.t - pad or j > x + L + w.t + pad for j in w.joints) and \
                all(g[0] is not w or g[2] < x - 25 * K or g[1] > x + L + 25 * K for g in self.gaps) and \
                self.clear(w, self.swing(w, x, x + L, kind, side)):
            self.gaps.append((w, x, x + L, kind, side, self.rnd.choice((-1, 1))))
            return True
        return False

    def fill(self):
        rnd, K = self.rnd, self.K
        skip = {id(w) for w in getattr(self, "ring", [])}  # a house's outline filled by its snake
        for cl in list(self.closets):  # one entrance at least, any side, the host's piece too
            walls, host, x0, x1 = cl
            sides = [(v, v.a + v.t, v.b - v.t) for v in walls] + [(host, x0 + walls[0].t, x1 - walls[0].t)]
            rnd.shuffle(sides)
            done = False
            for w, a, b in sides:
                for _ in range(10):
                    kinds = [k for k in ENTRY if GAP[k][0] * K <= b - a]
                    if not kinds:
                        break
                    kind = self.coin(kinds)
                    L = rnd.uniform(GAP[kind][0], min(GAP[kind][1], (b - a) / K)) * K
                    if self.try_gap(w, rnd.uniform(a, b - L), L, kind, 0):
                        done = True
                        break
                if done:
                    break
            if not done:  # no entrance would stand: no closet
                self.walls = [v for v in self.walls if all(v is not x for x in walls)]
                self.closets.remove(cl)
                continue
            skip |= {id(v) for v in walls}
        for w in self.walls:
            if id(w) in skip or w.b - w.a < 80 * K or rnd.random() < P_BLANK:
                continue
            x = w.a + rnd.uniform(15, 120) * K
            while True:
                kind = self.coin(self.kinds(w))
                L = rnd.uniform(*GAP[kind]) * K
                if x + L > w.b - 15 * K:
                    break
                if self.try_gap(w, x, L, kind, 4):
                    x += L
                x += rnd.uniform(25, 220) * K  # the pier
        if not any(g[3] != "empty" for g in self.gaps):  # the author, 2026-12-23: one instance at least a drawing
            walls = [w for w in self.walls if w.b - w.a >= 80 * K]
            rnd.shuffle(walls)
            for w in walls:
                kinds = [k for k in self.kinds(w) if k != "empty"]
                for _ in range(10):
                    kind = self.coin(kinds)
                    L = rnd.uniform(*GAP[kind]) * K
                    if w.b - w.a - 30 * K >= L and self.try_gap(w, rnd.uniform(w.a + 15 * K, w.b - 15 * K - L), L,
                                                                kind, 4):
                        break
                if self.gaps:
                    break

    def entrances(self):
        """a house: every closed room one entrance at least (a door, a double door, a slider, an opening, an empty
        gap), cut in one of the walls round it"""
        rnd, K = self.rnd, self.K
        wm = np.zeros((SIZE, SIZE), np.uint8)
        for w in self.walls:
            cv2.fillPoly(wm, [np.round(np.array(w.quad(w.a, w.b))).astype(np.int32)], 1)
        n, lab = cv2.connectedComponents((1 - wm).astype(np.uint8), connectivity=4)
        hm = np.zeros((SIZE, SIZE), np.uint8)
        cv2.fillPoly(hm, [np.round(self.poly).astype(np.int32)], 1)
        out_ids = set(np.unique(lab[hm == 0]))

        def touched(w, a, b):
            ids = set()
            for v in (-1, 1):
                for f in (0.25, 0.5, 0.75):
                    c = w.at(a + f * (b - a), v * (w.t / 2 + 3))
                    x, y = int(round(c[0])), int(round(c[1]))
                    if 0 <= x < SIZE and 0 <= y < SIZE and lab[y, x]:
                        ids.add(int(lab[y, x]))
            return ids
        reached = set()
        for w, a, b, kind, _, _ in self.gaps:
            if kind != "window":
                reached |= touched(w, a, b)
        for rid in range(1, n):
            if rid in out_ids or rid in reached or (lab == rid).sum() < 400:
                continue
            walls = [w for w in self.walls if w.b - w.a >= 80 * K and rid in touched(w, w.a, w.b)]
            rnd.shuffle(walls)
            done = False
            for w in walls:
                for _ in range(10):
                    kind = rnd.choice([k for k in self.kinds(w) if k != "window"])
                    L = rnd.uniform(*GAP[kind]) * K
                    if w.b - w.a - 30 * K < L:
                        continue
                    x = rnd.uniform(w.a + 15 * K, w.b - 15 * K - L)
                    if rid in touched(w, x, x + L) and self.try_gap(w, x, L, kind, 4):
                        reached |= touched(w, x, x + L)
                        done = True
                        break
                if done:
                    break

    def render(self, key=""):
        """the walls and their gaps drawn and labelled by the plan generator itself (tools/training/generator/walls/walls_brush.py) -> (image,
        labels)"""
        import walls_brush
        self.classes = KINDS
        return walls_brush.render(self, self.rnd, key)


def draw(seed, stats=None):
    """one drawing of the seed -> (image SIZE x SIZE uint8 grey, [(class, [ring Kx2 float])]); with stats (Stats) its
    coins weighed by what came out before, and what comes out added to it after"""
    d = Drawing(random.Random(seed), stats)
    if not (d.rnd.random() < P_HOUSE and any(d.house() for _ in range(5))):
        d.walls, d.closets, d.poly = [], [], None
        d.layout()
    d.fill()
    if d.poly is not None:
        d.entrances()
    img, anns = d.render(str(seed))
    if stats is not None:  # the third pass
        stats.add(d, anns)
    return img, anns
