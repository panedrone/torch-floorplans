"""
=== panedrone: what stands round the walls of tools/walls_gen.py, unlabelled, by the old rules of the specs (the author,
2026-12-23: "by the old rules of the specs"): furniture (spec_simulator_furniture R1-R12, R22, R53, R73), text
(spec_simulator_text R13, R21, R74, the room names and areas of decorate(), the dimension chains of R35) and the
look-alikes (spec_simulator_lookalikes R23, R24, R51). The pieces are drawn by the generator's own symbols
(tools/synth/furniture.py _symbol(), tools/synth/text.py put_text()); where they stand is reckoned here, on the walls
and the instances of the drawing: one map of the busy paper a drawing.

With them (2026-12-23, the author: "move the marks, the clutter, the strips, the patio and the floors too"): the
floor tones (spec_simulator_floors R14, R98: filled before the walls, every gap cut out after, the paper's colour),
the room names pressed to a
wall face (spec_simulator_plan, clutter: the wall cuts the letters), the strips glued to faces (spec_simulator_walls
R18) and the patio outline with the title and the scale bar (spec_simulator_lookalikes R35, distract()).

The small marks of R34 are not drawn (the author, 2026-12-23: "I would not use that crutch with the pseudo-pillars
now; it may be harmful, we risk killing the idea").
"""
import math
import os

import cv2
import numpy as np

import synth_plans as sp

R9_OFF = (0, 0, 1, 1, 1, 2, 3, 4)  # R9: px off the face, equally likely
P_FILL_PLAN, P_FILL_PIECE = 0.25, 0.45  # R2
P_TILT, TILT_DEG = 0.4, (30, 60)  # R22
P_AT_WIN, AT_WIN_ALONG = 0.3, (0.9, 1.4)  # R53, docs/adr/0037: a piece flush at each side of a window
P_WALL_PLANT, WALL_PLANT_N, WALL_PLANT_FICUS = 0.4, (1, 3), 0.8  # R73
P_WALL_LETTERS, WALL_LETTERS_N, WALL_LETTERS_H, WALL_LETTERS_K, WALL_LETTERS_HOLLOW = 0.3, (1, 2), (1.5, 4.0), \
    (0.1, 0.3), 0.4  # R74
GLUED_DOORS_N, GLUED_SWING_DOUBLE = (1, 2), 0.35  # R51
NOGAP_N = (1, 2)  # R24
P_CLEAN, P_FLOOR, FLOOR_PLAN, FLOOR_TONE, FLOOR_SKIP = 0.5, 0.5, 0.6, (185, 248), 0.25  # R36, R98
P_CLUTTER, CLUTTER_AT_WALL = 1.0, 0.6  # spec_simulator_plan: the names pressed to one wall face
STRIPS_N = (1, 4)  # R18
P_PATIO, P_TITLE, P_SCALE = 1.0, 0.35, 0.15  # R35, distract()
FURN_N = (3, 10)
KINDS = [k for k in sp._FURN_SIZE if k not in sp.ARC_KINDS]


def _quad(c, ux, L, D):
    """the box of a piece: centre c, ux its along-axis (unit), L along, D deep -> 4 corners; the back is -uy"""
    uy = np.array([-ux[1], ux[0]])
    return np.array([c - ux * L / 2 - uy * D / 2, c + ux * L / 2 - uy * D / 2,
                     c + ux * L / 2 + uy * D / 2, c - ux * L / 2 + uy * D / 2])


def _hits(mask, poly):
    pts = np.asarray(poly, float)
    if pts.min() < 1 or pts.max() > mask.shape[0] - 2:
        return True
    lo = np.floor(pts.min(0)).astype(int)
    hi = np.ceil(pts.max(0)).astype(int) + 1
    m = np.zeros((hi[1] - lo[1], hi[0] - lo[0]), np.uint8)
    cv2.fillPoly(m, [np.round(pts - lo).astype(np.int32)], 1)
    return bool((m & mask[lo[1]:hi[1], lo[0]:hi[0]]).any())


def _mark(mask, poly, grow=0):
    cv2.fillPoly(mask, [np.round(np.asarray(poly)).astype(np.int32)], 1)
    if grow:
        pts = np.asarray(poly)
        lo = np.maximum(np.floor(pts.min(0)).astype(int) - grow - 1, 0)
        hi = np.minimum(np.ceil(pts.max(0)).astype(int) + grow + 2, mask.shape[0])
        sub = mask[lo[1]:hi[1], lo[0]:hi[0]]
        sub[...] = cv2.dilate(sub, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8))


def _paste(img, patch, quad, ink_only=True):
    """the patch (back at its top) onto the box quad of the drawing, its lines darkening the drawing"""
    h, w = patch.shape
    src = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    M = cv2.getPerspectiveTransform(src, np.float32(quad))
    lo = np.maximum(np.floor(quad.min(0)).astype(int) - 2, 0)
    hi = np.minimum(np.ceil(quad.max(0)).astype(int) + 3, img.shape[0])
    T = np.float32([[1, 0, -lo[0]], [0, 1, -lo[1]], [0, 0, 1]]) @ M
    out = cv2.warpPerspective(patch, T, (int(hi[0] - lo[0]), int(hi[1] - lo[1])), flags=cv2.INTER_LINEAR,
                              borderValue=255)
    reg = img[lo[1]:hi[1], lo[0]:hi[0]]
    reg[...] = np.minimum(reg, out)


def floors(d, img, rnd):
    """R14, R98: the floors filled as soon as the walls stand (the regions the whole walls cut the paper into), before
    the walls are painted; the gaps, cut after with the paper's colour, do the rest. None in P_CLEAN (R36)"""
    if rnd.random() < P_CLEAN or rnd.random() >= P_FLOOR:
        return
    S = img.shape[0]
    wm = np.zeros((S, S), np.uint8)
    for w in d.walls:
        _mark(wm, w.quad(w.a, w.b))
    lo = min(248, d.ink + 40)  # R14: lighter than every wall tone by 40
    low = max(lo, FLOOR_TONE[0])
    mid = (low + FLOOR_TONE[1]) // 2
    if rnd.random() < FLOOR_PLAN:  # the whole drawing on a tone, the regions on others
        img[wm == 0] = rnd.randint(max(228, lo), 250)
    n, lab = cv2.connectedComponents((1 - wm).astype(np.uint8), connectivity=4)
    order = list(range(1, n))
    rnd.shuffle(order)
    dark = rnd.random() < 0.5
    for k in order:
        if rnd.random() < FLOOR_SKIP:
            continue
        img[lab == k] = rnd.randint(low, mid) if dark else rnd.randint(mid, FLOOR_TONE[1])
        dark = not dark


class Dress:
    def __init__(self, d, img, rnd):
        self.d, self.img, self.rnd = d, img, rnd
        self.ink = d.ink  # R11: one manner a drawing -- the thin lines in the walls' ink
        S = img.shape[0]
        self.walls = np.zeros((S, S), np.uint8)
        for w in d.walls:
            _mark(self.walls, w.quad(w.a, w.b))
        self.walls_g = cv2.dilate(self.walls, np.ones((3, 3), np.uint8))
        self.zone = np.zeros((S, S), np.uint8)  # R12: the doors' zone; R53: a window keeps only its gap, 1 px round
        self.labels = np.zeros((S, S), np.uint8)
        g = int(round(1.6 * max(w.t for w in d.walls)))
        for w, a, b, kind, side, hand in d.gaps:
            poly = d.swing(w, a, b, kind, side)
            _mark(self.labels, poly)
            _mark(self.zone, poly, 1 if kind == "window" else g)
        self.busy = np.zeros((S, S), np.uint8)
        self.t_med = float(np.median([w.t for w in d.walls]))
        self.dist = cv2.distanceTransform((1 - self.walls).astype(np.uint8), cv2.DIST_L2, 3)

    # ---- furniture
    def size(self, kind, f=1.0):
        L, D = sp._FURN_SIZE[kind]
        k = self.d.K * self.rnd.uniform(0.85, 1.15) * f
        return L * k, D * k

    def free(self, quad, grow_walls=True):
        return not (_hits(self.walls_g if grow_walls else self.walls, quad) or _hits(self.zone, quad) or
                    _hits(self.busy, quad))

    def piece(self, kind, quad, L, D, fill):
        patch = sp._symbol(kind, max(3, int(round(L))), max(3, int(round(D))), self.ink, self.rnd)
        if fill is not None:  # R2: a light fill under the piece's own lines
            patch = np.where(patch > 250, np.uint8(fill), patch)
        if sp.solid_stroke(patch, self.t_med):  # R1: no piece whose lines merge into a stroke of the walls' weight
            return False
        _paste(self.img, patch, quad)
        _mark(self.busy, quad, 1)
        return True

    def at_wall(self, kind, L, D, corner, w=None, s=None, side=None, off=None):
        rnd = self.rnd
        cand = [v for v in self.d.walls if v.b - v.a > L + 2 * v.t] if w is None else [w]
        if not cand:
            return None
        w = w or rnd.choice(cand)
        side = side or rnd.choice((-1, 1))
        if s is None:
            if corner:  # R8: in a corner -- at a joint or an end of the wall
                j = rnd.choice(sorted(set([w.a, w.b] + w.joints)))
                s = j + rnd.choice((-1, 1)) * (L / 2 + self.t_med / 2 + 1)
            else:
                s = rnd.uniform(w.a + L / 2, w.b - L / 2)
        off = rnd.choice(R9_OFF) if off is None else off
        c = w.at(s, side * (w.t / 2 + off + D / 2))
        ux = w.u * side  # the back of the patch faces the wall
        return _quad(c, ux, L, D)

    def furniture(self):
        rnd = self.rnd
        tones = [self.d.ink]
        lo = max([130, self.ink + 40] + [t + 40 for t in tones])
        fill = rnd.randint(lo, 235) if lo <= 235 and rnd.random() < P_FILL_PLAN else None
        arc_done = False
        for _ in range(rnd.randint(*FURN_N) + 1):
            kind = rnd.choice(sp.ARC_KINDS) if not arc_done else rnd.choice(KINDS)  # R35: an arc that is no door
            arc_done = True
            L, D = self.size(kind)
            if min(L, D) < max(8, 2 * self.t_med):  # R10
                continue
            for _ in range(8):
                if rnd.random() < sp._OFF_WALL.get(kind, 0.2):  # R8, R9: off every wall
                    w = rnd.choice(self.d.walls)
                    ang = w.ang + rnd.choice((0, math.pi / 2, math.pi, -math.pi / 2))
                    if kind == "armchair" and rnd.random() < P_TILT:  # R22
                        ang += math.radians(rnd.uniform(*TILT_DEG)) * rnd.choice((-1, 1))
                    c = np.array([rnd.uniform(0, self.img.shape[1]), rnd.uniform(0, self.img.shape[0])])
                    q = _quad(c, np.array([math.cos(ang), math.sin(ang)]), L, D)
                    if self.free(q) and self.dist[int(np.clip(c[1], 0, 1023)), int(np.clip(c[0], 0, 1023))] > \
                            max(L, D) / 2 + 4 * self.d.K:
                        self.piece(kind, q, L, D, fill if rnd.random() < P_FILL_PIECE else None)
                        break
                else:
                    q = self.at_wall(kind, L, D, rnd.random() < sp._CORNER.get(kind, 0.0))
                    if q is not None and self.free(q, grow_walls=False):
                        self.piece(kind, q, L, D, fill if rnd.random() < P_FILL_PIECE else None)
                        break
        self.at_windows(fill)

    def at_windows(self, fill):
        """R53, docs/adr/0037: anything right against a window, on either side, two hair widths of paper off it"""
        rnd = self.rnd
        for w, a, b, kind, *_ in self.d.gaps:
            if kind != "window":
                continue
            for side in (-1, 1):
                if rnd.random() >= P_AT_WIN:
                    continue
                k = rnd.choice(KINDS)
                L0, D = self.size(k)
                L = (b - a) * rnd.uniform(*AT_WIN_ALONG)
                D = max(D, 2 * self.t_med)
                q = self.at_wall(k, L, D, False, w=w, s=(a + b) / 2 + rnd.uniform(-0.1, 0.1) * (b - a), side=side,
                                 off=2 + rnd.choice(R9_OFF))
                if q is not None and not _hits(self.walls_g, q) and not _hits(self.busy, q):
                    self.piece(k, q, L, D, None)

    def wall_plants(self):
        """R73: a plant or a lamp on a wall, its leaves across the wall's ink; never on a label or a swing"""
        rnd = self.rnd
        if rnd.random() >= P_WALL_PLANT:
            return
        lab = cv2.dilate(self.labels, np.ones((5, 5), np.uint8))
        for _ in range(rnd.randint(*WALL_PLANT_N)):
            kind = "plant" if rnd.random() < WALL_PLANT_FICUS else "lamp"
            L, _ = self.size(kind, rnd.uniform(0.8, 1.4) / 1.0)
            L = max(L, 2 * self.t_med)
            w = rnd.choice(self.d.walls)
            where = rnd.choices(("end", "jamb", "along"), (0.4, 0.3, 0.3))[0]
            jambs = [x for g in self.d.gaps if g[0] is w for x in (g[1], g[2])]
            s = rnd.choice((w.a, w.b)) if where == "end" else rnd.choice(jambs) if where == "jamb" and jambs else \
                rnd.uniform(w.a, w.b)
            c = w.at(s, rnd.choice((-1, 1)) * (w.t / 2 + rnd.uniform(-0.5, 0.5) * L / 2))
            q = _quad(c, w.u, L, L)
            if not _hits(lab, q):
                patch = sp._symbol(kind, int(L), int(L), self.ink, rnd)
                _paste(self.img, patch, q)

    def pieces(self):
        """the walls between their gaps, as painted"""
        S = self.img.shape[0]
        m = np.zeros((S, S), np.uint8)
        for w in self.d.walls:
            x = w.a
            for a, b in sorted((a, b) for g, a, b, *_ in self.d.gaps if g is w) + [(w.b, None)]:
                if a - x > 1:
                    _mark(m, w.quad(x, a))
                x = b if b is not None else x
        return m

    def strips(self):
        """R18: 1-4 outlined strips glued along a face, 0.8-2 thicknesses deep, 3-12 depths long, empty, a cross in
        every cell or a rod; never over a gap, a swing, another wall or anything drawn; flat paper under it"""
        rnd = self.rnd
        cand = [w for w in self.d.walls if w.b - w.a >= 40 * self.d.K]
        if not cand:
            return
        forbid = cv2.dilate(self.walls | self.zone | self.busy, np.ones((3, 3), np.uint8))
        col = rnd.randint(self.d.ink, 170)
        need = rnd.randint(*STRIPS_N)
        ip = lambda v: tuple(np.round(np.asarray(v) * 16).astype(int))
        for _ in range(need * 8):
            if need <= 0:
                break
            w = rnd.choice(cand)
            dp = max(4.0, rnd.uniform(0.8, 2.0) * w.t)
            ln = rnd.uniform(3, 12) * dp
            if ln > w.b - w.a - 2 * w.t:
                continue
            a = rnd.uniform(w.a + w.t, w.b - w.t - ln)
            if any(a - w.t < j < a + ln + w.t for j in w.joints):
                continue
            sg, h = rnd.choice((1, -1)), w.t / 2
            rect = np.array([w.at(a, sg * h), w.at(a + ln, sg * h), w.at(a + ln, sg * (h + dp)), w.at(a, sg * (h + dp))])
            body = np.array([w.at(a, sg * (h + 2)), w.at(a + ln, sg * (h + 2)), w.at(a + ln, sg * (h + dp)),
                             w.at(a, sg * (h + dp))])
            if _hits(forbid, body):
                continue
            m = np.zeros_like(forbid)
            _mark(m, body)
            v = self.img[m > 0]
            if v.size == 0 or int(v.max()) - int(v.min()) > 25:
                continue
            cv2.polylines(self.img, [np.round(rect * 16).astype(np.int32)], True, col, 1, cv2.LINE_AA, 4)
            inner = rnd.choice(("empty", "cross", "rod"))
            n0, n1 = sg * h, sg * (h + dp)
            if inner == "rod":
                cv2.line(self.img, ip(w.at(a, sg * (h + dp / 2))), ip(w.at(a + ln, sg * (h + dp / 2))), col, 1,
                         cv2.LINE_AA, 4)
            elif inner == "cross":
                k = max(1, round(ln / dp))
                for i in range(k):
                    s0, s1 = a + ln * i / k, a + ln * (i + 1) / k
                    for qa, qb in ((n0, n1), (n1, n0)):
                        cv2.line(self.img, ip(w.at(s0, qa)), ip(w.at(s1, qb)), col, 1, cv2.LINE_AA, 4)
                    if i:
                        cv2.line(self.img, ip(w.at(s0, n0)), ip(w.at(s0, n1)), col, 1, cv2.LINE_AA, 4)
            _mark(self.busy, rect, 2)
            forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
            need -= 1

    def patio(self):
        """R35, distract(): three sides of a rectangle in one thin solid line, its open side on a wall's face, often
        faint, a loose shorter line along one side in half; a title with a solid underline; a scale bar. On free paper"""
        rnd, K, S = self.rnd, self.d.K, self.img.shape[0]
        ink = rnd.randint(0, 110)
        forbid = cv2.dilate(self.walls | self.zone | self.busy, np.ones((5, 5), np.uint8))
        ip = lambda v: tuple(np.round(np.asarray(v) * 16).astype(int))
        if rnd.random() < P_PATIO:
            for _ in range(8):
                w = rnd.choice(self.d.walls)
                ln = rnd.uniform(0.3, 0.9) * (w.b - w.a)
                if ln < 30 * K:
                    continue
                a = rnd.uniform(w.a, w.b - ln)
                dep, sg, h = rnd.uniform(0.04, 0.16) * S, rnd.choice((-1, 1)), w.t / 2
                pts = [w.at(a, sg * h), w.at(a, sg * (h + dep)), w.at(a + ln, sg * (h + dep)), w.at(a + ln, sg * h)]
                inner = np.array([w.at(a, sg * (h + 3)), pts[1], pts[2], w.at(a + ln, sg * (h + 3))])
                if _hits(forbid, inner):
                    continue
                tone = rnd.randint(150, 238) if rnd.random() < 0.6 else ink
                cv2.polylines(self.img, [np.round(np.array(pts) * 16).astype(np.int32)], False, tone, 1, cv2.LINE_AA, 4)
                if rnd.random() < 0.5:  # the loose parallel line inside, along one of the three sides
                    k = rnd.randint(0, 2)
                    p, q = pts[k], pts[k + 1]
                    L = np.linalg.norm(q - p)
                    u = (q - p) / L
                    nv = np.array([-u[1], u[0]])
                    c = np.mean(pts, axis=0)
                    if np.dot(c - p, nv) < 0:
                        nv = -nv
                    g = rnd.uniform(4, 11) * K
                    t0 = rnd.uniform(0.0, 0.5) * L
                    t1 = t0 + rnd.uniform(0.25, 0.6) * L
                    if t1 < L - 3 * K and g < 0.5 * dep:
                        cv2.line(self.img, ip(p + u * t0 + nv * g), ip(p + u * t1 + nv * g),
                                 tone if rnd.random() < 0.5 else ink, 1, cv2.LINE_AA, 4)
                _mark(self.busy, np.array(pts), 2)
                break
        if rnd.random() < P_TITLE:
            font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_COMPLEX])
            sc = rnd.uniform(0.45, 0.8) * K
            txt = rnd.choice(sp.TITLES)
            (tw, th), _ = sp.text_size(txt, font, sc, 1)
            for _ in range(8):
                x, y = rnd.uniform(4, max(5, S - tw - 8)), rnd.uniform(th + 4, S - 12 * K)
                u, ext = y + rnd.uniform(3, 6) * K, rnd.uniform(0, 30) * K
                box = np.array([[x - ext, y - th], [x + tw + ext, y - th], [x + tw + ext, u + 7 * K], [x - ext, u + 7 * K]])
                if _hits(forbid, box):
                    continue
                sp.put_text(self.img, txt, (int(x), int(y)), font, sc, ink, 1 + (rnd.random() < 0.3), cv2.LINE_AA)
                for k in range(1 if rnd.random() < 0.7 else 2):
                    yy = int(round(u + k * 3 * K))
                    cv2.line(self.img, (int(x - ext), yy), (int(x + tw + ext), yy), ink, 1 + (rnd.random() < 0.3),
                             cv2.LINE_AA)
                _mark(self.busy, box, 2)
                break
        if rnd.random() < P_SCALE:
            L = rnd.uniform(0.15, 0.35) * S
            for _ in range(8):
                x, y = rnd.uniform(8, S - L - 8), rnd.uniform(20, S - 20)
                box = np.array([[x, y - 8 * K], [x + L, y - 8 * K], [x + L, y + 14 * K], [x, y + 14 * K]])
                if _hits(forbid, box):
                    continue
                cv2.line(self.img, (int(x), int(y)), (int(x + L), int(y)), ink, 1, cv2.LINE_AA)
                n = rnd.randint(2, 5)
                for k in range(n + 1):
                    xx = int(x + L * k / n)
                    cv2.line(self.img, (xx, int(y - 4 * K)), (xx, int(y)), ink, 1, cv2.LINE_AA)
                    sp.put_text(self.img, str(k * rnd.choice([1, 2, 5])), (xx - 3, int(y + 12 * K)),
                                cv2.FONT_HERSHEY_PLAIN, 0.7 * K, ink, 1, cv2.LINE_AA)
                _mark(self.busy, box, 2)
                break

    # ---- look-alikes
    def door_swing(self, w, s0, L, side, double, hinge_end=None):
        """a leaf and its sweep standing on a face of the whole wall -> (the sweep's box, draw())"""
        h = w.t / 2
        a, b = (s0, s0 + L)
        far = side * (h + (L if not double else L / 2))
        box = [w.at(a, side * h), w.at(b, side * h), w.at(b, far), w.at(a, far)]

        def draw():
            ip = lambda p: tuple(np.round(np.asarray(p) * 16).astype(int))
            leaves = [(a, L, 1)] if not double else [(a, L / 2, 1), (b, L / 2, -1)]
            if not double and hinge_end == "b":
                leaves = [(b, L, -1)]
            for j, r, dn in leaves:
                cv2.line(self.img, ip(w.at(j, side * h)), ip(w.at(j, side * (h + r))), self.d.ink, self.d.hair + 1,
                         cv2.LINE_AA, 4)
                pts = [w.at(j + dn * r * math.sin(t), side * (h + r * math.cos(t))) for t in np.linspace(0, math.pi / 2, 24)]
                cv2.polylines(self.img, [np.round(np.array(pts) * 16).astype(np.int32)], False, self.d.ink, self.d.hair,
                              cv2.LINE_AA, 4)
        return np.array(box), draw

    def glued_doors(self):
        """R51: a swing door on the face of a whole wall, no gap; free paper only"""
        rnd, K = self.rnd, self.d.K
        lab = cv2.dilate(self.labels | self.walls, np.ones((5, 5), np.uint8))
        for _ in range(rnd.randint(*GLUED_DOORS_N)):
            double = rnd.random() < GLUED_SWING_DOUBLE
            kind = "door2" if double else "door"
            for _ in range(10):
                w = rnd.choice(self.d.walls)
                L = rnd.uniform(*self.d.GAP[kind]) * K
                if w.b - w.a < L + 2 * w.t:
                    continue
                s0 = rnd.uniform(w.a + w.t, w.b - w.t - L)
                box, draw = self.door_swing(w, s0, L, rnd.choice((-1, 1)), double, rnd.choice("ab"))
                inner = box.copy()
                side_shift = (inner[2] - inner[1]) / max(np.linalg.norm(inner[2] - inner[1]), 1e-6) * 3
                inner[0] += side_shift
                inner[1] += side_shift
                if all(j < s0 - w.t or j > s0 + L + w.t for j in w.joints) and not _hits(lab, inner) and \
                        not _hits(self.busy, box):
                    draw()
                    _mark(self.busy, box, 1)
                    break

    def corner_doors(self):
        """R24: a swing in a corner -- the hinge at the end of a wall in its corner with the next, the sweep off its
        own wall and crossing no other; no label under it"""
        rnd, K = self.rnd, self.d.K
        lab = cv2.dilate(self.labels, np.ones((5, 5), np.uint8))
        for _ in range(rnd.randint(*NOGAP_N)):
            double = rnd.random() < 0.35
            kind = "door2" if double else "door"
            for _ in range(20):
                w = rnd.choice(self.d.walls)
                L = rnd.uniform(*self.d.GAP[kind]) * K
                j = rnd.choice(sorted(set(w.joints + [w.a, w.b])))
                end = rnd.choice(("a", "b"))
                s0 = j + w.t if end == "a" else j - w.t - L
                if s0 < w.a or s0 + L > w.b:
                    continue
                box, draw = self.door_swing(w, s0, L, rnd.choice((-1, 1)), double, end)
                inner = box.copy()
                sh = (inner[2] - inner[1]) / max(np.linalg.norm(inner[2] - inner[1]), 1e-6) * 3
                inner[0] += sh
                inner[1] += sh
                if not _hits(self.walls_g, inner) and not _hits(lab, box) and not _hits(self.busy, box):
                    draw()
                    _mark(self.busy, box, 1)
                    break

    # ---- text
    def text_face(self):
        """the plan's text face, as tools/synth/sheet.py render() throws it (R21: an Eastern script in a share)"""
        rnd = self.rnd
        fonts = sp.font_files()
        sp.TEXT_FONT = rnd.choice(fonts) if fonts and rnd.random() < sp.P_TTF else None
        sp.TEXT_EAST, sp.TEXT_CYR = None, False
        if sp.P_EAST and rnd.random() < sp.P_EAST:
            script = rnd.choice(sorted(sp.EAST_SCRIPTS))
            faces = sp.east_fonts(script)
            if faces:
                sp.TEXT_EAST, sp.TEXT_FONT, sp.TEXT_EAST_SALT = script, rnd.choice(faces), rnd.getrandbits(32)
        if sp.TEXT_EAST is None:
            sp.TEXT_CYR = bool(sp.P_CYR) and rnd.random() < sp.P_CYR and \
                any(sp.FONT_CYR.search(os.path.basename(f)) for f in fonts)
        if sp.TEXT_CYR:
            sp.TEXT_FONT = rnd.choice([f for f in fonts if sp.FONT_CYR.search(os.path.basename(f))])
        sp.TEXT_SLANT = rnd.uniform(0.18, 0.35) if sp.P_SLANT and rnd.random() < sp.P_SLANT else 0.0
        sp._TEXT = None

    def names(self):
        """the room names and areas of decorate(): on free paper, never on a wall (R13; across a piece allowed)"""
        rnd, K = self.rnd, self.d.K
        font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_PLAIN,
                           cv2.FONT_HERSHEY_COMPLEX_SMALL])
        g = rnd.randint(0, 120)
        for _ in range(rnd.randint(2, 6)):
            sc = rnd.uniform(0.3, 0.55) * K
            txt = rnd.choice(sp.ROOM_NAMES)
            (tw, th), _ = sp.text_size(txt, font, sc, 1)
            if P_CLUTTER and rnd.random() < CLUTTER_AT_WALL and self.at_face(txt, font, rnd):
                continue
            area = rnd.random() < 0.6
            for _ in range(8):
                x, y = rnd.uniform(0, 1024 - tw), rnd.uniform(th, 1024 - 2 * th)
                box = np.array([[x - 2, y - th - 2], [x + tw + 2, y - th - 2], [x + tw + 2, y + (2.2 * th if area else 0) + 2],
                                [x - 2, y + (2.2 * th if area else 0) + 2]])
                if not _hits(self.walls_g, box) and not _hits(self.zone, box):
                    sp.put_text(self.img, txt, (int(x), int(y)), font, sc, g, 1, cv2.LINE_AA)
                    if area:
                        sp.put_text(self.img, f"{rnd.uniform(2, 30):.1f}" + rnd.choice([" m2", "", " sq.m"]),
                                    (int(x), int(y + th + 6 * K)), font, sc * 0.8, g, 1, cv2.LINE_AA)
                    _mark(self.busy, box)
                    break

    def at_face(self, txt, font, rnd):
        """spec_simulator_plan, clutter: a room name pressed to one face of a wall that runs along the text (within 10
        degrees of level or upright), bigger, close enough that the wall cuts the letters; the wall's pieces stay
        whole over it -> drawn or not"""
        K = self.d.K
        sc = rnd.uniform(0.4, 0.8) * K
        (tw, th), _ = sp.text_size(txt, font, sc, 1)
        for _ in range(6):
            w = rnd.choice(self.d.walls)
            c, sn = abs(math.cos(w.ang)), abs(math.sin(w.ang))
            if max(c, sn) < math.cos(math.radians(10)):
                continue
            s = rnd.uniform(w.a, w.b)
            f = w.t / 2 * rnd.uniform(0.3, 1.0) + rnd.uniform(0, 2)  # from the axis to the text's edge
            sg = rnd.choice((-1, 1))
            p = w.at(s)
            if c >= sn:  # a level wall: the text above or below it
                x = p[0] - tw / 2
                y = p[1] - f if sg < 0 else p[1] + f + th
            else:
                y = p[1] + th / 2
                x = p[0] - f - tw if sg < 0 else p[0] + f
            box = np.array([[x - 2, y - th - 2], [x + tw + 2, y - th - 2], [x + tw + 2, y + 3], [x - 2, y + 3]])
            if _hits(self.zone, box) or _hits(self.busy, box) or box.min() < 2 or box.max() > self.img.shape[0] - 3:
                continue
            lay = np.full_like(self.img, 255)
            sp.put_text(lay, txt, (int(x), int(y)), font, sc, rnd.randint(0, 120), 1, cv2.LINE_AA)
            lay[self.pieces() > 0] = 255  # the wall drawn later cuts it
            np.minimum(self.img, lay, out=self.img)
            _mark(self.busy, box)
            return True
        return False

    def dimensions(self):
        """R35: dimension chains along walls, on free paper, a tick at each end and joint, the length written"""
        rnd, K = self.rnd, self.d.K
        g = rnd.randint(0, 120)
        for _ in range(rnd.randint(1, 3)):
            w = rnd.choice(self.d.walls)
            if w.b - w.a < 150 * K:
                continue
            side, off = rnd.choice((-1, 1)), rnd.uniform(14, 28) * K + w.t / 2
            p, q = w.at(w.a, side * off), w.at(w.b, side * off)
            band = np.array([w.at(w.a, side * (off - 3)), w.at(w.b, side * (off - 3)), w.at(w.b, side * (off + 3)),
                             w.at(w.a, side * (off + 3))])
            if _hits(self.walls_g, band) or _hits(self.zone, band):
                continue
            ip = lambda v: tuple(np.round(v * 16).astype(int))
            cv2.line(self.img, ip(p), ip(q), g, 1, cv2.LINE_AA, 4)
            k = 4 * K
            for s in sorted(set([w.a, w.b] + [j for j in w.joints if w.a < j < w.b])):
                c = w.at(s, side * off)
                d = (w.u + w.n) / math.sqrt(2) * k
                cv2.line(self.img, ip(c - d), ip(c + d), g, 1, cv2.LINE_AA, 4)
            mid = w.at((w.a + w.b) / 2, side * (off + 6 * K))
            sp.put_text(self.img, f"{rnd.uniform(3, 15):.2f}", (int(mid[0] - 12 * K), int(mid[1])),
                        cv2.FONT_HERSHEY_PLAIN, 0.8 * K, g, 1, cv2.LINE_AA)
            _mark(self.busy, band, 2)

    def wall_letters(self):
        """R74: pale words laid over the drawing across walls, unlabelled; the walls stay walls"""
        rnd = self.rnd
        if rnd.random() >= P_WALL_LETTERS:
            return
        S = self.img.shape[0]
        for _ in range(rnd.randint(*WALL_LETTERS_N)):
            w = rnd.choice(self.d.walls)
            c = w.at(rnd.uniform(w.a, w.b))
            txt = "".join(chr(rnd.randint(65, 90)) for _ in range(rnd.randint(5, 10)))
            hpx = max(12.0, rnd.uniform(*WALL_LETTERS_H) * w.t)
            font = cv2.FONT_HERSHEY_SIMPLEX
            sc = hpx / 22.0
            thick = rnd.randint(1, 3)
            (tw, th), _ = cv2.getTextSize(txt, font, sc, thick)
            lay = np.zeros((S, S), np.uint8)
            cv2.putText(lay, txt, (int(c[0] - tw / 2), int(c[1] + th / 2)), font, sc, 255, thick + 2 if
                        rnd.random() < WALL_LETTERS_HOLLOW else thick, cv2.LINE_AA)
            if rnd.random() < WALL_LETTERS_HOLLOW:
                lay = cv2.subtract(lay, cv2.erode(lay, np.ones((3, 3), np.uint8)))
            ang = math.degrees(w.ang) + rnd.choice((0, 90, rnd.uniform(-45, 45)))
            M = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), -ang, 1.0)
            lay = cv2.warpAffine(lay, M, (S, S)).astype(np.float32) / 255
            tone, k = rnd.randint(235, 255), rnd.uniform(*WALL_LETTERS_K)
            img = self.img.astype(np.float32)
            self.img[...] = np.clip(img + (tone - img) * k * lay, 0, 255).astype(np.uint8)


def dress(d, img, rnd):
    """everything unlabelled round the walls of the drawing d, onto its image img (the walls and the instances drawn)"""
    x = Dress(d, img, rnd)
    x.text_face()
    x.glued_doors()
    x.corner_doors()
    x.strips()
    x.furniture()
    x.names()
    x.dimensions()
    x.patio()
    x.wall_plants()
    x.wall_letters()
