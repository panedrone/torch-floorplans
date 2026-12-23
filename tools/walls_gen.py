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

draw(seed) -> (image HxW uint8 grey, [(class, [ring Kx2 float, x y px])]). Simplified brushes for now: a window is
the faces and a middle line, a door one leaf and its arc, a double door two, a sliding door two leaves in the wall, an
opening a dashed line along each face; the real brushes of tools/synth come next.
"""
import math
import random

import cv2
import numpy as np

SIZE, MARGIN = 1024, 12
T_RANGE = (4, 46)  # the tables' wall thicknesses at the network's input (tools/window_brushes.py WB.TS)
WIN_T_MAX = 19  # tools/synth/windows.py WINDOW_TABLES, 960 px and more: no window in a wall over 19 px
TURNS = (90, 90, 90, 45, 135)  # degrees of a turn or a branch (the author: not only right angles; shares not his)
GAP = {"window": (50, 160), "door": (45, 80), "door2": (90, 140), "door-s": (70, 130), "opening": (50, 110)}  # x K
ENTRY = ("door", "door2", "door-s", "opening")
P_BLANK = 0.35  # the share of walls left blank
DEPTH = 4  # vectors grown from vectors at most
DRESS = True  # furniture, text and look-alikes round the walls (the author, 2026-12-23)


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


class Drawing:
    def __init__(self, rnd):
        self.rnd = rnd
        self.T_out = rnd.randint(*T_RANGE)  # the pair, evenly over the tables' range
        self.T_in = rnd.randint(T_RANGE[0], self.T_out)
        self.K = self.T_out / 12
        self.m = MARGIN + self.T_out  # the walls' ends and faces inside the canvas
        self.walls, self.closets, self.gaps = [], [], []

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

    def closet(self):
        """a small box on one side of a wall, its walls along and across it"""
        rnd, K = self.rnd, self.K
        s = rnd.choice(self.walls)
        wd, dp = rnd.uniform(80, 140) * K, rnd.uniform(70, 120) * K  # room for a door
        if s.b - s.a < wd + 40 * K:
            return
        x, side = rnd.uniform(s.a + 20 * K, s.b - 20 * K - wd), rnd.choice((-1, 1))
        corners = [s.at(x), s.at(x + wd), s.at(x, side * dp), s.at(x + wd, side * dp)]
        if not all(self.m < c[0] < SIZE - self.m and self.m < c[1] < SIZE - self.m for c in corners):
            return
        if not (self.free(s.at(x), s.n * side, dp) and self.free(s.at(x + wd), s.n * side, dp) and
                self.free(s.at(x, side * dp), s.u, wd)):
            return
        t, na = self.pick(), math.atan2(side * s.n[1], side * s.n[0])
        walls = [Wall(s.at(x), na, 0.0, dp, t), Wall(s.at(x + wd), na, 0.0, dp, t),
                 Wall(s.at(x, side * dp), s.ang, -t / 2, wd + t / 2, t)]
        for w in walls[:2]:
            w.a -= s.t / 2
            w.joints += [0.0, dp]
            s.joints.append(float(np.dot(w.p0 - s.p0, s.u)))
        walls[2].joints += [0.0, wd]
        self.walls += walls
        self.closets.append((walls, s, x, x + wd))

    def swing(self, w, a, b, kind, side):
        h = w.t / 2
        if kind not in ("door", "door2"):
            return w.quad(a, b)
        far = side * (h + (b - a if kind == "door" else (b - a) / 2))
        return [w.at(a, -side * h), w.at(b, -side * h), w.at(b, far), w.at(a, far)]

    def clear(self, w, poly):
        """no other wall under a door's swing, nothing past the canvas"""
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
        return not (m & o).any()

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
        skip = set()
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
                    kind = rnd.choice(kinds)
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
                kind = rnd.choice([k for k in GAP if k != "window" or w.t <= WIN_T_MAX])
                L = rnd.uniform(*GAP[kind]) * K
                if x + L > w.b - 15 * K:
                    break
                if self.try_gap(w, x, L, kind, 4):
                    x += L
                x += rnd.uniform(25, 220) * K  # the pier
        if not self.gaps:  # the author, 2026-12-23: one instance at least on every drawing
            walls = [w for w in self.walls if w.b - w.a >= 80 * K]
            rnd.shuffle(walls)
            for w in walls:
                kinds = [k for k in GAP if k != "window" or w.t <= WIN_T_MAX]
                for _ in range(10):
                    kind = rnd.choice(kinds)
                    L = rnd.uniform(*GAP[kind]) * K
                    if w.b - w.a - 30 * K >= L and self.try_gap(w, rnd.uniform(w.a + 15 * K, w.b - 15 * K - L), L,
                                                                kind, 4):
                        break
                if self.gaps:
                    break

    def render(self):
        rnd = self.rnd
        paper, ink = rnd.randint(228, 255), rnd.randint(0, 90)
        hair = rnd.choice((1, 1, 2))
        self.paper, self.ink, self.hair, self.GAP = paper, ink, hair, GAP
        img = np.full((SIZE, SIZE), paper, np.uint8)
        ip = lambda pts: np.round(np.array(pts) * 16).astype(np.int32)
        if DRESS:  # R14, R98: the floors as soon as the walls stand, the gaps cut after
            import walls_dress
            walls_dress.floors(self, img, rnd)
        for w in self.walls:
            cv2.fillPoly(img, [ip(w.quad(w.a, w.b))], ink, cv2.LINE_AA, 4)
        anns = []
        for w, a, b, kind, side, hand in self.gaps:
            cv2.fillPoly(img, [ip(w.quad(a, b))], paper, cv2.LINE_AA, 4)
            h = w.t / 2

            def ln(p, q, k=hair):
                cv2.line(img, tuple(ip(w.at(*p))), tuple(ip(w.at(*q))), ink, k, cv2.LINE_AA, 4)

            if kind == "window":
                for v in (-h, 0, h):
                    ln((a, v), (b, v))
                ln((a, -h), (a, h)), ln((b, -h), (b, h))
            elif kind == "opening":
                dash, gap = rnd.uniform(4, 8), rnd.uniform(3, 4)
                for v in (-h, h):
                    x = a
                    while x < b:
                        ln((x, v), (min(x + dash, b), v))
                        x += dash + gap
            elif kind == "door-s":
                m = (a + b) / 2
                ln((a, -h / 3), (m + 8, -h / 3), hair + 1), ln((m - 8, h / 3), (b, h / 3), hair + 1)
            else:
                leaves = [(a, b - a, 1)] if kind == "door" else [(a, (b - a) / 2, 1), (b, (b - a) / 2, -1)]
                if kind == "door" and hand < 0:
                    leaves = [(b, b - a, -1)]
                for j, r, dn in leaves:
                    ln((j, side * h), (j, side * (h + r)), hair + 1)
                    pts = [w.at(j + dn * r * math.sin(t), side * (h + r * math.cos(t)))
                           for t in np.linspace(0, math.pi / 2, 24)]
                    cv2.polylines(img, [ip(pts)], False, ink, hair, cv2.LINE_AA, 4)
            anns.append((kind, [np.array(self.swing(w, a, b, kind, side))]))
        if DRESS:  # what stands round the walls, unlabelled, by the old rules of the specs (tools/walls_dress.py)
            import walls_dress
            walls_dress.dress(self, img, rnd)
        for w in self.walls:  # the walls: the pieces between gaps
            x = w.a
            for a, b in sorted((a, b) for g, a, b, *_ in self.gaps if g is w) + [(w.b, None)]:
                if a - x > 1:
                    anns.append(("wall", [np.array(w.quad(x, a))]))
                x = b if b is not None else x
        return img, anns


def draw(seed):
    """one drawing of the seed -> (image SIZE x SIZE uint8 grey, [(class, [ring Kx2 float])])"""
    d = Drawing(random.Random(seed))
    d.layout()
    d.fill()
    return d.render()
