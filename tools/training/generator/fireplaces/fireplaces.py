# === panedrone: part of tools/training/generator/common/synth_plans.py (run in its namespace) -- the fireplaces: a breast of masonry at a wall
# with its firebox splayed towards the room and the hearth in front, labelled `fireplace`
# (docs/specs/simulator/spec_simulator_fireplaces.md).

P_FIRE = 0.0  # the plans with fireplaces (0.5 until 2026-12-17; off, the author, docs/adr/0049: neither placed, drawn
# nor labelled for now; the dice still thrown, the plan's stream kept) ...
FIRE_N = (1, 2)  # ... this many tried a plan ...
FIRE_SUB = (0.4, 0.3, 0.3)  # ... the block against the face, the block astride the wall, the outlined box in its place
FIRE_LEN = (0.045, 0.08)  # the breast this share of the plan's side along its wall (the openings' S)
FIRE_DEPTH = (0.35, 0.7)  # the block this share of its length deep off the face ...
FIRE_OUT = (0.3, 0.8)  # ... astride: out of the far face this share of its depth (the chimney)
FIRE_MOUTH = (0.45, 0.65)  # the firebox's mouth this share of the breast ...
FIRE_BACK = (0.45, 0.75)  # ... its back this share of the block's depth in ...
FIRE_SPLAY = (20.0, 45.0)  # ... its sides splayed this many degrees
FIRE_BOX = (0.35, 0.6)  # the outlined box out of the far face this share of its length deep ...
FIRE_BOX_INSET = (0.15, 0.3)  # ... its back this share of its length shorter at each end ...
FIRE_BOX_LW = (0.35, 0.6)  # ... its outline this share of the wall's thickness wide
FIRE_HEARTH = (0.3, 0.4, 0.3)  # the hearth: none, an outlined rectangle, a band of tiles
FIRE_HEARTH_DEPTH = (0.2, 0.4)  # the hearth this share of the breast's length deep ...
FIRE_HEARTH_WIDE = (0.0, 0.15)  # ... past the breast at each end this share of its length
FIRE_GREY = 0.5  # the blocks filled grey of their own (else the walls' ink), 100-170
FIRE_FLAME = 0.5  # a flame symbol in the box or the firebox ...
FIRE_FP = 0.3  # ... else the letters "F.P." by the firebox in this share
FIRE_PX = ("D", "out", "box", "inset", "lw", "hd", "he")  # the sizes of fire_look() in px: a big sheet multiplies them (R94)


def fire_look(wl, L, sub, rnd):
    """the dice of one fireplace of length L on the wall wl (subtype sub: 0 against the face, 1 astride, 2 the box)"""
    hearth = rnd.choices(("none", "outline", "tiles"), FIRE_HEARTH)[0]
    D = rnd.uniform(*FIRE_DEPTH) * L
    flame = rnd.random() < FIRE_FLAME
    return {"sub": sub, "D": D, "out": rnd.uniform(*FIRE_OUT) * D, "mouth": rnd.uniform(*FIRE_MOUTH),
            "back": rnd.uniform(*FIRE_BACK), "splay": rnd.uniform(*FIRE_SPLAY),
            "box": rnd.uniform(*FIRE_BOX) * L, "inset": rnd.uniform(*FIRE_BOX_INSET) * L,
            "lw": max(2.0, rnd.uniform(*FIRE_BOX_LW) * wl.t), "hearth": hearth,
            "hd": rnd.uniform(*FIRE_HEARTH_DEPTH) * L, "he": rnd.uniform(*FIRE_HEARTH_WIDE) * L,
            "rows": rnd.choice((1, 2)), "tone": rnd.randint(100, 170) if rnd.random() < FIRE_GREY else None,
            "flame": flame, "fp": not flame and rnd.random() < FIRE_FP}


def _fire_extent(wl, f):
    """-> (along a, along b, normal n_far, normal n_room) of what is drawn: the breast (or the box) and the hearth;
    f = (a, b, side, look), side the sign of the room's face"""
    a, b, side, k = f
    h = wl.t / 2
    if k["sub"] == 0:
        far, room = h, h + k["D"]
    elif k["sub"] == 1:
        far, room = -(h + k["out"]), h + k["D"]
    else:
        far, room = -(h + k["box"] + k["lw"] / 2), h
    e = 0.0
    if k["hearth"] != "none":
        room += k["hd"]
        e = k["he"]
    return a - e, b + e, side * far, side * room


def _bevel(chain, d, out):
    """the chain of points (s, q) moved d off itself away from out (a point inside its bend), each corner cut
    straight across as the drawn lines meet (bevelled, no sharp tip past the ink)"""
    pts = []
    for (s0, q0), (s1, q1) in zip(chain, chain[1:]):
        ln = math.hypot(s1 - s0, q1 - q0)
        ns, nq = -(q1 - q0) / ln, (s1 - s0) / ln
        if ns * ((s0 + s1) / 2 - out[0]) + nq * ((q0 + q1) / 2 - out[1]) < 0:
            ns, nq = -ns, -nq
        pts += [(s0 + d * ns, q0 + d * nq), (s1 + d * ns, q1 + d * nq)]
    return pts


def _fire_outline(wl, f):
    """-> the silhouette of what is drawn, as points (s along the wall, q off its axis towards the room): the breast
    (or the outlined box, its lines' width taken in) and the hearth in front of it, one polygon; f = (a, b, side, look)"""
    a, b, side, k = f
    h = wl.t / 2
    if k["sub"] in (0, 1):
        q0 = h if k["sub"] == 0 else -(h + k["out"])
        r0 = h + k["D"]
        body = [(a, r0), (a, q0), (b, q0), (b, r0)]
    else:
        q = -(h + k["box"])
        chain = [(a, h), (a, -h), (a + k["inset"], q), (b - k["inset"], q), (b, -h), (b, h)]
        body = _bevel(chain, k["lw"] / 2, ((a + b) / 2, (q + h) / 2))
        r0 = h
    pts = list(body)
    if k["hearth"] != "none":
        e, r1 = k["he"], r0 + k["hd"]
        pts += [(b + e, r0), (b + e, r1), (a - e, r1), (a - e, r0)]
    out = []
    for p in pts:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 0.05:
            out.append(p)
    if len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= 0.05:
        out.pop()
    return out


def fire_label(wl, f):
    """the label of a fireplace: its silhouette, the breast (or the box) and the hearth, nothing of the paper round
    them (the author, 2026-12-16: "fireplaces, as windows, labelled by the silhouette")"""
    side = f[2]
    return [at(wl.p0, wl.p1, s, side * q) for s, q in _fire_outline(wl, f)]


def draw_fireplace(img, wl, f, ink):
    """a fireplace as its spec draws it, over the drawn wall (the box: in the gap the wall leaves for it)"""
    a, b, side, k = f
    h, L, m = wl.t / 2, b - a, (a + b) / 2
    P = lambda s, q: at(wl.p0, wl.p1, s, side * q)  # noqa: E731  (q off the axis towards the room)
    hair = max(1.0, float(_GAP_HAIR))
    if k["sub"] in (0, 1):
        q0 = h if k["sub"] == 0 else -(h + k["out"])
        q1 = h + k["D"]
        tone = ink if k["tone"] is None else max(ink, k["tone"])
        block = np.full_like(img, 255)
        cv2.fillPoly(block, [ipoly([P(a, q0), P(b, q0), P(b, q1), P(a, q1)])], tone, cv2.LINE_AA)
        wm = k["mouth"] * L
        db = k["back"] * k["D"]
        wb = max(0.3 * wm, wm - 2 * db * math.tan(math.radians(k["splay"])))
        cv2.fillPoly(block, [ipoly([P(m - wm / 2, q1 + 1), P(m + wm / 2, q1 + 1), P(m + wb / 2, q1 - db),
                                    P(m - wb / 2, q1 - db)])], 255, cv2.LINE_AA)
        np.minimum(img, block, out=img)  # astride: the wall goes on through the block
        mouth_q, inner = q1, (m, q1 - db / 2)
    else:
        lw = k["lw"]
        q = -(h + k["box"])
        pts = [P(a, h), P(a, -h), P(a + k["inset"], q), P(b - k["inset"], q), P(b, -h), P(b, h)]
        for p0, p1 in zip(pts, pts[1:]):
            hair_line(img, p0, p1, ink, lw)
        mouth_q, inner = h, (m, (q + h) / 2)
    if k["hearth"] != "none":
        e, hd = k["he"], k["hd"]
        r0, r1 = mouth_q, mouth_q + hd
        hair_poly(img, [P(a - e, r0), P(b + e, r0), P(b + e, r1), P(a - e, r1)], ink, hair)
        if k["hearth"] == "tiles":
            rows = k["rows"]
            cell = hd / rows
            for j in range(1, rows):
                hair_line(img, P(a - e, r0 + j * cell), P(b + e, r0 + j * cell), ink, hair)
            n = max(2, round((L + 2 * e) / cell))
            for j in range(1, n):
                s = a - e + j * (L + 2 * e) / n
                hair_line(img, P(s, r0), P(s, r1), ink, hair)
    if k["flame"]:  # a round grey mark with a white tongue in it
        c = P(*inner)
        r = max(2.0, 0.12 * L)
        cv2.circle(img, (int(round(c[0])), int(round(c[1]))), int(round(r)), 140, -1, cv2.LINE_AA)
        cv2.ellipse(img, (int(round(c[0])), int(round(c[1] + 0.15 * r))),
                    (max(1, int(round(0.35 * r))), max(1, int(round(0.6 * r)))), 0, 0, 360, 255, -1, cv2.LINE_AA)
    elif k["fp"]:  # the letters by the mouth, in the room
        c = P(m, mouth_q + 0.5 * k["hd"] if k["hearth"] != "none" else mouth_q + 0.25 * L)
        sc = max(0.25, 0.006 * L)
        (tw, th), _ = text_size("F.P.", cv2.FONT_HERSHEY_SIMPLEX, sc, 1)
        put_text(img, "F.P.", (int(round(c[0] - tw / 2)), int(round(c[1] + th / 2))), cv2.FONT_HERSHEY_SIMPLEX,
                 sc, ink, 1)


def fire_gap(wl, f):
    """the box stands in the wall's place: the gap the wall leaves for it, (a, b); None for the blocks"""
    return (f[0], f[1]) if f[3]["sub"] == 2 else None


def _fire_runs(wl):
    """-> the runs (a, b) of the wall where a fireplace may stand: off its ends, its gaps, its junctions and its other
    fireplaces by a thickness and 3 px"""
    m = wl.t + 3
    taken = sorted([(c[0] - m, c[1] + m) for c in wl.cuts + wl.blocked] + [(f[0] - m, f[1] + m) for f in wl.fires])
    runs, s = [], 2 * wl.t + 6
    for c0, c1 in taken:
        if c0 > s:
            runs.append((s, c0))
        s = max(s, c1)
    if wl.len - 2 * wl.t - 6 > s:
        runs.append((s, wl.len - 2 * wl.t - 6))
    return runs


def add_fireplaces(walls, rooms, poly, rnd):
    """FIRE_N fireplaces tried along the walls: the block against the face of a room (an outer wall: its inner face),
    the block astride an outer wall, the box in an inner wall's place; never over a gap, a junction, another wall or a
    door's sweep, the room's side inside the plan"""
    S = SIZE * _DK
    keep = np.zeros((SIZE, SIZE), np.uint8)  # the walls a fireplace keeps off (its own one is its place)
    swept = np.zeros_like(keep)  # the doors' sweeps (either side) and the other fireplaces: kept off by 3 px
    for w in walls:
        cv2.fillPoly(keep, [ipoly(seg_rect(w.p0, w.p1, w.t + 4, w.e0, w.e1))], 1)
        for a, b, kind, *rest in w.cuts:
            if kind in ("door", "door2") and rest:
                cv2.fillPoly(swept, [ipoly(door_geom(w, a, b, kind, rest[0], rest[1])[0])], 1)
                cv2.fillPoly(swept, [ipoly(door_geom(w, a, b, kind, -rest[0], rest[1])[0])], 1)
    swept |= passage_clearance(walls)  # R54: nor in front of a passage
    swept = cv2.dilate(swept, np.ones((7, 7), np.uint8))
    cand = [w for w in walls if not w.pillar and not w.bay and not is_tilted(w.p0, w.p1)]
    for _ in range(rnd.randint(*FIRE_N)):
        sub = rnd.choices((0, 1, 2), FIRE_SUB)[0]
        for _try in range(20):
            ws = [w for w in cand if (w.outer if sub == 1 else not w.outer if sub == 2 else True)]
            if not ws:
                break
            wl = rnd.choice(ws)
            L = rnd.uniform(*FIRE_LEN) * S
            runs = [r for r in _fire_runs(wl) if r[1] - r[0] >= L]
            if not runs:
                continue
            r0, r1 = rnd.choice(runs)
            a = rnd.uniform(r0, r1 - L)
            side = rnd.choice((-1, 1))
            if wl.outer:  # the room's face is the inner one
                side = 1 if inside(poly, at(wl.p0, wl.p1, a + L / 2, wl.t / 2 + 3), 0) else -1
            f = (a, a + L, side, fire_look(wl, L, sub, rnd))
            box = fire_label(wl, f)
            foot = np.zeros_like(keep)
            cv2.fillPoly(foot, [ipoly(box)], 1)
            own = np.zeros_like(keep)
            cv2.fillPoly(own, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 4, wl.e0, wl.e1))], 1)
            if ((foot > 0) & (keep > 0) & (own == 0)).any() or ((foot > 0) & (swept > 0)).any():
                continue
            if sub != 1 and not all(inside(poly, p, 2) for p in box):
                continue
            if any(x < 2 or y < 2 or x > CW - 3 or y > CH - 3 for x, y in box):
                continue
            wl.fires.append(f)
            cv2.fillPoly(foot, [ipoly(box)], 1)
            swept |= cv2.dilate(foot, np.ones((7, 7), np.uint8))
            break
