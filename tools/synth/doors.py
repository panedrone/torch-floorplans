"""
=== panedrone: part of the synthetic plan generator (tools/synth_plans.py) -- the doors: swing, double and folding doors, sliding doors, openings, entrance marks; the class of a cut.

Not a module of its own: tools/synth_plans.py runs every part of tools/synth/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

OPEN_DRAWN = True  # back on 2026-12-17 (v101.23, the author: the cause was not in them); was off: the author, 2026-12-16 (v101.18, with the sliding doors): the openings are placed as before, their
# gaps cut, but nothing is drawn in them and nothing labelled (an opening read as the window of type 1); True draws them
SLIDE_DRAWN = True  # back on 2026-12-17 (v101.23, as OPEN_DRAWN); was off: the author, 2026-12-16 (v101.18, by elimination): the sliding doors are placed as before, their gaps
# cut, but nothing is drawn in them and nothing labelled -- no leaves, no frames; True draws them again
SLIDE_N_W = (0.5, 0.2, 0.3)  # R61: 2, 3 or 4 leaves of a sliding door that is no wardrobe


SLIDE_OVER = (0.06, 0.15)  # R61: each leaf overlaps the next by this share of a leaf


SLIDE_TRACK3 = 0.3  # R61: three tracks (a triple snake) in this share of the doors of 3 leaves or more


SLIDE_LEAF_MIN = 3.0  # spec_simulator_sliding_doors (2026-12-15): a leaf this many px at the network's input at least, a leaf of
# paper between two tracks; a wall too thin for two such tracks takes none (slide_fits(), thin_sliders())


SLIDE_TEX_W = (0.42, 0.41, 0.17)  # R61: outline, outline grey, the ink (hair lines withdrawn 2026-12-15)


SLIDE_SUBS = ("snake", "step", "mirror", "face", "pocket", "slid")  # the subtypes (spec_simulator_sliding_doors) ...


SLIDE_SUB_W = (0.52, 0.09, 0.05, 0.11, 0.08, 0.15)  # ... one a plan, in these shares (provisional; the thin leaf 2026-12-15)


SLIDE_FACE_OVER = (0.0, 0.25)  # on the face: the leaves past each jamb by this share of the gap


SLIDE_POCKET = (0.33, 0.67)  # the pocket: its slot in the wall this share of the gap long


SLIDE_POCKET_OUT = (0.5, 0.85)  # the pocket's leaf pulled out over this share of the gap, the rest open (2026-12-15)


SLIDE_SLID_OVER = (0.15, 0.4)  # the thin leaf slid open: beside the wall's end by this share of the gap ...


SLIDE_SLID_RUN = (0.5, 0.85)  # ... over this share of the gap, the rest open ...


SLIDE_SLID_W = (1.5, 2.5)  # ... this many px wide at the network's input ...


SLIDE_SLID_GREY = (120, 200)  # ... in this grey (the author's two real plans, 2026-12-15)


SLIDE_SLID_SEEN = 80  # ... and this many levels darker than the floor under it at least (seen on the thumbnail)
SLIDE_SLID_LEN = 12.0  # ... and this long at the network's input at least: a shorter one reads as a dash


SLIDE_JAMB_BOX = 0.5  # R61: white squares at the jambs of a sliding door (any texture, no wardrobe)


SLIDE_JAMB_SIZE = (0.6, 1.0)  # R61: the side of a jamb square, share of the thickness
SLIDE_JAMB_ROOM = 0.6  # ... drawn only where the leaves between them keep this share of the gap


SLIDE_OUTLINE_MIN = 4.0  # an empty outline leaf this many px at the network's input at least, else filled grey (2026-12-15)






OPEN_LEN = (0.035, 0.4)  # spec_simulator_openings: an opening this share of the sheet long (R100's law)
OPEN_SINGLE = 0.4  # spec_simulator_openings: a single dashed line in this share of the openings, else double ...
OPEN_SINGLE_AXIS = 0.5  # ... a single one along the axis in this share, else along a face
OPEN_DASHES = 5  # a line of this many dashes at least (never one or two) ...
OPEN_DASH = (3, 7)  # ... each this many px long (x PX) ...
OPEN_GAP = (2, 4)  # ... the gaps between them this many ...
OPEN_DASH_MIN = 2  # ... shorter on a short gap, down to this many hair widths each; then the opening becomes wall


WALL_OFF = (0.25, 1.0, 2.0)  # spec_simulator_openings: the wall beside a gap measured a thickness long, this many thicknesses off either jamb


P_DOOR_SILL = 0.5  # docs/adr/0006 R46: plans with sills in door gaps, drawn as the plan's windows ...


DOOR_SILL_GAPS = 0.6  # ... in this share of the gaps of their swing doors


P_DOOR_TEXT = 0.6  # share of plans with room labels lying over door swings (each door then 0.35)


P_ENTRY = 0.5  # docs/adr/0006 R68: plans with the mark of an entrance (a step, an arrow in) at an outer gap ...


ENTRY_TWO = 0.3  # ... two marks in this share of them, else one ...


ENTRY_STEP_ALONG = (1.0, 1.6)  # ... the step this many gap lengths along the face ...


ENTRY_STEP_DEPTH = (0.3, 0.8)  # ... this many gap lengths deep (a wall thickness at least) ...


ENTRY_AT_DOOR = 0.4  # ... this share of the marks at an outer swing door (labelled as ever), the rest at an empty gap



P_DOOR2_SWEEP = 0.5  # share of partially open double doors drawn with the whole sweep back to the gap centre


DOOR_TEXT_EACH = 0.5  # the doors' spec: of the plans with text over doors (P_DOOR_TEXT) each door in this share ...
DOOR_TEXT_BLOCK = 0.5  # ... the label a block of the name, the area and the dimensions in this share, else one line
DOOR_ROOMS = ["Half Bathroom", "Bathroom", "Laundry / Utilities", "Laundry", "Closet", "Pantry", "Powder Room",
              "Mud Room", "Walk-in Closet", "Storage", "Utility", "Toilet", "Shower", "Bath", "Linen", "Hall"]


# thickness 0.035 of the side and 0.55% thick AND long walls, synthetic v20: p99 0.020 and none -- such walls got cut
ROBE_TEXT = ["ROBE", "LINEN", "W.I.R.", "CUPBOARD", "CL", "WARDROBE", "PANTRY", "BIR", "ROBE/LINEN", "LIN"]


def cut_class(kind, hinge):
    """the label of a cut. Up to v31 a bi-fold door2 (hinge field 2) was "door-f"; since docs/adr/0001 (2026-12-03) it
    is a door2 like the others -- the drawing stays, the class is one"""
    return kind


DOOR_TEXT = ["MUD RM.", "PWD. 2", "PWD.", "STOR.", "BATH", "W.I.C.", "LAUNDRY", "HALL", "FOYER", "CL.", "LINEN",
             "ENS.", "MSTR. BED", "BED 2", "DEN", "GAR.", "PANTRY", "KIT.", "DIN.", "LIV. RM.", "OFFICE", "UTIL."]


def entry_marks(img, walls, gap_mask, poly, rnd):
    """R68: the mark of an entrance on the outer face of a gap of an outer wall -- the step (a rectangle along the gap,
    open to the wall when it stands on the face), the arrow pointing in, or both; at an empty gap from a door's width
    to a double door's, or (ENTRY_AT_DOOR) at an outer swing door. Unlabelled, on free paper only -> how many drawn"""
    forbid = (gap_mask > 0).astype(np.uint8)
    for wl in walls:
        cv2.fillPoly(forbid, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
    for kind, pp, _ in annotate(walls):
        if kind != "wall":
            cv2.fillPoly(forbid, [ipoly(pp)], 1, cv2.LINE_8)
    if _PASS is not None:
        forbid[_PASS] = 1  # R54: no arrow through a passage
    forbid = cv2.dilate(forbid, np.ones((3, 3), np.uint8))
    pg = np.array(poly, np.float32)
    S = SIZE * _DK
    empty, doors = [], []
    for wl in walls:
        if not wl.outer or wl.pillar:
            continue
        for a, b, kind, side, hinge in wl.cuts:
            if kind == "empty" and hinge == 0 and 0.025 * S <= b - a <= 0.15 * S:
                empty.append((wl, a, b, kind))
            elif kind in ("door", "door2"):
                doors.append((wl, a, b, kind))
    rnd.shuffle(empty)
    rnd.shuffle(doors)
    ink = _WLOOK["ink"] if rnd.random() < 0.5 else rnd.randint(max(60, _WLOOK["ink"] + 40), 170)
    drawn = 0
    for _ in range(2 if rnd.random() < ENTRY_TWO else 1):
        pool = doors if rnd.random() < ENTRY_AT_DOOR else empty
        while pool:
            wl, a, b, kind = pool.pop()
            h, L, mid = wl.t / 2, b - a, (a + b) / 2
            out = [s for s in (-1, 1) if cv2.pointPolygonTest(
                pg, tuple(float(v) for v in at(wl.p0, wl.p1, mid, s * (h + 3))), False) < 0]
            if len(out) != 1:
                continue
            sgn = out[0]
            what = rnd.choice(("step", "arrow", "both"))
            sl = L * rnd.uniform(*ENTRY_STEP_ALONG)
            s0 = mid - sl / 2 + rnd.uniform(-0.1, 0.1) * L
            depth = max(wl.t, L * rnd.uniform(*ENTRY_STEP_DEPTH))
            off = rnd.choice((0.0, 0.0, rnd.uniform(2, 4) * _GAP_HAIR))  # 0: the step's side is the face itself
            am = mid + rnd.uniform(-0.15, 0.15) * L  # the arrow
            if what == "both":
                tail = off + depth * rnd.uniform(0.7, 0.95)
            else:
                tail = max(2 * wl.t, 8.0, L * rnd.uniform(0.4, 0.9))
            tip = h if kind != "empty" or GAP_BARE or rnd.random() < 0.5 else h * rnd.uniform(0.2, 1.0)  # at the face or in the gap
            head = max(3.0 * _GAP_HAIR + 2, 0.3 * (tail + h - tip))
            hw = head * np.tan(np.radians(rnd.uniform(20, 35)))
            lo = min(s0, am - hw) if what != "arrow" else am - hw
            hi = max(s0 + sl, am + hw) if what != "arrow" else am + hw
            reach = max(off + depth if what != "arrow" else 0.0, tail)
            if _glued_place(img, forbid, wl, lo - 2, hi - lo + 4, sgn, reach + 2, start=5.0) is None:
                continue

            def P(s, q):  # wall coordinates, q off the axis on the outer side
                return ipoly([at(wl.p0, wl.p1, s, sgn * q)])[0]

            if what != "arrow":
                q0, q1 = h + off, h + off + depth
                pts = [P(s0, q0), P(s0, q1), P(s0 + sl, q1), P(s0 + sl, q0)]
                cv2.polylines(img, [np.array(pts)], off > 0, ink, _GAP_HAIR, cv2.LINE_AA)
            if what != "step":
                style = rnd.choice(("open", "filled", "head"))
                t0, base = P(am, tip), tip + head
                hl, hr = P(am - hw, base), P(am + hw, base)
                if style != "head":
                    cv2.line(img, P(am, h + tail), t0 if style == "open" else P(am, base), ink, _GAP_HAIR, cv2.LINE_AA)
                if style == "open" or (style == "head" and rnd.random() < 0.5):
                    cv2.polylines(img, [np.array([hl, t0, hr])], False, ink, _GAP_HAIR, cv2.LINE_AA)
                else:
                    cv2.fillPoly(img, [np.array([hl, t0, hr])], ink, cv2.LINE_AA)
            m = np.zeros_like(forbid)
            cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=lo - 2, b=hi + 2, n0=min(sgn * h, sgn * (h + reach)),
                                            n1=max(sgn * h, sgn * (h + reach))))], 1, cv2.LINE_8)
            forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
            drawn += 1
            break
    return drawn


def slide_subtype(rnd):
    """spec_simulator_sliding_doors, the subtypes: the one of the plan's sliding doors"""
    return rnd.choices(SLIDE_SUBS, SLIDE_SUB_W)[0]


def _paper_only(img, poly, ink):
    """True when the polygon covers paper alone: nothing darker than the ink's midway to the paper there (a wall, a
    line) -- leaves on a face and a pocket never cross another object"""
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(m, [ipoly(poly)], 1)
    v = img[m > 0]
    if v.size == 0 or not np.all((np.float32(poly) >= 0) & (np.float32(poly) < np.array(img.shape[1::-1]))):
        return False
    return int(v.min()) > (int(np.median(v)) + ink) / 2


def slide_fits(t):
    """spec_simulator_sliding_doors (2026-12-15): two tracks of SLIDE_LEAF_MIN fit inside a wall t thick, a leaf of
    paper between them (the step seen) and 1 px off each face, all at the network's input (t times _TSCALE)"""
    return t * _TSCALE >= 3 * SLIDE_LEAF_MIN + 2


def draw_sliding(img, wl, a, b, style, ink, rnd, sub=None):
    """door-s as on real plans, spec_simulator_sliding_doors. sub, the plan's subtype (slide_subtype()): "snake" -- n
    leaves of equal length along the gap, each overlapping the next, every leaf on the next track across the wall (two
    tracks, or three: 0, 1, 2, 1, 0 ...); "step" -- the leaves as one bar stepping from track to track; "mirror" --
    four leaves on the tracks 0, 1, 1, 0, the middle two meeting; "face" -- two leaves off the wall along a face, past
    the jambs (only on paper); "pocket" -- one leaf whose tail runs into a slot in the wall beside a jamb, a box at the
    other jamb, the leaf pulled out over a part of the gap; "slid" -- one thin grey leaf off one face, from beside
    the wall's end over a part of the gap. The face and the pocket fall back to the snake where they find no room,
    and look-alikes (sub None) draw the snake. style 0: 2-4 leaves (SLIDE_N_W); style 3: a wardrobe slider, 2-4 leaves along a long gap and a
    ROBE / LINEN label beside it. The texture, one a door (SLIDE_TEX_W): outline, outline filled grey, the ink -- never
    hair lines; a leaf SLIDE_LEAF_MIN px at the network's input at least, a leaf of paper between two tracks (the step
    seen, 2026-12-15); white jamb squares in SLIDE_JAMB_BOX (SLIDE_JAMB_SIZE), the jamb lines across the wall
    otherwise in 0.6. No lone leaf (R60), no frame of the faces across the gap. -> (j0, j1, lo, hi): the label (R67),
    along between the jamb squares, across the band of the leaves (past a face on "face")"""
    t, L = wl.t, b - a
    sub = sub or "snake"
    n = rnd.choice([2, 3, 4]) if style == 3 else rnd.choices([2, 3, 4], SLIDE_N_W)[0]
    if n > 2 and L / n < 1.5 * t:  # R100: any gap's length; a leaf 1.5 thicknesses of the wall long at least
        n = 2
    tex = rnd.choices(range(3), SLIDE_TEX_W)[0]
    if sub == "pocket":  # the pocket's leaf: an outline, half the wall wide (a solid bar is a window)
        tex = 0
    u = 1.0 / max(_TSCALE, 1e-6)  # one px at the network's input, in the drawing's px (2026-12-15)
    lmin = SLIDE_LEAF_MIN * u
    lt = max(lmin, t * rnd.uniform(0.15, 0.45))
    m = 3 if sub == "snake" and n >= 3 and rnd.random() < SLIDE_TRACK3 else 2
    if m == 3 and 5 * lmin > t - 2 * u:  # three tracks, a leaf of paper between each two, do not fit: two
        m = 2
    if sub == "face":  # a leaf, not a share of the wall
        lt = max(lmin, rnd.uniform(2.0, 4.0) * PX)
    else:
        lt = max(lmin, min(lt, (t - 2 * u) / (2 * m - 1)))  # a leaf of paper between the tracks: the step seen
    Q = lt * (m - 1)  # neighbouring axes two leaves apart
    qs = [-Q + 2 * Q * j / (m - 1) for j in range(m)]
    if rnd.random() < 0.5:
        qs = qs[::-1]
    if style == 3:
        robe_label(img, wl, a, b, rnd)
    fill = rnd.randint(140, 215) if tex == 1 else ink if tex == 2 else None
    if fill is None and lt * _TSCALE < SLIDE_OUTLINE_MIN:  # an empty outline this thin is two hair lines: filled grey
        fill = rnd.randint(140, 215)
    ov = rnd.uniform(*SLIDE_OVER)

    def leaf(s0, s1, q, w_=None):  # one leaf from s0 to s1 along, its axis q across, in the door's texture
        w_ = lt if w_ is None else w_
        r = seg_rect(wl.p0, wl.p1, w_, a=s0, b=s1, n0=q - w_ / 2, n1=q + w_ / 2)
        if fill is not None:
            cv2.fillPoly(img, [ipoly(r)], fill, cv2.LINE_AA)
        cv2.polylines(img, [ipoly(r)], True, ink, _GAP_HAIR, cv2.LINE_AA)

    e_ = lt / 2  # a leaf stands this far past its axis
    plan = None  # the face or the pocket, where it finds room: (side, along [u0, u1] of the leaves, extra)
    if sub == "face":
        n_f = 2  # one bar off a face is a line (R60)
        off = rnd.uniform(1.0, 3.0)
        depth = off + n_f * lt + (n_f - 1) * lt  # a leaf of paper between the two
        prev = max([c[1] for c in wl.cuts if c[1] <= a + 1e-6 and (c[0], c[1]) != (a, b)] + [0.0])
        nxt = min([c[0] for c in wl.cuts if c[0] >= b - 1e-6 and (c[0], c[1]) != (a, b)] + [wl.len])
        el = min(rnd.uniform(*SLIDE_FACE_OVER) * L, max(0.0, a - prev - t))
        er = min(rnd.uniform(*SLIDE_FACE_OVER) * L, max(0.0, nxt - b - t))
        for sd in rnd.sample([-1, 1], 2):
            n0, n1 = sorted((sd * (t / 2 + 0.5), sd * (t / 2 + depth + 1)))
            if _paper_only(img, seg_rect(wl.p0, wl.p1, t, a=a - el, b=b + er, n0=n0, n1=n1), ink):
                plan = (sd, n_f, off, el, er)
                break
        sub = "face" if plan else "snake"
    if sub == "slid":  # one thin grey leaf off a face, from beside a jamb's wall end over a part of the gap
        got = _slid_leaf(img, wl, a, b, u, ink, rnd)
        if not got and not slide_fits(t):  # no clean floor for it and no snake in the wall: where it is least spoilt
            got = _slid_leaf(img, wl, a, b, u, ink, rnd, force=True)
        if got:
            lo, hi = got
        else:  # no clean room for it: the snake (the wall holds one, slid_fits() let nothing else in)
            sub = "snake"
    if sub == "pocket":
        P = rnd.uniform(*SLIDE_POCKET) * L
        prev = max([c[1] for c in wl.cuts if c[1] <= a + 1e-6 and (c[0], c[1]) != (a, b)] + [0.0])
        nxt = min([c[0] for c in wl.cuts if c[0] >= b - 1e-6 and (c[0], c[1]) != (a, b)] + [wl.len])
        sides = [sd for sd in (-1, 1) if (a - prev if sd < 0 else nxt - b) >= P + 2 * t]
        if sides and t >= 7:  # a slot with a leaf in it needs the room
            plan = (rnd.choice(sides), P)
        sub = "pocket" if plan else "snake"
    jbox = sub in ("snake", "step", "mirror") and style != 3 and rnd.random() < SLIDE_JAMB_BOX
    jb = min(max(3.0, rnd.uniform(*SLIDE_JAMB_SIZE) * t), max(1.0, t - 1)) if jbox else 0.0
    if jbox and L - 2 * jb < SLIDE_JAMB_ROOM * L:  # the squares would eat the gap: the leaves a stub -- none
        jbox, jb = False, 0.0
    j0, j1 = (a + jb, b - jb) if jbox else (a, b)
    mid = (a + b) / 2
    if sub == "step":  # one bar stepping from track to track where the leaves meet
        k = 1 if n == 2 or rnd.random() < 0.6 else 2
        qa, qb = qs[0], qs[-1]
        xs = [j0 + (j1 - j0) * (i + 1) / (k + 1) for i in range(k)]
        pts, q = [at(wl.p0, wl.p1, j0, qa)], qa
        for x in xs:
            pts.append(at(wl.p0, wl.p1, x, q))
            q = qb if q == qa else qa
            pts.append(at(wl.p0, wl.p1, x, q))
        pts.append(at(wl.p0, wl.p1, j1, q))
        th = max(1, int(round(lt)))  # a bar a leaf wide, in the ink: never a hair stroke, never grey (2026-12-15)
        cv2.polylines(img, [ipoly(pts)], False, ink, th, cv2.LINE_AA)
        lo, hi = min(qa, qb) - th / 2 - 0.5, max(qa, qb) + th / 2 + 0.5
    elif sub == "slid":  # drawn above, before the jamb squares and lines (none on it)
        pass
    elif sub == "face":  # off the wall along a face, past the jambs
        sd, n_f, off, el, er = plan
        qq = [sd * (t / 2 + off + lt / 2 + j * 2 * lt) for j in range(n_f)]
        w_ = (L + el + er) / (2 - ov)
        leaf(a - el, a - el + w_, qq[1])
        leaf(b + er - w_, b + er, qq[0])
        far = max(abs(q) for q in qq) + e_
        lo, hi = (-t / 2, far) if sd > 0 else (-far, t / 2)
    elif sub == "pocket":  # the leaf's tail in a slot of the wall beside a jamb, a box at the other jamb
        sd, P = plan
        bw = max(3.0, t - 2)  # the slot, hollow, nearly the wall
        lt = max(lmin, 2.0 * _GAP_HAIR + 1, 0.5 * t)
        e_ = lt / 2
        jb = min(max(3.0, rnd.uniform(*SLIDE_JAMB_SIZE) * t), max(1.0, t - 1))
        s0, s1 = (a - P, a) if sd < 0 else (b, b + P)
        slot = seg_rect(wl.p0, wl.p1, bw, a=s0, b=s1, n0=-bw / 2, n1=bw / 2)
        cv2.fillPoly(img, [ipoly(slot)], 255, cv2.LINE_AA)
        cv2.polylines(img, [ipoly(slot)], True, ink, _GAP_HAIR, cv2.LINE_AA)
        bx = (b - jb, b) if sd < 0 else (a, a + jb)
        r = seg_rect(wl.p0, wl.p1, jb, a=bx[0], b=bx[1], n0=-jb / 2, n1=jb / 2)
        cv2.fillPoly(img, [ipoly(r)], 255, cv2.LINE_AA)
        cv2.polylines(img, [ipoly(r)], True, ink, _GAP_HAIR, cv2.LINE_AA)
        tail = rnd.uniform(0.3, 0.9) * P
        out = rnd.uniform(*SLIDE_POCKET_OUT) * (L - jb)  # pulled out over a part of the gap, the rest open
        if sd < 0:
            leaf(a - tail, a + out, 0.0)
            j0, j1 = a, b - jb
        else:
            leaf(b - out, b + tail, 0.0)
            j0, j1 = a + jb, b
        lo, hi = -max(e_, bw / 2), max(e_, bw / 2)
    else:  # the snake, or the mirror: four leaves on the tracks 0, 1, 1, 0, the middle two meeting
        if sub == "mirror":
            n, order = 4, [0, 1, 1, 0]
            w_ = (j1 - j0) / (4 - 2 * ov)
            spans = [(j0, j0 + w_), (j0 + w_ * (1 - ov), mid), (mid, j1 - w_ * (1 - ov)), (j1 - w_, j1)]
        else:
            order = [k % (2 * m - 2) for k in range(n)]
            order = [o if o < m else 2 * m - 2 - o for o in order]
            w_ = (j1 - j0) / (n - (n - 1) * ov)
            spans = [(j0 + k * w_ * (1 - ov), j1 if k == n - 1 else j0 + k * w_ * (1 - ov) + w_) for k in range(n)]
        qq = [qs[o] for o in order]
        lo, hi = min(qq) - e_, max(qq) + e_
        for (s0, s1), q in zip(spans, qq):
            leaf(s0, s1, q)
    if jbox:  # white squares at the jambs, the leaves between them
        for s_ in (a, b - jb):
            r = seg_rect(wl.p0, wl.p1, jb, a=s_, b=s_ + jb, n0=-jb / 2, n1=jb / 2)
            cv2.fillPoly(img, [ipoly(r)], 255, cv2.LINE_AA)
            cv2.polylines(img, [ipoly(r)], True, ink, _GAP_HAIR, cv2.LINE_AA)
    elif sub not in ("pocket", "slid") and rnd.random() < 0.6:
        for s_ in (a, b):
            cv2.line(img, ipoly([at(wl.p0, wl.p1, s_, -t / 2)])[0], ipoly([at(wl.p0, wl.p1, s_, t / 2)])[0], ink, _GAP_HAIR,
                     cv2.LINE_AA)
    if not hasattr(wl, "ssub"):
        wl.ssub = {}
    wl.ssub[(a, b)] = sub  # as drawn (the face and the pocket fall back to the snake), for the image entry
    if sub in ("face", "slid"):
        return j0, j1, lo, hi
    return j0, j1, max(-t / 2, lo), min(t / 2, hi)


_SLID_KEEP = None  # render(): the walls, the door swings and the fireplaces of the plan, which a thin leaf keeps off


def _slid_leaf(img, wl, a, b, u, ink, rnd, force=False):
    """the thin leaf slid open (spec_simulator_sliding_doors, subtype 7), drawn only where the spec holds: its strip
    (the leaf and 2 px round it) on clean paper or an even floor, off every other wall, door swing and fireplace
    (_SLID_KEEP), the leaf darker than that floor by SLIDE_SLID_SEEN and paler than its wall by as much; a third of the
    gap and 3 px at the network's input left open; force (no snake in the wall): its floor need not be clean, the room
    kept as slid_fits() found it -> (lo, hi) across, or None (nothing drawn)"""
    t, L = wl.t, b - a
    run_hi = L - max(L / 3, 3 * u)
    run_lo = max(SLIDE_SLID_RUN[0] * L, SLIDE_SLID_LEN * u)
    if run_hi < run_lo:
        return None
    lw = rnd.uniform(*SLIDE_SLID_W) * u
    run = rnd.uniform(run_lo, min(run_hi, SLIDE_SLID_RUN[1] * L))
    prev = max([c[1] for c in wl.cuts if c[1] <= a + 1e-6 and (c[0], c[1]) != (a, b)] + [0.0])
    nxt = min([c[0] for c in wl.cuts if c[0] >= b - 1e-6 and (c[0], c[1]) != (a, b)] + [wl.len])
    own = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(own, [ipoly(seg_rect(wl.p0, wl.p1, t + 2, wl.e0, wl.e1))], 1)
    body = img[own > 0]
    body = body[body < 230]  # the wall's own ink, not the paper of its gaps
    wall_tone = int(np.median(body)) if body.size else 0
    for sd, h in rnd.sample([(-1, 0), (-1, 1), (1, 0), (1, 1)], 4):
        q = sd * (t / 2 + lw / 2 + rnd.uniform(0.0, 1.0) * u)
        room = (a - prev if h == 0 else nxt - b) - t
        for over in (min(rnd.uniform(*SLIDE_SLID_OVER) * L, max(0.0, room)), 0.0):
            s0, s1 = (a - over, a + run) if h == 0 else (b - run, b + over)
            strip = np.zeros_like(own)
            cv2.fillPoly(strip, [ipoly(seg_rect(wl.p0, wl.p1, lw, a=s0 - 2, b=s1 + 2, n0=q - lw / 2 - 2,
                                                n1=q + lw / 2 + 2))], 1)
            if not strip.any() or (_SLID_KEEP is not None and ((strip > 0) & (_SLID_KEEP > 0) & (own == 0)).any()):
                continue
            v = img[(strip > 0) & (own == 0)]
            if v.size == 0 or not force and int(v.min()) < int(np.median(v)) - 15:  # a line, a letter, a tone's edge
                continue
            under = int(np.median(v))
            g = min(rnd.randint(*SLIDE_SLID_GREY), under - SLIDE_SLID_SEEN)
            if not force and abs(g - wall_tone) < SLIDE_SLID_SEEN:  # far from its wall's tone, or it reads as the wall
                continue
            cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, lw, a=s0, b=s1, n0=q - lw / 2, n1=q + lw / 2))], g,
                         cv2.LINE_AA)
            far = abs(q) + lw / 2
            return (-t / 2, far) if sd > 0 else (-far, t / 2)
    return None


def robe_label(img, wl, a, b, rnd):
    """ROBE / LINEN / W.I.R. written along the wall next to a wardrobe slider, on one side, off the gap"""
    txt = rnd.choice(ROBE_TEXT)
    font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_PLAIN, cv2.FONT_HERSHEY_COMPLEX_SMALL])
    sc = rnd.uniform(0.3, 0.5) * PX
    (tw, th), base = text_size(txt, font, sc, 1)
    if tw > (b - a) * 1.2 or tw < 2:
        return
    patch = np.full((th + base + 4, tw + 4), 255, np.uint8)
    put_text(patch, txt, (2, th + 2), font, sc, rnd.randint(0, 110), 1, cv2.LINE_AA)
    vertical = abs(wl.p1[0] - wl.p0[0]) < abs(wl.p1[1] - wl.p0[1])
    if vertical:
        patch = np.rot90(patch, rnd.choice([1, 3]))
    side = rnd.choice([-1, 1])
    off = wl.t / 2 + rnd.uniform(3, 9) * PX + (patch.shape[1] if vertical else patch.shape[0]) / 2
    cx, cy = at(wl.p0, wl.p1, (a + b) / 2, side * off)
    ph, pw = patch.shape
    x0, y0 = int(cx - pw / 2), int(cy - ph / 2)
    if 0 <= x0 and 0 <= y0 and x0 + pw < SIZE and y0 + ph < SIZE:
        np.minimum(img[y0:y0 + ph, x0:x0 + pw], patch, out=img[y0:y0 + ph, x0:x0 + pw])
        mark_text(x0, y0, patch < 255)


def open_fits(L):
    """spec_simulator_openings: a gap L long holds OPEN_DASHES dashes and their gaps of OPEN_DASH_MIN hair widths each"""
    return L >= OPEN_DASHES * 2 * OPEN_DASH_MIN * _GAP_HAIR


def draw_opening(img, wl, a, b, ink, rnd):
    """spec_simulator_openings: a doorless passage, dashed lines across the gap from jamb to jamb -- single (one line,
    along a face or the axis) or double (both faces); OPEN_DASHES dashes at least a line, shorter on a short gap; no
    solid line (a window's), no hatching, no end ticks, no cross"""
    t, L = wl.t, b - a
    ink = seen_ink(img, wl, a, b, ink)  # R62: the dashes darker than the paper of the gap, as a window's lines
    dash, gap = open_dashes(L, rnd)
    if rnd.random() < OPEN_SINGLE:
        qs = [0.0] if rnd.random() < OPEN_SINGLE_AXIS else [rnd.choice((-t / 2, t / 2))]
    else:
        qs = [-t / 2, t / 2]
    if not hasattr(wl, "oband"):
        wl.oband = {}
    h_ = _GAP_HAIR / 2  # the label: across, the outer edges of the dashed lines only
    wl.oband[(a, b)] = (max(-t / 2, min(qs) - h_), min(t / 2, max(qs) + h_))
    for q in qs:
        dash_line(img, wl, a, b, q, dash, gap, ink)


def open_dashes(L, rnd):
    """spec_simulator_openings: (the dash, the gap) of a dashed line L long -- OPEN_DASHES dashes at least, shorter on
    a short line down to OPEN_DASH_MIN hair widths; R63: drawn _GAP_HAIR times larger, a gap survives the shrink"""
    dash, gap = rnd.uniform(*OPEN_DASH) * PX * _GAP_HAIR, rnd.uniform(*OPEN_GAP) * PX * _GAP_HAIR
    k = min(1.0, L / (OPEN_DASHES * (dash + gap)))
    return max(OPEN_DASH_MIN * _GAP_HAIR, dash * k), max(OPEN_DASH_MIN * _GAP_HAIR, gap * k)


def dash_line(img, wl, a, b, q, dash, gap, ink):
    """a dashed line along wl from a to b, q off its axis, the first dash at a"""
    s = a
    while s < b:
        e = min(s + dash, b)
        cv2.line(img, ipoly([at(wl.p0, wl.p1, s, q)])[0], ipoly([at(wl.p0, wl.p1, e, q)])[0], ink, _GAP_HAIR,
                 cv2.LINE_AA)
        s = e + gap


def cross_points(g, p0, p1, a, b, t):
    """spec_simulator_openings, its gap: the points of the profile across the wall from face to face over its stretch
    [a, b] on the drawing shrunk by g (the network's input), the middle three fifths of the stretch, a point every
    quarter px -> (mx, my), float32; profile_at() takes the profile there"""
    o = np.float64(at(p0, p1, 0.0, 0.0))
    U, V = np.float64(at(p0, p1, 1.0, 0.0)) - o, np.float64(at(p0, p1, 0.0, 1.0)) - o
    ss = np.linspace(a + 0.2 * (b - a), b - 0.2 * (b - a), 15)
    qs = np.arange(-t / 2, t / 2 + 1e-9, 0.25 / g)  # a quarter of a px at the network's input
    P = o + ss[:, None, None] * U + qs[None, :, None] * V
    return (g * P[..., 0] + 0.5 * g - 0.5).astype(np.float32), (g * P[..., 1] + 0.5 * g - 0.5).astype(np.float32)


def profile_at(img, pts):
    """the profile across a wall at the points pts (cross_points()) of a grey image: the median over the stretch"""
    return np.median(cv2.remap(img, pts[0], pts[1], cv2.INTER_LINEAR, borderValue=255).astype(np.float32), 0)


def light_mean(pr):
    """the mean of the points of a profile lighter than its own mean (all of it when it is flat): a solid grey has no
    light part"""
    return float(pr[pr >= pr.mean()].mean())


def wall_stretches(wl, a, b):
    """the stretches of the wall's body beside the gap [a, b] -- a thickness long, WALL_OFF off either jamb, on the
    wall and clear of other cuts -> [(s0, s1)]"""
    out = []
    for o in WALL_OFF:
        for s0, s1 in ((b + o * wl.t, b + (o + 1) * wl.t), (a - (o + 1) * wl.t, a - o * wl.t)):
            if 0 <= s0 and s1 <= wl.len and not any(c[0] < s1 and c[1] > s0 for c in wl.cuts):
                out.append((s0, s1))
    return out


def door_code(hinge):
    """hinge field -> (hinge side or door2 style, opening angle in degrees (90 = fully open), arc mode)
    arc mode: 0 short arc at the leaf tip (the whole sweep when fully open), 1 no arc, 2 the whole sweep back to the
    closed position (a partially open double door then looks like a W touching the wall in the middle), 3 a straight
    line from the leaf tip back to the closed position"""
    ang = (hinge % 10000) // 100
    return hinge % 100, (ang or 90), hinge // 10000


def door_geom(wl, a, b, kind, side, hinge):
    """-> annotation polygon, keypoints, leaves [(hinge point, leaf end, arc points)] (side: +1/-1 = swing normal)"""
    t, L = wl.t, b - a
    leaves = []
    hinge, ang, _ = door_code(hinge)
    th = math.radians(ang)
    if kind == "door2" and hinge == 2:  # bi-fold -- a zigzag W in front of the gap, no arcs
        depth = t / 2 + 0.18 * L  # shallower, as real folding doors
        n0, n1 = (-t / 2, depth) if side > 0 else (-depth, t / 2)
        poly = seg_rect(wl.p0, wl.p1, t, a=a, b=b, n0=n0, n1=n1)
        kp = {"gap": [at(wl.p0, wl.p1, a), at(wl.p0, wl.p1, b)],
              "hinge": [at(wl.p0, wl.p1, a, side * t / 2), at(wl.p0, wl.p1, b, side * t / 2)],
              "leaf_end": [at(wl.p0, wl.p1, (a + b) / 2, side * t / 2)]}
        return poly, kp, []
    hinges = [(a, b)] if kind == "door" and hinge == 0 else [(b, a)] if kind == "door" else [(a, a + L / 2),
                                                                                             (b, b - L / 2)]
    for hs, es in hinges:
        r = abs(es - hs)
        h = at(wl.p0, wl.p1, hs, side * t / 2)
        # f = 0: the leaf at 90 degrees, f = pi/2: closed (along the wall); a partially open leaf stops at pi/2 - th
        tip = at(wl.p0, wl.p1, hs + (es - hs) * math.cos(th), side * (t / 2 + r * math.sin(th)))
        arc = [at(wl.p0, wl.p1, hs + (es - hs) * math.sin(f), side * (t / 2 + r * math.cos(f)))
               for f in np.linspace(math.pi / 2 - th, math.pi / 2, 24)]
        leaves.append((h, tip, arc))
    depth = t / 2 + (L if kind == "door" else L / 2) * math.sin(th)
    n0, n1 = (-t / 2, depth) if side > 0 else (-depth, t / 2)
    poly = seg_rect(wl.p0, wl.p1, t, a=a, b=b, n0=n0, n1=n1)
    kp = {"gap": [at(wl.p0, wl.p1, a), at(wl.p0, wl.p1, b)],
          "hinge": [lf[0] for lf in leaves], "leaf_end": [lf[1] for lf in leaves]}
    return poly, kp, leaves


def fold_points(wl, a, b, side):
    """the five points of the zigzag W of a folding door in front of the gap [a, b]"""
    t, L = wl.t, b - a
    d = 0.18 * L
    # the middle of the W stays off the wall line (folded panels meet in front of the gap), so that a
    # folding door is never "two V's touching the wall" -- that is how two partially open double doors look
    mid = d * (0.45 if (a + b) % 2 < 1 else 0.6)
    depth_k = [0, d, mid, d, 0]
    return [at(wl.p0, wl.p1, a + L * k / 4, side * (t / 2 + depth_k[k])) for k in range(5)]


def slide_label(wl, a, b, grow=True):
    """R67: the label of the sliding door cut [a, b] -- the band of its leaves (draw_sliding()'s, wl.slide) plus
    WIN_MARGIN a side, never past a face but where the leaves hang on it; the whole gap while nothing is drawn yet.
    grow: R102, its ends into the wall (gap_run()), leaves reaching past it keep their run; False -- the gap alone"""
    sl = getattr(wl, "slide", {}).get((a, b))
    if sl is None:
        ga, gb = gap_run(wl, a, b) if grow else (a, b)
        return seg_rect(wl.p0, wl.p1, wl.t, a=ga, b=gb)
    j0, j1, lo, hi = sl
    h_ = wl.t / 2
    n0 = lo - WIN_MARGIN * LW if lo < -h_ - 1e-6 else max(-h_, lo - WIN_MARGIN * LW)
    n1 = hi + WIN_MARGIN * LW if hi > h_ + 1e-6 else min(h_, hi + WIN_MARGIN * LW)
    ga, gb = gap_run(wl, a, b) if grow else (j0, j1)
    return seg_rect(wl.p0, wl.p1, wl.t, a=min(j0, ga), b=max(j1, gb), n0=n0, n1=n1)


def opening_label(wl, a, b, grow=True):
    """R64: the label of the opening cut [a, b] -- the gap along, the outer edges of its dashed lines across
    (draw_opening()'s, wl.oband); the whole gap while nothing is drawn. grow: R102 (gap_run()); False -- the gap
    alone"""
    n0, n1 = getattr(wl, "oband", {}).get((a, b), (-wl.t / 2, wl.t / 2))
    ga, gb = gap_run(wl, a, b) if grow else (a, b)
    return seg_rect(wl.p0, wl.p1, wl.t, a=ga, b=gb, n0=n0, n1=n1)


def door_label(wl, a, b, kind, side, hinge, grow=True):
    """docs/adr/0006 R57: the label of a swing or a folding door as it is drawn -- the gap across the wall and in
    front of it the swing of every leaf (from the leaf closed along the wall round the arc to its tip, back along the
    leaf to the hinge; the chord where the arc is drawn as a straight line, arc mode 3), or the zigzag of a folding
    door; not the box of them (door_geom()'s polygon, kept for every other use)"""
    t = wl.t
    ga, gb = gap_run(wl, a, b) if grow else (a, b)  # R102; grow False -- the gap alone, what the audits measure

    def far(u):
        return at(wl.p0, wl.p1, u, -side * t / 2)

    def near(u):
        return at(wl.p0, wl.p1, u, side * t / 2)

    def clean(pts):  # no point twice in a row (a grown end that met the gap's own)
        out = []
        for p in pts:
            if not out or math.dist(out[-1], p) > 1e-6:
                out.append(p)
        return out[:-1] if len(out) > 1 and math.dist(out[0], out[-1]) <= 1e-6 else out

    code, _, mode = door_code(hinge)
    if kind == "door2" and code == 2:
        return clean([far(ga), far(gb), near(gb), *reversed(fold_points(wl, a, b, side)), near(ga)])
    leaves = door_geom(wl, a, b, kind, side, hinge)[2]

    def swing(lf):  # the closed position, round to the tip, the hinge
        h, tip, arc = lf
        return [arc[-1], tip, h] if mode == 3 else [*reversed(arc), h]

    if kind == "door":
        hs, es = (ga, gb) if code == 0 else (gb, ga)
        return clean([far(hs), far(es), near(es), *swing(leaves[0]), near(hs)])
    return clean([far(ga), far(gb), near(gb), *reversed(swing(leaves[1])), *swing(leaves[0]), near(ga)])


def draw_door(img, wl, a, b, kind, side, hinge, ink, lw):
    if kind == "door2" and door_code(hinge)[0] == 2:  # bi-fold zigzag
        pts = fold_points(wl, a, b, side)
        cv2.polylines(img, [ipoly(pts)], False, ink, lw, cv2.LINE_AA)  # thin, as on the real plans
        if (a * 7) % 10 < 5:  # small hinge knobs at the folds on about half of them (real ones often have them)
            for k in (1, 3):
                cv2.circle(img, tuple(int(round(v)) for v in pts[k]), max(1, int(wl.t * 0.15)), ink, -1, cv2.LINE_AA)
        return
    _, _, leaves = door_geom(wl, a, b, kind, side, hinge)
    _, ang, mode = door_code(hinge)
    for h, tip, arc in leaves:
        cv2.line(img, ipoly([h])[0], ipoly([tip])[0], ink, lw + 1, cv2.LINE_AA)
        if mode == 0:
            # a partially open leaf gets a short arc at its tip (as on real plans), not the whole sweep
            cv2.polylines(img, [ipoly(arc if ang == 90 else arc[:max(4, len(arc) // 3)])], False, ink, lw,
                          cv2.LINE_AA)
        elif mode == 2:
            cv2.polylines(img, [ipoly(arc)], False, ink, lw, cv2.LINE_AA)
        elif mode == 3:
            cv2.line(img, ipoly([tip])[0], ipoly([arc[-1]])[0], ink, lw, cv2.LINE_AA)



def slid_fits(room, wl, a, b):
    """step 5 (v101.5): the thin leaf slid open fits the gap [a, b] of wl -- long enough for its run (_slid_leaf()),
    and its strip along a face beside one of the jambs clear of every other wall, swing and fireplace (Room)"""
    u = 1.0 / max(_TSCALE, 1e-6)
    L = b - a
    run_lo = max(SLIDE_SLID_RUN[0] * L, SLIDE_SLID_LEN * u)
    if L - max(L / 3, 3 * u) < run_lo:
        return False
    lw = SLIDE_SLID_W[1] * u
    for sd in (-1, 1):
        q = sd * (wl.t / 2 + lw / 2 + u)
        for s0, s1 in ((a, a + run_lo), (b - run_lo, b)):
            strip = seg_rect(wl.p0, wl.p1, lw, a=s0 - 2, b=s1 + 2, n0=q - lw / 2 - 2, n1=q + lw / 2 + 2)
            joined, apart, taken, _ = room.hits(strip, wl)
            if joined + apart + taken == 0:
                return True
    return False
