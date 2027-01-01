"""
=== panedrone: part of the synthetic plan generator (tools/training/generator/common/synth_plans.py) -- furniture and fixtures: drawn symbols, real stamps, turned pieces, armchairs at empty gaps, small marks.

Not a module of its own: tools/training/generator/common/synth_plans.py runs every part of tools/training/generator/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

# v27 (docs/adr/0001): real furniture / fixtures cut from hand-labelled real plans (tools/training/generator/common/stamps_furniture.py), pasted as
# unlabelled background instead of a procedural symbol in P_FURN_STAMP of the pieces; a folder that is not there (a
# clone without the internal sets) is skipped with one line of warning: procedural pieces only
FURN_DIR = "stamps_furniture_internal"


P_FURN_STAMP = 0.0  # docs/adr/0006 R29: the pieces came from an old hand-labelled set -- none


# v42 (docs/adr/0006 R22): share of the armchairs turned by an angle, the angle (degrees, either way), and the share of
# the turned ones that stand in a room's corner (the rest off the walls, close to them); up to v41 never
P_TILT = 0.4


TILT_DEG = (30, 60)


TILT_CORNER = 0.6


P_NEAR_GAP = 0.3  # R22 amended: the share of the empty gaps that try a turned armchair at the end of the wall


# docs/adr/0006 R23: an arc is a door only at a wall's opening -- the share of the rooms that try one arc that is no
# door: a curved stair, a free arc (a railing, a round landing), a swing with no opening; equally
P_ARC = 0.2


ARC_KINDS = ("stair-arc", "arc-free", "arc-swing")


FURN_SCALE = (1.2, 1.9)  # stamps come from 640 px plans, the canvas is 1024 (x PX): about 1.6 x


_FURN = None


# docs/adr/0006 R34: share of the plans with small marks (unlabelled: sockets, lamps, seats), share of the square /
# rectangle / diamond groups with a light fill, share of the filled groups with a soft outline (10-60 under the fill)
P_MARKS = 1.0  # every plan; its first group is light-filled squares (the office, docs/adr/0006 R34)


MARK_LIGHT = 0.6


MARK_FLOOR = 170  # the lightest a mark's fill starts at (and 40 over every wall tone of the plan, R14)


MARK_SOFT = 0.5


MARK_GREY_CIRCLE = 0.6  # R34 amended: share of the circle / oval groups not filled with the ink with a grey fill, 60-245


MARK_TEXTURE = 0.8  # R39: share of the mark groups (every shape) with a texture inside


MARK_INK_SQUARE = 0.25  # R39: share of the square groups after the first filled with the ink, textured in white




MARK_NO_OUTLINE = 0.3  # R41: share of the light-filled square groups drawn with no outline at all


MARK_PLAIN_FIRST = 0.5  # R41: share of the plans whose first group of marks (light squares) has no texture inside


# R39: the textures inside a mark and their weights, the thin crosses the most often
# anything that is not the walls' own fill: a wall has only the ink or one grey tone inside (R43)
MARK_TEXTURES = (("cross", 3), ("diag", 3), ("plus", 2), ("dot", 1), ("dots", 1), ("line", 1), ("ring", 1),
                 ("circle", 1), ("ticks", 1), ("grid", 1), ("zigzag", 1), ("scribble", 1),
                 ("half", 1))


# v38 (docs/adr/0006): share of plans with clutter pressed to the walls -- room names set against a wall face
# (touching it, cut by the wall), furniture flush in rooms down to closet size (example4: the word "Closet" on the
# closet wall costs the closet door and wall, the bath fixtures the bath wall); 0 == as up to v37
P_CLUTTER = 1.0  # docs/adr/0006 R35: every plan (was 0.3)


_CLUTTER = False  # the current plan has clutter against the walls (P_CLUTTER)


# ... furniture stamps: real pieces cut by the hand labels (tools/training/generator/common/stamps_furniture.py, docs/adr/0001) ..................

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
    """a boolean ink mask thinned to lines one pixel wide (Zhang-Suen): docs/adr/0006 R1 -- a real piece scaled to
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
    """docs/adr/0006 R1: a random real piece in any of the 8 orientations, scaled to the canvas, then brought to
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


# ... furniture, fixtures, stairs, text ............................................................

P_RIM = 0.5  # R89: the bathtubs with a narrow rim, the counters with a back line close to the back ...
RIM_IN = (2.0, 4.0)  # ... this many px in
STAIR_TURN_W = (0.45, 0.6)  # R90: a stair with a turn -- its flights this share of the box wide ...
STAIR_TURN_SHORT = (2, 4)  # ... its short flight this many treads

FURN = ["bath", "toilet", "sink", "shower", "stove", "counter", "bed", "wardrobe", "sofa", "table", "stairs",
        "washer", "desk",  # "fireplace" out 2026-12-17 (docs/adr/0049: no fireplace drawn, not even as furniture)
        # things people keep at home for no particular reason
        "plant", "tv", "lamp", "fridge", "appliance", "armchair", "nightstand", "coffee", "rug", "piano", "bin",
        "stairs-turn"]  # R90


FURN_W = [1.0, 1.2, 1.2, 0.8, 0.8, 1.0, 1.0, 1.0, 0.9, 1.0, 0.5, 0.5, 0.6,  # the fireplace's 0.3 out (0049)
          1.3, 0.9, 1.0, 0.8, 1.0, 0.9, 0.8, 0.6, 0.4, 0.2, 0.5,
          0.5]  # R90: a stair with a turn as often as a straight one


NOTES = ["CL", "W/D", "REF", "DW", "UP", "DN", "WIC", "PANTRY", "LINEN", "A/C", "W/H", "OPEN TO BELOW", "LAUNDRY",
         "STOR", "BENCH", "DESK", "F.P.", "COATS", "OVEN", "MW"]


def solid_stroke(P, t_med):
    """R1 (2026-12-10): has the piece a solid stroke -- ink as thick as 0.6 of the plan's median wall (3 px at least)
    and two median wall thicknesses long, the measure of R15? Small pieces of dense plans (a plant, the tap of a
    sink, a narrow rim of R89) drew their one-pixel lines into one blot"""
    t = max(3, int(round(0.6 * t_med)))
    dark = (P <= (int(P.min()) + 255) // 2).astype(np.uint8)
    _, _, stats, _ = cv2.connectedComponentsWithStats(cv2.erode(dark, np.ones((t, t), np.uint8)))
    return any(max(s_[2], s_[3]) + t - 1 >= 2 * t_med for s_ in stats[1:])


def _symbol(kind, w, h, ink, rnd):
    """canonical patch h x w (back of the object at the top, against the wall), white 255, lines in ink"""
    P = np.full((max(3, int(h)), max(3, int(w))), 255, np.uint8)
    h, w = P.shape
    lw = lw_(1)  # R94

    def R(x0, y0, x1, y1):
        cv2.rectangle(P, (int(x0), int(y0)), (int(x1), int(y1)), ink, lw, cv2.LINE_AA)

    def E(cx, cy, rx, ry):
        cv2.ellipse(P, (int(cx), int(cy)), (max(1, int(rx)), max(1, int(ry))), 0, 0, 360, ink, lw, cv2.LINE_AA)

    def Ln(x0, y0, x1, y1):
        cv2.line(P, (int(x0), int(y0)), (int(x1), int(y1)), ink, lw, cv2.LINE_AA)

    if kind == "closet":  # built-in cabinets in a row along a wall (ADR 0063, the author's drawing: by a window),
        # 2-4 modules, each its own box, an inner line in half of the rows
        n = rnd.randint(2, 4)
        inner = rnd.random() < 0.5
        for k in range(n):
            a, b = w * k / n, w * (k + 1) / n - 1
            R(a, 0, b, h - 1)
            if inner:
                R(a + 0.15 * h, 0.15 * h, b - 0.15 * h, h - 1 - 0.15 * h)
    elif kind == "bath":
        R(0, 0, w - 1, h - 1)
        i = rnd.uniform(*RIM_IN) if rnd.random() < P_RIM else 0.12 * min(w, h)  # R89: a narrow rim in half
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
        if rnd.random() < P_RIM:  # R89: a back line close to the back (the wall's side, at the top)
            r_ = rnd.uniform(*RIM_IN)
            Ln(0, r_, w - 1, r_)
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
    elif kind == "stairs-turn":  # R90: a long flight, winders, a short flight of 2-4 treads along the back
        fw = rnd.uniform(*STAIR_TURN_W) * w  # the flights' width
        R(0, fw, fw, h - 1)  # the long flight, down the depth
        n = rnd.randint(6, 12)
        for k in range(1, n):
            y = fw + (h - 1 - fw) * k / n
            Ln(0, y, fw, y)
        Ln(fw / 2, h - 0.1 * h, fw / 2, fw + 0.12 * h)
        Ln(fw / 2, fw + 0.12 * h, fw / 2 - 0.12 * fw, fw + 0.2 * h)
        Ln(fw / 2, fw + 0.12 * h, fw / 2 + 0.12 * fw, fw + 0.2 * h)
        R(0, 0, fw, fw)  # the winders: lines from the inner corner
        for u in ((0.5, 0), (0, 0), (0, 0.5)) if rnd.random() < 0.5 else ((0.6, 0), (0.15, 0), (0, 0.15), (0, 0.6)):
            Ln(fw, fw, u[0] * fw, u[1] * fw)
        k = rnd.randint(*STAIR_TURN_SHORT)  # the short flight: its open end at the side of the box
        Ln(fw, 0, w - 1, 0)
        Ln(fw, fw, w - 1, fw)
        for j in range(1, k + 1):
            x = fw + (w - 1 - fw) * j / k
            Ln(x, 0, x, fw)
        if rnd.random() < 0.5:
            P[:] = P[:, ::-1]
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
    elif kind in ARC_KINDS:  # R23
        _arc_symbol(P, kind, ink, rnd)
    return P


_FURN_SIZE = {  # (along the wall, depth) in plan pixels at PX = 1 (a 640 plan, ~45 px per 1 m)
    "bath": (75, 34), "toilet": (20, 30), "sink": (24, 20), "shower": (40, 40), "stove": (30, 28),
    "counter": (120, 28), "bed": (70, 90), "wardrobe": (80, 26), "sofa": (95, 38), "table": (70, 70),
    "stairs": (45, 130), "stairs-turn": (90, 130), "fireplace": (40, 20), "washer": (28, 28), "desk": (60, 30),
    "plant": (22, 22), "tv": (60, 14), "lamp": (16, 16), "fridge": (32, 30), "appliance": (26, 24),
    "armchair": (34, 34), "nightstand": (18, 18), "coffee": (40, 26), "rug": (110, 75), "piano": (60, 26),
    "bin": (10, 10),
    "stair-arc": (90, 75), "arc-free": (70, 70), "arc-swing": (40, 40)}


# docs/adr/0006 R8: where a piece stands follows its kind -- the shares measured on the labelled real plans. Off every
# wall (the rest stand with the back on a wall); and, of those on a wall, in a corner
_OFF_WALL = {"armchair": 0.82, "sofa": 0.67, "l-sofa": 0.40, "bed": 0.22, "bed1": 0.10, "toilet": 0.27, "stove": 0.17,
             "basin": 0.66, "sink": 0.05, "bath": 0.07, "shower": 0.02, "stairs": 0.06, "stairs-turn": 0.06,
             "table": 0.6, "plant": 0.3,
             "lamp": 0.6, "coffee": 0.8, "rug": 0.8, "bin": 0.3, "desk": 0.3, "piano": 0.3,
             "stair-arc": 0.06, "arc-free": 0.9, "arc-swing": 0.5}


_CORNER = {"bath": 0.80, "shower": 0.87, "sink": 0.38, "bed1": 0.50, "stairs": 0.69, "stairs-turn": 0.69,
           "l-sofa": 0.17, "toilet": 0.10,
           "wardrobe": 0.30, "fridge": 0.30, "stair-arc": 0.69}


_STAMP_KIND = {"sofa1": "armchair", "sofa2": "sofa", "sofa3": "sofa", "l-sofa": "l-sofa", "bed": "bed1", "bed2": "bed",
               "toilet": "toilet", "stove": "stove", "sink": "basin", "vanity": "sink", "bathtub": "bath",
               "shower": "shower", "stair": "stairs"}


def _off_walls(wz, X, Y, pw, ph, side, reach):
    """docs/adr/0006 R4: the nearest place of a patch that no wall covers -- away from the wall at its back first, then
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


def _tilt(P, ang, ink):
    """docs/adr/0006 R22: a piece turned by ang degrees on a canvas that holds it whole, its lines back in the ink"""
    h, w = P.shape
    m = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
    c, s = abs(m[0, 0]), abs(m[0, 1])
    W, H = int(h * s + w * c) + 2, int(h * c + w * s) + 2
    m[0, 2] += W / 2 - w / 2
    m[1, 2] += H / 2 - h / 2
    R = cv2.warpAffine(P, m, (W, H), flags=cv2.INTER_LINEAR, borderValue=255)
    return np.where(R < 200, ink, 255).astype(np.uint8)


def _armchairs_at_empty_gaps(lay, walls, gap_mask, swings, busy, wz, t_med, t_max, ink, rnd, poly):
    """docs/adr/0006 R22 (amended 2026-12-05): a turned armchair at the end of a wall beside an EMPTY gap, by one face
    of the wall, mostly along it and up to a quarter in front of the gap; never in the zone of a labelled door, window
    or door frame. Draws into lay; returns the mask of what it drew (the empty gaps' zone must not erase it)."""
    near = np.zeros(lay.shape, bool)
    lab = np.zeros(lay.shape, np.uint8)  # the gaps that are labelled
    for wl in walls:
        for a, b, kind, *_ in wl.cuts:
            if kind != "empty":
                cv2.fillPoly(lab, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 2, a=a, b=b))], 255, cv2.LINE_8)
    for kind_, pp, _ in annotate(walls, objects=True):
        if kind_ != "wall":
            cv2.fillPoly(lab, [ipoly(pp)], 255, cv2.LINE_8)
    k = 2 * int(round(1.6 * t_max)) + 1
    zone = (cv2.dilate(lab, np.ones((k, k), np.uint8)) > 0) | (swings > 0)
    if _PASS is not None:
        zone |= _PASS  # R54 (2026-12-15): not even a quarter of it in front of the passage
    for wl in walls:
        dx, dy = wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1]
        L = math.hypot(dx, dy)
        if L < 1 or min(abs(dx), abs(dy)) > 0.01 * L:  # straight walls only
            continue
        ux, uy = dx / L, dy / L
        for a, b, kind, _, hinge in wl.cuts:
            if kind != "empty" or hinge == GAP_LINE or rnd.random() >= P_NEAR_GAP:
                continue
            if P_FURN_STAMP and FURN_DIR and furniture_stamps() and rnd.random() < P_FURN_STAMP:
                P, cls = furniture_stamp(rnd, ink)
                if _STAMP_KIND.get(cls) != "armchair":
                    P = None
            else:
                P = None
            if P is None:
                along, depth = _FURN_SIZE["armchair"]
                sc = PX * rnd.uniform(0.75, 1.3)
                P = _symbol("armchair", along * sc, depth * sc, ink, rnd)
            if min(P.shape) < max(8, 2 * t_med) or solid_stroke(P, t_med):  # R10, R1
                continue
            P = _tilt(P, rnd.choice([-1, 1]) * rnd.uniform(*TILT_DEG), ink)
            ph, pw = P.shape
            end, d = (a, 1) if rnd.random() < 0.5 else (b, -1)  # the wall's end; d points into the gap
            ex, ey = wl.p0[0] + ux * end, wl.p0[1] + uy * end
            s_ = rnd.choice([-1, 1])  # which face
            nx, ny = -uy * s_, ux * s_
            l_al, l_ac = (pw, ph) if abs(ux) > 0.5 else (ph, pw)
            c_al = rnd.uniform(-0.5 * l_al, 0.25 * l_al)  # the centre: mostly along the wall, a little in front of the gap
            c_ac = wl.t / 2 + rnd.randint(1, 4) + l_ac / 2
            cx = ex + d * ux * c_al + nx * c_ac
            cy = ey + d * uy * c_al + ny * c_ac
            X, Y = int(round(cx - pw / 2)), int(round(cy - ph / 2))
            if X < 0 or Y < 0 or X + pw > SIZE or Y + ph > SIZE:
                continue
            ink_px = P < 200
            if busy[Y:Y + ph, X:X + pw].any() or (zone[Y:Y + ph, X:X + pw] & ink_px).any() \
                    or (wz[Y:Y + ph, X:X + pw] & ink_px).any():
                continue
            if poly is not None and not all(inside(poly, c, 2 * PX) for c in
                                            ((X, Y), (X + pw, Y), (X, Y + ph), (X + pw, Y + ph))):
                continue
            busy[max(0, Y - 3):Y + ph + 3, max(0, X - 3):X + pw + 3] = 1
            np.minimum(lay[Y:Y + ph, X:X + pw], P, out=lay[Y:Y + ph, X:X + pw])
            near[Y:Y + ph, X:X + pw] |= ink_px
            _look("wall")
    return near


def furnish(img, walls, rooms, gap_mask, rnd, poly=None, win_gaps=None):
    """v40 (docs/adr/0006): furniture and fixtures by the rules of real drawings, NOT annotated.
    R1 lines of one pixel at any scale (a real piece is thinned to one pixel after scaling); R2 a fill is rare (a
    quarter of the plans, under half of their pieces), light, lighter than every wall tone by 40 levels, under the
    piece's own dark lines; R3 / R12 a piece is a closed outline that nothing cuts: one that would reach into the zone
    of a door, a window or a door frame is not placed; R4 no wall is painted over a piece: at a wall it stands at the
    wall's FACE, 0..4 px off it (R9); R8 where it stands follows its kind (_OFF_WALL, _CORNER); R10 its short side is
    at least two median wall thicknesses of the plan; its ink the plan's thin lines' (thin_ink(): the walls' ink, or
    the pale windows' tone in a pale plan; R11's lighter ink in 70% of the plans withdrawn 2026-12-18). With them, unlabelled as well: notes (CL, W/D, REF, dimensions in feet), the negative
    pieces and the look-alikes of every class."""
    lay = np.full_like(img, 255)
    w_ink, tones, t_med, t_max = _WLOOK["ink"], _WLOOK["tones"], _WLOOK["t_med"], _WLOOK["t_max"]
    ink = rnd.randint(max(60, w_ink + 40), 170) if rnd.random() < 0.7 else w_ink
    ink = thin_ink(w_ink)  # one manner a plan (the author, 2026-12-18): the windows' tone -- R11's lighter ink withdrawn,
    # its draw kept (the plan's stream as before)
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
    # R53: with win_gaps (render() rolled P_AT_WIN) the windows have no zone -- only their gaps are kept free
    at_win = win_gaps is not None
    every = at_win and AT_ANY_GAP  # docs/adr/0121: win_gaps holds every gap, none has a zone
    gm = gap_mask
    if at_win:
        gm = gap_mask.copy()
        gm[win_gaps > 0] = 0
        for wl in walls if not every else ():  # a door gap sharing an edge with a window (R52) stays whole
            for a, b, kind, *_ in wl.cuts:
                if kind not in ("window", "empty"):
                    cv2.fillPoly(gm, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 2, a=a, b=b))], 255, cv2.LINE_8)
    keep = gm.copy()
    for kind, pp, _ in annotate(walls, objects=True):
        if kind in ("door", "door2", "door-f") or (kind in ("door-s", "opening") and not every):
            cv2.fillPoly(swings, [ipoly(pp)], 1, cv2.LINE_8)
        if kind != "wall" and not (at_win and kind == "window") and not (every and kind in ("door-s", "opening")):
            cv2.fillPoly(keep, [ipoly(pp)], 255, cv2.LINE_8)
    swings = cv2.dilate(swings, np.ones((3, 3), np.uint8), iterations=max(1, round(2 * PX)))
    keep = (cv2.dilate(keep, np.ones((3, 3), np.uint8), iterations=max(2, round(3 * PX))) > 0) | (swings > 0)
    if at_win:
        keep |= cv2.dilate(win_gaps, np.ones((3, 3), np.uint8)) > 0  # R53: the window's gap itself stays free
    if every:  # ... and two hair widths of paper before any other gap: no piece's back is a line of it
        for wl in walls:
            for a, b, kind, *_ in wl.cuts:
                if kind != "window":
                    cv2.fillPoly(gm, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 4 * _HAIR, a=a, b=b))], 255, cv2.LINE_8)
        keep |= gm > 0
        gm[:] = 0
    k = 2 * int(round(1.6 * t_max)) + 1  # a door frame (hollow_jambs()) sticks out of the wall (by up to 1.3 thicknesses before 2026-12-18)
    zone = keep | (cv2.dilate(gm, np.ones((k, k), np.uint8)) > 0)
    if not every:
        zone |= passage_clearance(walls) > 0  # R54
    zone |= fire_clearance(walls) > 0  # nothing walls a fireplace in (the author, 2026-12-15)
    reach = int(t_max) + 3
    arc_done = False
    for (x0, y0, x1, y1) in rooms:
        rw, rh = x1 - x0, y1 - y0
        if rw < (14 if _CLUTTER else 30) * PX or rh < (14 if _CLUTTER else 30) * PX:
            continue
        arc = not arc_done or rnd.random() < P_ARC  # R23; R35: the first furnished room always
        arc_done = True
        for i in range(int(dens * rnd.uniform(1, 4)) + arc):
            if arc and i == 0:
                kind = rnd.choice(ARC_KINDS)
                along, depth = _FURN_SIZE[kind]
                sc = PX * rnd.uniform(0.75, 1.3)
                along, depth = along * sc, depth * sc
                P = None
            elif P_FURN_STAMP and FURN_DIR and furniture_stamps() and rnd.random() < P_FURN_STAMP:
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
            tilt = kind == "armchair" and rnd.random() < P_TILT  # R22
            if P is None:
                P = _symbol(kind, along, depth, ink, rnd)
                if solid_stroke(P, t_med):  # R1: not placed
                    continue
            P = {0: P, 1: np.rot90(P, 2), 2: np.rot90(P, 1), 3: np.rot90(P, 3)}[side]
            if tilt:  # turned on a canvas that holds it whole: along / depth are the canvas's from here on
                P = _tilt(P, rnd.choice([-1, 1]) * rnd.uniform(*TILT_DEG), ink)
                along, depth = (P.shape[1], P.shape[0]) if side < 2 else (P.shape[0], P.shape[1])
                if along > 0.9 * span or depth > 0.6 * room_depth:
                    continue
                corner = rnd.random() < TILT_CORNER
                off_wall = not corner
            pos = rnd.choice([0.0, span - along]) if corner else rnd.uniform(0, span - along)
            k_off = rnd.uniform(0.02, 0.15) if tilt else rnd.uniform(0.15, 0.6)  # a turned one stays close
            off = k_off * (room_depth - depth) if off_wall else 0.0
            gap = 0 if off_wall else (rnd.randint(1, 4) if tilt else rnd.choice([0, 0, 1, 1, 1, 2, 3, 4]))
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
    near = _armchairs_at_empty_gaps(lay, walls, gap_mask, swings, busy, wz, t_med, t_max, ink, rnd, poly)
    if P_NEG and NEG_DIR and negative_pieces() and rnd.random() < P_NEG:
        paste_negatives(lay, walls, rnd)
    if LOOK_BALANCE:
        balance_lookalikes(lay, walls, rooms, ink, rnd)
    lay[keep & ~near] = 255
    if fill_tone is not None:
        img[fill & ~keep] = fill_tone
    np.minimum(img, lay, out=img)


def small_marks(img, walls, rooms, wall_mask, gap_mask, ink, rnd, n, floor):
    """docs/adr/0006 R34: small marks, NOT annotated, in the sizes of the free pillars: round, triangular or six-sided
    ones filled with the ink or outlined, square / rectangular / diamond ones outlined with a light fill or none
    (a pillar is drawn in the walls' fill, never so); in a grid, a row or scattered in a room, away from the walls,
    the gaps, the door swings and anything drawn. R37: n marks, as many as the labelled pillars of the plan, in groups
    until they are all placed (or no room is left) -> the number drawn"""
    t_ref = max(w.t for w in walls)
    drawn = 0
    busy = (wall_mask > 0) | (gap_mask > 0) | (img != floor)  # floor: the image before anything stood on it
    busy = busy.astype(np.uint8)
    for wl in walls:
        for a, b, kind, side, hinge in wl.cuts:
            if kind in ("door", "door2"):
                pp, _, _ = door_geom(wl, a, b, kind, side, hinge)
                cv2.fillPoly(busy, [ipoly(pp)], 1)
    k = 2 * int(round(max(3, 0.5 * _WLOOK["t_med"]))) + 1  # clear of a wall by half a wall, as furniture stands
    busy = cv2.dilate(busy, np.ones((k, k), np.uint8))
    if _PASS is not None:
        busy[_PASS] = 1  # R54: no mark in front of a passage
    lo = min(245, max(MARK_FLOOR, max(_WLOOK["tones"] + [0]) + 40))  # R14's margin over every wall
    h, w = img.shape
    def free(cx, cy, hw, hh, x1, y1):
        """-> the box of a mark when nothing is in its way (a flat floor only), else None"""
        bx0, by0 = int(cx - hw) - 2, int(cy - hh) - 2
        bx1, by1 = int(math.ceil(cx + hw)) + 3, int(math.ceil(cy + hh)) + 3
        if bx0 < 0 or by0 < 0 or bx1 > w or by1 > h or cx + hw > x1 or cy + hh > y1:
            return None
        if busy[by0:by1, bx0:bx1].any():
            return None  # never on a wall, a gap, a door swing, another mark or anything drawn (a tiled floor may)
        return bx0, by0, bx1, by1

    plain_first = rnd.random() < MARK_PLAIN_FIRST  # R41: the light squares of the first group with nothing inside
    for group in range(40):  # three groups, then single marks where a group no longer fits (R37: all n placed)
        if drawn >= n:
            break
        good = []
        for _try in range(10):  # a group is placed where at least half of it fits, two marks at least (one if one is left)
            x0, y0, x1, y1 = rnd.choice(rooms)
            t = t_ref if group < 3 else _WLOOK["t_med"]  # a single mark: the size of a pillar of the median wall
            s = rnd.uniform(max(5.0 * PX, 0.6 * t), max(8.0 * PX, 2.2 * t))
            if x1 - x0 < (4 if group < 3 else 2) * s or y1 - y0 < (4 if group < 3 else 2) * s:
                continue
            shape = rnd.choice(["square", "rect", "diamond"] if group == 0 else
                               ["circle", "oval", "triangle", "hexagon", "square", "rect", "diamond"])
            aspect = rnd.uniform(1.2, 2.0) if shape in ("rect", "oval") else 1.0
            tall = rnd.random() < 0.5
            layout = rnd.choices(["grid", "row", "scatter"], [0.4, 0.3, 0.3])[0] if group < 3 else "single"
            if layout == "single":
                cs = [(rnd.uniform(x0 + s, x1 - s), rnd.uniform(y0 + s, y1 - s))]
            elif layout == "scatter":
                cs = [(rnd.uniform(x0 + s, x1 - s), rnd.uniform(y0 + s, y1 - s)) for _ in range(rnd.randint(3, 12))]
            else:
                rows, cols = (rnd.randint(1, 3), rnd.randint(2, 8)) if layout == "grid" else (1, rnd.randint(2, 8))
                pitch = rnd.uniform(3, 8) * s
                if rnd.random() < 0.5:
                    rows, cols = cols, rows
                cols = max(1, min(cols, int((x1 - x0 - 2 * s) // pitch) + 1))
                rows = max(1, min(rows, int((y1 - y0 - 2 * s) // pitch) + 1))
                ax = rnd.uniform(x0 + s, max(x0 + s, x1 - s - (cols - 1) * pitch))
                ay = rnd.uniform(y0 + s, max(y0 + s, y1 - s - (rows - 1) * pitch))
                cs = [(ax + i * pitch, ay + j * pitch) for j in range(rows) for i in range(cols)]
            hw, hh = (s / 2, s * aspect / 2) if tall else (s * aspect / 2, s / 2)
            good = [(cx, cy, bb) for cx, cy in cs for bb in [free(cx, cy, hw, hh, x1, y1)] if bb]
            if len(good) >= min(n - drawn, len(cs), max(2, len(cs) // 2)):
                break
            good = []
        good = good[:n - drawn]
        if not good:
            continue
        square = shape in ("square", "rect", "diamond")
        ink_square = square and group > 0 and rnd.random() < MARK_INK_SQUARE  # R39: the pillar's twin, crossed
        filled = (not square and rnd.random() < 0.5) or ink_square
        fill = (rnd.randint(lo, 245) if square and not ink_square and (group == 0 or rnd.random() < MARK_LIGHT)
                else None)
        if shape in ("circle", "oval") and not filled and rnd.random() < MARK_GREY_CIRCLE:
            fill = rnd.randint(60, 245)  # a grey circle or oval of any tone: never a pillar
        detail = (rnd.choices([k for k, _ in MARK_TEXTURES], [q for _, q in MARK_TEXTURES])[0]
                  if ink_square or rnd.random() < MARK_TEXTURE else None)  # R39: a texture inside is background
        if group == 0 and plain_first:
            detail = None  # R41
        no_outline = square and fill is not None and rnd.random() < MARK_NO_OUTLINE  # R41: a flat light square
        line_ink = min(200, ink + rnd.randint(0, 120))
        det_ink = line_ink
        if fill is not None and rnd.random() < MARK_SOFT:  # a soft edge: the mark is a light grey blob (the office)
            line_ink = max(0, fill - rnd.randint(10, 60))
            det_ink = rnd.randint(min(ink, 150), 150)
        if filled:
            det_ink = 255  # a texture on the ink in the paper's white (R39)
        for cx, cy, (bx0, by0, bx1, by1) in good:
            if busy[by0:by1, bx0:bx1].any():  # two scattered marks of the group would touch
                continue
            r = s / 2
            if shape == "oval":
                pts = None
                ax = (max(2, int(round(hw))), max(2, int(round(hh))))
                if filled:
                    cv2.ellipse(img, (int(round(cx)), int(round(cy))), ax, 0, 0, 360, ink, -1, cv2.LINE_AA)
                elif fill is not None:
                    cv2.ellipse(img, (int(round(cx)), int(round(cy))), ax, 0, 0, 360, fill, -1, cv2.LINE_AA)
                cv2.ellipse(img, (int(round(cx)), int(round(cy))), ax, 0, 0, 360, ink if filled else line_ink, lw_(1),
                            cv2.LINE_AA)
            elif shape == "circle":
                pts = None
            elif shape == "triangle":
                pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (-90, 30, 150)]
            elif shape == "hexagon":
                pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(0, 360, 60)]
            elif shape == "diamond":
                pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
            else:
                pts = [(cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw, cy + hh), (cx - hw, cy + hh)]
            c = (int(round(cx)), int(round(cy)))
            if shape == "oval":
                pass  # drawn above
            elif pts is None:
                rad = max(2, int(round(r)))
                if filled:
                    cv2.circle(img, c, rad, ink, -1, cv2.LINE_AA)
                elif fill is not None:
                    cv2.circle(img, c, rad, fill, -1, cv2.LINE_AA)
                cv2.circle(img, c, rad, ink if filled else line_ink, lw_(1), cv2.LINE_AA)
            else:
                q = np.round(np.array(pts)).astype(np.int32)
                if filled:
                    cv2.fillPoly(img, [q], ink, cv2.LINE_AA)
                elif fill is not None:
                    cv2.fillPoly(img, [q], fill, cv2.LINE_AA)
                if not no_outline:
                    cv2.polylines(img, [q], True, ink if filled else line_ink, lw_(1), cv2.LINE_AA)
            if detail in ("cross", "diag"):  # a small x, or the diagonals corner to corner (a shaft, a void)
                k = 0.6 if detail == "cross" or shape not in ("square", "rect") else 1.0
                cv2.line(img, (int(round(cx - hw * k)), int(round(cy - hh * k))),
                         (int(round(cx + hw * k)), int(round(cy + hh * k))), det_ink, lw_(1), cv2.LINE_AA)
                cv2.line(img, (int(round(cx - hw * k)), int(round(cy + hh * k))),
                         (int(round(cx + hw * k)), int(round(cy - hh * k))), det_ink, lw_(1), cv2.LINE_AA)
            elif detail == "dots":
                for f in (-0.45, 0.0, 0.45):
                    cv2.circle(img, (int(round(cx + f * hw)), int(round(cy + f * hh))), 1, det_ink, -1, cv2.LINE_AA)
            elif detail == "circle":
                cv2.circle(img, c, max(1, int(round(0.6 * min(hw, hh)))), det_ink, lw_(1), cv2.LINE_AA)
            elif detail == "grid":  # a mesh of two lines each way
                for f in (-1 / 3, 1 / 3):
                    cv2.line(img, (int(round(cx - hw * 0.7)), int(round(cy + f * hh))),
                             (int(round(cx + hw * 0.7)), int(round(cy + f * hh))), det_ink, lw_(1), cv2.LINE_AA)
                    cv2.line(img, (int(round(cx + f * hw)), int(round(cy - hh * 0.7))),
                             (int(round(cx + f * hw)), int(round(cy + hh * 0.7))), det_ink, lw_(1), cv2.LINE_AA)
            elif detail == "crosshatch":  # hatching both ways
                for f in (-0.35, 0.35):
                    for sg in (1, -1):
                        cv2.line(img, (int(round(cx + (f - 0.35) * hw)), int(round(cy - sg * (f + 0.35) * hh))),
                                 (int(round(cx + (f + 0.35) * hw)), int(round(cy - sg * (f - 0.35) * hh))),
                                 det_ink, lw_(1), cv2.LINE_AA)
            elif detail == "zigzag":
                q = [(cx + hw * (-0.6 + 0.3 * i), cy + hh * (0.25 if i % 2 else -0.25)) for i in range(5)]
                cv2.polylines(img, [np.round(np.array(q)).astype(np.int32)], False, det_ink, lw_(1), cv2.LINE_AA)
            elif detail == "scribble":  # a few random strokes: a symbol of something
                q = [(cx + hw * rnd.uniform(-0.6, 0.6), cy + hh * rnd.uniform(-0.6, 0.6))
                     for _ in range(rnd.randint(3, 5))]
                cv2.polylines(img, [np.round(np.array(q)).astype(np.int32)], False, det_ink, lw_(1), cv2.LINE_AA)
            elif detail == "half":  # one half filled, as the switch and the outlet symbols are
                q = [(cx - hw * 0.6, cy - hh * 0.6), (cx + hw * 0.6, cy - hh * 0.6), (cx - hw * 0.6, cy + hh * 0.6)]
                cv2.fillPoly(img, [np.round(np.array(q)).astype(np.int32)], det_ink, cv2.LINE_AA)
            elif detail == "plus":
                cv2.line(img, (int(cx - hw * 0.6), c[1]), (int(cx + hw * 0.6), c[1]), det_ink, lw_(1), cv2.LINE_AA)
                cv2.line(img, (c[0], int(cy - hh * 0.6)), (c[0], int(cy + hh * 0.6)), det_ink, lw_(1), cv2.LINE_AA)
            elif detail == "dot":
                cv2.circle(img, c, 1, det_ink, -1, cv2.LINE_AA)
            elif detail == "line":
                cv2.line(img, (int(cx - hw * 0.6), c[1]), (int(cx + hw * 0.6), c[1]), det_ink, lw_(1), cv2.LINE_AA)
            elif detail == "ring":
                cv2.circle(img, c, max(1, int(round(0.35 * min(hw, hh)))), det_ink, lw_(1), cv2.LINE_AA)
            elif detail == "ticks":  # short strokes on the corners, along the diagonals
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    cv2.line(img, (int(round(cx + sx * hw * 0.7)), int(round(cy + sy * hh * 0.7))),
                             (int(round(cx + sx * (hw + 1.5))), int(round(cy + sy * (hh + 1.5)))), det_ink, lw_(1), cv2.LINE_AA)
            busy[by0:by1, bx0:bx1] = 1
            drawn += 1
    return drawn
