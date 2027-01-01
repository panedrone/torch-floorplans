"""
=== panedrone: part of the synthetic plan generator (tools/training/generator/common/synth_plans.py) -- the sheet: rendering one plan, colour, the sheet in the air, the scale of the resample, the labels, the set and its preview.

Not a module of its own: tools/training/generator/common/synth_plans.py runs every part of tools/training/generator/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

PAR_MIN_PLANS = 50  # generate(): a pool of processes only from this many plans a process (a test set is drawn here)


# docs/adr/0006 R28 (the author, 2026-12-16): the sheet's long side in this range -- the grid's (SHEET_CELLS, plan.py;
# 320-2048 log-normal before); None: the drawing scale kept (the tests)
SHEET_LONG = (640, 1024)  # ~~(256, 1024)~~ ~~(640, 1280)~~ (the author, 2026-12-22): SHEET_LONG_MIN, SHEET_LONG_MAX of plan.py
_CELL = (1024, 1024)  # the plan's cell of the grid (w, h), set by _one_plan()
KEEP_PLAN = True  # the plan's image written into its set (synth_plans, the validation); the pass turns it off when no
# audit reads the set (augment_set.py without --keep, the author 2026-12-16)
LAST_PLAN = None  # the image _one_plan() drew last, as it is written: the pass (augment_set._draw()) makes its scenes
# from it in memory, never reading its file back


# docs/adr/0006 R28: the size of the objects at the network's input (2026-12-16; the sheet's pixels before), (min, max) of the plan's median:
# the thickness of a wall, the width of a door (its longer side). The resolution is drawn inside the scales that keep
# both, never blind to the detail
OBJ_PX = {"wall": (3.0, 25.0), "door": (12.0, 240.0)}  # the wall 25 px at most (the author, 2026-12-31, docs/adr/0114: as in
# v226 and v227; 20 in v228 lost the thick walls; 46 before, the thickest real window)


# the author, 2026-12-22: the sheet always square, its side the cell's long side; the plan laid out in the cell's
# frame (its aspect and which way it lies, the grid's die) in the middle, the rest empty paper -- a turn by 90 then
# keeps the sheet's shape (a 1280 x 512 sheet turned was a strip 410 x 1024)
# ~~SQUARE_SHEET = True~~ (the author, 2026-12-23: the drawing turned whole on a sheet big enough for any angle, the
# input picture the box round the turned drawing, the rest of the sheet's paper in its corners; augmented at that
# size, then shrunk to the network's side as at inference -- tools/training/augmentation/augment_set.py)
SQUARE_SHEET = False
P_TURN = 0.5  # R91, docs/adr/0126 (the author, 2026-12-31): plans turned whole, the rest dead straight as a program draws them ...
TURN_DEG = (-15.0, 15.0)  # ... by an angle uniform here, a photo a little askew, at the drawing's resolution, the labels with it; never
# mirrored
_LT = 0.0  # R91: the long side of the plan's turned drawing, set by _one_plan()
_AL = 0.0  # the long side of the drawing area itself, unturned: what the sheet's size is taken by (the author,
# 2026-12-23: the area by the grid, then turned whole, the input the box round it -- up to the area's diagonal)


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
_WALLS = None  # the look of its walls (wall_look()), set by _one_plan() once the walls are known, before the windows


ROLES = ("other", "floor", "decor", "furniture", "labels", "walls", "openings", "background")


_PASS = None  # R54: the clearances of the plan's passages (bool), set by render() for every step that draws
_GAPINK = np.zeros((SIZE, SIZE), bool)  # R54: what the gaps drew (windows, doors, openings, sliding doors), set by render()
_PIECES = np.zeros((SIZE, SIZE), bool)  # docs/adr/0121: the boxes of the pieces at the gaps, set by render()
_OWN = {}  # R54: (wall id, a, b) -> the pixels a passage drew itself, set by render()
_PASSAGES = []  # R54: (kind, gap rectangle, foreign pixels in its clearance) of the plan being drawn


def passages_blocked(walls, roles):
    """R54 measured on the drawing: for every passage -- a sliding door, an opening, an empty passage (no garage door,
    no bay) -- the pixels of its clearance, off its own wall and its own label, that a later step drew as furniture
    or as an opening or decor (another door's swing, a balcony, a look-alike, a piece at a window, a box, a dimension
    line); text (_TEXT), the floor and the drawings of the gaps (_GAPINK: a gap beside touching the clearance's edge,
    a door's swing being kept off by clear_ok()) do not count, nor does the furniture (docs/adr/0121) -> [(kind, gap rectangle, pixels)]"""
    bad = np.isin(roles, [ROLES.index(r) for r in (("decor", "openings") if AT_ANY_GAP else ("decor", "furniture", "openings"))]) & ~_TEXT & ~_GAPINK & ~_PIECES
    out = []
    for wl in walls:
        for a, b, kind, side, hinge in wl.cuts:
            if kind not in ("door-s", "opening") and not (kind == "empty" and hinge in (0, GAP_LINE)):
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
    global TEXT_FONT, _PASS, _TEXT, _GAPINK, _PIECES
    _PASS = passage_clearance(walls) > 0
    _OWN.clear()
    _GAPINK = np.zeros((SIZE, SIZE), bool)  # R94: the canvas of this plan
    _TEXT = np.zeros((SIZE, SIZE), bool)
    _PIECES = np.zeros((SIZE, SIZE), bool)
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
    stray_plan(f"{_STRIPES}:stray")  # docs/adr/0108
    _FRAMES.clear()
    win_look = _WINLOOK or window_look(rnd)  # R45: drawn with the plan (_one_plan()), before anything asks annotate() for a label
    _LOOK["win"] = win_look  # the look itself, for window_type() in the image entry
    _LOOK["wtype"] = win_look["type"]  # the type of the plan's windows, for the image entry ...
    _LOOK["wuneven"] = bool(win_look.get("uneven"))  # ... and type 3 with the wide paper at the faces ...
    _LOOK["wmid"] = "dash" if win_look["dash"] else "knots" if win_look["knots"] else "bar" if win_look["thick"] else ""  # ... type 1's middle ...
    _LOOK["wface"] = "sill" if win_look["sill"] else "faces" if win_look["rims"] else "bare"  # ... type 4's faces and sill ...
    _LOOK["wboss"] = bool(win_look["boss"])  # ... and its frame blocks; types 3 and 4: lines across the ends
    _LOOK["wends"] = bool(win_look["ends"])
    wlook = _WALLS or wall_look(walls, rnd)  # thrown with the plan (_one_plan()); a scene drawn alone: here
    dress_walls(walls, wlook)  # every wall its tones: a window is reckoned against its wall
    plan_windows(walls, win_look)  # "One look a plan", 3: every window its band, before anything is drawn
    for wl in walls:
        wl.ssub = {}  # the subtypes of the sliding doors as drawn
    p_sill = P_DOOR_SILL_V101 if DOORS_V101 else P_DOOR_SILL
    sills = bool(p_sill) and rnd.random() < p_sill  # R46; no random number drawn when off
    _DOOR_HOLLOW[:] = [True] if DOOR_BRUSHES and rnd.random() < P_DOOR_HOLLOW else []  # the plan's leaves hollow or
    _ARC_DASH[:] = [True] if P_ARC_DASH and rnd.random() < P_ARC_DASH else []  # its swings dashed (docs/adr/0078)
    _SILL_TWO[:] = [True] if sills and rnd.random() < P_SILL_TWO else []  # its sills two lines (docs/adr/0078)
    # a line, every swing door alike, the look-alikes too (the author, 2026-12-24)
    sills = sills and not _ARC_DASH  # no dashed line across a door's gap (the author, 2026-12-30, docs/adr/0078)
    for wl in walls:
        wl.sill = {(c[0], c[1]) for c in wl.cuts
                   if sills and c[2] in ("door", "door2")}  # every swing door of the plan (the author, 2026-12-22)
    figure_gaps(walls, poly, win_look, rnd)  # R55
    for wl in walls:  # empty gaps: outer ones look like windows, inner ones like doors
        for c in wl.cuts:
            if c[2] == "empty" and c[4] != GAP_LINE:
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
    for wl in walls:  # nothing stands on a fireplace: kept free as a gap
        for f in wl.fires:
            cv2.fillPoly(gap_mask, [ipoly(fire_label(wl, f))], 255, cv2.LINE_8)
    # the walls' look was thrown before the windows (wall_look()); here its groups as drawn
    global _WLOOK
    style, in_style, ink = wlook["styles"][0], wlook["styles"][-1], wlook["ink"]
    tones, faint = wlook["tones"], wlook["faint"]
    parts = wall_parts(wall_mask, walls, wlook["styles"])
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
    if not clean:  # the small rooms tiled up to the faces (ADR 0063), by their own dice
        tile_floors(img, rooms, poly, random.Random(f"{_STRIPES}:tiles"))
    pre = img.copy()
    img[gaps_paper(walls) > 0] = 255  # the floors filled, then the gaps cut out of them: the paper, every drawing
    slide_floors(img, pre, walls, random.Random(f"{_STRIPES}:slide_floor"))  # but a slider's: its room's floor
    mark("floor")
    floor = img.copy()  # R37: the marks keep off what is drawn on the floor, not off the floor's own pattern
    decorate(img, rooms, poly, rnd, max(w.t for w in walls if w.outer) / 2, None)
    mark("decor")
    at_win = bool(P_AT_WIN) and rnd.random() < P_AT_WIN  # R53; no random number drawn when off
    win_gaps = np.zeros_like(gap_mask)  # R53: the window gaps, kept free when nothing else is kept from them
    if at_win:
        for wl in walls:
            for a, b, kind, *_ in wl.cuts:
                if kind == "window":
                    cv2.fillPoly(win_gaps, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 2, a=a, b=b))], 255, cv2.LINE_8)
    distract(img, rooms, poly, gap_mask, rnd, win_gaps if at_win else None)
    if AT_ANY_GAP:
        win_gaps |= gap_mask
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
    img[wall_mask > 0] = 255  # decoration never shows through walls
    for (mask, st), tone, f in zip(parts, tones, faint):
        draw_wall_style(img, mask, st, ink, rnd, walls, tone)
        if f:
            faint_fill(img, mask, ink, f[0], f[1], rnd)
    stripe_walls(img, walls, parts, tones)  # R95: by its own dice
    if P_JAMBS and rnd.random() < P_JAMBS:  # no random draw while off: plans up to v37 unchanged
        hollow_jambs(img, walls, ink, rnd)
    if P_FRAMED_WALL and rnd.random() < P_FRAMED_WALL:  # R49; no random number drawn when off
        framed_walls(img, walls, poly, ink, rnd)
    for wl in walls:  # the fireplaces, over their walls
        for f in wl.fires:
            draw_fireplace(img, wl, f, ink)
    mark("walls")
    roles[wall_mask > 0] = ROLES.index("walls")
    frame, framed = wall_frame(img, parts)  # R103: the walls' outline as drawn, kept at every gap (keep_frame() below)
    # the window look is chosen at the start (R45); in 30% of the plans the windows are drawn lighter than the walls
    # (light grey thin lines in a dark wall)
    win_ink = ink  # R62 (2026-12-09): the walls' ink; the light windows' ink is withdrawn

    lw = lw_(1)  # R94
    # spec_simulator_windows, mush windows (the author, 2026-12-20): never thrown -- made where the grey lines of a
    # window of type 3 or 5 stand too close (window_tight()); ~~one draw a plan, P_WIN_MUSH with grey walls among its
    # walls, P_WIN_MUSH_SOLID with black walls alone; every window of the plan alike~~ (2026-12-16)
    rnd.random()  # the old draw kept: the plan's stream as before
    mush = _MUSH_OK  # one style a drawing (mush_plan(), set by dress_walls() before the windows were reckoned)
    mush = mush and win_look.get("type") != 2  # never type 2 (the author, 2026-12-18): no lines between its faces, a
    # grey strip with nothing in it -- a grey wall to the eye (the draw kept: the plan's stream as before)
    mush5 = win_look.get("type") == 5  # type 5: a share of its clusters made mush in any wall (the author, 2026-12-20)
    mush_deg = mush_degree(rnd) if mush or mush5 else 0.0  # the draughtsman's madness, one a plan
    for wl in walls:
        wd = window_ink(win_look, *wl.tones)  # R78: the look's offset over the darkest of this wall
        wl.dark = wl.tones[2] is not None and wd < wl.tones[2]  # a window darker than its grey wall, for the audit
        g_ = 0 if len(parts) == 1 or wl.outer else 1
        wl.mush = tones[g_] if mush and tones[g_] is not None else None  # grey lines alone (2026-12-20)
        for a, b, kind, side, hinge in wl.cuts:
            if kind == "window":
                before = img.copy()
                made = wl.mush is not None and window_type(wl.t, win_look, wl.win[(a, b)]) in (3, 5) and window_tight(
                    wl, a, b, win_look)  # its lines too close: made mush (the author, 2026-12-20)
                fill = wl.mush
                if mush5 and not made and rnd.random() < P_WIN5_MUSH:  # a cluster made mush, in any wall
                    made, fill = True, tones[g_] if tones[g_] is not None else ink
                look_w = mush_look(win_look) if made else win_look
                if wl.bay:  # no sill box off a face: the next one stands at an angle to it
                    look_w = dict(look_w, sill=False)
                draw_window(img, wl, a, b, wd, rnd, look_w, wl.win[(a, b)], solid=ink,  # R78; reckoned, never redrawn
                            room=room_side(wl, a, b, poly) if wl.outer else None)
                if made:  # made over once it is drawn
                    window_mush(img, before, wl, a, b, fill, mush_deg)
                    wl.mushed = getattr(wl, "mushed", set()) | {(a, b)}
                if wl.bay:
                    miter_cut(img, before, wl, wd)
                _GAPINK[img != before] = True
                if win_look["balcony"] and wl.outer and not wl.bay and not in_porch(wl, a, b) and rnd.random() < BALCONY_GAPS:  # R47
                    draw_balcony(img, wl, a, b, thin_ink(win_ink), rnd, poly, wall_mask)
            elif kind == "opening" and OPEN_DRAWN:
                before = img.copy()
                draw_opening(img, wl, a, b, ink, rnd)
                _OWN[(id(wl), a, b)] = img != before  # R54: its own lines are no foreign ink in its clearance
                _GAPINK[_OWN[(id(wl), a, b)]] = True
            elif kind == "door-s" and SLIDE_DRAWN:
                wl.slide = getattr(wl, "slide", {})
                before = img.copy()
                wl.slide[(a, b)] = draw_sliding(img, wl, a, b, hinge, ink, rnd)  # R67: its label; its brush (ADR 0043)
                _OWN[(id(wl), a, b)] = img != before
                _GAPINK[_OWN[(id(wl), a, b)]] = True
                if win_look["balcony"] and wl.outer and rnd.random() < BALCONY_GAPS:  # R47: a door out to it
                    draw_balcony(img, wl, a, b, thin_ink(win_ink), rnd, poly, wall_mask, door=True)
            elif kind == "empty":  # nothing drawn in the gap -- but for the gate's line
                if hinge == GAP_LINE:
                    before = img.copy()
                    draw_gap_line(img, wl, a, b, side, ink)
                    _OWN[(id(wl), a, b)] = img != before
                    _GAPINK[_OWN[(id(wl), a, b)]] = True
                elif hinge in (4, 5):  # R56: the stick, hair lines at a face (unlabelled)
                    for j in range(int(side)):
                        q = (wl.t / 2 - 0.5 - j * _GAP_HAIR) * (1 if hinge == 4 else -1)
                        cv2.line(img, ipoly([at(wl.p0, wl.p1, a, q)])[0], ipoly([at(wl.p0, wl.p1, b, q)])[0],
                                 win_ink, _GAP_HAIR, cv2.LINE_AA)
                elif hinge in (6, 7):  # R56: the solid stroke at a face (labelled wall)
                    n0, n1 = edge_band(wl, side, hinge)
                    cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=n0, n1=n1))], ink,
                                 cv2.LINE_AA)
            else:
                if (a, b) in wl.sill:  # R46: one line closing the swing's sector (docs/adr/0078; ~~a window of
                    draw_sill(img, wl, a, b, side, ink, lw)  # type 2~~, ~~a double line at the faces~~)
                before = img.copy()
                draw_door(img, wl, a, b, kind, side, hinge, ink, lw)
                _GAPINK[img != before] = True
                if win_look["balcony"] and wl.outer and not in_porch(wl, a, b) and rnd.random() < BALCONY_GAPS:  # R47: a door out to it
                    draw_balcony(img, wl, a, b, thin_ink(win_ink), rnd, poly, wall_mask,
                                 avoid=door_geom(wl, a, b, kind, side, hinge)[0], door=True)
    keep_frame(img, frame, framed)  # R103: the walls' outline kept at every gap, every style, no exception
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
    false = [rnd.choice(FALSE_DOOR_PLACES) for _ in range(rnd.randint(*FALSE_DOORS_N))]  # the false doors' places
    if "wall" in false:  # R51
        glued_doors(img, walls, gap_mask, ink, lw, rnd, false.count("wall"))
    if at_win:  # R53: outside too
        pieces_at_windows(img, walls, gap_mask, poly, rnd)
        if AT_ANY_GAP:  # by its own dice
            pieces_at_gaps(img, walls, gap_mask, poly, random.Random(f"{_STRIPES}:gaps"))
    for place in ("corner", "air"):  # R24
        if place in false:
            doors_without_opening(img, walls, poly, ink, lw, rnd, false.count(place), air=place == "air")
    mouth_dash(img, walls, ink)  # docs/adr/0117
    stray_dashes(img, walls, poly, gap_mask, ink)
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
        img = colourize(img, roles, rooms, poly, rnd, gaps_paper(walls))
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


def colourize(img, roles, rooms, poly, rnd, gaps=None):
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
        for k, q in enumerate(rooms):
            if rnd.random() < 0.8:
                x0, y0, x1, y1 = q
                cv2.rectangle(zone, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), k + 1, -1)
        zoned = empty & (zone > 0) & (gaps is None or gaps == 0)  # no zone in the gaps (the author, 2026-12-22: they are cut out of the floors)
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
    doors' median when none is cut yet"""
    sizes = {"wall": [], "door": []}
    for kind, pp, _ in annotate(walls, objects=True):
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
    al = _AL or _LT
    lo, hi = SHEET_LONG[0] / al, SHEET_LONG[1] / al  # ~~/ _LT~~ (2026-12-23: the area brought into SHEET_LONG)
    for k, m in _obj_medians(walls, door).items():
        if m:
            a, b = OBJ_PX[k]
            lo = max(lo, min(a / m, net))
            if b / m < net:
                hi = min(hi, b / m)
    return lo, hi


def sheet_cell(rnd):
    """R28 (0033): the die -- one cell of SHEET_CELLS, every cell alike -> (w, h)"""
    return SHEET_CELLS[rnd.randrange(len(SHEET_CELLS))]


def cell_frame(cell, size):
    """R27 (0033): the frame the plan is laid out in -- the cell's aspect, its long side size -> (CW, CH)"""
    w, h = cell
    return (size, int(round(size * h / w))) if w >= h else (int(round(size * w / h)), size)


def sheet_scale(walls, rnd, door=None):
    """R28 (2026-12-16): the sheet factor -- the long side of the plan's cell of the grid (_CELL), cut to what
    _scale_range() leaves; where nothing is left the detail wins: the smallest factor that keeps the minimum. Over 1
    the plan is drawn big (R94). rnd: kept for the callers (the die is cast in _one_plan())"""
    lo, hi = _scale_range(walls, door)
    if lo >= hi:
        return lo
    return min(max(max(_CELL) / (_AL or _LT), lo), hi)  # ~~/ _LT~~ (2026-12-23)


def annotate(walls, objects=False):
    """the labels of the plan -> [(class, polygon, more)]. objects True: the drawn things the steps of drawing go by
    (where a text may lie, where furniture stands off, the plan's scale, the look-alikes' counts) -- a swing double
    door whose leaves meet one thing, as it is drawn, though it is labelled two single doors (DOOR2_MEET_SINGLES,
    docs/adr/0100): the drawing of a plan does not follow the labelling"""
    anns = []
    for wl in walls:
        fig = getattr(wl, "fig", {})
        pieces, s, ns = [], -wl.e0, None
        for a, b, *_ in sorted(list(wl.cuts) + [fire_gap(wl, f) for f in wl.fires if fire_gap(wl, f)]):
            f = fig.get((a, b))  # R55: (side, edge, before, after, splayed)
            pieces.append((s, a, ns, (f[0], f[1], f[2], f[4]) if f and f[2] else None))
            s, ns = b, ((f[0], f[1], f[3], f[4]) if f and f[3] else None)
        pieces.append((s, wl.len + wl.e1, ns, None))
        for j0, j1 in getattr(wl, "jambs", ()):  # the door frames out of the wall's label (hollow_jambs(), 2026-12-20)
            cut = []
            for a, b, n0, n1 in pieces:
                if j1 <= a or j0 >= b:
                    cut.append((a, b, n0, n1))
                    continue
                if j0 > a:
                    cut.append((a, j0, n0, None))
                if j1 < b:
                    cut.append((j1, b, None, n1))
            pieces = cut
        for a, b, n0, n1 in pieces:
            if b - a > 3:
                anns.append(("wall", wall_piece(wl, a, b, n0, n1),
                             {"style": getattr(wl, "style", None), "pillar": wl.pillar,
                              "faint": getattr(wl, "faint", None)}))
        for a, b, kind, side, hinge in wl.cuts:
            if kind == "empty":  # an empty passage is not annotated, the gate's line neither (docs/adr/0109) -- but
                # for the solid stroke at its edge (R56); the gate's line a thing in the way all the same
                if objects and hinge == GAP_LINE:
                    anns.append(("gap-line", gap_line_label(wl, a, b, side),
                                 {"gap": gap_line_label(wl, a, b, side, grow=False)}))
                if hinge in (6, 7):
                    n0, n1 = edge_band(wl, side, hinge)
                    anns.append(("wall", seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=n0, n1=n1),
                                 {"style": getattr(wl, "style", None), "pillar": False,
                                  "faint": getattr(wl, "faint", None)}))
                continue
            if kind == "window":  # R45: the band of its lines
                for poly in window_labels(wl, a, b):  # one label, the whole span (the author, 2026-12-21)
                    anns.append((kind, poly, {"gap": window_label(wl, a, b, grow=False)}))
            elif kind == "door-s":  # R67; SLIDE_DRAWN off: no label of its own
                if SLIDE_DRAWN:
                    anns.append((kind, slide_label(wl, a, b), {"gap": slide_label(wl, a, b, grow=False)}))
            elif kind == "opening":  # R64; OPEN_DRAWN off: no label of its own
                if OPEN_DRAWN and (objects or open_lines(wl, a, b) == 2):  # one dashed line has no label
                    # (docs/adr/0109); a thing in the way either way
                    anns.append((kind, opening_label(wl, a, b), {"gap": opening_label(wl, a, b, grow=False)}))
            else:
                _, kp, leaves = door_geom(wl, a, b, kind, side, hinge)
                if (a, b) in getattr(wl, "sill", ()):  # R46: the door says it carries a sill
                    kp = dict(kp, sill=True)
                labs = door_labels(wl, a, b, kind, side, hinge, meet=not objects)  # R57: as drawn, not the box; a swing double door
                # two single doors (DOOR2_APART_SINGLES, DOOR2_MEET_SINGLES), a folding one too (DOOR2_FOLD_SINGLES)
                for k, (cls, poly, gap) in enumerate(labs):
                    one = kp if len(labs) == 1 else dict(kp, hinge=[leaves[k][0]], leaf_end=[leaves[k][1]]) if leaves \
                        else dict(kp, hinge=[kp["hinge"][k]])  # a half of a folding door: its own jamb, the middle fold
                    anns.append((cls, poly, dict(one, gap=gap)))  # R102: the gap for the audits
        for f in wl.fires:  # the breast (or the box) and the hearth, one rectangle
            anns.append(("fireplace", fire_label(wl, f), None))
    return anns


def draw_sill(img, wl, a, b, side, ink, lw):
    """R46 as in nature (the author, 2026-12-26, docs/adr/0078): a door's sill across the gap [a, b], from jamb to jamb,
    by the brush of the door's swing (door_stroke(): its ink, its line): one line at the face the door swings to -- with
    the leaf and the arc it closes the swing's sector -- or two, one at each face (_SILL_TWO). Solid alone: with a
    dashed swing no sill at all (the author, 2026-12-30: a dashed line across a gap is no door's).
    ~~A window of type 2 (2026-12-24)~~: a sill is no window"""
    if _ARC_DASH:
        return
    for q in ((1, -1) if _SILL_TWO else (1,)):
        q = q * side * (wl.t / 2 - 0.5)
        door_stroke(img, [at(wl.p0, wl.p1, a, q), at(wl.p0, wl.p1, b, q)], ink, lw)


def label_gap(a):
    """R102: the gap of a stored label, no piece of wall in it (its "gap" field), what the audits measure in; the label
    itself where it has none (a wall, a fireplace, a label of a set before R102)"""
    return a.get("gap") or a["segmentation"][0]


def clip_ok(poly):
    p = np.array(poly)
    return (p >= 0).all() and (p[:, 0] <= CW - 1).all() and (p[:, 1] <= CH - 1).all()  # R27: inside the frame


def scale_plan(walls, rooms, poly, k):
    """R94: the plan laid out and its gaps cut, multiplied by k -- the walls (ends, thicknesses, cuts,
    junctions, fireplaces, the empty gaps the balance left), the rooms, the outline, the jogs' strips and the
    small rooms -> (rooms, poly)"""
    for w in walls:
        w.p0, w.p1 = (w.p0[0] * k, w.p0[1] * k), (w.p1[0] * k, w.p1[1] * k)
        w.t, w.e0, w.e1, w.len = w.t * k, w.e0 * k, w.e1 * k, w.len * k
        w.cuts = [(c[0] * k, c[1] * k, *c[2:]) for c in w.cuts]
        w.blocked = [(a * k, b * k) for a, b in w.blocked]
        if w.bay:
            w.bay = dict(w.bay, cut=tuple(v * k for v in w.bay["cut"]))
        w.porches = [(a * k, b * k) for a, b in w.porches]
        w.fires = [(a * k, b * k, side, dict(look, **{q: look[q] * k for q in FIRE_PX}))
                   for a, b, side, look in w.fires]
        if hasattr(w, "bal_empty"):
            w.bal_empty = {(a * k, b * k) for a, b in w.bal_empty}
    _JOGS[:] = [([(x * k, y * k) for x, y in pts], (sx * k, sy * k)) for pts, (sx, sy) in _JOGS]
    _CELLS[:] = [(tuple(v * k for v in r), front, s0 * k, s1 * k) for r, front, s0, s1 in _CELLS]
    return [tuple(v * k for v in r) for r in rooms], [(x * k, y * k) for x, y in poly]


ROOM_WIN_TRIES = 40  # a plan whose big room on an outer wall holds no window is drawn again, with new dice, this many
# times at most (the author, 2026-12-22: "no drawing without windows, never; no big outer room without windows")


def rooms_lit(walls, rooms, look):
    """every big room on an outer wall (room_spans()) has a window in a stretch of outer wall that the plan's look holds
    (the author, 2026-12-22)"""
    for r in rooms:
        spans = [x for x in room_spans(walls, r) if window_in(x[0], look) is not None]
        if room_spans(walls, r) and not room_lit(spans):
            return False
    return True


def _one_plan(job):
    """plan i of the set of the given seed -> (image entry, labels without ids, tilted walls/windows). Every plan has
    its own random stream, seeded by (seed, i): the plans are drawn in any order and in any process, the set stays
    the same. A plan with a big outer room and no window there drawn again (rooms_lit(), ROOM_WIN_TRIES)"""
    for n in range(ROOM_WIN_TRIES + 1):
        got = _one_plan_try(job, n)
        if got is not None:
            return got
    raise AssertionError("unreachable: the last try is always kept")




def _one_plan_try(job, n):
    """_one_plan()'s try n: its dice seeded by (seed, i) and n past the first -> its result, or None where a big room
    on an outer wall holds no window (the last try kept whatever it holds)"""
    out, seed, i, *given = job  # given: the turn of the scene's set (plan_scene.set_of()), else by the dice
    key = f"{seed}:{i}" + (f":again{n}" if n else "")
    global PX, _DK, _CLUTTER, _GRAND, CW, CH, _HAIR, _GAP_HAIR, _TSCALE, _PALE_SHARE, _NET_CAP, _GX, _GY, _LT, _AL, _NET_LONG
    rnd = random.Random(key)
    global _STRIPES, _DOOR_W
    _STRIPES = f"{key}:stripes"  # R95: the stripes' own dice
    _DOOR_W = random.Random(f"{key}:door").uniform(*DOOR_LEN)  # one single door's width a plan, its own dice,
    # whatever the walls (the author, 2026-12-24; ~~DOOR_T thicknesses of its inner walls~~, v193-v195)
    global SIZE, LW
    SIZE, LW = NET_SIDE, 1.0  # R94: every plan starts on the frame of the network's input
    _HAIR = _GAP_HAIR = 1  # R63: every plan is built at the drawing's hair -- the one before leaves nothing (the bands of R45 read it)
    global _CELL
    _CELL = sheet_cell(rnd)  # R27, R28: the die names the cell of the grid
    CW, CH = cell_frame(_CELL, SIZE)
    PX = rnd.uniform(1.0, SIZE / 640)
    global _WINLOOK
    _WINLOOK = window_look(rnd)  # the windows' type first: type 4 has thick outer walls, never a dense plan
    throw_bay(random.Random(f"{seed}:{i}:bay"), random.Random(f"{key}:bay"))  # docs/adr/0117: one coin a plan
    if _BAY:
        _WINLOOK = dict(_WINLOOK, sunk=False)  # its posts have no room for a frame sunk into them
    four = _WINLOOK["type"] == 4
    # P_DENSE of all the plans, every one among those not of type 4; no random number drawn when off
    dense = not four and bool(P_DENSE) and rnd.random() < P_DENSE / (1 - type4_share())  # every brush alike (2026-12-21)
    _DK = rnd.uniform(0.45, 0.7) if dense else 1.0
    if dense:
        PX = _DK  # the absolute sizes (furniture, pillars, text) shrink with the rooms
    _GRAND = not dense and rnd.random() < P_GRAND  # R26
    if _GRAND:
        PX = rnd.uniform(*GRAND_PX)
    _CLUTTER = bool(P_CLUTTER) and rnd.random() < P_CLUTTER  # no random number drawn when off
    global _F
    _SLIDE_PICK.clear()  # ADR 0043: the plan's sliding doors, one slider brush a wall brush and place, thrown as met
    _OPEN_PICK.clear()  # ... and its openings, one opening brush a wall brush
    od = random.Random(f"{key}:open")  # the openings' dash and gap, one a drawing (2026-12-21), own dice
    _OPEN_DASH[:] = list(OB.throw(od))
    sl = random.Random(f"{key}:slide_leaves")  # ADR 0074: the sliders' real leaves (P_SLIDE_LEAVES), own dice
    _SLIDE_REAL[:] = [sl.randrange(len(slide_leaves()))] if SLIDE_LEAVES and sl.random() < P_SLIDE_LEAVES else []
    tr = random.Random(f"{key}:turn")  # R91: its own dice, the plan's stream untouched
    turn = tr.uniform(*TURN_DEG) if tr.random() < P_TURN else 0.0
    if given and given[0] is not None:
        turn = float(given[0])
    _TURN[0] = turn  # the label boxes of the gaps kept apart as the turned drawing has them (label_free())
    co, si = abs(math.cos(math.radians(turn))), abs(math.sin(math.radians(turn)))
    LT = _LT = max(CW * co + CH * si, CW * si + CH * co)  # the long side of the turned drawing
    _AL = max(CW, CH)  # the area's own (2026-12-23)
    _NET_CAP = NET_SIDE / LT  # dense windows: the sheet at the network's input (win_net())
    # step 1's scale before the walls (docs/adr/0043, the author, 2026-12-18: "for each sheet size the thicknesses it
    # takes"): the cell's own factor, cut by R28 to the doors' median (the walls' is the dictionary's own); the
    # network's input, the hair there and its grid known, the walls' thicknesses are taken from the dictionary of the
    # sheet -- whole px at the input, the outer ones a row of the table of window looks that holds the plan's look
    f = sheet_scale([], rnd, door=0.055 * SIZE * _DK) if SHEET_LONG else 1.0  # None: the drawing scale (the tests)
    ts_ = f * min(1.0, NET_SIDE / (LT * f))
    _NET_LONG = min(NET_SIDE, LT * f)  # WINDOW_TABLES: the picture's long side at the input (2026-12-23)
    hair_in = hair_of(f) * ts_
    W_, H_ = max(1, int(round(CW * f))), max(1, int(round(CH * f)))  # the sheet, then the network's input
    k_ = min(1.0, NET_SIDE / max(W_, H_))  # (scenes.load_image_polys(): round(w * k))
    grid_ = "free" if turn else "grid"
    if f > 1:  # R94: a big sheet is drawn at f, its hair and grid then as the big branch below sets them -- the look
        # and the walls reckoned against them, or the windows they chose do not read when drawn (2026-12-22: 34 of 108
        # big sheets with no window at all)
        gb = min(1.0, NET_SIDE / (LT * f))
        hair_in, grid_ = _hair(gb) * gb, "free"

    def snap(t_out, t_in):
        if t_out * ts_ > OBJ_PX["wall"][1]:  # thrown past the most: thrown anew under it, evenly, the partitions in their share
            k = rnd.uniform(4.0, OBJ_PX["wall"][1]) / (t_out * ts_)
            t_out, t_in = t_out * k, t_in * k
        T_out, T_in = wall_pair(t_out * ts_, t_in * ts_, hair_in, grid_, _WINLOOK)
        return T_out / ts_ + 1e-6, T_in / ts_ + 1e-6

    while True:  # steps 2 and 3: the house in the sheet, its walls and small rooms; one sticking out: another
        _CELLS.clear()
        poly, walls, rooms, _ = make_plan(rnd, dense, thick=four, snap=snap if SHEET_LONG else None)
        _JOGS.clear()
        if P_JOG and rnd.random() < P_JOG:  # R70; no random number drawn when off
            add_jogs(walls, poly, rnd)
        add_small_walls(walls, rooms, poly, rnd)
        unglue(walls)  # R25
        if all(clip_ok(pp) for _, pp, _ in annotate(walls, objects=True)):
            break
    # ~~step 1's scale, the walls known: R28, R63; the windows' paper by the look of step 1 (R86)~~ (2026-12-18: taken
    # before the walls, above)
    _PALE_SHARE = 1.0 if rnd.random() < P_WIN_PALE else 0.0  # pale windows: the whole plan ("One look a plan", 1)
    _F = f
    _HAIR, _TSCALE = hair_of(f), f * min(1.0, NET_SIDE / (LT * f))
    _GAP_HAIR = max(1, round(1 / f)) if f < 1 else 1  # R63: the doors, openings, look-alikes
    _GX, _GY = (round(W_ * k_) if k_ < 1 else W_) / CW, (round(H_ * k_) if k_ < 1 else H_) / CH
    if turn:  # R91: a turned sheet's lines as drawn
        _GX = _GY = 0.0
    if f > 1:  # R94: a big sheet's hair and grid already as the big branch draws them (the hair of the big drawing in
        # the drawing's px, its lines on no pixels), so that every window reckoned before it reads when drawn
        # (2026-12-22: 34 of 108 big sheets with no window at all)
        _HAIR, _GX, _GY = _hair(min(1.0, NET_SIDE / (LT * f))) / f, 0.0, 0.0
    # ~~outer walls under WIN_EDGES_T at the input drawn that thick (docs/adr/0041)~~ (2026-12-18: the dictionary of
    # the walls' thicknesses gives them a row of the table with windows)
    room = Room(walls)
    global _WALLS
    _WALLS = wall_look(walls, rnd)  # the walls' tones before the windows: a window is reckoned against its wall
    dress_walls(walls, _WALLS)
    outer = [wl for wl in walls if wl.outer and not wl.pillar]
    # "One look a plan", 4: the scale and the walls' tones known, a look that fewer than WIN_WALLS_MIN outer walls hold
    # is thrown again whole, with new dice, of any type (the author, 2026-12-17, docs/adr/0041: "plans without windows
    # are forbidden"; until then only a look no outer wall held, and only where three flush lines fitted some wall --
    # a plan of thin walls drew none): WIN_WALLS_MIN, or as many outer walls as are WIN_EDGES_T thick at the input;
    # ~~400 throws at most, then the best of them~~ (2026-12-18, docs/adr/0043: the table of window looks,
    # tools/training/generator/windows/window_brushes.json, decides: the plan's look kept where the table holds it in enough outer walls, else one
    # look taken from the table among those it holds there, once, no throws again; the walls the look does not hold
    # get no window, as "One look a plan", 3 says)
    need = min(WIN_WALLS_MIN, sum(1 for wl in outer if wl.t * _TSCALE >= WIN_EDGES_T))
    if need and sum(1 for wl in outer if table_holds(wl, _WINLOOK)) < need:
        wr = random.Random(f"{key}:winlook")  # their own dice, the plan's stream untouched
        want = table_look(outer, need, wr) or table_look(outer, 1, wr)
        if want:
            _WINLOOK = dict(window_look(wr, want), **({"sunk": False} if _BAY else {}))
    _WINLOOK = bay_look(walls, random.Random(f"{key}:baylook")) or _WINLOOK
    faces = [wl for wl in outer if wl.bay]
    # R78 by the walls' tones (the author, 2026-12-18): the walls' tones known, the windows' lines take an offset of the
    # ten that leaves the opening lighter than the wall in enough outer walls -- one throw among those, no throw again
    if need and sum(1 for wl in outer if window_in(wl, _WINLOOK) is not None) < need:
        inks = ink_offsets(outer, _WINLOOK, need) or ink_offsets(outer, _WINLOOK, 1)
        if inks:
            _WINLOOK = dict(_WINLOOK, ink=random.Random(f"{key}:winink").choice(inks))
    if faces and any(window_in(wl, _WINLOOK) is None for wl in faces):  # ... and in every face of the bay
        inks = ink_offsets(faces, _WINLOOK, len(faces))
        if inks:
            _WINLOOK = dict(_WINLOOK, ink=random.Random(f"{key}:bayink").choice(inks))
    if rnd.random() < P_FIRE:  # step 3's last: the fireplaces take their wall and room before any gap
        add_fireplaces(walls, rooms, poly, rnd)
    loggia = bool(P_LOGGIA) and rnd.random() < P_LOGGIA  # R56; no random number drawn when off
    make_plan_gaps(walls, poly, rnd, room, loggia, rooms)  # step 4; the big outer rooms' windows first
    light_rooms(walls, rooms, rnd, room)  # every big outer room a window (the author, 2026-12-22): what is still left
    poly = add_porch(walls, poly, room, random.Random(f"{key}:porch{n}"))  # docs/adr/0127, by its own dice
    if n < ROOM_WIN_TRIES and not bay_ok(walls):  # the coin gave a bay, and it is not there or has no windows: again
        return None
    if n < ROOM_WIN_TRIES and not rooms_lit(walls, rooms, _WINLOOK):  # a big outer room without a window: again
        return None
    if n < ROOM_WIN_TRIES and any(sum(c[2] == "empty" for c in wl.cuts) > EMPTY_A_WALL for wl in walls):
        return None  # a small room's gap no door fitted made a second empty passage in a wall (EMPTY_A_WALL): again
    if n < ROOM_WIN_TRIES and not rooms_reached(walls):
        return None  # a room no passage fitted into, closed: again (the author, 2026-12-22: no room without an entrance)
    # ~~no door from the street: again (the author, 2026-12-22)~~ withdrawn by the author, 2026-12-24: a second floor
    # or a half-basement has none
    big = f if f > 1 else 0.0
    if big:  # R94: laid out at 1024, then everything multiplied: drawn at the sheet's size, no resample
        rooms, poly = scale_plan(walls, rooms, poly, big)
        CW, CH, PX, SIZE, LW = int(round(CW * big)), int(round(CH * big)), PX * big, int(round(NET_SIDE * big)), big
        LT = _LT = LT * big
        f = _F = 1.0
        _NET_CAP = NET_SIDE / LT
        _HAIR, _TSCALE = hair_of(f), min(1.0, NET_SIDE / LT)
        _GAP_HAIR = lw_(1)
        _GX = _GY = 0.0  # the big sheet's lines as drawn
        # the windows reckoned again as drawn: a big outer room without a window that reads, or a plan with no window
        # at all, drawn again (2026-12-22: the big sheets lost their windows -- reckoned at the drawing's pixels, not
        # the big sheet's, a window read before and not when drawn)
        lit = any(any(c[2] == "window" for c in wl.cuts) and window_in(wl, _WINLOOK) is not None
                  for wl in walls if wl.outer)
        if n < ROOM_WIN_TRIES and not (lit and rooms_lit(walls, rooms, _WINLOOK)):
            return None
    img = render(walls, rooms, poly, rnd)[:CH, :CW]  # R27: the sheet cut to the frame
    DW, DH, fs, ox, oy = CW, CH, f, 0, 0
    if SQUARE_SHEET and CW != CH:  # the sheet square, the plan's frame in its middle, the rest the paper's colour
        DW = DH = max(CW, CH)
        ox, oy = (DW - CW) // 2, (DH - CH) // 2
        edge = np.concatenate([img[0], img[-1], img[:, 0], img[:, -1]])
        sq = np.empty((DH, DW) + img.shape[2:], img.dtype)
        sq[:] = np.median(edge, 0).astype(img.dtype)
        sq[oy:oy + CH, ox:ox + CW] = img
        img = sq
    M = np.float64([[1, 0, ox], [0, 1, oy]])  # R91: the drawing -> the (square, turned) sheet (DW x DH)
    if turn:
        R = cv2.getRotationMatrix2D(((DW - 1) / 2, (DH - 1) / 2), turn, 1.0)
        cs = np.float64([[0, 0], [DW - 1, 0], [0, DH - 1], [DW - 1, DH - 1]]) @ R[:, :2].T + R[:, 2]
        R[:, 2] -= cs.min(0)
        M = np.hstack([R[:, :2], (R[:, :2] @ (ox, oy) + R[:, 2])[:, None]])
        DW, DH = (int(math.ceil(v)) + 1 for v in cs.max(0) - cs.min(0))
        edge = np.concatenate([img[0], img[-1], img[:, 0], img[:, -1]])  # the paper's colour (2026-12-23; white before)
        paper = tuple(float(v) for v in np.atleast_1d(np.median(edge, 0)))
        img = cv2.warpAffine(img, R, (DW, DH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                             borderValue=paper if len(paper) > 1 else paper[0])
        # ~~if SHEET_LONG: fs = min(f, SHEET_LONG[1] / max(DW, DH))  # the long side kept in SHEET_LONG~~ (2026-12-23:
        # the turned picture kept whole, up to the cell's diagonal; augmented at that size, then shrunk to the
        # network's side as at inference)
    W, H = max(1, int(round(DW * fs))), max(1, int(round(DH * fs)))
    fx, fy = W / DW, H / DH

    def T(pts):  # R91, R28: drawing points -> the sheet's (turned, resampled)
        arr = np.asarray(pts, np.float64).reshape(-1, 2)
        return ((arr @ M[:, :2].T + M[:, 2]) * (fx, fy)).astype(np.float32)

    interp = rnd.choice([cv2.INTER_AREA, cv2.INTER_LINEAR, cv2.INTER_CUBIC] if f < 1 else
                        [cv2.INTER_LINEAR, cv2.INTER_CUBIC])
    img = cv2.resize(img, (W, H), interpolation=interp)
    fn = f"synth_{seed}_{i:05d}.png"
    if KEEP_PLAN:
        cv2.imwrite(f"{out}/images/{fn}", img)
    global LAST_PLAN
    LAST_PLAN = img
    entry = {"id": i, "file_name": fn, "width": W, "height": H, **({"tags": ["grand"]} if _GRAND else {}),
             **({"big": round(big, 3)} if big else {}),
             **({"turn": round(turn, 2)} if turn else {}),
             "marks": _LOOK.get("pillar", 0), "wtype": _LOOK.get("wtype", 0),
             "wuneven": _LOOK.get("wuneven", False), "wmid": _LOOK.get("wmid", ""),
             "wface": _LOOK.get("wface", ""), "wboss": _LOOK.get("wboss", False),
             "wends": _LOOK.get("wends", False)}  # R37: the unlabelled irregular pillars drawn (small_marks())
    # R45: the gaps drawn with the gate's one line (unlabelled, docs/adr/0109), for tools/training/torch/eval_garage.py
    garage = [[round(float(v), 2) for v in T(seg_rect(wl.p0, wl.p1, wl.t, a=c[0], b=c[1])).reshape(-1)]
              for wl in walls for c in wl.cuts if c[2] == "empty" and c[4] == GAP_LINE]
    if garage:
        entry["garage"] = garage
    wins = []  # R45, R75: every window with what is drawn in its label, for tools/training/generator/windows/evaluate_windows.py
    for wl in walls:
        for (a, b), (n0, n1, k) in getattr(wl, "win", {}).items():
            if not any(cu[0] == a and cu[1] == b and cu[2] == "window" for cu in wl.cuts) or not clip_ok(
                    window_label(wl, a, b)):
                continue
            w_ = {"poly": [round(float(v), 2) for v in T(window_label(wl, a, b, grow=False)).reshape(-1)],  # the gap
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
    if _PASSAGES:  # R54: every passage with what foreign ink its clearance holds, for tools/training/generator/common/evaluate_passages.py
        entry["passages"] = [{"kind": k, "poly": [round(float(v), 2) for v in T(r).reshape(-1)], "blocked": n}
                             for k, r, n in _PASSAGES]
    if _FRAMES:  # the door frames over the wall ends (out of the walls' labels, 2026-12-20), for tools/training/generator/windows/evaluate_windows.py
        entry["frames"] = [[round(float(v), 2) for v in T(r).reshape(-1)] for r in _FRAMES]
    if _NOGAP:  # R24: the doors drawn in a corner or in the air with no gap (unlabelled), for tools/training/generator/doors/evaluate_doors.py
        entry["nogap"] = [{"cls": c, "place": where, "poly": [round(float(v), 2) for v in T(r).reshape(-1)]}
                          for c, r, where in _NOGAP]
    stray = [k for k in _STRAY_LINES if k[0] != "free arc"]  # docs/adr/0108, 0111
    if stray:  # the unlabelled lines, their ends
        entry["stray"] = [{"place": place, "kind": kind, "axis": [round(float(v), 2) for v in T([p, q]).reshape(-1)]}
                          for place, p, q, kind in stray]
    if any(k[0] == "free arc" for k in _STRAY_LINES):
        entry["stray_arc"] = True  # tried under a free arc: the arc may have found no room
    if _SHAPES_DRAWN:  # docs/adr/0132: the unlabelled shapes, their outlines
        entry["shapes"] = [{"kind": kind, "place": place, "style": style, "poly": [round(float(v), 2) for v in T(pts).reshape(-1)]}
                           for kind, place, style, pts in _SHAPES_DRAWN]
    if _GLUED:  # R50, R51: the look-alikes glued to walls (unlabelled), for tools/training/torch/eval_glued.py
        entry["glued"] = [{"cls": c, "poly": [round(float(v), 2) for v in T(r).reshape(-1)]}
                          for c, r in _GLUED]
    anns, n_tilted = [], 0
    for kind, pp, kp in annotate(walls):
        if kind == "door-s" and not clip_ok(pp):  # ~~the label cut at the frame (2026-12-20)~~ (the author, 2026-12-23:
            # no cut label; slide_ok() keeps a slider off the edge, and one past it all the same draws the plan again)
            if n < ROOM_WIN_TRIES:
                return None
            pp = [(min(max(x, 0.0), CW - 1), min(max(y, 0.0), CH - 1)) for x, y in pp]  # the last try only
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
        if kind != "wall" and kp and "gap" in kp and kind not in ("door", "door2", "door-f"):  # R102
            a["gap"] = [round(float(v), 2) for v in np.round(T(kp["gap"]), 2).reshape(-1)]
            kp = None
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
            gap = kp.pop("gap", None)  # R102: the label with no piece of wall, what the audits measure in
            if gap is not None:
                a["gap"] = [round(float(v), 2) for v in np.round(T(gap), 2).reshape(-1)]
            if kp:
                a["door_kp"] = {k: [[round(float(x_), 2), round(float(y_), 2)] for x_, y_ in T(v)]
                                for k, v in kp.items()}
        anns.append(a)
        ang = cv2.minAreaRect(arr)[2] % 90
        n_tilted += kind in ("wall", "window") and min(ang, 90 - ang) > 5
    SIZE, LW = NET_SIDE, 1.0  # R94: the frame back for whatever reads it after the plan
    _NET_LONG = 0.0  # WINDOW_TABLES: the first size for whatever draws after the plan (the stand)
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
       "opening": (0, 200, 0), "door-s": (0, 160, 0), "door-f": (160, 0, 160), "gap-line": (160, 160, 0),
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
