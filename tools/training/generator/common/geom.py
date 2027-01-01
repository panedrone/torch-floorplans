"""
=== panedrone: part of the synthetic plan generator (tools/training/generator/common/synth_plans.py) -- the canvas and its geometry: the drawing size, the scale of the absolute sizes, the hair width; segments, rectangles along a wall, points.

Not a module of its own: tools/training/generator/common/synth_plans.py runs every part of tools/training/generator/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

# ... the recipe: every share below mirrors docs/adr/0006 ("The recipe of the set"); nothing is set from the command
# line. "0 == off" in the notes below is the history of a share, not a switch .....................................
SIZE = 1024  # canvas side (R94: k times it while a big sheet is drawn, back to NET_SIDE before every plan)


NET_SIDE = 1024  # the network's input: the long side a sheet is shrunk to by the loader (R28)


LW = 1.0  # R94: the line-width factor of the current plan, k on a big sheet


def lw_(n):
    """R94: a line width written in pixels at the plan's line-width factor (a fill, -1, and 0 as they are)"""
    return n if n <= 0 else max(1, int(round(n * LW)))


PX = 1.0  # per-plan pixel scale of the absolute sizes (line widths stay 1 px): random in


_GRAND = False  # the current plan is large-scale (docs/adr/0006 R26)


_HAIR = 1  # R63, R81: the width of a window's hair line, ceil(0.9 / f) when the sheet shrinks
_GAP_HAIR = 1  # R63: the width of every other thin line of the gap kind, round(1 / f) when the sheet shrinks


CW, CH = SIZE, SIZE  # the frame of the current plan (docs/adr/0006 R27): the image is cut to it


_DK = 1.0  # scale of the opening lengths of the current plan: 1 == as ever, 0.45..0.7 on a dense plan


CATS = ["wall", "window", "door", "door2", "opening", "door-s", "door-f", "fireplace", "gap-line", "open-line"]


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


GAP_GRIP = 0.0  # R102 struck (the author, 2026-12-21: "take the crutch of grabbing the wall out"): a gap's label is
# the gap alone, ~~every class~~ every class but the swing and folding doors; ~~3.0 px at the network's input of the wall
# at each end ("three pixels")~~ (2026-12-16)
DOOR_GRIP = 3.0  # R102 back for the swing and folding doors (the author, 2026-12-21): px at the network's input of the
# wall at each end -- the real labels take the jambs (real test: v160 doors 0.94 of their length, poly AP50 0.82 -> 0.59)


def grip(px=None):
    """R102: GAP_GRIP (or px) in the drawing's px (more on a big sheet, which the loader shrinks)"""
    return (GAP_GRIP if px is None else px) / max(_TSCALE, 1e-6)


def grow_run(a, b, th, lo, hi):
    """spec_simulator_plan R102: the run [a, b] grown by th at each end, never past lo and hi"""
    return max(lo, a - th), min(hi, b + th)


def gap_run(wl, a, b, px=None):
    """spec_simulator_plan R102: the run along the wall of the label of the gap [a, b] -- the gap grown by grip() at
    each end, never past the wall's labelled ends, never past the middle of the pier to the next gap (a fireplace's box
    in the wall's place included) -> (a', b')"""
    lo, hi = -wl.e0, wl.len + wl.e1
    for c in list(wl.cuts) + [g for g in (fire_gap(wl, f) for f in wl.fires) if g]:
        if (c[0], c[1]) == (a, b):
            continue
        if c[1] <= a + 1e-6:
            lo = max(lo, (c[1] + a) / 2)
        elif c[0] >= b - 1e-6:
            hi = min(hi, (b + c[0]) / 2)
    return grow_run(a, b, grip(px), lo, hi)


def at(p0, p1, s, q=0.0):
    u = unit((p1[0] - p0[0], p1[1] - p0[1]))
    return p0[0] + u[0] * s - u[1] * q, p0[1] + u[1] * s + u[0] * q


def is_tilted(p0, p1):
    return abs(p1[0] - p0[0]) > 1 and abs(p1[1] - p0[1]) > 1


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


def _shifted(w, d):
    w.p0, w.p1 = (w.p0[0] + d[0], w.p0[1] + d[1]), (w.p1[0] + d[0], w.p1[1] + d[1])


def _rect_box(w):
    """the axis-aligned bounding box (x0, y0, x1, y1) of wall w with its end extensions"""
    P = np.float32(seg_rect(w.p0, w.p1, w.t, w.e0, w.e1))
    return float(P[:, 0].min()), float(P[:, 1].min()), float(P[:, 0].max()), float(P[:, 1].max())


def _boxes_meet(a, b, tol=1.0):
    return a[0] < b[2] - tol and b[0] < a[2] - tol and a[1] < b[3] - tol and b[1] < a[3] - tol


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


# ... drawing ............................................................................................

def hair_line(img, p, q, ink, w, ss=4):
    """R63 (2026-12-09): a line w px of ink from p to q -- a band w wide filled at ss times the resolution and averaged
    down (OpenCV's thickness w inks about 2w - 0.5 px)"""
    p, q = np.float64(p), np.float64(q)
    d = q - p
    L = max(float(np.hypot(*d)), 1e-9)
    n = np.array([-d[1], d[0]]) / L * w / 2
    pts = np.array([p + n, q + n, q - n, p - n])
    x0, y0 = np.maximum(np.floor(pts.min(0)).astype(int) - 1, 0)
    x1, y1 = np.minimum(np.ceil(pts.max(0)).astype(int) + 2, [img.shape[1], img.shape[0]])
    if x1 <= x0 or y1 <= y0:
        return
    m = np.zeros(((y1 - y0) * ss, (x1 - x0) * ss), np.uint8)
    cv2.fillPoly(m, [np.round((pts - (x0, y0) + 0.5) * ss * 16).astype(np.int32)], 255, cv2.LINE_8, shift=4)
    c = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    sub = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = np.round(sub * (1 - c) + np.minimum(sub, ink) * c).astype(np.uint8)


def hair_poly(img, pts, ink, w):
    """R63: a closed outline of hair lines"""
    pts = [tuple(map(float, p)) for p in pts]
    for p, q in zip(pts, pts[1:] + pts[:1]):
        hair_line(img, p, q, ink, w)


def ipoly(pts):
    return np.round(np.array(pts, np.float64)).astype(np.int32)


def _frame(wl):
    """-> (centre, unit axis, length with the extensions, thickness) of a wall"""
    u = np.float64(unit((wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1])))
    p0 = np.float64(wl.p0) - u * wl.e0
    L = wl.len + wl.e0 + wl.e1
    return p0 + u * L / 2, u, L, wl.t


def _inside(wl, pt):
    """pt inside the rectangle of wall wl (its extensions included)"""
    c, u, L, t = _frame(wl)
    d = np.float64(pt) - c
    return abs(d @ u) <= L / 2 and abs(d @ np.float64([-u[1], u[0]])) <= t / 2
