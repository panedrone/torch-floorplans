"""
=== panedrone: part of the synthetic plan generator (tools/training/generator/common/synth_plans.py) -- the look of the walls: their styles and tones, framed runs, faint patterns, figured gaps, door jambs, plants and pale letters over walls, strips.

Not a module of its own: tools/training/generator/common/synth_plans.py runs every part of tools/training/generator/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

#            [1, SIZE / 640] -- 1 == a finely detailed drawing, SIZE / 640 == a 640 plan blown up
MIX_STYLES = 0.4  # share of plans whose inner walls have their own style


# docs/adr/0006 R44: a black wall with a faint pattern inside is a black wall. Share of the wall groups drawn solid
# whose ink carries the pattern; its kinds, equally; how much lighter than the ink it gets at most (levels, per group)
P_FAINT_FILL = 0.4


FAINT_KINDS = ["grain", "mottle"]  # "hatch" withdrawn 2026-12-10: no hatching anywhere


FAINT_DEPTH = (10, 40)
STRIPE_KINDS = ("none", "along", "diagonal")  # R95: one a plan: smooth, along the wall, at 45 degrees to it
STRIPE_KIND_W = (1, 0, 1)  # half none, half at 45 degrees; the lengthwise stripes out (2026-12-17, docs/adr/0051; a third each before)
STRIPE_PITCH = (3.0, 7.0)  # px at the network's input, the pitch of the old hatching (R40), dark and light stripes equal
STRIPE_DARK = (6.0, 40.0)  # levels under the fill, one depth a plan
STRIPE_TILT = 3.0  # degrees off the drawing's axes: a tilted wall, no 45-degree stripes (R42)
_STRIPES = "0:0:stripes"  # the seed of the stripes' own dice, set by _one_plan(): the plan's stream untouched


P_FRAMED_WALL = 0.0  # docs/adr/0006 R49: plans with framed outer walls ... (switched off by the author 2026-12-11 -- a paper strip
# along a wall, labelled wall, is the picture of a window; left at 0.1 in this line by mistake until 2026-12-18)


FRAMED_WALLS = 0.6  # ... this share of their outer walls ...


FRAMED_T_MIN = 8.0  # ... this thick (px) or more ...


FRAMED_STRIP_W = (0.5, 0.75)  # ... a paper strip this share of the thickness along the outer face ...


FRAMED_RIB_STEP = (2.0, 5.0)  # ... crossed by pairs of ribs this many thicknesses apart ...


FRAMED_RUN_MIN = 4.0  # ... on runs of solid wall this many thicknesses long or more; labelled wall


P_WALL_PLANT = 0.4  # R73: plans with round symbols standing on a wall, the leaves over its ink, unlabelled ...


WALL_PLANT_N = (1, 3)  # ... this many ...


WALL_PLANT_AT = (0.4, 0.3, 0.3)  # ... at a wall's end, at a jamb, anywhere along ...


WALL_PLANT_FICUS = 0.8  # ... a ficus in this share, a floor lamp in the rest


P_WALL_LETTERS = 0.3  # R74: plans with pale words laid over the drawing, their strokes across walls, unlabelled ...


WALL_LETTERS_N = (1, 2)  # ... this many words ...


WALL_LETTERS_H = (1.5, 4.0)  # ... the letters this many wall thicknesses high (12 px at least) ...


WALL_LETTERS_K = (0.1, 0.3)  # ... blended in at this strength (a wall of 40 lighter by about 20-60) ...


WALL_LETTERS_HOLLOW = 0.4  # ... hollow letters in this share of the words


P_FIG = 0.3  # docs/adr/0006 R55: plans with figured gaps ...


FIG_GAPS = 0.6  # ... this share of the gaps of their walls ...


FIG_T_MIN = 8.0  # ... this thick (px, x PX) or more ...


FIG_NARROW = (0.25, 0.6)  # ... the narrow part (the frame) this share of the thickness from one face ...


FIG_WIDEN = (0.3, 1.2)  # ... the niche in the rest this many thicknesses wider a side ...


FIG_KEEP = 0.5  # ... this share of the thickness of solid wall kept around it ...


FIG_SPLAY = 0.5  # ... splayed in this share of the plans, else stepped


# v41 (docs/adr/0006 R18): share of plans with unlabelled outlined strips glued along the face of a filled wall (a
# shelf, a counter, a closet rod): an empty outline pressed to a filled wall is never a wall
P_WALL_STRIP = 1.0  # docs/adr/0006 R35: every plan (was 0.4)


# v38 (docs/adr/0006): share of plans whose door jambs are drawn as small outlined WHITE blocks across the wall line
# (door frames, as on example4 of the viewer pool); 0 == none
P_JAMBS = 0.3
JAMB_ALONG = (0.3, 0.8)  # a frame along the wall, wall thicknesses (the author, 2026-12-18: an ordinary door's box)
JAMB_OUT = (1.0, 4.0)  # ... past each face, px at the network's input


# v40 (docs/adr/0006): furniture drawn by the rules of real drawings (furnish()): one-pixel lines at any scale, real
# pieces thinned to one pixel; a closed outline that no wall and no door zone cuts; at a wall it stands at the wall's
# FACE; where it stands follows its kind; never narrower than two wall thicknesses; a fill is rare, light and
# outlined, lighter than the walls; floors lighter than the walls. The walls' look is chosen before anything is drawn
# under them (the filled furniture of v30..v39, any tone up to wall-dark, is gone)
_WLOOK = None  # the walls' look of the current plan -- fill tones, ink, median and largest thickness


# wall fills, one per plan (inner walls their own in MIX_STYLES of the plans); every wall label carries its "style"
# (docs/adr/0001: "grey" without an outline is new in v27, "grey-framed" is the "grey" of v26 and before)
WALL_STYLES = ["solid", "grey", "grey-framed"]  # docs/adr/0006 R42, R43: no wall is an empty outline, none is hatched
WALL_STYLE_W = (0.68, 0.16, 0.16)  # 2026-12-10: the real plans, 68% solid and 32% grey (framed or not)
GREY_MIN, GREY_MAX = 110, 150  # the tone of a grey wall group, no frame: never paler than 150 (the author, 2026-12-16; 190 before)
GREY_FRAMED_MAX = 210  # ... a grey-framed group: its black frame holds it (the author, 2026-12-16)
GREY_PILLAR_MAX = 150  # R41: a group with a free-standing pillar, framed or not


def wall_look(walls, rnd):
    """the walls' look of a plan, thrown before anything of it is drawn and before its windows are reckoned against
    their walls: {"ink", "styles": the outer walls' style (and the inner walls' own, in MIX_STYLES of the plans),
    "tones": the grey of each group (None: no grey), "faint": its faint pattern (kind, depth) or None (R44)}. Wall
    styles by their shares; piers, stubs and pillars are walls too and get the style of their wall group"""
    ink = rnd.randint(0, 60)
    mix = rnd.random() < MIX_STYLES
    style = rnd.choices(WALL_STYLES, WALL_STYLE_W)[0]
    styles = [style, rnd.choice([s for s in WALL_STYLES if s != style])] if mix else [style]

    def grey_max(k, st):  # the palest of a grey group: by its frame, and R41's free-standing pillar
        outer = None if len(styles) == 1 else k == 0
        free = any(w.pillar and w.blocked != [(-1e9, 1e9)] and (outer is None or w.outer == outer) for w in walls)
        return GREY_PILLAR_MAX if free else GREY_FRAMED_MAX if st == "grey-framed" else GREY_MAX

    tones = [rnd.randint(GREY_MIN, grey_max(k, st)) if st in ("grey", "grey-framed") else None
             for k, st in enumerate(styles)]
    faint = [(rnd.choice(FAINT_KINDS), rnd.randint(*FAINT_DEPTH)) if st == "solid" and rnd.random() < P_FAINT_FILL
             else None for st in styles]
    return {"ink": ink, "styles": styles, "tones": tones, "faint": faint}


def wall_body(t, style, ink, tone, faint):
    """a wall's profile across as draw_wall_style() draws it: [(px, level)] from face to face of a wall t px thick --
    the ink (under a faint pattern: its lightest); the grey; the grey between two outer rows of the ink"""
    if style == "solid":
        return [(t + 1.0, ink + (faint[1] if faint else 0))]
    if style == "grey":
        return [(t + 1.0, tone)]
    return [(1.0, ink), (t - 1.0, tone), (1.0, ink)]


def dress_walls(walls, look):
    """every wall its group's look: wl.style, wl.faint (R44, written into the labels too), wl.tones (style, ink, grey)
    and wl.body (wall_body())"""
    for wl in walls:
        g = 0 if len(look["styles"]) == 1 or wl.outer else 1
        f = look["faint"][g]
        wl.style, wl.faint = look["styles"][g], f[0] if f else None
        wl.tones = (wl.style, look["ink"], look["tones"][g])
        wl.body = wall_body(wl.t, *wl.tones, f)
    global _MUSH_OK
    _MUSH_OK = mush_plan(look)  # known before the windows are reckoned against their walls (window_in())


def wall_parts(wall_mask, walls, styles):
    """the wall groups of a plan as drawn: [(mask, style)] -- all the walls, or the outer and the inner ones apart"""
    if len(styles) == 1:
        return [(wall_mask, styles[0])]
    outer_mask = np.zeros_like(wall_mask)
    for wl in walls:
        if wl.outer:
            cv2.fillPoly(outer_mask, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 255, cv2.LINE_8)
    outer_mask[wall_mask == 0] = 0
    inner_mask = wall_mask.copy()
    inner_mask[outer_mask > 0] = 0
    return [(outer_mask, styles[0]), (inner_mask, styles[1])]


def figure_gaps(walls, poly, look, rnd):
    """docs/adr/0006 R55: in P_FIG of the plans FIG_GAPS of the gaps of the walls FIG_T_MIN px thick or more get a
    niche on one side -> wl.fig[(a, b)] = (side, the narrow part's inner edge across the wall, widening before a,
    widening after b, splayed); every wall gets its wl.fig ({} when none). The window band of a figured window moves
    into the narrow part; a figured door loses its sill (R46)"""
    for wl in walls:
        wl.fig = {}
    if not (P_FIG and rnd.random() < P_FIG):  # no random number drawn when off
        return
    splay = rnd.random() < FIG_SPLAY
    pg = np.array(poly, np.float32)
    for wl in walls:
        if wl.pillar or wl.bay or wl.t < FIG_T_MIN * PX:
            continue
        h, keep = wl.t / 2, max(2.0, FIG_KEEP * wl.t)
        others = [w for w in walls if w is not wl]
        cuts = sorted(wl.cuts)
        last = -wl.e0  # what came before along the wall ends here
        for i, (a, b, kind, side, hinge) in enumerate(cuts):
            nxt = cuts[i + 1][0] if i + 1 < len(cuts) else wl.len + wl.e1
            if (kind == "empty" and hinge >= 2) or rnd.random() >= FIG_GAPS:
                last = b
                continue
            if kind == "window" and look.get("type", 4) != 4:  # a figured window is a band narrower than the wall
                last = b  # at its jambs: type 4 alone (R17, G57, G60; 2026-12-10)
                continue
            if kind == "window":  # the niche inside the plan's outline
                mid = (a + b) / 2
                sg = -1 if cv2.pointPolygonTest(pg, tuple(float(v) for v in at(wl.p0, wl.p1, mid, -(h + 3))),
                                                False) >= 0 else 1
            elif kind in ("door", "door2"):  # away from the swing
                sg = -side if side else rnd.choice([-1, 1])
            else:
                sg = rnd.choice([-1, 1])
            narrow = rnd.uniform(*FIG_NARROW) * wl.t
            if kind == "window" and (narrow < WIN_EDGES_T * LW or narrow * _TSCALE < WIN_THIN_T
                                     or window_band(narrow, dict(look, wide=0.0)) is None):  # R82; R55: no figured
                # window with a narrow part too thin for its lines ("One look a plan", 3: the look reckoned there)
                last = b
                continue
            edge = sg * (h - (wl.t - narrow))  # the narrow part spans -sg*h .. edge
            e = rnd.uniform(*FIG_WIDEN) * wl.t
            room0, room1 = a - (last + keep), (nxt - keep) - b
            for j0, j1 in wl.blocked:
                if j1 <= a:
                    room0 = min(room0, a - (j1 + keep))
                elif j0 >= b:
                    room1 = min(room1, j0 - keep - b)
            w0, w1 = max(0.0, min(e, room0)), max(0.0, min(e, room1))

            def hits(s0, s1):  # the niche's rectangle reaches into another wall
                return any(_inside(o, at(wl.p0, wl.p1, s, q)) for o in others
                           for s in np.linspace(s0, s1, 6) for q in np.linspace(edge, sg * h, 3))
            if w0 >= 1.5 and hits(a - w0, a):
                w0 = 0.0
            if w1 >= 1.5 and hits(b, b + w1):
                w1 = 0.0
            w0, w1 = (w0 if w0 >= 1.5 else 0.0), (w1 if w1 >= 1.5 else 0.0)
            if not (w0 or w1):
                last = b
                continue
            wl.fig[(a, b)] = (sg, edge, w0, w1, splay)
            last = b + w1
            if kind == "window" and (a, b) in getattr(wl, "win", {}):  # the band in the narrow part
                n0, n1, k = window_band(narrow, dict(look, wide=0.0))  # R22, G63: never wide in a niche
                c = -sg * (h - narrow / 2)
                wl.win[(a, b)] = (n0 + c, n1 + c, k)
            getattr(wl, "sill", set()).discard((a, b))


def fig_span(wl, a, b):
    """R55: the cut [a, b] with its niche, along the wall"""
    f = getattr(wl, "fig", {}).get((a, b))
    return (a - f[2], b + f[3]) if f else (a, b)


def fig_poly(wl, a, b):
    """R55: the outline of the niche of the cut [a, b] (1 px past the face, as the gap mask)"""
    sg, edge, w0, w1, splay = wl.fig[(a, b)]
    out = sg * (wl.t / 2 + 1)
    pts = [(a, edge), (b, edge), (b + w1, out), (a - w0, out)] if splay else \
        [(a - w0, edge), (b + w1, edge), (b + w1, out), (a - w0, out)]
    return [at(wl.p0, wl.p1, s, q) for s, q in pts]


def wall_piece(wl, s, e, n_s=None, n_e=None):
    """the label of the wall piece [s, e]: its rectangle, less the niche (R55) of the gap before it (n_s) and after it
    (n_e), each (side, edge, width, splayed) or None"""
    h = wl.t / 2
    pts = []
    if n_s and n_s[0] < 0:  # the corner (s, -h)
        _, q, w, sp = n_s
        pts += ([(s, q)] if sp else [(s, q), (s + w, q)]) + [(s + w, -h)]
    else:
        pts.append((s, -h))
    if n_e and n_e[0] < 0:  # (e, -h)
        _, q, w, sp = n_e
        pts += [(e - w, -h)] + ([(e, q)] if sp else [(e - w, q), (e, q)])
    else:
        pts.append((e, -h))
    if n_e and n_e[0] > 0:  # (e, h)
        _, q, w, sp = n_e
        pts += ([(e, q)] if sp else [(e, q), (e - w, q)]) + [(e - w, h)]
    else:
        pts.append((e, h))
    if n_s and n_s[0] > 0:  # (s, h)
        _, q, w, sp = n_s
        pts += [(s + w, h)] + ([(s, q)] if sp else [(s + w, q), (s, q)])
    else:
        pts.append((s, h))
    return [at(wl.p0, wl.p1, u, v) for u, v in pts]


_FRAMES = []  # the door frames drawn over the wall ends (hollow_jambs()): their rectangles, for the audits -- a
# frame is no part of the wall's body, ~~and lies under its wall's label~~ out of it since 2026-12-20 (wl.jambs)


def hollow_jambs(img, walls, ink, rnd):
    """v38 (docs/adr/0006): door frames -- at both ends of every door / door2 / door-s gap a block, white with a 1-px
    outline in the wall ink, over the wall, centred on the axis. One size per plan. ~~0.8..1.5 wall thicknesses along
    the wall and 1.0..2.6 across it; the labels stay as they are, the parts that stick out not labelled~~ (the author,
    2026-12-18: "an ordinary door's box", never deep into the wall nor far past its faces) 0.3..0.8 thicknesses along
    (3 px at the network's input at least), past each face by 1..4 px at the network's input. ~~A sliding door's label
    takes its frames whole (wl.jframe)~~ (2026-12-18 to 2026-12-21: the leaves alone); the doors' labels as before."""
    k_along, out = rnd.uniform(*JAMB_ALONG), rnd.uniform(*JAMB_OUT)
    u = 1.0 / max(_TSCALE, 1e-6)  # one px at the network's input, in the drawing's px
    for wl in walls:
        for a, b, kind, side, hinge in wl.cuts:
            if kind not in ("door", "door2", "door-s") or (a, b) in getattr(wl, "fig", {}):  # R55: no frame there
                continue
            if kind == "door-s" and not SLIDE_DRAWN:  # nothing drawn in its gap, no frame either
                continue
            L, W = max(3.0 * u, wl.t * k_along), wl.t + 2 * out * u
            ends = []
            for s0, s1 in ((a - L, a), (b, b + L)):
                s0, s1 = max(-wl.e0, s0), min(wl.len + wl.e1, s1)
                if s1 - s0 < 2:
                    continue
                pp = ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1, n0=-W / 2, n1=W / 2))
                cv2.fillPoly(img, [pp], 255, cv2.LINE_8)
                cv2.polylines(img, [pp], True, ink, lw_(1), cv2.LINE_8)
                _FRAMES.append(np.array(seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1, n0=-W / 2, n1=W / 2), np.float32))
                wl.jambs = getattr(wl, "jambs", []) + [(s0, s1)]  # out of the wall's label (annotate(); the author,
                # 2026-12-20: a white box in a dark outline labelled wall taught the network a hollow wall is a wall)
                ends += [s0, s1]
            if kind == "door-s" and ends:
                wl.jframe = getattr(wl, "jframe", {})
                wl.jframe[(a, b)] = (min(ends), max(ends), W / 2)


def framed_runs(wl, margin):
    """R49: the runs (a, b) along wall wl where it may be drawn framed -- between its gaps, its junctions and its ends,
    margin off each, FRAMED_RUN_MIN thicknesses long or more"""
    runs, s = [], margin
    for a, b in sorted([fig_span(wl, c[0], c[1]) for c in wl.cuts] + [tuple(x) for x in wl.blocked]):
        if a - margin > s:
            runs.append((s, a - margin))
        s = max(s, b + margin)
    if wl.len - margin > s:
        runs.append((s, wl.len - margin))
    return [(a, b) for a, b in runs if b - a >= FRAMED_RUN_MIN * wl.t]


def framed_walls(img, walls, poly, ink, rnd):
    """R49: FRAMED_WALLS of the outer walls FRAMED_T_MIN px thick or more, drawn solid, get, on their runs (framed_runs()), a paper
    strip along the outer face (the face line kept) crossed by pairs of ribs; the labels do not change"""
    pg = np.array(poly, np.float32)
    for wl in walls:
        if not wl.outer or wl.pillar or wl.bay or wl.t < FRAMED_T_MIN * LW or rnd.random() >= FRAMED_WALLS \
                or getattr(wl, "style", "solid") != "solid":  # R49 (2026-12-09): solid walls only, any tone
            continue
        t, h = wl.t, wl.t / 2
        out = [s for s in (-1, 1) if cv2.pointPolygonTest(
            pg, tuple(float(v) for v in at(wl.p0, wl.p1, wl.len / 2, s * (h + 3))), False) < 0]
        if not out:
            continue
        s = out[0]
        n0, n1 = sorted((s * (h - rnd.uniform(*FRAMED_STRIP_W) * t), s * (h - 1.0)))
        step, gap = rnd.uniform(*FRAMED_RIB_STEP) * t, rnd.uniform(1.5, 3.0)
        for a, b in framed_runs(wl, 2 * t):
            cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, t, a=a, b=b, n0=n0, n1=n1))], 255, cv2.LINE_AA)
            face = s * (h - 0.5)  # the face line, whole again where the paper's antialiased edge touched it
            cv2.line(img, ipoly([at(wl.p0, wl.p1, a, face)])[0], ipoly([at(wl.p0, wl.p1, b, face)])[0], ink, lw_(1),
                     cv2.LINE_AA)
            k = max(1, int((b - a) // step))
            for j in range(1, k):
                u = a + (b - a) * j / k
                for v in (u - gap / 2, u + gap / 2):
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, v, n0)])[0], ipoly([at(wl.p0, wl.p1, v, n1)])[0], ink, lw_(1),
                             cv2.LINE_AA)


def _frame_edge(mask):
    """the pixels of a wall mask's outline, the gap ends included: where a grey-framed wall draws its dark frame"""
    return (cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0) & (mask > 0)


def wall_frame(img, parts):
    """the walls' outline as drawn, for keep_frame(): (its pixels, the image as the walls left it) -- of every style:
    a grey-framed wall's dark frame, a solid wall's ink, a grey wall's fill"""
    frame = np.zeros(img.shape[:2], bool)
    for mask, st in parts:
        frame |= _frame_edge(mask)
    return (frame, img.copy()) if frame.any() else (None, None)


def keep_frame(img, frame, drawn):
    """R103 (the author, 2026-12-21): "if the walls are drawn with a frame, it is kept at every gap, no exception";
    the same day, of every style: "we keep the style of the walls the same along their runs and at the gaps' ends" --
    every pixel of the walls' outline a gap drawn after the walls (a window's paper, a slider) left lighter, put back
    as the walls drew it; a gap's line over it, darker, stays"""
    if frame is not None:
        back = frame & (img > drawn)
        img[back] = drawn[back]


def draw_wall_style(img, mask, style, ink, rnd, walls=(), tone=None):
    """one wall style on one wall mask; tone: the grey of a grey wall, chosen beforehand (render())"""
    inner = mask > 0
    edge = _frame_edge(mask)
    if style == "solid":
        img[inner] = ink
    elif style == "grey":  # grey fill, no outline (v27, docs/adr/0001)
        img[inner] = rnd.randint(GREY_MIN, GREY_MAX) if tone is None else tone
    elif style == "grey-framed":  # grey fill with a dark outline ("grey" up to v26)
        img[inner] = rnd.randint(GREY_MIN, GREY_FRAMED_MAX) if tone is None else tone
        img[edge] = ink
    else:
        raise ValueError(f"no such wall style: {style}")  # docs/adr/0006 R42, R43: neither hollow nor hatched


def faint_fill(img, mask, ink, kind, depth, rnd):
    """R44: a faint pattern in the ink fill of one wall mask, never lighter than ink + depth. "hatch": lines one way
    at 45 degrees, 1 px, 3..6 px apart, the outline left in the ink; "grain": every pixel its own; "mottle": soft
    blotches of 4..24 px"""
    inner = mask > 0
    h, w = mask.shape
    if kind == "hatch":
        step = rnd.randint(3, 6)
        yy, xx = np.mgrid[0:h, 0:w]
        lines = ((xx + (yy if rnd.random() < 0.5 else -yy)) % step) == 0
        edge = cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
        img[inner & lines & ~edge] = ink + depth
        return
    rng = np.random.default_rng(rnd.getrandbits(32))
    if kind == "grain":
        f = rng.random((h, w), dtype=np.float32)
    else:
        cell = rnd.randint(4, 24)
        f = rng.random((max(2, h // cell), max(2, w // cell)), dtype=np.float32)
        f = np.clip(cv2.resize(f, (w, h), interpolation=cv2.INTER_CUBIC), 0, 1)
    img[inner] = np.round(ink + depth * f[inner]).astype(np.uint8)


def stripe_walls(img, walls, parts, tones):
    """R95: the stripes of the plan's kind in the walls of the grey and grey-framed groups (parts, tones: render()'s),
    on the pixels of the group's tone only, by the stripes' own dice"""
    sr = random.Random(_STRIPES)
    kind = sr.choices(STRIPE_KINDS, STRIPE_KIND_W)[0]
    if kind == "none":
        return
    pitch, depth = sr.uniform(*STRIPE_PITCH) / max(_TSCALE, 1e-6), sr.uniform(*STRIPE_DARK)
    taken = np.zeros(img.shape[:2], bool)  # a pixel of two walls (a joint) striped once
    for wl in walls:
        g = 0 if len(parts) == 1 or wl.outer else 1
        tone = tones[g]
        if tone is None:
            continue  # a solid group
        ang = math.atan2(wl.p1[1] - wl.p0[1], wl.p1[0] - wl.p0[0])
        tilt = abs((math.degrees(ang) + 45.0) % 90.0 - 45.0)
        if kind == "diagonal" and (wl.pillar or tilt > STRIPE_TILT):
            continue  # R42's limits of the old hatching
        pp = ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))  # on the wall's own box
        x0, y0 = max(0, int(pp[:, 0].min())), max(0, int(pp[:, 1].min()))
        x1, y1 = min(img.shape[1], int(pp[:, 0].max()) + 1), min(img.shape[0], int(pp[:, 1].max()) + 1)
        if x1 <= x0 or y1 <= y0:
            continue  # off the sheet
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        cv2.fillPoly(m, [pp - np.int32([x0, y0])], 255, cv2.LINE_8)
        ys, xs = np.nonzero((m > 0) & (parts[g][0][y0:y1, x0:x1] > 0) & (img[y0:y1, x0:x1] == tone)
                            & ~taken[y0:y1, x0:x1])
        ys, xs = ys + y0, xs + x0
        taken[ys, xs] = True
        a = ang + (math.pi / 4 if kind == "diagonal" else 0.0)  # the stripes' way
        d = (xs - wl.p0[0]) * -math.sin(a) + (ys - wl.p0[1]) * math.cos(a)  # across the stripes
        k = np.clip(0.5 + 2.0 * np.cos(2.0 * math.pi * d / pitch), 0.0, 1.0)  # a square wave, its edges soft
        img[ys, xs] = np.round(np.maximum(tone - depth * k, 0.0)).astype(np.uint8)


def wall_plants(img, walls, rnd):
    """docs/adr/0006 R73: WALL_PLANT_N round symbols on straight walls, the middle within half the size of a face, at a
    wall's end, a jamb or anywhere along (WALL_PLANT_AT); never on a label of a gap or a door (grown by 2 px);
    unlabelled -> how many drawn"""
    forbid = np.zeros(img.shape[:2], np.uint8)
    for kind, pp, _ in annotate(walls, objects=True):
        if kind != "wall":
            cv2.fillPoly(forbid, [ipoly(pp)], 1, cv2.LINE_8)
    if _PASS is not None:
        forbid[_PASS] = 1  # R54: no plant in front of a passage
    forbid = cv2.dilate(forbid, np.ones((5, 5), np.uint8))
    straight = [w for w in walls if not is_tilted(w.p0, w.p1) and w.len > 2 * w.t]
    if not straight:
        return 0
    ink = rnd.randint(max(60, _WLOOK["ink"] + 40), 170) if rnd.random() < 0.7 else _WLOOK["ink"]
    drawn = 0
    for _ in range(rnd.randint(*WALL_PLANT_N)):
        kind = "plant" if rnd.random() < WALL_PLANT_FICUS else "lamp"
        size = max(_FURN_SIZE[kind][0] * PX * rnd.uniform(0.8, 1.4), 8.0, 2 * _WLOOK["t_med"])  # R10
        for _try in range(20):
            wl = rnd.choice(straight)
            r = rnd.random()
            if r < WALL_PLANT_AT[0]:  # at an end, a little past it or before it
                s_ = rnd.choice([-wl.e0, wl.len + wl.e1]) + rnd.uniform(-0.5, 0.5) * size
            elif r < WALL_PLANT_AT[0] + WALL_PLANT_AT[1] and wl.cuts:  # at a jamb
                c = rnd.choice(wl.cuts)
                s_ = rnd.choice([c[0] - 0.5 * size, c[1] + 0.5 * size]) + rnd.uniform(-0.2, 0.2) * size
            else:
                s_ = rnd.uniform(0, wl.len)
            q = rnd.choice([-1, 1]) * (wl.t / 2 + rnd.uniform(-0.5, 0.5) * size)
            cx, cy = at(wl.p0, wl.p1, s_, q)
            P = _symbol(kind, size, size, ink, rnd)
            if solid_stroke(P, _WLOOK["t_med"]):  # R1
                continue
            ph, pw = P.shape
            X, Y = int(round(cx - pw / 2)), int(round(cy - ph / 2))
            if X < 2 or Y < 2 or X + pw > CW - 2 or Y + ph > CH - 2:
                continue
            if (forbid[Y:Y + ph, X:X + pw][P < 255]).any():
                continue
            np.minimum(img[Y:Y + ph, X:X + pw], P, out=img[Y:Y + ph, X:X + pw])
            drawn += 1
            break
    return drawn


def wall_letters(img, walls, rnd):
    """docs/adr/0006 R74: WALL_LETTERS_N pale words of 5-10 Latin letters, centred on a point of a straight wall's axis,
    along it, across it or turned by up to 45 degrees, WALL_LETTERS_H of its thickness high, solid or hollow, blended
    in as a light tone at WALL_LETTERS_K; unlabelled -> how many words"""
    straight = [w for w in walls if not is_tilted(w.p0, w.p1) and w.len > 2 * w.t]
    if not straight:
        return 0
    H, W = img.shape[:2]
    n = 0
    for _ in range(rnd.randint(*WALL_LETTERS_N)):
        wl = rnd.choice(straight)
        cx, cy = at(wl.p0, wl.p1, rnd.uniform(0, wl.len))
        word = "".join(rnd.choice(string.ascii_lowercase) for _ in range(rnd.randint(5, 10)))
        font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_TRIPLEX])
        hgt = max(12.0, rnd.uniform(*WALL_LETTERS_H) * wl.t)
        (tw, th), _ = cv2.getTextSize(word, font, 1.0, 1)
        sc = hgt / max(1, th)
        thick = lw_(rnd.randint(1, 3))  # R94
        layer = np.zeros((H, W), np.uint8)
        org = (int(cx - tw * sc / 2), int(cy + hgt / 2))
        hollow = rnd.random() < WALL_LETTERS_HOLLOW
        cv2.putText(layer, word, org, font, sc, 255, thick + lw_(2 if hollow else 0), cv2.LINE_AA)
        if hollow:  # the outline only: the inside of every stroke taken out again
            cv2.putText(layer, word, org, font, sc, 0, thick, cv2.LINE_AA)
        u = unit((wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1]))
        along = math.degrees(math.atan2(u[1], u[0]))
        ang = rnd.choice([along, along + 90, along + rnd.uniform(-45, 45)])
        m = cv2.getRotationMatrix2D((float(cx), float(cy)), -ang, 1.0)
        a = cv2.warpAffine(layer, m, (W, H)).astype(np.float32) / 255.0
        k, tone = rnd.uniform(*WALL_LETTERS_K), rnd.uniform(235, 255)
        f = img.astype(np.float32)
        img[...] = np.clip(f * (1 - a * k) + tone * a * k, 0, 255).astype(np.uint8)
        if img.shape[:2] == (SIZE, SIZE):
            mark_text(0, 0, a > 0)
        n += 1
    return n


def wall_strips(img, walls, gap_mask, style_of, rnd):
    """v41 (docs/adr/0006 R18): 1..4 outlined strips, NOT annotated, each glued along one face of a filled wall: 0.8..2
    wall thicknesses deep, 3..12 depths long, empty, with a cross in every cell (shelves) or with a line along the
    middle (a rod). Never over a gap, a door swing, another wall or anything already drawn. The wall, drawn later,
    covers the side that lies on its face."""
    cand = [w for w in walls if not w.pillar and not is_tilted(w.p0, w.p1) and w.len >= 40 * PX]
    if not cand:
        return
    forbid = (gap_mask > 0).astype(np.uint8)
    for wl in walls:
        cv2.fillPoly(forbid, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
    for kind, pp, _ in annotate(walls, objects=True):
        if kind in ("door", "door2", "door-f", "door-s", "opening"):
            cv2.fillPoly(forbid, [ipoly(pp)], 1, cv2.LINE_8)
    if _PASS is not None:
        forbid[_PASS] = 1  # R54: no strip in front of a passage
    forbid = cv2.dilate(forbid, np.ones((3, 3), np.uint8))
    col = rnd.randint(_WLOOK["ink"], 170)
    need = rnd.randint(1, 4)
    for _ in range(need * 8):
        if need <= 0:
            break
        wl = rnd.choice(cand)
        d = max(4.0, rnd.uniform(0.8, 2.0) * wl.t)
        ln = rnd.uniform(3, 12) * d
        if ln > wl.len - 2 * wl.t:
            continue
        a = rnd.uniform(wl.t, wl.len - wl.t - ln)
        sgn = rnd.choice([1, -1])
        h = wl.t / 2
        n0, n1 = sorted((sgn * h, sgn * (h + d)))
        t0, t1 = sorted((sgn * (h + 2), sgn * (h + d)))
        rect = ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=a + ln, n0=n0, n1=n1))
        if rect.min() < 2 or rect.max() > SIZE - 3:
            continue
        m = np.zeros_like(forbid)
        cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=a + ln, n0=t0, n1=t1))], 1, cv2.LINE_8)
        v = img[m > 0]
        if (m & forbid).any() or v.size == 0 or int(v.max()) - int(v.min()) > 25:
            continue
        cv2.polylines(img, [rect], True, col, lw_(1), cv2.LINE_AA)
        inner = rnd.choice(["empty", "cross", "rod"])
        if inner == "rod":
            q = sgn * (h + d / 2)
            cv2.line(img, ipoly([at(wl.p0, wl.p1, a, q)])[0], ipoly([at(wl.p0, wl.p1, a + ln, q)])[0], col, lw_(1),
                     cv2.LINE_AA)
        elif inner == "cross":
            k = max(1, round(ln / d))
            for i in range(k):
                s0, s1 = a + ln * i / k, a + ln * (i + 1) / k
                for qa, qb in ((n0, n1), (n1, n0)):
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, qa)])[0], ipoly([at(wl.p0, wl.p1, s1, qb)])[0], col, lw_(1),
                             cv2.LINE_AA)
                if i:
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, n0)])[0], ipoly([at(wl.p0, wl.p1, s0, n1)])[0], col, lw_(1),
                             cv2.LINE_AA)
        forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
        _look("wall")
        need -= 1
