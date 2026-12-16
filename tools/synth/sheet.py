"""
=== panedrone: part of the synthetic plan generator (tools/synth_plans.py) -- the sheet: rendering one plan, colour, the sheet in the air, the scale of the resample, the labels, the set and its preview.

Not a module of its own: tools/synth_plans.py runs every part of tools/synth/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

PAR_MIN_PLANS = 50  # generate(): a pool of processes only from this many plans a process (a test set is drawn here)


# docs/adr/0006 R28 (the author, 2026-12-16): the sheet's long side in this range, no thresholds; over the network's
# input the plan is drawn at that size (R94), never a stretched drawing (the short side 320-1280 before) ...
SHEET_LONG = (320, 2048)  # the author, 2026-12-16: the miniatures too (640 the same day before)
SHEET_MEDIAN = 1141.0  # ... log-normal, fitted to the real sizes of the viewers' galleries (71 images): its median ...
SHEET_LOG_SD = 0.47  # ... and the sigma of the logarithm (half-normal from 640 and uniform before)


# docs/adr/0006 R28: the size of the objects at the network's input (2026-12-16; the sheet's pixels before), (min, max) of the plan's median:
# the thickness of a wall, the width of a door (its longer side). The resolution is drawn inside the scales that keep
# both, never blind to the detail
OBJ_PX = {"wall": (3.0, 40.0), "door": (12.0, 240.0)}


P_TURN = 0.5  # R91 (the author, 2026-12-10: any turn of a drawing is thrown at us): plans turned whole ...
TURN_DEG = (0.0, 360.0)  # ... by an angle uniform here, at the drawing's resolution, the labels with it; never mirrored
_LT = 0.0  # R91: the long side of the plan's turned drawing, set by _one_plan()


# v41 (docs/adr/0006 R19): share of plans drawn as a sheet that does not fill the frame -- its edge, its shadow and
# the clips on it against a background; v40d2 found walls along the edges of photographed and scanned sheets
P_SHEET = 0.3


# v41 (docs/adr/0006 R20): share of plans drawn as a small picture blown up -- a Gaussian blur of 1..2.5 px or a
# downscale to 0.3..0.5 with JPEG and back. v40d2 lost a quarter of the windows there, a wall over half of the lost
P_SOFT = 0.0  # R59: withdrawn (0014: a small sheet is no longer blown up)


# docs/adr/0006 R30, docs/adr/0010: share of plans drawn in colour -- every pixel keeps its grey level and gets the
# hue of its role; in P_ZONES of them the rooms are painted by zone (a light tint on the empty floor)
P_COLOUR = 0.0  # withdrawn 2026-12-05 (docs/adr/0010): no colour plan


COLOUR_SAT = (0.25, 1.0)  # the saturation of a role that gets a hue (2/3 of them)


_WINLOOK = None  # the look of the windows of the plan being drawn, set by _one_plan() before make_plan()


ROLES = ("other", "floor", "decor", "furniture", "labels", "walls", "openings", "background")


_PASS = None  # R54: the clearances of the plan's passages (bool), set by render() for every step that draws
_GAPINK = np.zeros((SIZE, SIZE), bool)  # R54: what the gaps drew (windows, doors, openings, sliding doors), set by render()
_OWN = {}  # R54: (wall id, a, b) -> the pixels a passage drew itself, set by render()
_PASSAGES = []  # R54: (kind, gap rectangle, foreign pixels in its clearance) of the plan being drawn


def passages_blocked(walls, roles):
    """R54 measured on the drawing: for every passage -- a sliding door, an opening, an empty passage (no garage door,
    no bay) -- the pixels of its clearance, off its own wall and its own label, that a later step drew as furniture
    or as an opening or decor (another door's swing, a balcony, a look-alike, a piece at a window, a box, a dimension
    line); text (_TEXT), the floor and the drawings of the gaps (_GAPINK: a gap beside touching the clearance's edge,
    a door's swing being kept off by clear_ok()) do not count -> [(kind, gap rectangle, pixels)]"""
    bad = np.isin(roles, [ROLES.index(r) for r in ("decor", "furniture", "openings")]) & ~_TEXT & ~_GAPINK
    out = []
    for wl in walls:
        for a, b, kind, side, hinge in wl.cuts:
            if kind not in ("door-s", "opening") and not (kind == "empty" and hinge == 0):
                continue
            d = wl.t / 2 + min(max(CLEAR_MIN * wl.t, CLEAR_DEPTH * (b - a)), CLEAR_MAX * SIZE)
            m = np.zeros(roles.shape, np.uint8)
            cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a + 1, b=b - 1, n0=-d, n1=d))], 1, cv2.LINE_8)
            cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 4, wl.e0, wl.e1))], 0, cv2.LINE_8)
            if (id(wl), a, b) in _OWN:  # what the passage drew itself, and its anti-aliasing
                m[cv2.dilate(_OWN[(id(wl), a, b)].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 0
            out.append((kind, seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b), int((bad & (m > 0)).sum())))
    return out


def render(walls, rooms, poly, rnd):
    global TEXT_FONT, _SLID_KEEP, _PASS, _TEXT, _GAPINK
    _PASS = passage_clearance(walls) > 0
    _OWN.clear()
    _GAPINK = np.zeros((SIZE, SIZE), bool)  # R94: the canvas of this plan
    _TEXT = np.zeros((SIZE, SIZE), bool)
    fonts = font_files()
    TEXT_FONT = rnd.choice(fonts) if fonts and rnd.random() < P_TTF else None
    global TEXT_SLANT, TEXT_CYR, TEXT_EAST, TEXT_EAST_SALT
    TEXT_EAST, TEXT_CYR = None, False
    if P_EAST and rnd.random() < P_EAST:  # R21: every text in one Eastern script, in a face that draws it
        script = rnd.choice(sorted(EAST_SCRIPTS))
        faces = east_fonts(script)
        if faces:
            TEXT_EAST, TEXT_FONT, TEXT_EAST_SALT = script, rnd.choice(faces), rnd.getrandbits(32)
    if TEXT_EAST is None:
        TEXT_CYR = bool(P_CYR) and rnd.random() < P_CYR and any(FONT_CYR.search(os.path.basename(f)) for f in fonts)
    if TEXT_CYR:  # Hershey has no Cyrillic: a TrueType face that has it
        TEXT_FONT = rnd.choice([f for f in fonts if FONT_CYR.search(os.path.basename(f))])
    TEXT_SLANT = rnd.uniform(0.18, 0.35) if P_SLANT and rnd.random() < P_SLANT else 0.0
    img = np.full((SIZE, SIZE), 255, np.uint8)
    _LOOK.clear()
    _GLUED.clear()
    _NOGAP.clear()
    win_look = _WINLOOK or window_look(rnd)  # R45: drawn with the plan (_one_plan()), before anything asks annotate() for a label
    _LOOK["win"] = win_look  # the look itself, for window_type() in the image entry
    _LOOK["wtype"] = win_look["type"]  # the type of the plan's windows, for the image entry ...
    _LOOK["wuneven"] = bool(win_look.get("uneven"))  # ... and type 3 with the wide paper at the faces ...
    _LOOK["wmid"] = "dash" if win_look["dash"] else "knots" if win_look["knots"] else "bar" if win_look["thick"] else ""  # ... type 1's middle ...
    _LOOK["wface"] = "sill" if win_look["sill"] else "faces" if win_look["rims"] else "bare"  # ... type 4's faces and sill ...
    _LOOK["wboss"] = bool(win_look["boss"])  # ... and its frame blocks; types 3 and 4: joints, lines across the ends
    _LOOK["wjoint"], _LOOK["wends"] = bool(win_look["mull"]), bool(win_look["ends"])
    _LOOK["slide"] = _SLIDE_SUB  # the subtype of the plan's sliding doors (_one_plan(), step 1)
    for wl in walls:
        wl.bare = set()  # R82 (amended): the windows drawn with no faces across the gap
        wl.win = {(c[0], c[1]): window_band(wl.t, win_look) for c in wl.cuts if c[2] == "window"}
        wl.wfull = bool(win_look.get("uneven"))  # type 3 with wide paper at the faces: its inner band labelled face to face
        wl.thick = {}  # R75: filled as the windows are drawn
        wl.sunk = {}  # R66: filled as the windows are drawn
        wl.ssub = {}  # the subtypes of the sliding doors as drawn
        wl.pale = set()  # how it looks: marked again at every drawing
    sills = bool(P_DOOR_SILL) and rnd.random() < P_DOOR_SILL  # R46; no random number drawn when off
    for wl in walls:
        wl.sill = {(c[0], c[1]) for c in wl.cuts
                   if sills and c[2] in ("door", "door2") and rnd.random() < DOOR_SILL_GAPS}
    figure_gaps(walls, poly, win_look, rnd)  # R55
    net, hair = win_net(_F), hair_of(_F)
    for wl in walls:  # R86 (amended): a window's lines as many as the paper of its own band takes, two at least
        for ab, (n0, n1, k) in list(wl.win.items()):
            if wl.t >= WIN_THICK_T * LW and win_look.get("thick"):
                continue  # R75: the bar and its knots keep their own paper
            while k > 2 and window_need(wl, n0, n1, k, hair) > net:
                k -= 1
            wl.win[ab] = (n0, n1, k)
    for wl in walls:  # empty gaps: outer ones look like windows, inner ones like doors
        for c in wl.cuts:
            if c[2] == "empty":
                _look("window" if wl.outer else "door")
    wall_mask = np.zeros((SIZE, SIZE), np.uint8)
    gap_mask = np.zeros((SIZE, SIZE), np.uint8)
    for wl in walls:
        cv2.fillPoly(wall_mask, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 255, cv2.LINE_8)
        for a, b, *_ in wl.cuts:
            cv2.fillPoly(gap_mask, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 2, a=a, b=b))], 255, cv2.LINE_8)
            n0, n1, _ = wl.win.get((a, b), (0.0, 0.0, 0))
            if n1 - n0 > wl.t:  # R22, G63: the box out of the wall kept free too
                cv2.fillPoly(gap_mask, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=n0 - 1, n1=n1 + 1))], 255,
                             cv2.LINE_8)
            if (a, b) in wl.fig:  # R55: the niche is part of the gap
                cv2.fillPoly(gap_mask, [ipoly(fig_poly(wl, a, b))], 255, cv2.LINE_8)
        for f in wl.fires:  # the box of a fireplace stands in the wall's place
            g = fire_gap(wl, f)
            if g:
                cv2.fillPoly(gap_mask, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 2, a=g[0], b=g[1]))], 255, cv2.LINE_8)
    wall_mask[gap_mask > 0] = 0
    for wl in walls:  # R72: the posts of a bay are wall, drawn in its style
        for a, b, kind, side, hinge in wl.cuts:
            if kind == "empty" and hinge >= 20:
                for pp in bay_posts(wl, bay_legs(wl, a, b, side, hinge)):
                    cv2.fillPoly(wall_mask, [ipoly(pp)], 255, cv2.LINE_8)
    for wl in walls:  # nothing stands on a fireplace: kept free as a gap
        for f in wl.fires:
            cv2.fillPoly(gap_mask, [ipoly(fire_label(wl, f))], 255, cv2.LINE_8)
    # v40 (docs/adr/0006 R7): the walls' look is chosen before anything is drawn under them. Wall styles equally
    # likely; piers, stubs and pillars are walls too and get the style of their wall group. In MIX_STYLES of the plans
    # the inner walls (incl. stubs and pillars) get their own style
    global _WLOOK
    style, ink, in_style, parts = _pick_wall_look(wall_mask, walls, rnd)
    def grey_max(k, st):  # the palest of a grey group: by its frame, and R41's free-standing pillar
        outer = None if len(parts) == 1 else k == 0
        free = any(w.pillar and w.blocked != [(-1e9, 1e9)] and (outer is None or w.outer == outer) for w in walls)
        return GREY_PILLAR_MAX if free else GREY_FRAMED_MAX if st == "grey-framed" else GREY_MAX

    tones = [rnd.randint(GREY_MIN, grey_max(k, st)) if st in ("grey", "grey-framed") else None
             for k, (_, st) in enumerate(parts)]
    # R44: a solid group may carry a faint pattern -- (kind, depth) or None, chosen here with the look
    faint = [(rnd.choice(FAINT_KINDS), rnd.randint(*FAINT_DEPTH)) if st == "solid" and rnd.random() < P_FAINT_FILL
             else None for _, st in parts]
    fills = [(ink + (f[1] if f else 0)) if t is None else t  # the lightest tone of every fill (R14's margins)
             for (m, st), t, f in zip(parts, tones, faint) if m.any()]
    if any(w.pillar for w in walls):
        fills.append(ink)
    ts = [w.t for w in walls if not w.pillar]
    _WLOOK = {"tones": fills, "ink": ink, "t_med": float(np.median(ts)), "t_max": float(max(ts))}
    roles = np.zeros((SIZE, SIZE), np.uint8)  # R30: what every pixel belongs to, for the colour plans
    snap = img.copy()

    def mark(role):  # the pixels changed since the last mark belong to role
        nonlocal snap
        roles[snap != img] = ROLES.index(role)
        snap = img.copy()

    clean = rnd.random() < P_CLEAN  # R36
    if not clean and P_FLOOR and rnd.random() < P_FLOOR:
        floor_fills(img, walls, rooms, poly, rnd)
    for pts, (sx, sy) in _JOGS:  # R70: the strip a jog moved into another room takes that room's floor
        x, y = int(round(sx)), int(round(sy))
        if 0 <= x < SIZE and 0 <= y < SIZE:
            cv2.fillPoly(img, [ipoly(pts)], int(img[y, x]), cv2.LINE_8)
    mark("floor")
    floor = img.copy()  # R37: the marks keep off what is drawn on the floor, not off the floor's own pattern
    keep = None  # spec_simulator_sliding_doors: the strips of the thin leaves slid open, no room name over them
    if _SLIDE_SUB == "slid":
        keep = np.zeros((SIZE, SIZE), np.uint8)
        u = 1.0 / max(_TSCALE, 1e-6)
        for wl in walls:
            for c in wl.cuts:
                if c[2] == "door-s":
                    o = SLIDE_SLID_OVER[1] * (c[1] - c[0])
                    cv2.fillPoly(keep, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=c[0] - o, b=c[1] + o,
                                                       n0=-wl.t / 2 - 4 * u, n1=wl.t / 2 + 4 * u))], 1, cv2.LINE_8)
    decorate(img, rooms, poly, rnd, max(w.t for w in walls if w.outer) / 2, keep)
    mark("decor")
    at_win = bool(P_AT_WIN) and rnd.random() < P_AT_WIN  # R53; no random number drawn when off
    win_gaps = np.zeros_like(gap_mask)  # R53: the window gaps, kept free when nothing else is kept from them
    if at_win:
        for wl in walls:
            for a, b, kind, *_ in wl.cuts:
                if kind == "window":
                    cv2.fillPoly(win_gaps, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 2, a=a, b=b))], 255, cv2.LINE_8)
    distract(img, rooms, poly, gap_mask, rnd, win_gaps if at_win else None)
    furnish(img, walls, rooms, gap_mask, rnd, poly, win_gaps if at_win else None)
    mark("furniture")
    if P_MARKS and rnd.random() < P_MARKS:  # R34
        _look("pillar", small_marks(img, walls, rooms, wall_mask, gap_mask, ink, rnd,
                                    sum(1 for wl in walls if wl.pillar), floor))
    mark("furniture")
    if P_INNER_DIM and rnd.random() < P_INNER_DIM:  # R25
        inner_dims(img, walls, rooms, rnd)
    mark("decor")
    if rnd.random() < P_WALL_STRIP:
        wall_strips(img, walls, gap_mask, lambda w: style if w.outer else in_style, rnd)
    mark("furniture")
    label_doors(img, walls, gap_mask, poly, rnd)
    mark("labels")
    for wl in walls:  # the fill of every wall, written into its labels (wall subclasses, docs/adr/0001)
        wl.style = style if wl.outer else in_style
        f = faint[0 if len(parts) == 1 or wl.outer else 1]
        wl.faint = f[0] if f else None  # R44, written into the labels too
    img[wall_mask > 0] = 255  # decoration never shows through walls
    for (mask, st), tone, f in zip(parts, tones, faint):
        draw_wall_style(img, mask, st, ink, rnd, walls, tone)
        if f:
            faint_fill(img, mask, ink, f[0], f[1], rnd)
    if P_JAMBS and rnd.random() < P_JAMBS:  # no random draw while off: plans up to v37 unchanged
        hollow_jambs(img, walls, ink, rnd)
    if P_FRAMED_WALL and rnd.random() < P_FRAMED_WALL:  # R49; no random number drawn when off
        framed_walls(img, walls, poly, ink, rnd)
    for wl in walls:  # the fireplaces, over their walls
        for f in wl.fires:
            draw_fireplace(img, wl, f, ink)
    mark("walls")
    roles[wall_mask > 0] = ROLES.index("walls")
    # the window look is chosen at the start (R45); in 30% of the plans the windows are drawn lighter than the walls
    # (light grey thin lines in a dark wall)
    win_ink = ink  # R62 (2026-12-09): the walls' ink; the light windows' ink is withdrawn

    u = rnd.randrange(len(WIN_INK_SOLID))  # R78 (2026-12-10): the plan's windows against their walls, as the real

    def wall_dark(wl):  # R78: the darkest of a wall -- its ink where it has one (a frame is ink), its grey where not
        g = 0 if len(parts) == 1 or wl.outer else 1
        st = parts[g][1]
        return max(ink, tones[g]) if st == "grey" and tones[g] is not None else ink

    def win_dark(wl):  # R78: the windows' lines this much paler than the darkest of their wall (the real plans)
        g = 0 if len(parts) == 1 or wl.outer else 1
        over = WIN_INK_SOLID[u] if parts[g][1] == "solid" else WIN_INK_GREY[u]
        return int(min(max(0, wall_dark(wl) + over), WIN_PAPER_TONE - WIN_BG_OVER))

    def wall_grey(wl):  # R78: a window darker than its grey wall, marked for the audit
        g = 0 if len(parts) == 1 or wl.outer else 1
        return parts[g][1] != "solid" and tones[g] is not None and win_dark(wl) < tones[g]

    lw = lw_(1)  # R94
    _SLID_KEEP = np.zeros((SIZE, SIZE), np.uint8)  # what a thin leaf keeps off: walls, door swings, fireplaces
    for wl in walls:
        cv2.fillPoly(_SLID_KEEP, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
        for a, b, kind, side, hinge in wl.cuts:
            if kind in ("door", "door2"):
                cv2.fillPoly(_SLID_KEEP, [ipoly(door_geom(wl, a, b, kind, side, hinge)[0])], 1, cv2.LINE_8)
        for f_ in wl.fires:
            cv2.fillPoly(_SLID_KEEP, [ipoly(fire_label(wl, f_))], 1, cv2.LINE_8)
    # spec_simulator_windows, mush windows (the author, 2026-12-16): one draw a plan, P_WIN_MUSH with grey walls among
    # its walls, P_WIN_MUSH_SOLID with black walls alone; mush or not, every window of the plan alike, each reckoned
    # from its own wall (the grey's fill, the black's ink)
    grey = any(t is not None for t in tones)
    mush = rnd.random() < (P_WIN_MUSH if grey else P_WIN_MUSH_SOLID)
    mush_deg = mush_degree(rnd) if mush else 0.0  # the draughtsman's madness, one a plan
    for wl in walls:
        wd = win_dark(wl)
        wl.dark = wall_grey(wl)
        g_ = 0 if len(parts) == 1 or wl.outer else 1
        wl.mush = None if not mush else tones[g_] if tones[g_] is not None else ink
        for a, b, kind, side, hinge in wl.cuts:
            if kind == "window":
                before, state = img.copy(), rnd.getstate()
                look_w = mush_look(win_look) if wl.mush is not None else win_look
                draw_window(img, wl, a, b, wd, rnd, look_w, wl.win[(a, b)], solid=ink)  # R78
                while wl.win[(a, b)][2] > 2 and (a, b) not in getattr(wl, "thick", {}) and window_unseen(img, wl, a, b):
                    # spec_simulator_windows, the whole opening lighter than the wall, paper between the lines:
                    # measured as it is drawn, the window drawn with one line fewer in the same ink and look, its
                    # lines over the same band
                    n0, n1, k = wl.win[(a, b)]
                    wl.win[(a, b)] = (n0, n1, k - 1)
                    img[...] = before
                    rnd.setstate(state)
                    draw_window(img, wl, a, b, wd, rnd, look_w, wl.win[(a, b)], solid=ink)
                if wl.mush is not None:  # made over once it is drawn, its lines as the unseen check left them
                    window_mush(img, before, wl, a, b, wl.mush, mush_deg)
                    wl.mushed = getattr(wl, "mushed", set()) | {(a, b)}
                _GAPINK[img != before] = True
                if win_look["balcony"] and wl.outer and rnd.random() < BALCONY_GAPS:  # R47
                    draw_balcony(img, wl, a, b, win_ink, rnd, poly, wall_mask)
            elif kind == "opening":
                before = img.copy()
                draw_opening(img, wl, a, b, ink, rnd)
                _OWN[(id(wl), a, b)] = img != before  # R54: its own lines are no foreign ink in its clearance
                _GAPINK[_OWN[(id(wl), a, b)]] = True
            elif kind == "door-s":
                wl.slide = getattr(wl, "slide", {})
                before = img.copy()
                wl.slide[(a, b)] = draw_sliding(img, wl, a, b, hinge, ink, rnd, sub=_LOOK["slide"])  # R67: its label
                _OWN[(id(wl), a, b)] = img != before
                _GAPINK[_OWN[(id(wl), a, b)]] = True
                if win_look["balcony"] and wl.outer and rnd.random() < BALCONY_GAPS:  # R47: a door out to it
                    draw_balcony(img, wl, a, b, win_ink, rnd, poly, wall_mask, door=True)
            elif kind == "empty":  # nothing drawn in the gap -- but for the door line of a garage bay
                if hinge in (2, 3):
                    q = (wl.t / 2 - 0.5) * (1 if hinge == 2 else -1)
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, a, q)])[0], ipoly([at(wl.p0, wl.p1, b, q)])[0], ink, _GAP_HAIR,
                             cv2.LINE_AA)
                elif hinge in (4, 5):  # R56: the stick, hair lines at a face (unlabelled)
                    for j in range(int(side)):
                        q = (wl.t / 2 - 0.5 - j * _GAP_HAIR) * (1 if hinge == 4 else -1)
                        cv2.line(img, ipoly([at(wl.p0, wl.p1, a, q)])[0], ipoly([at(wl.p0, wl.p1, b, q)])[0],
                                 win_ink, _GAP_HAIR, cv2.LINE_AA)
                elif hinge in (6, 7):  # R56: the solid stroke at a face (labelled wall)
                    n0, n1 = edge_band(wl, side, hinge)
                    cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=n0, n1=n1))], ink,
                                 cv2.LINE_AA)
                elif hinge >= 20:  # R72: a bay -- every leg a window band of 2 or 3 hair lines
                    P, tb, ps = bay_legs(wl, a, b, side, hinge), bay_band(wl), bay_post(wl)
                    nl = rnd.choice([2, 3][:bay_lines(tb) - 1])
                    for p, q in zip(P, P[1:]):  # the window of a leg runs between its two posts (the wall drawn)
                        d = math.dist(p, q)
                        for j in range(nl):
                            off = -tb / 2 + 0.5 + j * (tb - 1) / (nl - 1)
                            cv2.line(img, ipoly([at(p, q, ps / 2, off)])[0], ipoly([at(p, q, d - ps / 2, off)])[0],
                                     wd, _HAIR, cv2.LINE_AA)
            else:
                if (a, b) in wl.sill:  # R46: a sill drawn as the windows of the plan, under the leaf
                    look_s = dict(win_look, sill=False, thick=False, wide=0.0)  # R46: never a thick or wide window under the leaf
                    draw_window(img, wl, a, b, wd, rnd, look_s, window_band(wl.t, look_s))
                before = img.copy()
                draw_door(img, wl, a, b, kind, side, hinge, ink, lw)
                _GAPINK[img != before] = True
                if win_look["balcony"] and wl.outer and rnd.random() < BALCONY_GAPS:  # R47: a door out to it
                    draw_balcony(img, wl, a, b, win_ink, rnd, poly, wall_mask,
                                 avoid=door_geom(wl, a, b, kind, side, hinge)[0], door=True)
    if P_FACE_LINE and rnd.random() < P_FACE_LINE:  # R69; no random number drawn when off
        face_lines(img, walls, poly, win_ink, rnd)
    if P_WALL_PLANT and rnd.random() < P_WALL_PLANT:  # R73; no random number drawn when off
        wall_plants(img, walls, rnd)
    if P_WALL_LETTERS and rnd.random() < P_WALL_LETTERS:  # R74; no random number drawn when off
        wall_letters(img, walls, rnd)
    if P_ENTRY and rnd.random() < P_ENTRY:  # R68; no random number drawn when off
        entry_marks(img, walls, gap_mask, poly, rnd)
    if P_WIN_GLUED and rnd.random() < P_WIN_GLUED:  # R50; no random number drawn when off
        glued_lookalikes(img, walls, gap_mask, poly, win_ink, rnd)
    if rnd.random() < P_DOOR_GLUED:  # R51
        glued_doors(img, walls, gap_mask, ink, lw, rnd)
    if at_win:  # R53: outside too
        pieces_at_windows(img, walls, gap_mask, poly, rnd)
    if rnd.random() < P_NOGAP_DOOR:  # R24
        doors_without_opening(img, walls, poly, ink, lw, rnd)
    mark("openings")
    _PASSAGES[:] = passages_blocked(walls, roles)
    if not clean and rnd.random() < P_SHEET:
        img = sheet_in_air(img, rnd)
        mark("background")
    if rnd.random() < P_SOFT:  # R20; the strength is held back on thin walls: a wall stays 1.5 px or more
        t_med = _WLOOK["t_med"]
        if rnd.random() < 0.5:
            img = cv2.GaussianBlur(img, (0, 0), rnd.uniform(1.0, min(2.5, 1.0 + 0.25 * t_med / LW)) * LW)  # R94
        else:
            k = rnd.uniform(max(0.3, min(0.5, 1.5 * LW / t_med)), 0.5)
            small = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
            small = cv2.imdecode(cv2.imencode(".jpg", small, [cv2.IMWRITE_JPEG_QUALITY, rnd.randint(40, 75)])[1], 0)
            img = cv2.resize(small, (SIZE, SIZE), interpolation=rnd.choice([cv2.INTER_LINEAR, cv2.INTER_CUBIC]))
    elif rnd.random() < 0.5:
        img = cv2.GaussianBlur(img, (3, 3) if LW == 1 else (0, 0), rnd.uniform(0.3, 0.8) * LW)  # R94
    if P_COLOUR and rnd.random() < P_COLOUR:  # R30, the last step: the blur and the JPEG above stay grey
        img = colourize(img, roles, rooms, poly, rnd)
    return img


# BT.601, the weights of cv2's BGR -> grey: a colour along a direction of zero brightness keeps the grey level (R30)
_LUMA = np.float32([0.114, 0.587, 0.299])  # B, G, R


def _hue_dir(rnd):
    """a BGR direction of zero brightness, of length 1 in its largest channel, for a random hue"""
    h = rnd.random()
    rgb = np.float32([max(0.0, min(1.0, abs((h * 6 + k) % 6 - 3) - 1)) for k in (0, 4, 2)])  # pure hue, R G B
    d = rgb[::-1] - float(rgb[::-1] @ _LUMA)
    return d / max(1e-6, float(np.abs(d).max()))


def _tint(g, d, sat):
    """grey levels g (float32) -> BGR with the hue d at saturation sat, the grey level kept: the shift is scaled by
    the room between g and black or white, so that black and white stay as they are"""
    room = np.minimum(g, 255.0 - g)[..., None]
    return g[..., None] + sat * room * d[None, None, :]


def colourize(img, roles, rooms, poly, rnd):
    """R30 (docs/adr/0010): the grey plan -> a colour plan of the same brightness. Every role of ROLES gets a hue and
    a saturation (none in a third of the cases); the paper a slight warm or cool cast; rooms painted by zone in P_ZONES
    of the plans: a light tint (215..245) on their empty floor, which is the one change of brightness, at the level of
    the floor fills of R14"""
    g = img.astype(np.float32)
    zone = zoned = None
    if P_ZONES and rnd.random() < P_ZONES:
        plan = np.zeros(img.shape, np.uint8)
        cv2.fillPoly(plan, [ipoly(poly)], 1)
        empty = (plan > 0) & (img >= 250) & np.isin(roles, (ROLES.index("other"), ROLES.index("floor")))
        zone = np.zeros(img.shape, np.uint8)
        for k, (x0, y0, x1, y1) in enumerate(rooms):
            if rnd.random() < 0.8:
                cv2.rectangle(zone, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), k + 1, -1)
        zoned = empty & (zone > 0)
        for k in np.unique(zone[zoned]):
            g[zoned & (zone == k)] = rnd.randint(215, 245)
    out = np.empty(img.shape + (3,), np.float32)
    for r in range(len(ROLES)):
        m = roles == r
        if not m.any():
            continue
        sat = 0.0 if rnd.random() < 1 / 3 else rnd.uniform(*COLOUR_SAT)
        out[m] = _tint(g[m][None], _hue_dir(rnd), sat)[0]
    if zoned is not None:  # a hue per zone, over the hue of its role
        for k in np.unique(zone[zoned]):
            m = zoned & (zone == k)
            out[m] = _tint(g[m][None], _hue_dir(rnd), rnd.uniform(0.3, 1.0))[0]
    paper = rnd.random()
    if paper < 0.5:  # a warm or cool cast on the light pixels, a few levels
        cast = np.float32([rnd.uniform(-6, 0), rnd.uniform(-3, 0), rnd.uniform(-1, 0)])
        if rnd.random() < 0.5:
            cast = cast[::-1]
        out += cast[None, None, :] * (g[..., None] / 255.0)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def sheet_in_air(img, rnd):
    """v41 (docs/adr/0006 R19): the drawing as a sheet that does not fill the frame, NOT annotated. The sheet is the
    box of everything drawn plus 6..60 px a side, turned by up to 1.5 degrees; outside it lies a background -- dark
    (a scanner bed, a table), mid-grey, or almost white -- with a slow gradient; a soft shadow of the sheet falls on
    it (always on the almost white one: there the shadow alone shows the sheet). Sometimes dark clips sit on the
    sheet's edge. The long straight edge, the shadow and the clips are what the net took for walls."""
    ys, xs = np.nonzero(img < 250)
    if not len(xs):
        return img
    x0, x1 = xs.min() - rnd.uniform(6, 60), xs.max() + rnd.uniform(6, 60)
    y0, y1 = ys.min() - rnd.uniform(6, 60), ys.max() + rnd.uniform(6, 60)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def mask(deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        pts = [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c)
               for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        m = np.zeros(img.shape, np.uint8)
        cv2.fillPoly(m, [ipoly(pts)], 1, cv2.LINE_8)
        return m, pts

    sheet, pts = mask(rnd.uniform(-1.5, 1.5))
    if (img[sheet == 0] < 250).any():  # the turned sheet would cut the drawing
        sheet, pts = mask(0.0)
    if sheet.all():
        return img
    kind = rnd.choice(["dark", "mid", "light"])
    tone = {"dark": rnd.randint(0, 90), "mid": rnd.randint(110, 200), "light": rnd.randint(232, 250)}[kind]
    g = np.linspace(-1.0, 1.0, SIZE, dtype=np.float32)
    bg = tone + rnd.uniform(-12, 12) * g[None, :] + rnd.uniform(-12, 12) * g[:, None]
    if kind == "light" or rnd.random() < 0.5:
        m = np.float32([[1, 0, rnd.uniform(-12, 12)], [0, 1, rnd.uniform(2, 12)]])
        sh = cv2.warpAffine(sheet * 255, m, (SIZE, SIZE), flags=cv2.INTER_LINEAR, borderValue=0)
        sh = cv2.GaussianBlur(sh, (0, 0), rnd.uniform(4, 14)).astype(np.float32) / 255
        bg = bg * (1 - rnd.uniform(0.15, 0.5) * sh)
    out = np.where(sheet > 0, img, np.clip(bg, 0, 255).astype(np.uint8))
    if rnd.random() < 0.25:  # clips holding the sheet
        for _ in range(rnd.randint(1, 4)):
            k = rnd.randrange(4)
            p, q = pts[k], pts[(k + 1) % 4]
            s = rnd.uniform(0.1, 0.9)
            ex, ey = p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s
            w, h = (rnd.uniform(30, 90), rnd.uniform(18, 50)) if k % 2 == 0 else (rnd.uniform(18, 50), rnd.uniform(30, 90))
            r0, r1 = (int(ex - w / 2), int(ey - h / 2)), (int(ex + w / 2), int(ey + h / 2))
            clip = np.zeros(img.shape, np.uint8)
            cv2.rectangle(clip, r0, r1, 1, -1)
            if (img[(clip > 0) & (sheet > 0)] < 250).any():
                continue
            cv2.rectangle(out, r0, r1, rnd.randint(0, 45), -1)
    _look("wall")
    return out


# ... annotation .........................................................................................

def _obj_medians(walls, door=None):
    """R28: the plan's median wall thickness and door width in the drawing's px ({kind: median or None}); door: the
    doors' median when none is cut yet (plan_scale())"""
    sizes = {"wall": [], "door": []}
    for kind, pp, _ in annotate(walls):
        (_, _), (w, h), _ = cv2.minAreaRect(np.float32(pp).reshape(-1, 2))
        if kind == "wall":
            sizes["wall"].append(min(w, h))
        elif kind.startswith("door"):
            sizes["door"].append(max(w, h))
    if door and not sizes["door"]:
        sizes["door"] = [door]
    return {k: float(np.median(v)) if v else None for k, v in sizes.items()}


def _scale_range(walls, door=None):
    """R28 (2026-12-16): (lo, hi) of the sheet factor -- the long side of the turned drawing (R91) brought into
    SHEET_LONG, cut to the factors that keep the plan's median wall and door inside OBJ_PX at the network's input. A
    factor past NET_SIDE / _LT changes nothing there (the loader shrinks the sheet back), so a lower limit asks for
    that much at most and an upper one cuts only under it. lo > hi: the detail wins (lo)"""
    net = NET_SIDE / _LT
    lo, hi = SHEET_LONG[0] / _LT, SHEET_LONG[1] / _LT
    for k, m in _obj_medians(walls, door).items():
        if m:
            a, b = OBJ_PX[k]
            lo = max(lo, min(a / m, net))
            if b / m < net:
                hi = min(hi, b / m)
    return lo, hi


def sheet_scale(walls, rnd, door=None):
    """R28 (2026-12-16): the sheet factor -- its long side from the log-normal law of SHEET_MEDIAN and SHEET_LOG_SD, cut
    to what _scale_range() leaves (one uniform number through the law's inverse); where nothing is left the detail
    wins: the smallest factor that keeps the minimum. Over 1 the plan is drawn big (R94)"""
    lo, hi = _scale_range(walls, door)
    if lo >= hi:
        return lo
    law = statistics.NormalDist(math.log(SHEET_MEDIAN), SHEET_LOG_SD)
    u = rnd.uniform(law.cdf(math.log(lo * _LT)), law.cdf(math.log(hi * _LT)))
    return min(max(math.exp(law.inv_cdf(min(max(u, 1e-12), 1 - 1e-12))) / _LT, lo), hi)


def reach_scale(walls):
    """R28, R81: the largest factor the sheet may take (_scale_range()); what a window's lines may count on"""
    return max(_scale_range(walls))


def annotate(walls):
    anns = []
    for wl in walls:
        fig = getattr(wl, "fig", {})
        pieces, s, ns = [], -wl.e0, None
        for a, b, *_ in sorted(list(wl.cuts) + [fire_gap(wl, f) for f in wl.fires if fire_gap(wl, f)]):
            f = fig.get((a, b))  # R55: (side, edge, before, after, splayed)
            pieces.append((s, a, ns, (f[0], f[1], f[2], f[4]) if f and f[2] else None))
            s, ns = b, ((f[0], f[1], f[3], f[4]) if f and f[3] else None)
        pieces.append((s, wl.len + wl.e1, ns, None))
        for a, b, n0, n1 in pieces:
            if b - a > 3:
                anns.append(("wall", wall_piece(wl, a, b, n0, n1),
                             {"style": getattr(wl, "style", None), "pillar": wl.pillar,
                              "faint": getattr(wl, "faint", None)}))
        for a, b, kind, side, hinge in wl.cuts:
            if kind == "empty":  # an empty passage is not annotated -- but for the solid stroke at its edge (R56)
                if hinge in (6, 7):
                    n0, n1 = edge_band(wl, side, hinge)
                    anns.append(("wall", seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=n0, n1=n1),
                                 {"style": getattr(wl, "style", None), "pillar": False,
                                  "faint": getattr(wl, "faint", None)}))
                if hinge >= 20:  # R72: a bay, every leg a window between two posts, every post a wall
                    P, ps = bay_legs(wl, a, b, side, hinge), bay_post(wl)
                    for p, q in zip(P, P[1:]):
                        anns.append(("window", seg_rect(p, q, bay_band(wl), a=ps / 2, b=math.dist(p, q) - ps / 2),
                                     None))
                    for pp in bay_posts(wl, P):
                        anns.append(("wall", pp, {"style": getattr(wl, "style", None), "pillar": False,
                                                  "faint": getattr(wl, "faint", None)}))
                continue
            if kind == "window":  # R45: the band of its lines
                anns.append((kind, window_label(wl, a, b), None))
            elif kind == "door-s":  # R67: the snake's band, the whole gap while nothing is drawn yet
                sl = getattr(wl, "slide", {}).get((a, b))
                if sl is None:
                    anns.append((kind, seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b), None))
                else:
                    j0, j1, lo, hi = sl
                    h_ = wl.t / 2  # never past a face -- but where the leaves hang on it (the subtype on the face)
                    n0 = lo - WIN_MARGIN * LW if lo < -h_ - 1e-6 else max(-h_, lo - WIN_MARGIN * LW)
                    n1 = hi + WIN_MARGIN * LW if hi > h_ + 1e-6 else min(h_, hi + WIN_MARGIN * LW)
                    anns.append((kind, seg_rect(wl.p0, wl.p1, wl.t, a=j0, b=j1, n0=n0, n1=n1), None))
            elif kind == "opening":  # the gap along (R64), the outer edges of its dashed lines across
                n0, n1 = getattr(wl, "oband", {}).get((a, b), (-wl.t / 2, wl.t / 2))  # the whole gap while nothing is drawn
                anns.append((kind, seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=n0, n1=n1), None))
            else:
                _, kp, _ = door_geom(wl, a, b, kind, side, hinge)
                poly = door_label(wl, a, b, kind, side, hinge)  # R57: as drawn, not the box
                if (a, b) in getattr(wl, "sill", ()):  # R46: the door says it carries a sill
                    kp = dict(kp, sill=True)
                # a bi-fold "door2" (hinge field 2) is annotated as "door-f"
                anns.append((cut_class(kind, hinge), poly, kp))
        for f in wl.fires:  # the breast (or the box) and the hearth, one rectangle
            anns.append(("fireplace", fire_label(wl, f), None))
    return anns


def clip_ok(poly):
    p = np.array(poly)
    return (p >= 0).all() and (p[:, 0] <= CW - 1).all() and (p[:, 1] <= CH - 1).all()  # R27: inside the frame


def scale_plan(walls, rooms, poly, k):
    """R94: the plan laid out and its gaps cut, multiplied by k -- the walls (ends, thicknesses, cuts and the bays'
    depths, junctions, fireplaces, the empty gaps the balance left), the rooms, the outline, the jogs' strips and the
    small rooms -> (rooms, poly)"""
    for w in walls:
        w.p0, w.p1 = (w.p0[0] * k, w.p0[1] * k), (w.p1[0] * k, w.p1[1] * k)
        w.t, w.e0, w.e1, w.len = w.t * k, w.e0 * k, w.e1 * k, w.len * k
        w.cuts = [(c[0] * k, c[1] * k, c[2], c[3] * k, *c[4:]) if c[2] == "empty" and len(c) > 4 and c[4] >= 20
                  else (c[0] * k, c[1] * k, *c[2:]) for c in w.cuts]  # R72: a bay's side field is its depth
        w.blocked = [(a * k, b * k) for a, b in w.blocked]
        w.fires = [(a * k, b * k, side, dict(look, **{q: look[q] * k for q in FIRE_PX}))
                   for a, b, side, look in w.fires]
        if hasattr(w, "bal_empty"):
            w.bal_empty = {(a * k, b * k) for a, b in w.bal_empty}
    _JOGS[:] = [([(x * k, y * k) for x, y in pts], (sx * k, sy * k)) for pts, (sx, sy) in _JOGS]
    _CELLS[:] = [(tuple(v * k for v in r), front, s0 * k, s1 * k) for r, front, s0, s1 in _CELLS]
    return [tuple(v * k for v in r) for r in rooms], [(x * k, y * k) for x, y in poly]


def _one_plan(job):
    """plan i of the set of the given seed -> (image entry, labels without ids, tilted walls/windows). Every plan has
    its own random stream, seeded by (seed, i): the plans are drawn in any order and in any process, the set stays
    the same"""
    out, seed, i = job
    global PX, _DK, _CLUTTER, _GRAND, CW, CH, _HAIR, _GAP_HAIR, _TSCALE, _PALE_SHARE, _NET_CAP, _GX, _GY, _LT
    rnd = random.Random(f"{seed}:{i}")
    global SIZE, LW
    SIZE, LW = NET_SIDE, 1.0  # R94: every plan starts on the frame of the network's input
    _HAIR = _GAP_HAIR = 1  # R63: every plan is built at the drawing's hair -- the one before leaves nothing (the bands of R45 read it)
    if rnd.random() < P_SQUARE:  # R27
        CW = CH = SIZE
    else:
        short = int(round(SIZE / rnd.uniform(*ASPECT)))
        CW, CH = (SIZE, short) if rnd.random() < 0.5 else (short, SIZE)
    PX = rnd.uniform(1.0, SIZE / 640)
    global _WINLOOK
    _WINLOOK = window_look(rnd)  # the windows' type first: type 4 has thick outer walls, never a dense plan
    four = _WINLOOK["type"] == 4
    # P_DENSE of all the plans, every one among those not of type 4; no random number drawn when off
    dense = not four and bool(P_DENSE) and rnd.random() < P_DENSE / (1 - WIN_TYPES_W[3])
    _DK = rnd.uniform(0.45, 0.7) if dense else 1.0
    if dense:
        PX = _DK  # the absolute sizes (furniture, pillars, text) shrink with the rooms
    _GRAND = not dense and rnd.random() < P_GRAND  # R26
    if _GRAND:
        PX = rnd.uniform(*GRAND_PX)
    _CLUTTER = bool(P_CLUTTER) and rnd.random() < P_CLUTTER  # no random number drawn when off
    global _SLIDE_SUB, _F
    _SLIDE_SUB = slide_subtype(rnd)  # the subtype of the plan's sliding doors: what a thin wall may take (step 5)
    tr = random.Random(f"{seed}:{i}:turn")  # R91: its own dice, the plan's stream untouched
    turn = tr.uniform(*TURN_DEG) if tr.random() < P_TURN else 0.0
    co, si = abs(math.cos(math.radians(turn))), abs(math.sin(math.radians(turn)))
    LT = _LT = max(CW * co + CH * si, CW * si + CH * co)  # the long side of the turned drawing
    _NET_CAP = NET_SIDE / LT  # dense windows: the sheet at the network's input (win_net())
    while True:  # steps 2 and 3: the house in the sheet, its walls and small rooms; one sticking out: another
        _CELLS.clear()
        poly, walls, rooms, _ = make_plan(rnd, dense, thick=four)
        _JOGS.clear()
        if P_JOG and rnd.random() < P_JOG:  # R70; no random number drawn when off
            add_jogs(walls, poly, rnd)
        add_small_walls(walls, rooms, poly, rnd)
        unglue(walls)  # R25
        if all(clip_ok(pp) for _, pp, _ in annotate(walls)):
            break
    # step 1's scale, the walls known: R28, R63; the windows' paper by the look of step 1 (R86)
    bays = rnd.random() < P_BAY  # R72: a long window may be a bay (step 5)
    f = plan_scale(walls, rnd, bays) if SHEET_LONG else 1.0  # None: the drawing scale kept (the tests: its pixels)
    _PALE_SHARE = rnd.choice(WIN_PALE_SHARES) if rnd.random() < P_WIN_PALE else 0.0  # pale windows, once a plan
    _F = f
    _HAIR, _TSCALE = hair_of(f), f * min(1.0, NET_SIDE / (LT * f))
    _GAP_HAIR = max(1, round(1 / f)) if f < 1 else 1  # R63: the doors, openings, look-alikes
    W_, H_ = max(1, int(round(CW * f))), max(1, int(round(CH * f)))  # the sheet, then the network's input
    k_ = min(1.0, NET_SIDE / max(W_, H_))  # (scenes.load_image_polys(): round(w * k))
    _GX, _GY = (round(W_ * k_) if k_ < 1 else W_) / CW, (round(H_ * k_) if k_ < 1 else H_) / CH
    if turn:  # R91: a turned sheet's lines as drawn
        _GX = _GY = 0.0
    room = Room(walls)
    if rnd.random() < P_FIRE:  # step 3's last: the fireplaces take their wall and room before any gap
        add_fireplaces(walls, rooms, poly, rnd)
    loggia = bool(P_LOGGIA) and rnd.random() < P_LOGGIA  # R56; no random number drawn when off
    make_plan_gaps(walls, poly, rnd, room, loggia)  # step 4
    if bays:
        add_bays(walls, poly, rnd)
    big = f if f > 1 else 0.0
    if big:  # R94: laid out at 1024, then everything multiplied: drawn at the sheet's size, no resample
        global _WIN_CEIL
        rooms, poly = scale_plan(walls, rooms, poly, big)
        CW, CH, PX, SIZE, LW = int(round(CW * big)), int(round(CH * big)), PX * big, int(round(NET_SIDE * big)), big
        LT = _LT = LT * big
        f = _F = 1.0
        _NET_CAP, _WIN_CEIL = NET_SIDE / LT, _WIN_CEIL / big
        _HAIR, _TSCALE = hair_of(f), min(1.0, NET_SIDE / LT)
        _GAP_HAIR = lw_(1)
        _GX = _GY = 0.0  # the big sheet's lines as drawn
    img = render(walls, rooms, poly, rnd)[:CH, :CW]  # R27: the sheet cut to the frame
    M = np.float64([[1, 0, 0], [0, 1, 0]])  # R91: the drawing -> the turned drawing (DW x DH)
    DW, DH, fs = CW, CH, f
    if turn:
        M = cv2.getRotationMatrix2D(((CW - 1) / 2, (CH - 1) / 2), turn, 1.0)
        cs = np.float64([[0, 0], [CW - 1, 0], [0, CH - 1], [CW - 1, CH - 1]]) @ M[:, :2].T + M[:, 2]
        M[:, 2] -= cs.min(0)
        DW, DH = (int(math.ceil(v)) + 1 for v in cs.max(0) - cs.min(0))
        img = cv2.warpAffine(img, M, (DW, DH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=255)
        if SHEET_LONG:
            fs = min(f, SHEET_LONG[1] / max(DW, DH))  # the long side kept in SHEET_LONG
    W, H = max(1, int(round(DW * fs))), max(1, int(round(DH * fs)))
    fx, fy = W / DW, H / DH

    def T(pts):  # R91, R28: drawing points -> the sheet's (turned, resampled)
        arr = np.asarray(pts, np.float64).reshape(-1, 2)
        return ((arr @ M[:, :2].T + M[:, 2]) * (fx, fy)).astype(np.float32)

    interp = rnd.choice([cv2.INTER_AREA, cv2.INTER_LINEAR, cv2.INTER_CUBIC] if f < 1 else
                        [cv2.INTER_LINEAR, cv2.INTER_CUBIC])
    img = cv2.resize(img, (W, H), interpolation=interp)
    fn = f"synth_{seed}_{i:05d}.png"
    cv2.imwrite(f"{out}/images/{fn}", img)
    entry = {"id": i, "file_name": fn, "width": W, "height": H, **({"tags": ["grand"]} if _GRAND else {}),
             **({"big": round(big, 3)} if big else {}),
             **({"turn": round(turn, 2)} if turn else {}),
             "marks": _LOOK.get("pillar", 0), "wtype": _LOOK.get("wtype", 0),
             "wuneven": _LOOK.get("wuneven", False), "wmid": _LOOK.get("wmid", ""),
             "wface": _LOOK.get("wface", ""), "wboss": _LOOK.get("wboss", False),
             "wjoint": _LOOK.get("wjoint", False), "wends": _LOOK.get("wends", False)}  # R37: the unlabelled irregular pillars drawn (small_marks())
    # R45: the gaps drawn with the garage door's one line at a face (unlabelled), for tools/eval_garage.py
    garage = [[round(float(v), 2) for v in T(seg_rect(wl.p0, wl.p1, wl.t, a=c[0], b=c[1])).reshape(-1)]
              for wl in walls for c in wl.cuts if c[2] == "empty" and c[4] in (2, 3)]
    if garage:
        entry["garage"] = garage
    wins = []  # R45, R75: every window with what is drawn in its label, for tools/evaluate_windows.py
    for wl in walls:
        for (a, b), (n0, n1, k) in getattr(wl, "win", {}).items():
            if not any(cu[0] == a and cu[1] == b and cu[2] == "window" for cu in wl.cuts) or not clip_ok(
                    window_label(wl, a, b)):
                continue
            w_ = {"poly": [round(float(v), 2) for v in T(window_label(wl, a, b)).reshape(-1)],
                  "t": round(wl.t * fx, 2), "k": k, "fig": (a, b) in getattr(wl, "fig", {}),
                  "axis": [round(float(v), 2) for v in T([at(wl.p0, wl.p1, a, 0), at(wl.p0, wl.p1, b, 0)]).reshape(-1)],
                  "tilted": bool(is_tilted(wl.p0, wl.p1)) or bool(turn)}  # the gap's middle line; R91: turned
            if (a, b) not in getattr(wl, "thick", {}) and (a, b) not in getattr(wl, "fig", {}):
                w_["lines"] = band_lines(wl.t, (n0, n1, k)) - 2 * ((a, b) in wl.bare)  # R82: drawn across the gap
                if (a, b) in getattr(wl, "sillbox", {}):  # the face and the sill's line in the label too (2026-12-14)
                    w_["lines"] += wl.sillbox[(a, b)][3]
                    w_["sill"] = wl.sillbox[(a, b)][3]  # how many
            w_["type"] = window_type(wl.t, _LOOK["win"], (n0, n1, k))  # as drawn, not as the plan's look asked
            if n1 - n0 < wl.t - 1e-6 and not getattr(wl, "wfull", False):
                w_["band"] = True  # a band narrower than the wall, labelled face to face round it (2026-12-15)
            if getattr(wl, "wlw", {}).get((a, b), 0.0) > _HAIR:  # docs/adr/0026: lines thicker than a hair
                w_["lw"] = round(wl.wlw[(a, b)] * fx, 2)
            if (a, b) in getattr(wl, "sunk", {}):
                w_["sunk"] = True
            if (a, b) in getattr(wl, "mushed", ()):
                w_["mush"] = True  # spec_simulator_windows: made over in its walls' fill and a grey
            if (a, b) in getattr(wl, "pale", ()):
                w_["pale"] = True  # how it looks: a dense window of a thin wall, its lines pale  # R66: the frame in the wall ends, in the label
            if getattr(wl, "dark", False):
                w_["dark"] = True  # R78 (amended): drawn darker than its grey wall on purpose
            if (a, b) in getattr(wl, "thick", {}):
                c, w, nk, _ = wl.thick[(a, b)]
                w_.update(thick=True, c=round(c / wl.t, 3), w=round(w / wl.t, 3), knots=nk)
            wins.append(w_)
    if wins:
        entry["wins"] = wins
    slides = [{"sub": wl.ssub[ab], "axis": [round(float(v), 2) for v in T([at(wl.p0, wl.p1, ab[0], 0), at(wl.p0, wl.p1, ab[1], 0)]).reshape(-1)],
               "t": round(wl.t * fx, 2)}
              for wl in walls for ab in getattr(wl, "ssub", {})
              if any(cu[0] == ab[0] and cu[1] == ab[1] and cu[2] == "door-s" for cu in wl.cuts)]
    if slides:
        entry["slides"] = slides  # the sliding doors by subtype, as drawn
    if _PASSAGES:  # R54: every passage with what foreign ink its clearance holds, for tools/evaluate_passages.py
        entry["passages"] = [{"kind": k, "poly": [round(float(v), 2) for v in T(r).reshape(-1)], "blocked": n}
                             for k, r, n in _PASSAGES]
    if _NOGAP:  # R24: the doors drawn in a corner with no gap (unlabelled), for tools/evaluate_doors.py
        entry["nogap"] = [{"cls": c, "poly": [round(float(v), 2) for v in T(r).reshape(-1)]} for c, r in _NOGAP]
    if _GLUED:  # R50, R51: the look-alikes glued to walls (unlabelled), for tools/eval_glued.py
        entry["glued"] = [{"cls": c, "poly": [round(float(v), 2) for v in T(r).reshape(-1)]}
                          for c, r in _GLUED]
    anns, n_tilted = [], 0
    for kind, pp, kp in annotate(walls):
        if not clip_ok(pp):
            continue
        arr = T(pp)  # R28: with the sheet's resolution; R91: turned
        arr = np.round(arr, 2).astype(np.float32)  # as written: the audit measures the stored polygon
        if cv2.contourArea(arr) * min(1.0, NET_SIDE / max(W, H)) ** 2 < 4:  # R28: a sliver at the network's input is not labelled
            continue
        x, y, w, h = cv2.boundingRect(np.round(arr).astype(np.int32))
        a = {"image_id": i, "category_id": CATS.index(kind),
             "segmentation": [[round(float(v), 2) for v in arr.reshape(-1)]], "bbox": [x, y, w, h],
             "area": float(cv2.contourArea(arr)), "iscrowd": 0}
        if kind == "wall":
            a["style"] = kp["style"]
            if kp["pillar"]:  # R37: the audit balances the pillars against the marks
                a["pillar"] = True
            if kp["faint"]:  # R44: the kind of the faint pattern in a solid fill
                a["faint"] = kp["faint"]
        elif kp:
            kp = dict(kp)
            if kp.pop("sill", False):  # R46
                a["sill"] = True
            a["door_kp"] = {k: [[round(float(x_), 2), round(float(y_), 2)] for x_, y_ in T(v)] for k, v in kp.items()}
        anns.append(a)
        ang = cv2.minAreaRect(arr)[2] % 90
        n_tilted += kind in ("wall", "window") and min(ang, 90 - ang) > 5
    SIZE, LW = NET_SIDE, 1.0  # R94: the frame back for whatever reads it after the plan
    return entry, anns, n_tilted


def generate(out, n, seed, preview=None, preview_n=24):
    """n plans into out. On a big set the plans are drawn by a pool of processes (one per core but two); a small one
    (the tests) is drawn here, in this process, where a test may have changed a constant. Both give the same set"""
    os.makedirs(f"{out}/images", exist_ok=True)
    coco = {"images": [], "annotations": [], "categories": [{"id": i, "name": c} for i, c in enumerate(CATS)]}
    n_tilted = 0
    for d, what, share in ((FURN_DIR, "real furniture pieces", P_FURN_STAMP), (NEG_DIR, "negative pieces", P_NEG)):
        if share and not os.path.isfile(os.path.join(d, "index.json")):
            print(f"warning: {d} is not there -- the set is drawn without the {what}, not by the recipe of docs/adr/0006")
    t0 = time.time()
    jobs = [(out, seed, i) for i in range(n)]
    workers = min(max(1, (os.cpu_count() or 1) - 2), n // PAR_MIN_PLANS)
    pool = multiprocessing.get_context("spawn").Pool(workers) if workers > 1 else None
    try:
        results = pool.imap(_one_plan, jobs, chunksize=4) if pool else map(_one_plan, jobs)
        for i, (entry, anns, tilted) in enumerate(results):
            coco["images"].append(entry)
            for a in anns:
                coco["annotations"].append({"id": len(coco["annotations"]), **a})
            n_tilted += tilted
            progress(i, n, t0, "plans")
    finally:
        if pool:
            pool.close()
            pool.join()
    with open(f"{out}/instances_synth.json", "w", encoding="utf-8") as fh:
        json.dump(coco, fh)
    print(f"{n} plans, {len(coco['annotations'])} objects ({n_tilted} tilted walls/windows) -> {out}")
    if preview:
        write_preview(out, coco, preview, preview_n)


COL = {"wall": (255, 120, 0), "window": (255, 0, 255), "door": (0, 200, 255), "door2": (0, 0, 255),
       "opening": (0, 200, 0), "door-s": (0, 160, 0), "door-f": (160, 0, 160),
       "fireplace": (0, 90, 200)}


def write_preview(out, coco, pdir, k):
    """image | the same with filled annotations (class colours), door hinges as red dots"""
    os.makedirs(pdir, exist_ok=True)
    by = {}
    for a in coco["annotations"]:
        by.setdefault(a["image_id"], []).append(a)
    for im in coco["images"][:k]:
        g = cv2.imread(f"{out}/images/{im['file_name']}", cv2.IMREAD_COLOR)
        ov = g.copy()
        for a in by.get(im["id"], []):
            name = CATS[a["category_id"]]
            p = np.round(np.array(a["segmentation"][0]).reshape(-1, 2)).astype(np.int32)
            cv2.fillPoly(ov, [p], COL[name])
        mix = cv2.addWeighted(g, 0.4, ov, 0.6, 0)
        for a in by.get(im["id"], []):
            for h in a.get("door_kp", {}).get("hinge", []):
                cv2.circle(mix, (int(h[0]), int(h[1])), 3, (0, 0, 220), -1)
        cv2.imwrite(f"{pdir}/{os.path.splitext(im['file_name'])[0]}.jpg", np.hstack([g, mix]),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(f"preview: {min(k, len(coco['images']))} -> {pdir}")


def run(argv=None):
    """a set of plans (the command line's arguments, or argv): opens with its banner, closes with its time"""
    ap = argparse.ArgumentParser(description="synthetic floor plans by the rules and the recipe of docs/adr/0006; "
                                             "there is no rule or recipe parameter")
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=400)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--preview")
    ap.add_argument("--preview-n", type=int, default=24)
    a = ap.parse_args(argv)
    banner("synthetic plans", f"{a.out}: {a.n} plans, seed {a.seed}")
    generate(a.out, a.n, a.seed, a.preview, a.preview_n)
    finished()
