"""
=== panedrone: part of the synthetic plan generator (tools/training/generator/common/synth_plans.py) -- the bay in the outline of the house
(docs/adr/0117, the author, 2026-12-31), its shapes from a collection of real ones. In P_BAY of the plans one bay at a
random place of a random side: an arc of five windows through posts, or a trapezoid of windows -- with posts at its
corners, or all of glass, its panes meeting at the corners. Every face of it is an outer wall with one window, by the
plan's one look, labelled by itself; the posts are wall; no door in a bay. The house makes room for it on the sheet.
"""
P_BAY = 0.5  # plans with a bay (the author); 0: none, as in v236 alone (docs/adr/0129)
P_BAY_ARC = 0.5  # an arc, else a trapezoid ...
P_BAY_GLASS = 0.5  # ... all of glass, else with posts (two and two in the collection)
BAY_MOUTH = {"arc": (0.14, 0.20), "posts": (0.14, 0.18), "glass": (0.17, 0.23)}  # its width at the house, share of the
# sheet's long side, as read off the real ones ...
BAY_MOUTH_MAX = 0.25  # ... wider, up to this, where the plan's thick walls leave no window in it
BAY_DEPTH = {"arc": (0.30, 0.50), "posts": (0.25, 0.30), "glass": (0.30, 0.36)}  # its depth, share of the mouth
BAY_FACES = 5  # an arc's windows (both real ones)
BAY_ANGLE = (45, 60)  # the slanted faces of a trapezoid with posts, degrees; those of the glass one 45
BAY_STRAIGHT = (0.45, 0.6)  # the glass one's straight sides, share of the depth
BAY_POST = (0.3, 0.6)  # a post at a corner takes this many thicknesses of each of its two faces ...
BAY_POST_MIN = 4.0  # ... and this many px at least (a piece of 3 px has no label)
BAY_SIDE_MAX = 0.7  # the mouth takes this share of its side of the house at most
P_BAY_DASH = 0.3  # bays with a dashed line across the mouth, no label

_BAY = []  # the plan's bay as thrown, set by _one_plan_try(); empty: none (the stand, a scene drawn alone)


def throw_bay(coin, r):
    """the plan's bay: whether it has one by the coin of the plan (the same at every try), its look by the try's dice"""
    _BAY.clear()
    if not (P_BAY and coin.random() < P_BAY):
        return
    kind = "arc" if coin.random() < P_BAY_ARC else "glass" if coin.random() < P_BAY_GLASS else "posts"
    sides = ["top", "right", "bottom", "left"]
    r.shuffle(sides)
    _BAY.append({"kind": kind, "mouth": r.uniform(*BAY_MOUTH[kind]), "depth": r.uniform(*BAY_DEPTH[kind]),
                 "angle": 45 if kind == "glass" else r.choice(BAY_ANGLE), "straight": r.uniform(*BAY_STRAIGHT),
                 "post": r.uniform(*BAY_POST), "sides": sides, "place": r.random(), "dash": r.random() < P_BAY_DASH})


def bay_points(b, m):
    """the corners of bay b with a mouth m px wide -> [(along the side from the mouth's start, out of the house)]"""
    d = b["depth"] * m
    if b["kind"] == "arc":
        R = (m * m / 4 + d * d) / (2 * d)
        th = math.atan2(m / 2, R - d)
        return [(m / 2 + R * math.sin(v), R * math.cos(v) - (R - d))
                for v in (th * (2 * i / BAY_FACES - 1) for i in range(BAY_FACES + 1))]
    s = b["straight"] * d if b["kind"] == "glass" else 0.0
    k = (d - s) / math.tan(math.radians(b["angle"]))
    top = [(k, d), (m - k, d)]
    return [(0.0, 0.0), (0.0, s)] + top + [(m, s), (m, 0.0)] if s else [(0.0, 0.0)] + top + [(m, 0.0)]


def bay_post(b, t):
    return max(BAY_POST_MIN, b["post"] * t)


def bay_mouth(b, t, scale):
    """the mouth of bay b in walls t px thick, px: as thrown, or wider until every face holds a window -> px or None"""
    least = max(WIN_MIN_T * t, GAP_MIN["window"][1] / max(scale, 1e-6)) + 1.0
    side = max(CW, CH) * _DK
    share = b["mouth"]
    while share <= BAY_MOUTH_MAX + 1e-9:
        p = bay_points(b, share * side)
        L = [math.hypot(q[0] - o[0], q[1] - o[1]) for o, q in zip(p, p[1:])]
        if b["kind"] == "glass":
            L[0], L[-1] = L[0] - t / 2, L[-1] - t / 2  # its sides stand on the outer face of the house
        else:
            L = [v - 2 * bay_post(b, t) for v in L]
        if min(L) >= least:
            return share * side
        share += 0.005
    return None


def bay_room(box, t):
    """the house moved off the sheet's edge where the bay stands -> (the box, the bay's (side, corners, mouth)) or
    (the box, None): no side of the house takes it"""
    if not _BAY:
        return box, None
    b = _BAY[0]
    m = bay_mouth(b, t, min(NET_SIDE, _NET_LONG or NET_SIDE) / (_LT or NET_SIDE))
    if m is None:
        return box, None
    out = b["depth"] * m + 1.5 * t + 4
    for side in b["sides"]:
        x0, y0, x1, y1 = box
        if side == "top":
            y0 = max(y0, out)
        elif side == "bottom":
            y1 = min(y1, CH - 1 - out)
        elif side == "left":
            x0 = max(x0, out)
        else:
            x1 = min(x1, CW - 1 - out)
        L, D = (x1 - x0, y1 - y0) if side in ("top", "bottom") else (y1 - y0, x1 - x0)
        if m <= BAY_SIDE_MAX * L and L - m >= 6 * t and D >= max(0.25 * max(CW, CH), 8 * t):
            return (x0, y0, x1, y1), (side, bay_points(b, m), m)
    return box, None


def bay_walls(faces, t, ends):
    """the walls of a bay's faces [(p, q)], in their order round the house (ends: how far the first and the last run
    into the house's own walls), each its one window's place in wl.bay:
    {"cut": (from, to) along it, "miter": the tangents its panes are cut by at its two ends, 0 a square end}"""
    b, out = _BAY[0], []
    tans = [0.0] + [2 * miter_ext(p, q, q2, t) / t for (p, q), (_, q2) in zip(faces, faces[1:])] + [0.0]
    for i, (p, q) in enumerate(faces):
        if b["kind"] == "glass":  # no wall in it: the panes reach their outer corners, each cut by the miters
            e0 = tans[i] * t / 2 if i else -t / 2 - 1.0  # ... the first and the last stand on the house's outer face
            e1 = tans[i + 1] * t / 2 if i + 1 < len(faces) else -t / 2 - 1.0
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            wl = Wall(at(p, q, -e0), at(p, q, L + e1), t, outer=True)
            wl.bay = {"cut": (0.0, wl.len), "miter": (tans[i], tans[i + 1])}
        else:
            wl = Wall(p, q, t, tans[i] * t / 2 if i else ends[0],
                      tans[i + 1] * t / 2 if i + 1 < len(faces) else ends[1], outer=True)
            h = bay_post(b, t)
            wl.bay = {"cut": (h, wl.len - h), "miter": (0.0, 0.0)}
        out.append(wl)
    return out


def bay_windows(walls):
    """step 4's first: a window in every face of the bay, or in none -- its walls take no other gap"""
    faces = [wl for wl in walls if wl.bay]
    lit = bool(faces) and all(win_fit(wl) for wl in faces)
    for wl in faces:
        wl.small, wl.nmax = True, int(lit)
        if lit:
            wl.cuts = [(*wl.bay["cut"], "window", 0, 0)]


def bay_ok(walls):
    """the plan has the bay its coin gave it, a window in every face"""
    faces = [wl for wl in walls if wl.bay]
    return not _BAY or bool(faces) and all(any(c[2] == "window" for c in wl.cuts) for wl in faces)


def bay_look(walls, dice):
    """the plan's look where its bay holds no window of it: a look of the table that every face of the bay holds, the
    other outer walls too if there is one -> a look or None (the plan's own does, or none is found)"""
    faces = [wl for wl in walls if wl.bay]
    if not faces or all(table_holds(wl, _WINLOOK) for wl in faces):
        return None
    outer = [wl for wl in walls if wl.outer and not wl.pillar]
    want = table_look(outer, len(outer), dice) or table_look(faces, len(faces), dice)
    return dict(window_look(dice, want), sunk=False) if want else None


def miter_quad(wl, lo, hi):
    """a pane of the glass bay between lo and hi across it, cut by its miters: 4 corners in seg_rect()'s order"""
    (m0, m1), h = wl.bay["miter"], wl.t / 2
    s0, s1 = (lambda n: m0 * (h + n)), (lambda n: wl.len - m1 * (h + n))
    return [at(wl.p0, wl.p1, s0(lo), lo), at(wl.p0, wl.p1, s1(lo), lo),
            at(wl.p0, wl.p1, s1(hi), hi), at(wl.p0, wl.p1, s0(hi), hi)]


def miter_cut(img, before, wl, ink):
    """a pane drawn square, cut by its miters: past them the picture as it was; the line of the corner over the cut"""
    m0, m1 = wl.bay["miter"]
    if not (m0 or m1):
        return
    y, x = np.nonzero(img != before)
    if not len(x):
        return
    ux, uy = unit((wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1]))
    dx, dy = x - wl.p0[0], y - wl.p0[1]
    s, n = dx * ux + dy * uy, -dx * uy + dy * ux
    off = np.zeros(len(x), bool)
    if m0:
        off |= s < m0 * (wl.t / 2 + n)
    if m1:
        off |= s > wl.len - m1 * (wl.t / 2 + n)
    img[y[off], x[off]] = before[y[off], x[off]]
    if m0:  # the face before is drawn already: the walls of the outline come in their order
        _, _, lo, hi = _label_span(wl, *wl.bay["cut"], False)  # as wide as the window drawn, not as its wall
        q = miter_quad(wl, lo, hi)
        hair_line(img, q[0], q[3], ink, _HAIR)


def mouth_dash(img, walls, ink):
    """the dashed line across the bay's mouth, on the house wall's axis, by the openings' dashes; it has no label.
    Not drawn where a door swings through it"""
    faces = [wl for wl in walls if wl.bay]
    if not (faces and _BAY and _BAY[0]["dash"]):
        return
    p, q = faces[0].p0, faces[-1].p1
    if _BAY[0]["kind"] == "glass":  # its sides start on the outer face
        a, b = faces[0], faces[-1]
        p, q = at(a.p0, a.p1, -a.t / 2 - 1), at(b.p0, b.p1, b.len + b.t / 2 + 1)
    L, t = math.hypot(q[0] - p[0], q[1] - p[1]), faces[0].t
    p, q = at(p, q, 1.2 * t), at(p, q, L - 1.2 * t)
    pts = [tuple(map(float, v)) for v in np.linspace(p, q, max(2, int(L)))]
    for kind, pp, _ in annotate(walls, objects=True):  # not through a door's swing, nor any other label
        poly = np.float32(pp).reshape(-1, 1, 2)
        if kind != "wall" and max(cv2.pointPolygonTest(poly, v, True) for v in pts) > -1.0:
            return
    stray_line(img, p, q, ink, random.Random(f"{_STRIPES}:mouth"))
    _STRAY_LINES.append(("mouth", tuple(map(float, p)), tuple(map(float, q)), "dash"))
