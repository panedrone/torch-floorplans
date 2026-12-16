"""
=== panedrone: part of the synthetic plan generator (tools/synth_plans.py) -- the windows: their look and band, the lines, the thick line of R75, mullions, balconies, the pieces at windows, the face lines, the paper kept by the resample.

Not a module of its own: tools/synth_plans.py runs every part of tools/synth/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

# spec_simulator_windows (2026-12-10): the five types of the author, one type of the windows a plan
WIN_TYPES = (1, 2, 3, 4)  # 1 the faces and a middle that differs, 2 two lines at the faces, 3 symmetric lines flush,
# 4 a band narrower than the gap ...


WIN_TYPES_W = (0.08, 0.05, 0.44, 0.43)  # ... and how often (provisional: the 39 gallery windows sorted by the author)


WIN1_MID_W = (0.0, 0.5, 0.5)  # type 1: the middle a bar (R75; not drawn since 2026-12-10: a wall between face lines), a hair line with knots, a dashed line


WIN_DASH = (0.6, 0.3)  # type 1: a dash and the gap after it, shares of the thickness (G14)


WIN3_LINES_W = (0.56, 0.33, 0.11)  # type 3: 3, 4 or 5 equal lines


WIN4_LINES_W = (0.65, 0.35)  # type 4: a band of 2 or 3 lines ...


WIN_INSET_W = (0.2, 0.6)  # ... this share of the thickness wide (its originals; was 0.15-1.0), never past the room between the faces ...


P_WIN_TO_FACE = 0.4  # ... pressed to one face in this share of the plans, else anywhere between


P_WIN_RIMS = 0.75  # type 4: the faces drawn across the gap as lines in this share of the plans (unlabelled; 22 of its 30 originals)


P_WIN_ENDS = 0.5  # types 3 and 4: lines across the band at its ends


P_WIN3_UNEVEN = 0.07  # type 3 with the wide paper at the faces (A25, G50; type 5 until merged, 2026-12-10) ...


WIN3_INNER_W = (0.5, 0.5)  # ... 2 or 3 inner lines ...


WIN3_GAP = (2.0, 3.0)  # ... the paper at each face this many inner steps wide


P_WIN3_WIDE = 0.5  # R22, G63 (2026-12-14): plans of type 3 whose windows in thin walls are wider than the wall ...
WIN3_WIDE_T = (1.5, 2.2)  # ... a box this many thicknesses wide, out past both faces alike, labelled whole

P_WIN_BOSS = 0.3  # type 4: ink blocks of the frame at the ends of its band ...
WIN_BOSS_HOLLOW = 0.5  # ... outlined boxes with paper inside in this share of those plans (2026-12-10)


P_WIN_SUNK = 0.15  # R66, type 4: plans whose bands are sunk into the wall ends (A12, R24, R36, R39: 4 of 30; off and back 2026-12-10)


WIN_SUNK_DEPTH = (0.5, 1.0)  # R66: how far a sunk window runs into each wall end, share of the thickness


WIN4_EQUAL = 1.5  # a band between drawn faces whose gaps (faces included) differ less than this is type 3 ...


P_WIN_SILL = 0.2  # type 4: a sill box off one face, unlabelled (A17, A19, R23, R21, G02, A14: 6 of 30) ...


WIN_SILL_DEPTH = (0.2, 0.6)  # ... this share of the thickness deep ...


WIN_SILL_OVER = 0.3  # ... past each jamb by up to this share of the thickness


WIN_MARGIN = 1.0  # the label: the band plus this a side (px), never past the faces


WIN_BAND_MIN = 3.0  # an inset band is this wide (px) at least: never one thin line at the edge (a garage door)


WIN_FACE_MIN = (5.0, 0.2)  # R56: a band pressed to a face is this wide at least (px, share of the thickness)


INK_CONTRAST = 60  # R62: a labelled line in a gap is at least this many levels darker than the paper under it


WIN_THICK_T = 10  # R75, type 1: the bar and the knotted line on walls this many px thick and more (else dashed) ...


WIN_THICK_W = (0.25, 0.4)  # ... the bar this share of the thickness (R01, R15; was 0.0-0.33) ...


WIN_THICK_OFF = 0.15  # ... its middle at most this share of the thickness off the axis ...


WIN_THICK_KNOT_STEP = (1.5, 2.5)  # ... the sections between them this many wall thicknesses (log-uniform, 6 line widths at least)


P_WIN_MULLION = 0.5  # docs/adr/0006 R48: plans whose windows are split by mullions ...


WIN_MULL_STEP = (4.0, 10.0)  # ... by the length: a section this many wall thicknesses long, one per plan (2026-12-10) ...


P_MULLION_BOX = 0.5  # ... a small box across the band, else two close lines; inside the window's label


P_WIN_BALCONY = 0.3  # docs/adr/0006 R47: plans with balcony outlines off the outer face ...


BALCONY_GAPS = 0.5  # ... at this share of the windows and doors of their outer walls ...


P_BALCONY_CROSS = 0.5  # ... with a cross in this share of them ...
P_BALCONY_DOUBLE = 0.5  # ... a double outline in this share; unlabelled


P_SIDELIGHT = 0.3  # share of outer doors with narrow windows right next to them (sidelights)


P_FACE_LINE = 0.3  # R69: plans with a line along the outer face past the windows, unlabelled ...


FACE_LINE_WALLS = (1, 2)  # ... on this many outer walls with two windows or more


P_WIN_ROW = 0.4  # R86: of the windows followed by a pier, those that go on to a row ...
WIN_ROW_N = (3, 4)  # ... of this many windows
PIER_WIN = 0.5  # R69: share of the windows followed by a short pier and a second window ...


PIER_WIN_LEN = (0.5, 3.0)  # ... the pier this many thicknesses long
P_WIN_POSTS = 0.4  # windows through posts (2026-12-15): of the windows followed by a pier, a row through posts instead ...
WIN_POSTS_N = (2, 4)  # ... of this many windows of one length ...
WIN_POST_LEN = (0.4, 1.2)  # ... the posts this many thicknesses long (pieces of the wall, face to face) ...
WIN_POST_MIN = 4.0  # ... and this many px at least (2.0 until 2026-12-15: a post unseen, a row read as one window)


P_BAY = 0.4  # back 2026-12-15 (the author); R72: plans with bay windows -- an outer window turned into an empty gap with its legs out front ...


BAY_WINS = 0.3  # ... this share of the windows of their straight outer walls (one at least) ...
BAY_LEN = 0.04  # ... this share of the frame long or longer ...



BAY_DEPTH = (0.25, 0.6)  # ... standing out this share of the gap length ...


BAY_SHAPE = (0.4, 0.3, 0.3)  # ... a V (2 legs), a trapezoid (3), an arc (5-7) in these shares


P_AT_WIN = 1.0  # docs/adr/0006 R53: plans whose windows have no zone: anything may stand right at one, either side (2026-12-15: all)


AT_WIN_OUT = 0.3  # ... and this share of the windows of the outer walls a piece pressed to the outer face ...


AT_WIN_OUT_ALONG = (0.6, 1.4)  # ... this many window lengths long


AT_WIN_SMALL = 0.045  # ... a window this share of the sheet long or shorter is small ...


AT_WIN_TOILET = 0.6  # ... and this share of the small ones a toilet right against it, inside ...


AT_WIN_TOILET_BIG = 0.2  # ... and this share of the larger ones, a toilet of its own size anywhere along it


AT_WIN_KINDS = ["table", "sofa", "armchair", "plant", "counter", "stairs", "coffee", "rug", "bin", "desk"]


P_WIN_FLUSH = 0.25  # docs/adr/0006 R52: windows of the outer walls tried with one end at the face of a joint


P_WIN_DOOR = 0.15  # R52: windows of the outer walls with a balcony door on one side ...


WIN_DOOR_POST = (0.15, 0.6)  # ... through a post of this many thicknesses


WIN_STEP = 2  # R81: the lines of a window this many hair widths apart (one of paper between); 4 in v87-v88


_WIN_CEIL = 0.0  # the sheet's largest factor (SHEET_LONG), set by _one_plan(); 0: no sheet, no limit
WIN_LINES_T = (0.0, 6.0, 10.0, 13.0)  # how it looks: walls this many px thick at the network's input start the bins ...
WIN_LINES_P = ((0.19, 0.0), (0.66, 0.14), (0.86, 0.31), (0.9, 0.43))  # ... a third line, a fourth (the real, 2026-12-10)
WIN_GAP_MAX = 3.0  # docs/adr/0026: the paper between two lines of a window at most this many times its thickest line
WIN_STEP_NET = 2.0  # dense windows (2026-12-10, D01-D10): a window's lines this many px apart at the network's input
_NET_CAP = 0.0  # the factor that brings the sheet's long side to the network's input (NET_SIDE / it), set by _one_plan()
_GX = _GY = 0.0  # drawing px -> px at the network's input along x and y, set by _one_plan() before each drawing
_TSCALE = 1.0  # the factor from the drawing to the network's input, set by _one_plan() before each drawing
WIN_THIN_T = 6.0  # what a window is: a wall under this many px at the network's input carries few windows ...
P_WIN_THIN = 0.08  # ... this share of those placed there (the real: 7% of the windows in such walls; v88's trial 39%)
WIN_PAPER = 1.75  # how it looks (2026-12-09): px of paper between two lines of a window on the sheet ...
WIN_AA = 1.5  # ... and of antialiasing at each side of a line (measured on the resampled sheets 2026-12-10: 1.5 px)
HAIR_SEEN = 0.9  # R81, R63: a hair is this many px at the network's input at least
WIN_EDGES_T = 4.0  # R82: a wall this many px thick at least holds a window (a face, the middle, a face, paper between)
P_WIN_PALE = 0.15  # pale windows (the real originals L01-L12, 2026-12-10): plans that draw them ...
WIN_PALE_SHARES = (0.12, 0.17, 0.36, 0.81, 1.0)  # ... of their windows this share, one picked a plan (the wall's dice) ...
WIN_PALE_UNDER = (40.0, 80.0)  # ... the lines this many levels under the paper of the gap ...
_PALE_SHARE = 0.0  # the share of this plan's windows drawn pale, set by _one_plan()
WIN_INK_SOLID = (-20, 0, 25, 40, 55, 65, 75, 95, 115, 145)  # R78 (2026-12-10): the windows' lines over the darkest of a
WIN_INK_GREY = (-30, -10, 10, 25, 45, 55, 70, 75, 90, 105)  # solid / grey wall, one of ten a plan: the real deciles less the thin line's own
WIN_BG_OVER = 120  # R83: the lines of a window this many levels under the paper of its gap at least, as drawn (seen as the real)
P_WIN_MUSH = 0.5  # spec_simulator_windows, mush windows (the author, 2026-12-16): plans with grey walls that draw them ...
WIN_MUSH_POW = 2.0  # ... the degree of the mush a plan, 0 light (M02) to 1 heavy (M03): a uniform to this power, half under 0.25 ...
P_WIN_MUSH_SOLID = 0.1  # ... and of the plans with black walls alone (A7, A8; the author, 2026-12-16) ...
WIN_MUSH_WAY = (0.2, 0.85)
WIN_MUSH_WAY_SOLID = (0.6, 0.85)  # ... of black walls (A7, A8, P249, P253 at 0.63-0.81; the author, 2026-12-16)
WIN_MUSH_ROUND = 20  # the tone round a mush window: this many levels over its walls' fill at least, the wall left out  # ... by the degree: the window this share of the way from its walls' fill to the paper on average ...
WIN_MUSH_BLUR = (0.3, 1.2)  # ... blurred by this many px (sigma at the network's input, a third of its lines' step at most) ...
WIN_MUSH_LINES = (90.0, 20.0)  # ... its lines this many levels under the paper between them (M02: 115-156 on 160-230; M03: 163-175 on 185-205)
WIN_PAPER_TONE = 255.0  # R83 (2026-12-10): every window on the sheet's paper; tone games are the augmentation's
WIN_LEN_T = (2.0, 2.4, 3.1, 3.7, 4.2, 4.7, 5.3, 5.9, 8.0, 10.0, 20.0)  # R84: deciles of the real window length in thicknesses
WIN_MIN_T = 2.0  # R79: the gap of a window this many thicknesses of its wall long at least
WIN_MULL_SEC = 1.5  # R80: mullions leave sections this many wall thicknesses long at least (and 6 px) ...
MULLION_BOX_SEC = 0.25  # ... and a box across the band at most this share of its section long


def hair_of(f):
    """R63, R81: the width of a hair line in drawing px for a sheet factor f -- the least whole number that is
    HAIR_SEEN px at the network's input (2026-12-10: of the sheet before, and a big sheet shrunk to the network's
    input left the dense windows' lines under a pixel, paler than nature)"""
    g = win_net(f)
    return max(1, math.ceil(HAIR_SEEN / g - 1e-9)) if g < 1 else 1


def bay_band(wl):
    """R72: the width of the window band of a bay's legs; two lines with WIN_STEP hair widths between them at least"""
    return max(3.0, min(8.0, 0.5 * wl.t), WIN_STEP * _HAIR + _HAIR + 1)


def bay_post(wl):
    """R72: the side of the solid post at every corner of a bay and at its two ends (the original: short windows
    through posts on an arc), as wide as the band and a little more"""
    return bay_band(wl) + 2.0


def bay_posts(wl, P):
    """R72: the posts of a bay whose points are P -> polygons, each square to the leg it starts (the last: ends)"""
    s = bay_post(wl)
    out = []
    for i, p in enumerate(P):
        p0, p1 = (P[i], P[i + 1]) if i + 1 < len(P) else (P[i - 1], P[i])
        d = math.dist(p0, p1)
        u = 0.0 if i + 1 < len(P) else d
        out.append(seg_rect(p0, p1, s, a=u - s / 2, b=u + s / 2))
    return out


def bay_lines(tb):
    """R72: the most lines a bay's band holds, WIN_STEP hair widths apart (3 at most)"""
    return max(2, min(3, 1 + int((tb - 1) // (WIN_STEP * _HAIR))))


def window_look(rnd):
    """spec_simulator_windows: the look of the windows of a plan -- one of the four types"""
    typ = rnd.choices(WIN_TYPES, WIN_TYPES_W)[0]
    look = {"type": typ, "k": 3, "inset": None, "face": 0, "rims": True, "ends": False, "boss": False,
            "bhollow": False, "sill": False, "sunk": False, "thick": False, "knots": False, "dash": False,
            "mull": 0, "mbox": False, "wide": 0.0, "balcony": rnd.random() < P_WIN_BALCONY}  # R47
    if typ == 1:  # the faces and a middle that differs: a bar (R75), a knotted hair line, a dashed line
        mid = rnd.choices(("bar", "knots", "dash"), WIN1_MID_W)[0]
        look.update(thick=mid != "dash", knots=mid == "knots", dash=mid == "dash")
    elif typ == 2:  # the two faces alone
        look["k"] = 2
    elif typ == 3 and rnd.random() < P_WIN3_UNEVEN:  # the faces and an inner group, wide paper at each face
        look["k"] = rnd.choices((2, 3), WIN3_INNER_W)[0]
        look["r"] = rnd.uniform(*WIN3_GAP)
        look["inset"] = 0.0  # an inner band between the faces, centred, labelled face to face
        look["uneven"] = True
    elif typ == 3:  # equal lines, flush
        look["k"] = rnd.choices((3, 4, 5), WIN3_LINES_W)[0]
        if rnd.random() < P_WIN3_WIDE:  # R22, G63: in a thin wall, a box wider than the wall
            look["wide"] = rnd.uniform(*WIN3_WIDE_T)
    elif typ == 4:  # a band narrower than the gap
        look["k"] = rnd.choices((2, 3), WIN4_LINES_W)[0]
        look["inset"] = rnd.uniform(*WIN_INSET_W)
        look["face"] = rnd.choice([-1, 1]) if rnd.random() < P_WIN_TO_FACE else rnd.uniform(-1.0, 1.0)
        look["rims"] = rnd.random() < P_WIN_RIMS
        look["boss"] = rnd.random() < P_WIN_BOSS
        look["bhollow"] = look["boss"] and rnd.random() < WIN_BOSS_HOLLOW  # the frame blocks as outlined boxes
        look["sill"] = look["rims"] and rnd.random() < P_WIN_SILL  # the sill box, with the faces drawn across
        look["sunk"] = rnd.random() < P_WIN_SUNK  # R66: the band's frame runs into the wall ends
        if look["rims"] and not look["boss"]:  # the faces go on, nothing of its own make: off the axis, else type 3
            look["face"] = rnd.choice([-1, 1])
    if typ in (3, 4) and not look.get("uneven"):
        look["ends"] = rnd.random() < P_WIN_ENDS
        mull = rnd.random() < P_WIN_MULLION  # R48: the joints of types 3 and 4
        look["mull"] = rnd.uniform(*WIN_MULL_STEP) if mull else 0  # the section, in wall thicknesses
        look["mbox"] = mull and rnd.random() < P_MULLION_BOX
    return look


def draw_thick_window(img, wl, a, b, ink, rnd, look, solid=None):
    """R75: a hair line along each face across the gap, one solid line WIN_THICK_W of the thickness between them, its
    middle within WIN_THICK_OFF of the thickness off the axis, a face line thick at least, two hair
    widths of paper to each face line kept;
    knots on it by the look; solid: the ink of the thick line and its knots (R78: it may be the walls' ink, the face
    lines take the window's). Kept in wl.thick[(a, b)] = (middle, width) for R28 and the image entry"""
    t = wl.t
    solid = ink if solid is None else min(ink, solid)
    h = t / 2  # R81 (amended): the face lines on the faces
    for q in (-h, h):
        hair_line(img, at(wl.p0, wl.p1, a, q), at(wl.p0, wl.p1, b, q), ink, _HAIR)
    w = _HAIR if look.get("knots") else max(_HAIR, rnd.uniform(*WIN_THICK_W) * t)  # type 1: a knotted hair line, else the bar
    c = rnd.uniform(-WIN_THICK_OFF, WIN_THICK_OFF) * t
    room = h - _HAIR / 2 - (WIN_STEP - 1) * _HAIR  # from the axis to the paper kept at a face line
    wmin = _HAIR  # never thinner than the face lines
    w = max(wmin, min(w, 2 * (room - abs(c))))
    if abs(c) + w / 2 > room:  # no room for the offset: the line on the axis
        c = 0.0
        w = max(wmin, min(w, 2 * room))
    cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, t, a=a, b=b, n0=c - w / 2, n1=c + w / 2))], solid, cv2.LINE_AA)
    n, ks = 0, 0.0
    if look.get("knots"):
        L = b - a
        lo_, hi_ = (math.log(v) for v in WIN_THICK_KNOT_STEP)
        step = max(6 * w, math.exp(rnd.uniform(lo_, hi_)) * t)  # the frames of real windows: any period
        n = max(1, int(round(L / step)) - 1)  # equal sections, as many as the period gives, one knot at least (A9)
        ks = max(rnd.uniform(1.8, 2.6) * w, 3 * _HAIR, 0.25 * t)  # a knot seen as one (A9: about a quarter of the wall)
        ks = max(w, min(ks, 2 * (h - _HAIR / 2 - _HAIR - abs(c))))  # paper to the face lines kept around a knot
        dot = rnd.random() < 0.5
        for j in range(n):
            s_ = a + L * (j + 1) / (n + 1)
            if dot:
                cv2.circle(img, ipoly([at(wl.p0, wl.p1, s_, c)])[0], max(1, int(round(ks / 2))), solid, -1, cv2.LINE_AA)
            else:
                cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, t, a=s_ - ks / 2, b=s_ + ks / 2,
                                                  n0=max(-h, c - ks / 2), n1=min(h, c + ks / 2)))], solid, cv2.LINE_AA)
    if not hasattr(wl, "thick"):
        wl.thick = {}
    wl.thick[(a, b)] = (c, w, n, ks if n else 0.0)


def window_mullions(L, look, band, t=0.0):
    """R48: the mullions a window of length L takes -- by its length, a section of the look's thicknesses (6 px at least); none on
    a one-line window; R80: sections of WIN_MULL_SEC thicknesses t at least"""
    if band[2] < 2 or (band[2] == 2 and band[1] - band[0] >= t - 1e-6) or look.get("type", 3) not in (3, 4) or look.get("uneven"):
        return 0  # R80, R82: none on the edges alone; joints of types 3 and 4 only
    if not look.get("mull"):
        return 0
    if look.get("mush") and band[1] - band[0] >= t - 1e-6:
        return 0  # spec_simulator_windows, mush windows: a joint across the whole gap is a pier (the author, 2026-12-16)
    n = int(round(L / max(6.0, look["mull"] * t))) - 1  # a long window is assembled: joints by its length (2026-12-10)
    return max(0, min(n, int(L // max(6.0, WIN_MULL_SEC * t)) - 1))


def win_lines_cap(ts, t):
    """how it looks (back 2026-12-10, the author: the lines as they were): the most lines (edges counted) the windows
    of a wall ts px thick at the network's input take: 2, or as many as the look draws, by the shares of
    WIN_LINES_P; the dice is the wall's own (t, its thickness in the drawing)"""
    if ts < WIN_LINES_T[0]:
        return 2
    p3, _ = WIN_LINES_P[sum(ts >= x for x in WIN_LINES_T) - 1]
    u = (t * 7919.0137) % 1.0
    return 99 if u < p3 else 2  # the third line dealt; the fourth and fifth are the looks' (p4: the real, not dealt)


def window_band(t, look):
    """how it looks: the band of _window_band() with no more lines than the real take in a wall of this thickness at
    the network's input (win_lines_cap(): two, or as the look draws them); the look's lines given up one by one"""
    if look.get("thick") and t >= WIN_THICK_T * LW:
        return _window_band(t, look)
    if wide_wall(t, look):  # R22, G63: the lines of the box, as many as it holds
        return _window_band(t, look)
    cap, lk = win_lines_cap(t * _TSCALE, t), dict(look)
    if pale_wall(t):  # 2026-12-10: drawn pale there (draw_window()), lines kept
        cap = 99
    while True:
        band = _window_band(t, lk)
        if band_lines(t, band) <= cap:
            return band
        if lk["k"] > 2:
            lk["k"] -= 1
        elif lk.get("type") == 4 or lk.get("uneven"):
            lk["type"], lk["uneven"], lk["k"] = 2, False, 2  # an inset band gives up last: two flush lines
        else:
            return band


def _window_band(t, look):
    """spec_simulator_windows: (n0, n1, k) -- the band across a wall of thickness t where the k lines of a window run;
    flush (the faces among them, labelled face to face) for types 1, 2, 3 and 5, a band narrower than the wall for
    type 4 (the faces, if drawn, outside it). The lines stay WIN_STEP hair widths apart at least: fewer of them on a
    thin wall, never under three outside a thin wall; a type that has no room falls to the equal lines of type 3"""
    typ = look.get("type", 3)
    e = WIN_STEP * _HAIR
    most = max(2, 1 + int((t - 1) // e))  # equal lines that fit face to face ...
    # ... but never two flush lines outside a thin wall: that is type 2, found in thin walls alone (2026-12-10: a type
    # 3 window at a shrunk sheet's thick hair fell to two roomy lines); with no paper for three, R86 makes it wall
    most = max(2 if t * _TSCALE < WIN_THIN_T else 3, most)
    if _WIN_CEIL:  # flush lines WIN_STEP_NET apart at the network's input at the sheet's largest scale; two where
        # three do not (the author, 2026-12-10: two lines there, not a wall)
        fit = max(2, max([m for m in range(2, 8) if t / (m - 1) * win_net(_WIN_CEIL) >= WIN_STEP_NET] or [2]))
        most = min(most, fit)
    if typ == 1 and look.get("thick") and t >= WIN_THICK_T * LW:  # R75: the bar or the knotted line between the faces
        return -t / 2, t / 2, 3
    if typ == 1:
        return -t / 2, t / 2, min(3, most)  # the dashed middle (draw_window()); two lines where three do not fit
    if typ == 2 and t * _TSCALE < WIN_THIN_T:  # only in a thin wall
        return -t / 2, t / 2, 2
    if wide_wall(t, look):  # R22, G63: equal lines over a box wider than the thin wall, out past both faces
        w = look["wide"] * t
        fit = max(2, 1 + int((w - 1) // e))
        if _WIN_CEIL:
            fit = min(fit, max([m for m in range(2, 8) if w / (m - 1) * win_net(_WIN_CEIL) >= WIN_STEP_NET] or [2]))
        return -w / 2, w / 2, max(3, min(look["k"], fit))
    if typ in (2, 3) and not look.get("uneven"):
        return -t / 2, t / 2, min(max(3, look["k"]), most)  # most is 2 where three lines keep no paper
    if typ == 3:  # with the wide paper at the faces  # the inner step s_: the paper at each face r steps wide; a thin wall takes fewer lines, less paper
        for m in range(look["k"], 1, -1):
            r = min(look["r"], ((t - 1) / e - (m - 1)) / 2)
            if r >= WIN3_GAP[0]:  # less paper at the faces would be the equal lines of type 3
                w = (m - 1) * (t - 1) / (2 * r + m - 1)
                keep = 1.05 * (m - 1) * WIN_STEP_NET / win_net(_WIN_CEIL) if _WIN_CEIL else 0.0
                if w >= max(WIN_BAND_MIN * LW, keep):  # an inner band of 3 px at least, as every band, and its paper (R81)
                    return -w / 2, w / 2, m
        return -t / 2, t / 2, min(3, most)
    if t * _TSCALE < WIN_THIN_T:  # type 4 never in a thin wall: no room for a sill and a reveal (the author, 2026-12-10)
        return -t / 2, t / 2, min(3, most)
    room = t - 2 * e  # type 4: where its lines may stand, away from the faces
    g = min(look["k"], 1 + int(max(0.0, room) // e))
    keep = 1.05 * (max(g, 2) - 1) * WIN_STEP_NET / win_net(_WIN_CEIL) if _WIN_CEIL else 0.0  # its step
    if g < 2 or room < max(WIN_BAND_MIN * LW, keep):  # no room for a band and its paper: the equal lines of type 3
        return -t / 2, t / 2, min(3, most)
    w = min(room, max(e * (g - 1), WIN_BAND_MIN * LW, look["inset"] * t, keep))
    c = look["face"] * (room - w) / 2
    gaps = (c - w / 2 + t / 2, w / (g - 1), t / 2 - c - w / 2)  # the paper to a face, the step, the paper to the other
    if look["rims"] and max(gaps) <= WIN4_EQUAL * min(gaps):  # with the faces drawn: equal lines flush, type 3 (2026-12-10)
        return -t / 2, t / 2, min(3, most)
    return c - w / 2, c + w / 2, g


def wide_wall(t, look):
    """R22, G63: whether the windows of a wall t px thick are drawn wider than it -- a plan of type 3 that draws them
    so (look["wide"]), and a thin wall"""
    return look.get("type") == 3 and not look.get("uneven") and look.get("wide", 0.0) > 0 and t * _TSCALE < WIN_THIN_T


def window_type(t, look, band):
    """the type a window is drawn as (spec_simulator_windows), whatever its plan's look asked: the one answer for the
    image entry, the pairs and the audit -- type 4 is a window sunk into the gap, nothing across it at the wall's level
    (a band with no faces drawn across, R82); a band narrower than the wall between the faces is type 3 (the author,
    2026-12-15)"""
    n0, n1, k = band
    if look.get("uneven") and k >= 2:
        return 3  # an inner group with wide paper at the faces, labelled face to face
    if n1 - n0 < t - 1e-6:
        return 4 if look["inset"] is not None and not look["rims"] else 3  # draw_window()'s `bare`
    if look.get("type") == 1 and k == 3:
        return 1
    return 2 if k == 2 else 3


def band_lines(t, band):
    """R82: the lines drawn across a window of the band (n0, n1, k): the band's own, plus the two edges when the band
    stands between them (an inset band, the inner lines of a flush one)"""
    n0, n1, k = band
    return k if n0 <= -t / 2 + 1e-6 and n1 >= t / 2 - 1e-6 else k + 2


def window_label(wl, a, b):
    """R45: the label of the window cut [a, b] -- its band plus WIN_MARGIN a side, never past the faces; the whole
    gap while no band is chosen yet (before render()); with a sill box off a face, the figure of the box and the gap
    from it to the band"""
    band = getattr(wl, "win", {}).get((a, b))
    if band is None:
        return seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b)
    if band[1] - band[0] < wl.t - 1e-6 and not getattr(wl, "wfull", False):
        return _band_label(wl, a, b)
    box = getattr(wl, "sillbox", {}).get((a, b))
    if box is not None:  # the author, 2026-12-14: the part past the face is the window's, the label follows it
        sg, q, e, _ = box
        r = np.float32(_window_label(wl, a, b))
        u = np.float32(wl.p1) - np.float32(wl.p0)
        u /= np.linalg.norm(u)
        nv = np.float32([-u[1], u[0]])
        d = r - np.float32(wl.p0)
        s_, n_ = d @ u, d @ nv
        s0, s1 = float(s_.min()), float(s_.max())
        inner = float(n_.min()) if sg > 0 else float(n_.max())  # the band's far edge from the box
        f = sg * wl.t / 2
        e = max(e, 0.0)
        pts = [(s0, inner), (s1, inner), (s1, f), (b + e, f), (b + e, q), (a - e, q), (a - e, f), (s0, f)]
        return [at(wl.p0, wl.p1, s, n) for s, n in pts]
    return _window_label(wl, a, b)


def _band_label(wl, a, b):
    """spec_simulator_windows, a band narrower than the wall (the author, 2026-12-15): the whole gap face to face (never into a niche, R55),
    the band's strip in each wall end a sunk frame takes (R66), the sill box past the face (R45) -> the outline"""
    n0, n1, _ = wl.win[(a, b)]
    lo, hi = -wl.t / 2, wl.t / 2
    f = getattr(wl, "fig", {}).get((a, b))
    if f:
        lo, hi = (lo, f[1]) if f[0] > 0 else (f[1], hi)
    m = min(WIN_MARGIN * LW, (WIN_STEP - 1) * _HAIR / 2)
    b0, b1 = max(lo, n0 - m), min(hi, n1 + m)  # the sunk frame's strip, as the band's label was
    es = getattr(wl, "sunk", {}).get((a, b), 0.0)
    box = getattr(wl, "sillbox", {}).get((a, b))
    sg, q, e = (box[0], box[1], max(box[2], 0.0)) if box is not None else (1, None, 0.0)
    if sg < 0:  # traced with the sill on the side of +n, mirrored back
        lo, hi, b0, b1, q = -hi, -lo, -b1, -b0, None if q is None else -q
    pts = [(a, lo), (b, lo)]
    if es > 0:
        pts += [(b, b0), (b + es, b0), (b + es, b1), (b, b1)]
    pts += [(b, hi)] + ([(b + e, hi), (b + e, q), (a - e, q), (a - e, hi)] if q is not None else []) + [(a, hi)]
    if es > 0:
        pts += [(a, b1), (a - es, b1), (a - es, b0), (a, b0)]
    out = []
    for s_, n_ in pts:
        if not out or abs(out[-1][0] - s_) > 1e-6 or abs(out[-1][1] - sg * n_) > 1e-6:
            out.append((s_, sg * n_))
    return [at(wl.p0, wl.p1, s_, n_) for s_, n_ in out]


def _window_label(wl, a, b):
    """R45: window_label() without the sill box"""
    band = wl.win[(a, b)]
    lo, hi = -wl.t / 2, wl.t / 2
    f = getattr(wl, "fig", {}).get((a, b))
    if f:  # R55: never into the niche
        lo, hi = (lo, f[1]) if f[0] > 0 else (f[1], hi)
    if band[1] - band[0] > wl.t + 1e-6:  # R22, G63: the whole box, out of the wall
        n0, n1 = band[0], band[1]
    elif band[1] - band[0] >= wl.t - 1e-6 or getattr(wl, "wfull", False):  # types 1, 2, 3: the gap, face to face
        n0, n1 = lo, hi
    else:
        m = min(WIN_MARGIN * LW, (WIN_STEP - 1) * _HAIR / 2)  # R82: never as far as the edges
        n0, n1 = max(lo, band[0] - m), min(hi, band[1] + m)
        e = getattr(wl, "sunk", {}).get((a, b), 0.0)  # R66: the frame sunk into the wall ends, whole in the label
        return seg_rect(wl.p0, wl.p1, wl.t, a=a - e, b=b + e, n0=n0, n1=n1)
    return seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=n0, n1=n1)


def draw_balcony(img, wl, a, b, ink, rnd, poly, walls_mask, avoid=None, door=False):
    """R47: a balcony outline off the outer face of a window or a door (the face whose point 3 px off it is outside
    the plan's outline), about as long as the gap, 0.3-1 of its length deep, a cross in P_BALCONY_CROSS of them; not
    drawn over another wall, over avoid (the label of a door that swings out) or off the canvas. Unlabelled. Out of a
    door (door: any but a window) no line crosses the passage: no side along the wall's face, no cross (R54)"""
    L, t = b - a, wl.t
    pg = np.array(poly, np.float32)
    mid = (a + b) / 2
    out = [s for s in (-1, 1)
           if cv2.pointPolygonTest(pg, tuple(float(v) for v in at(wl.p0, wl.p1, mid, s * (t / 2 + 3))), False) < 0]
    if not out:
        return
    s = out[0]
    depth = max(6.0, rnd.uniform(0.3, 1.0) * L)
    e0, e1 = rnd.uniform(-0.1, 0.15) * L, rnd.uniform(-0.1, 0.15) * L
    if door:  # out of a door all of it beyond the passage's clearance (R54): no side inside the gap, deeper than it
        e0, e1 = max(e0, 4.0), max(e1, 4.0)
        depth = max(depth, min(max(CLEAR_MIN * t, CLEAR_DEPTH * L), CLEAR_MAX * SIZE) + 7)  # the second outline 3 px in
    q0, q1 = sorted((s * t / 2, s * (t / 2 + depth)))
    r = seg_rect(wl.p0, wl.p1, t, a=a - e0, b=b + e1, n0=q0, n1=q1)
    inner = seg_rect(wl.p0, wl.p1, t, a=a - e0 + 1, b=b + e1 - 1, n0=q0 + (1.5 if s > 0 else 0),
                     n1=q1 - (0 if s > 0 else 1.5))
    m = np.zeros(walls_mask.shape, np.uint8)
    cv2.fillPoly(m, [ipoly(inner)], 1)
    if avoid is not None:
        sw = np.zeros_like(m)
        cv2.fillPoly(sw, [ipoly(avoid)], 1)
        if (m.astype(bool) & (sw > 0)).any():
            return
    if (m.astype(bool) & (walls_mask > 0)).any() or not np.all((np.float32(r) >= 0) & (np.float32(r) < SIZE)):
        return
    edge = np.zeros_like(m)
    cv2.polylines(edge, [ipoly(r)], True, 1, lw_(3))
    if (not door or avoid is not None) and in_passage(edge):  # R54: a window's or a swing door's balcony keeps out of
        # a passage beside it (a sliding door's own clearance is its: its balcony lies beyond it)
        return
    p = ipoly(r)

    def outline(q):  # the face side (corners 0-1 when the balcony is on +n, 2-3 on -n) left open out of a door
        if not door:
            cv2.polylines(img, [q], True, ink, lw_(1), cv2.LINE_AA)
        else:
            cv2.polylines(img, [q[[1, 2, 3, 0]] if s > 0 else q[[2, 1, 0, 3]]], False, ink, lw_(1), cv2.LINE_AA)

    outline(p)
    if rnd.random() < P_BALCONY_DOUBLE:  # R47: a second outline inside, background as the first
        g = rnd.uniform(1.5, 3.0)
        r2 = seg_rect(wl.p0, wl.p1, t, a=a - e0 + g, b=b + e1 - g, n0=q0 + (g if s > 0 else g),
                      n1=q1 - (g if s > 0 else g))
        outline(ipoly(r2))
    if rnd.random() < P_BALCONY_CROSS and not door:
        cv2.line(img, tuple(int(v) for v in p[0]), tuple(int(v) for v in p[2]), ink, lw_(1), cv2.LINE_AA)
        cv2.line(img, tuple(int(v) for v in p[1]), tuple(int(v) for v in p[3]), ink, lw_(1), cv2.LINE_AA)


def seen_ink(img, wl, a, b, ink, lift=False):
    """R62, R78: the ink of the lines in the gap [a, b] of wl -- never darker than the ink given (the darkest of the
    wall); where the median of the paper there (a floor tone, a tile) is not INK_CONTRAST over it, the paper of the
    gap is lifted to that (lift: the windows; the doors' lines are darkened instead)"""
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b))], 1)
    px = img[m > 0]
    if px.size == 0:
        return ink
    paper = int(np.median(px if px.ndim == 1 else px.mean(axis=1)))
    if paper - INK_CONTRAST >= ink:
        return int(ink)
    if not lift:  # a door's lines (R62): darkened under the paper
        return int(max(0, paper - INK_CONTRAST))
    # R78: never darker than the wall -- the paper of the gap is lifted (the floor stops at the face)
    lift = min(255, int(ink) + INK_CONTRAST)
    img[m > 0] = np.maximum(img[m > 0], lift)
    return int(ink)


SILL_CLEAN = 50  # the sill box's strip: no pixel this much darker than its brightest (a line, a letter, a wall there)


def sill_clean(img, wl, s0, s1, q0, q1):
    """spec_simulator_windows (2026-12-15): the strip of a sill box, s0..s1 along wl, from the face q0 to its line q1,
    2 px round it, holds no line, letter or wall -- clean paper or an even floor (a box over a room's furniture ran its
    line on past the window's label)"""
    lo, hi = sorted((q0, q1))
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=s0 - 2, b=s1 + 2, n0=lo + (1 if q0 < q1 else -2),
                                    n1=hi + (2 if q0 < q1 else -1)))], 1)
    v = img[m > 0]
    return v.size > 0 and int(v.min()) > int(np.percentile(v, 95)) - SILL_CLEAN


def mush_look(look):
    """spec_simulator_windows, mush windows (the author, 2026-12-16): a mush window never has a dark frame -- the look
    of its plan with no sill box and no frame sunk into the wall ends; the frame blocks at its ends and the joints
    inside a band narrower than the wall stay, parts of the window made mush with it, while a joint across the whole
    gap is a pier and never drawn (window_mullions()); a band thicker than its wall stays, made mush whole"""
    return dict(look, sill=False, sunk=False, mush=True)


def mush_degree(rnd):
    """spec_simulator_windows, mush windows (the author, 2026-12-16): the madness of a plan's draughtsman, 0 light
    (M02) to 1 heavy (M03), the light more often"""
    return rnd.random() ** WIN_MUSH_POW


def _by(pair, deg):
    return pair[0] + deg * (pair[1] - pair[0])


def window_mush(img, before, wl, a, b, fill, deg):
    """spec_simulator_windows, mush windows (the author, 2026-12-16): the window drawn in the gap [a, b] of wl made
    over by the plan's degree `deg` (mush_degree()) -- blurred by WIN_MUSH_BLUR px (a third of the step of its lines at
    most, so that the stripes stay), its lines WIN_MUSH_LINES levels under the paper between them after the blur and
    never under the walls' fill, the gap WIN_MUSH_WAY (WIN_MUSH_WAY_SOLID by black walls) of the way from the walls' fill to the tone round the window on
    average (the paper, or a toned floor: P249, P253);
    what the window drew past its gap and label taken back to `before`, the sheet before it was drawn -> the grey
    between the lines"""
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b))], 1)
    cv2.fillPoly(m, [ipoly(window_label(wl, a, b))], 1)  # a band wider than the wall: the gap and its label
    past = (img != before) & (m == 0)
    img[past] = before[past]
    ys, xs = np.nonzero(m)
    if xs.size == 0:
        return None
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    box, mb = img[y0:y1, x0:x1].astype(np.float32), m[y0:y1, x0:x1].astype(np.float32)
    paper = float(WIN_PAPER_TONE)
    sur = window_round(before, m, fill)  # the tone round the window: the paper, or a floor (the author, 2026-12-16)
    lo = float(box[mb > 0].min())
    ink = np.clip((paper - box) / max(paper - lo, 1.0), 0.0, 1.0) * mb  # 1 a line, 0 the paper, the gap alone
    n0, n1, k = wl.win.get((a, b), (0.0, wl.t, 2))
    step = abs(n1 - n0) / max(k - 1, 1) * _TSCALE if k > 1 else wl.t * _TSCALE
    sig = max(0.3, min(_by(WIN_MUSH_BLUR, deg), step / 3.0)) / max(_TSCALE, 1e-6)  # in the sheet's px
    blur = cv2.GaussianBlur(ink, (0, 0), sig) / np.maximum(cv2.GaussianBlur(mb, (0, 0), sig), 1e-3)
    v = blur[mb > 0]
    q0, q1 = float(np.percentile(v, 5)), float(np.percentile(v, 95))
    blur = np.clip((blur - q0) / max(q1 - q0, 1e-3), 0.0, 1.0)  # 0 the paper between the lines, 1 a line's core
    mean, at = float(blur[mb > 0].mean()), fill + _by(WIN_MUSH_WAY if fill >= GREY_MIN else WIN_MUSH_WAY_SOLID, deg) * (sur - fill)  # the gap's mean
    c = min(_by(WIN_MUSH_LINES, deg), (at - fill) / max(1.0 - mean, 1e-3))  # its lines never under the walls' fill
    grey = float(min(at + c * mean, max(sur, at + 5.0), paper - 5.0))
    out = np.clip(grey - c * blur, 0, 255)
    img[y0:y1, x0:x1][mb > 0] = out[mb > 0].astype(np.uint8)
    return grey


def window_round(before, m, fill, ring=4):
    """spec_simulator_windows, mush windows: the tone round a window (its gap and label, the mask m) in the sheet
    `before` it was drawn -- the median of a ring of `ring` px round it, the wall left out (WIN_MUSH_ROUND over its fill
    at least): the paper, or the floor of a toned room; the paper where the ring holds nothing else"""
    d = cv2.dilate(m, np.ones((2 * ring + 1, 2 * ring + 1), np.uint8))
    v = before[(d > 0) & (m == 0)].astype(np.float32)
    v = v[v >= fill + WIN_MUSH_ROUND]
    return float(np.median(v)) if v.size else float(WIN_PAPER_TONE)


def window_paper(img, wl, a, b, ink, n0=None, n1=None):
    """R83 (2026-12-10): the gap [a, b] of wl cleared to the sheet's paper (WIN_PAPER_TONE) from face to face (or
    across n0..n1, a box wider than the wall: R22, G63), no floor tone under it; the ink kept at most WIN_BG_OVER under
    the paper -> (the ink, the paper)"""
    paper = int(WIN_PAPER_TONE)
    ink = int(min(ink, paper - WIN_BG_OVER))
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=n0, n1=n1))], 1)
    img[m > 0] = paper
    return ink, paper


def draw_window(img, wl, a, b, ink, rnd, look, band, solid=None):
    """R45: k parallel lines along the band (n0, n1) from jamb to jamb; by the look, lines across the band at its
    ends, ink blocks of the frame at the ends of an inset band, the faces of the wall over the gap where the band
    leaves them paper, a sill line off one face (the last two outside the label). The jambs belong to the wall."""
    t, (n0, n1, k) = wl.t, band
    h = t / 2  # R81 (amended): a line on a face straddles it
    bare = look["inset"] is not None and n1 - n0 < t and not look["rims"]  # R82: the band alone -- type 4, the window sunk into the gap
    wide = n1 - n0 > t + 1e-6  # R22, G63: a box out past both faces
    ink, paper = window_paper(img, wl, a, b, ink, *((n0, n1) if wide else ()))  # R62, R78, R83: the walls' ink on the sheet's paper
    if not (look.get("thick") and t >= WIN_THICK_T * LW) and pale_wall(t):
        ink = int(paper - rnd.uniform(*WIN_PALE_UNDER))  # pale windows: the lines much paler than the wall
        if not hasattr(wl, "pale"):
            wl.pale = set()
        wl.pale.add((a, b))
    if not hasattr(wl, "sillbox"):
        wl.sillbox = {}
    wl.sillbox.pop((a, b), None)  # drawn anew: the box of this drawing alone (window_label())
    if look.get("thick") and t >= WIN_THICK_T * LW:  # R75
        draw_thick_window(img, wl, a, b, ink, rnd, look, solid)
        return

    def line(s0, q0, s1, q1, wmin=0.0):
        q0, w0 = on_pixels(wl, q0)
        q1, w1 = on_pixels(wl, q1)
        w = max(w0, w1)
        if wmin > w:  # docs/adr/0026: thicker, a line on a face inward (the window inside its gap)
            q0 -= (wmin - w) / 2 * float(np.sign(q0)) if abs(q0) >= lo_band - 1e-6 else 0.0
            q1 -= (wmin - w) / 2 * float(np.sign(q1)) if abs(q1) >= lo_band - 1e-6 else 0.0
            w = wmin
        hair_line(img, at(wl.p0, wl.p1, s0, q0), at(wl.p0, wl.p1, s1, q1), ink, w)  # R63: _HAIR px of ink

    lo_, hi_ = (n0, n1) if wide else (-h, h)
    qs = [0.0] if k == 1 else [min(hi_, max(lo_, n0 + (n1 - n0) * j / (k - 1))) for j in range(k)]
    lo_band = min(abs(lo_), abs(hi_)) - _HAIR  # a line this far off the axis stands on a face (or the band's edge)
    step = max([qs[j + 1] - qs[j] for j in range(len(qs) - 1)] or [0.0])
    wgap = step / (1.0 + WIN_GAP_MAX)  # docs/adr/0026: paper = step - w <= WIN_GAP_MAX * w
    if not hasattr(wl, "wlw"):
        wl.wlw = {}
    wl.wlw[(a, b)] = wgap  # drawn: its lines' width for the audit (wins "lw")
    for q in qs:
        if (look.get("dash") or look.get("thick")) and k == 3 and q == qs[1]:  # type 1: the dashed middle (G14), a bar's wall too thin
            dl, gl = max(3.0, WIN_DASH[0] * t), max(2.0, WIN_DASH[1] * t)
            s_ = a + rnd.uniform(0, gl)
            while s_ < b:
                line(s_, q, min(b, s_ + dl), q, wgap)
                s_ += dl + gl
            continue
        line(a, q, b, q, wgap)
    fig = getattr(wl, "fig", {}).get((a, b))
    if look.get("sunk") and k > 1 and n1 - n0 < t and not fig:  # R66: sunk into both wall ends
        e = rnd.uniform(*WIN_SUNK_DEPTH) * t
        ends = [c for c in wl.cuts if c[:2] != (a, b)]
        left = a - max([c[1] for c in ends if c[1] <= a] + [0.0])
        right = min([c[0] for c in ends if c[0] >= b] + [wl.len]) - b
        if min(left, right) >= e + t:
            if not hasattr(wl, "sunk"):
                wl.sunk = {}
            wl.sunk[(a, b)] = e  # the label takes the frame in the wall ends (A12)
            bw = n1 - n0
            sb = 0.5 * bw
            for s0, s1, sq, bx in ((a - e, a, (a - e, a - e + bw), (a - e + bw, a - e + bw + sb)),
                                   (b, b + e, (b + e - bw, b + e), (b + e - bw - sb, b + e - bw))):
                cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, t, a=s0, b=s1, n0=n0, n1=n1))], 255, cv2.LINE_AA)
                hair_poly(img, seg_rect(wl.p0, wl.p1, t, a=sq[0], b=sq[1], n0=n0, n1=n1), ink, _HAIR)
                m_ = (n0 + n1) / 2
                hair_poly(img, seg_rect(wl.p0, wl.p1, t, a=bx[0], b=bx[1], n0=m_ - sb / 2, n1=m_ + sb / 2), ink, _HAIR)
            for q in qs:
                line(a - e + bw + sb, q, a, q)
                line(b, q, b + e - bw - sb, q)
    # R82 (amended): an inset band alone -- no faces across the gap, no sill line; a band of two lines always
    if bare:
        if not hasattr(wl, "bare"):
            wl.bare = set()
        wl.bare.add((a, b))
    if k > 1 and not bare and not wide:  # R82: the edges, the sill and the outer face, across the gap; outside the label of a band
        for f in (-h, h):
            if min(abs(f - q) for q in qs) >= 1.5:
                if fig and (f > 0) == (fig[0] > 0):  # R55: the niche's face, its whole width (the wide sill)
                    line(a - fig[2], f, b + fig[3], f)
                else:
                    line(a, f, b, f)
    if k > 1 and look["ends"]:
        for s in (a, b):
            line(s, qs[0], s, qs[-1])
    if k > 1 and look["boss"] and n1 - n0 < t:  # on a flush band a block would be the wall going on
        hollow = look.get("bhollow") and qs[-1] - qs[0] >= 3 * _HAIR  # a box with paper inside, else a block
        bl = min(0.2 * (b - a), max(3.0, qs[-1] - qs[0])) if hollow else min(0.15 * (b - a), max(1.5, 0.6 * (n1 - n0)))
        for s0, s1 in ((a, a + bl), (b - bl, b)):
            r_ = seg_rect(wl.p0, wl.p1, t, a=s0, b=s1, n0=qs[0], n1=qs[-1])
            if hollow:
                cv2.fillPoly(img, [ipoly(r_)], paper, cv2.LINE_AA)
                hair_poly(img, r_, ink, _HAIR)
            else:
                cv2.fillPoly(img, [ipoly(r_)], ink, cv2.LINE_AA)
    m = window_mullions(b - a, look, band, t)  # R48, R80: across the band, inside the label
    if m:
        sec = (b - a) / (m + 1)
        for j in range(1, m + 1):
            s = a + j * sec + rnd.uniform(-0.05, 0.05) * sec
            if look["mbox"]:
                g = min(rnd.uniform(2.0, 5.0), MULLION_BOX_SEC * sec)  # R80
                rr = seg_rect(wl.p0, wl.p1, t, a=s - g / 2, b=s + g / 2, n0=qs[0], n1=qs[-1])
                hair_poly(img, rr, ink, _HAIR)
            else:
                g = rnd.uniform(1.5, 3.0)
                for u in (s - g / 2, s + g / 2):
                    line(u, qs[0], u, qs[-1])
    if look["sill"] and not bare:  # R45 (2026-12-10): a box of hair lines off one face, past the jambs a little
        sg = rnd.choice([-1, 1])
        q = sg * (t / 2 + max(2.0 * _HAIR, rnd.uniform(*WIN_SILL_DEPTH) * t))
        e = rnd.uniform(0.0, WIN_SILL_OVER) * t
        if not sill_clean(img, wl, a - e, b + e, sg * h, q):
            return  # spec_simulator_windows, the sill box: on clean paper or an even floor alone (2026-12-15)
        line(a - e, q, b + e, q)
        for s in (a - e, b + e):
            line(s, sg * t / 2, s, q)
        face = k > 1 and not wide and min(abs(sg * h - q_) for q_ in qs) >= 1.5  # its face line drawn across the gap
        wl.sillbox[(a, b)] = (sg, q + sg * 1.0, e + 1.0, 1 + face)  # labelled with the window, its lines whole in it


def pieces_at_windows(img, walls, gap_mask, poly, rnd):
    """R53: AT_WIN_TOILET of the small windows of the outer walls (axis-aligned) get a toilet right against them inside,
    0-2 px off the face, AT_WIN_TOILET_BIG of the larger ones a toilet of its own size anywhere along them; of the rest AT_WIN_OUT a furniture symbol pressed to the outer face, 0-4 px off it,
    AT_WIN_OUT_ALONG of the window long. On free paper only (as R50), unlabelled -> how many drawn"""
    forbid = _glued_forbid(walls, gap_mask)
    pg = np.array(poly, np.float32)
    ink = rnd.randint(max(60, _WLOOK["ink"] + 40), 170) if rnd.random() < 0.7 else _WLOOK["ink"]
    drawn = 0
    for wl in walls:
        if not wl.outer or wl.pillar or is_tilted(wl.p0, wl.p1):
            continue
        for a, b, kind, *_ in wl.cuts:
            if kind != "window":
                continue
            h, mid = wl.t / 2, (a + b) / 2
            out = [s for s in (-1, 1) if cv2.pointPolygonTest(
                pg, tuple(float(v) for v in at(wl.p0, wl.p1, mid, s * (h + 3))), False) < 0]
            if len(out) != 1:
                continue
            if b - a <= AT_WIN_SMALL * SIZE and rnd.random() < AT_WIN_TOILET:  # a toilet under a small window
                sgn, what = -out[0], "toilet"
                along = max(8.0, (b - a) * rnd.uniform(0.6, 1.1))
                depth = along * rnd.uniform(1.4, 1.9)
                gap = rnd.choice([0, 0, 1, 2]) + (WIN_STEP - 1) * _HAIR  # R53 (2026-12-09): paper to the window's line
                s0 = mid - along / 2 + rnd.uniform(-0.15, 0.15) * (b - a)
            elif b - a > AT_WIN_SMALL * SIZE and rnd.random() < AT_WIN_TOILET_BIG:  # a toilet at a larger window
                sgn, what = -out[0], "toilet"
                along = _FURN_SIZE["toilet"][0] * PX * rnd.uniform(0.9, 1.2)
                depth = along * rnd.uniform(1.4, 1.9)
                gap = rnd.choice([0, 0, 1, 2]) + (WIN_STEP - 1) * _HAIR  # R53 (2026-12-09): paper to the window's line
                s0 = rnd.uniform(a, max(a, b - along))
            elif rnd.random() < AT_WIN_OUT:  # a piece outside, at the outer face
                sgn, what = out[0], rnd.choice(AT_WIN_KINDS)
                along = (b - a) * rnd.uniform(*AT_WIN_OUT_ALONG)
                depth = max(8.0, along * rnd.uniform(0.3, 0.8))
                gap = rnd.choice([0, 0, 1, 2, 3, 4]) + (WIN_STEP - 1) * _HAIR
                s0 = mid - along / 2 + rnd.uniform(-0.2, 0.2) * (b - a)
            else:
                continue
            short = max(8.0, 2 * _WLOOK["t_med"])  # R10: the short side two median thicknesses at least
            s0 -= (max(along, short) - along) / 2  # widened about the same middle
            along, depth = max(along, short), max(depth, short)
            # checked from 5 px off the face: a window's sill line and its face lines (R45) lie closer, and a piece
            # stands over them as it stands over the sill of a real window
            m = _glued_place(img, forbid, wl, s0, along, sgn, depth + gap + 1, start=5.0)
            if m is None:
                continue
            P = _symbol(what, along, depth, ink, rnd)  # the back at the top, against the wall
            if solid_stroke(P, _WLOOK["t_med"]):  # R1
                continue
            nx, ny = (lambda p, q: (p[0] - q[0], p[1] - q[1]))(at(wl.p0, wl.p1, mid, sgn), at(wl.p0, wl.p1, mid))
            P = np.rot90(P, 2 if ny < -0.5 else 0 if ny > 0.5 else 1 if nx > 0.5 else 3)
            c0 = at(wl.p0, wl.p1, s0, sgn * (h + gap))
            c1 = at(wl.p0, wl.p1, s0 + along, sgn * (h + gap + depth))
            X, Y = int(round(min(c0[0], c1[0]))), int(round(min(c0[1], c1[1])))
            ph, pw = P.shape
            if X < 2 or Y < 2 or X + pw > CW - 2 or Y + ph > CH - 2:
                continue
            np.minimum(img[Y:Y + ph, X:X + pw], P, out=img[Y:Y + ph, X:X + pw])
            forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
            _look("wall")
            drawn += 1
    return drawn


def face_lines(img, walls, poly, ink, rnd):
    """docs/adr/0006 R69: on FACE_LINE_WALLS straight outer walls with two windows or more (and no other cut but plain
    empty gaps) 1-2 hair lines along the outer face, WIN_STEP - 1 .. WIN_STEP + 2 hair widths off it, WIN_STEP apart, from the first window to the last, each
    end run on to the wall's end in half of them; unlabelled -> how many walls"""
    pg = np.array(poly, np.float32)
    cand = [wl for wl in walls if wl.outer and not wl.pillar and not is_tilted(wl.p0, wl.p1)
            and sum(c[2] == "window" for c in wl.cuts) >= 2
            and all(c[2] == "window" or (c[2] == "empty" and c[4] == 1) for c in wl.cuts)]  # R54: none over a passage
    rnd.shuffle(cand)
    done = 0
    for wl in cand[:rnd.randint(*FACE_LINE_WALLS)]:
        q = at(wl.p0, wl.p1, wl.len / 2, wl.t / 2 + 3)
        sgn = 1 if cv2.pointPolygonTest(pg, (float(q[0]), float(q[1])), False) < 0 else -1
        if any(box[0] == sgn for box in getattr(wl, "sillbox", {}).values()):
            continue  # a sill box on the outer face: the line would run through it, inside the window's label (2026-12-15)
        wins = [c for c in wl.cuts if c[2] == "window"]
        s0 = -wl.e0 if rnd.random() < 0.5 else wins[0][0]
        s1 = wl.len + wl.e1 if rnd.random() < 0.5 else wins[-1][1]
        off = rnd.uniform(WIN_STEP - 1, WIN_STEP + 2) * _HAIR  # R69 (2026-12-09): two hair widths of paper to the window
        for j in range(rnd.choice([1, 2])):
            d = sgn * (wl.t / 2 + 0.5 + off + WIN_STEP * j * _HAIR)
            cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, d)])[0], ipoly([at(wl.p0, wl.p1, s1, d)])[0], ink, _HAIR,
                     cv2.LINE_AA)
        done += 1
    return done


def on_pixels(wl, q):
    """a window's line on the pixels of the network's input (2026-12-10): the line q px off the axis of a straight
    wall, _HAIR wide, moved and widened to cover whole pixels there -> (q, its width in drawing px); a tilted wall's
    as drawn"""
    if not _GX or is_tilted(wl.p0, wl.p1):
        return q, _HAIR
    u = unit((wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1]))
    if abs(u[0]) >= abs(u[1]):  # along x: the line is a row, y = p0.y + u0 * q
        base, sg, g = wl.p0[1], (1.0 if u[0] > 0 else -1.0), _GY
    else:  # along y: x = p0.x - u1 * q
        base, sg, g = wl.p0[0], (-1.0 if u[1] > 0 else 1.0), _GX
    e = base + sg * q + 0.5  # the line's middle in pixel-edge coordinates of the drawing
    m0 = round((e - _HAIR / 2) * g)
    m1 = max(m0 + 1, round((e + _HAIR / 2) * g))
    return ((m0 + m1) / (2 * g) - 0.5 - base) * sg, (m1 - m0) / g


def win_net(f):
    """the factor from the drawing to the network's input at the sheet's factor f (a big sheet shrunk to SIZE, a small
    one as it is)"""
    return min(f, _NET_CAP) if _NET_CAP else f


def window_need(wl, n0, n1, k, hair):
    """dense windows (2026-12-10): the factor from the drawing to the network's input that puts the lines of a band
    WIN_STEP_NET apart (hair: kept for the callers)"""
    h = wl.t / 2  # the lines stand where draw_window() puts them: a face line on the face
    step = ((n1 - n0) if n1 - n0 > wl.t + 1e-6 else (min(n1, h) - max(n0, -h))) / (k - 1)  # R22, G63: the box's own
    return WIN_STEP_NET / step if step > 0 else float("inf")


WIN_LIGHT_OVER = 40.0  # spec_simulator_windows, the whole opening lighter than the wall: the light part of a window's
# profile this many levels over the wall's


def window_breaks(gap, walls):
    """spec_simulator_windows, the whole opening lighter than the wall -> (the light_mean() of the window's profile
    across the gap (profile_at()), the wall's -- the darkest of the profiles across the wall's body beside it (walls)
    --, the plain mean of the window's profile, the wall's -- the lightest of them) when the light part is not
    WIN_LIGHT_OVER over the wall's or the plain mean not over the wall's, equal too; else None"""
    o, w = light_mean(gap), min(light_mean(p) for p in walls)
    mo, mw = float(gap.mean()), max(float(p.mean()) for p in walls)
    return (o, w, mo, mw) if o < w + WIN_LIGHT_OVER or mo <= mw else None


WIN_SEEN_PROM = 20  # spec_simulator_windows, paper between the lines (the author, 2026-12-15): a line is seen where
# the profile at the network's input stands this many levels under the paper on both sides of it ...
WIN_SEEN_APART = 1.0  # ... two minima nearer than this many px there are one line


def seen_lines(pr, step):
    """the lines of a profile across a window (step: px of the network's input a point): its minima standing
    WIN_SEEN_PROM under the paper on both sides -- on one side at an end of it, past a face lies the floor or the wall --,
    two nearer than WIN_SEEN_APART one -> how many"""
    out, n = [], len(pr)
    for i in range(n):
        if (i and pr[i - 1] <= pr[i]) or (i + 1 < n and pr[i + 1] < pr[i]):
            continue
        j, lp = i - 1, pr[i]
        while j >= 0 and pr[j] >= pr[i]:
            lp, j = max(lp, pr[j]), j - 1
        j, rp = i + 1, pr[i]
        while j < n and pr[j] >= pr[i]:
            rp, j = max(rp, pr[j]), j + 1
        end = 1.0 / step  # within a px of an end: one side
        prom = rp - pr[i] if i < end else lp - pr[i] if i > n - 1 - end else min(lp, rp) - pr[i]
        if prom < WIN_SEEN_PROM:
            continue
        if out and (i - out[-1]) * step < WIN_SEEN_APART:
            if pr[i] < pr[out[-1]]:
                out[-1] = i
            continue
        out.append(i)
    return len(out)


def window_unseen(img, wl, a, b):
    """spec_simulator_windows -- the whole opening lighter than the wall (window_breaks(), against the wall's body
    beside it; no wall beside it: not measured) and paper between the lines (seen_lines(): as many seen as drawn) --:
    does the window [a, b] just drawn on img break either, measured as the network sees it: the drawing round the
    window taken to the sheet (_F, the linear resample where it is raised) and the sheet to the network's input
    (_TSCALE), both resamples blurring the lines"""
    n0, n1, k = wl.win[(a, b)]
    span = max(wl.t, n1 - n0)  # a band wider than the wall reaches past its faces
    st = wall_stretches(wl, a, b)
    reach = max([b + 1] + [s1 for _, s1 in st]), min([a - 1] + [s0 for s0, _ in st])
    box = np.float32([at(wl.p0, wl.p1, s, q) for s in reach for q in (-span, span)])
    x0, y0 = np.maximum(np.floor(box.min(0)).astype(int) - 4, 0)
    x1, y1 = np.ceil(box.max(0)).astype(int) + 5
    crop = img[y0:y1, x0:x1]
    if crop.size == 0:
        return False
    f, g = _F, _TSCALE
    sheet = cv2.resize(crop, (max(1, round(crop.shape[1] * f)), max(1, round(crop.shape[0] * f))),
                       interpolation=cv2.INTER_LINEAR if f >= 1 else cv2.INTER_AREA)
    net = cv2.resize(sheet, (max(1, round(crop.shape[1] * g)), max(1, round(crop.shape[0] * g))),
                     interpolation=cv2.INTER_AREA) if g < f else sheet
    o = np.float64([x0, y0])
    p0, p1 = np.float64(wl.p0) - o, np.float64(wl.p1) - o
    if seen_lines(profile_at(net, cross_points(g, p0, p1, a, b, span)), 0.25) < k:
        return True
    if not st:
        return False
    gap = profile_at(net, cross_points(g, p0, p1, a, b, wl.t))
    beside = [profile_at(net, cross_points(g, p0, p1, s0, s1, wl.t)) for s0, s1 in st]
    return window_breaks(gap, beside) is not None


def pale_wall(t):
    """pale windows (2026-12-10, the originals L01-L12): whether the windows of a wall t px thick in the drawing are
    drawn pale (draw_window()) -- the wall's own dice against the plan's share; the cap of the lines does not hold
    for them"""
    return _PALE_SHARE > 0.0 and (t * 7919.0137 + 0.37) % 1.0 < _PALE_SHARE

