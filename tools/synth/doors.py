"""
=== panedrone: part of the synthetic plan generator (tools/synth_plans.py) -- the doors: swing, double and folding doors, sliding doors, openings, entrance marks; the class of a cut.

Not a module of its own: tools/synth_plans.py runs every part of tools/synth/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

SLIDE_N_W = (0.5, 0.2, 0.3)  # R61: 2, 3 or 4 leaves of a sliding door that is no wardrobe


SLIDE_OVER = (0.06, 0.15)  # R61: each leaf overlaps the next by this share of a leaf


SLIDE_TRACK3 = 0.3  # R61: three tracks (a triple snake) in this share of the doors of 3 leaves or more


SLIDE_TEX_W = (0.25, 0.25, 0.1, 0.25, 0.15)  # R61: outline, outline grey, the ink, one hair line, two hair lines


SLIDE_SUBS = ("snake", "step", "mark", "mirror", "face", "pocket")  # the subtypes (spec_simulator_sliding_doors) ...


SLIDE_SUB_W = (0.55, 0.1, 0.1, 0.05, 0.12, 0.08)  # ... one a plan, in these shares (93 real ones by eye, provisional)


SLIDE_FACE_OVER = (0.0, 0.25)  # on the face: the leaves past each jamb by this share of the gap


SLIDE_TICK = 0.4  # the mark: two short dark ticks across the line, a white box otherwise


SLIDE_POCKET = (0.33, 0.67)  # the pocket: its slot in the wall this share of the gap long


SLIDE_BOX = (0.25, 0.45)  # R61: the stile and the jamb boxes, share of the thickness across (3 px at least)


SLIDE_JAMB_BOX = 0.5  # R61: white squares at the jambs of a sliding door (any texture, no wardrobe)


SLIDE_JAMB_SIZE = (0.6, 1.0)  # R61: the side of a jamb square, share of the thickness


SLIDE_FRAME = 0.35  # R61: both faces drawn across the gap around the snake, pale only (the dark frame withdrawn)


SLIDE_FRAME_PALE = (25, 60)  # R61: the frame's lines, levels under the paper of the gap


SLIDE_FRAME_GAP = 40  # R61: the frame at least this many levels lighter than the snake's lightest line


OPEN_P = (0.75, 0.35)  # spec_simulator_openings: the first opening of an inner wall in this share of them (a tilted wall's) ...
OPEN_SECOND = 0.3  # ... a second in this share of those
OPEN_LEN = (0.035, 0.4)  # ... an opening this share of the sheet long ...
OPEN_SHRINK = 0.7  # ... the longest a try may be this much shorter after each try with no room
OPEN_SINGLE = 0.4  # spec_simulator_openings: a single dashed line in this share of the openings, else double ...
OPEN_SINGLE_AXIS = 0.5  # ... a single one along the axis in this share, else along a face
OPEN_DASHES = 5  # a line of this many dashes at least (never one or two) ...
OPEN_DASH = (3, 7)  # ... each this many px long (x PX) ...
OPEN_GAP = (2, 4)  # ... the gaps between them this many ...
OPEN_DASH_MIN = 2  # ... shorter on a short gap, down to this many hair widths each; then the opening becomes wall


GAP_LIGHT_OVER = 40.0  # spec_simulator_openings, its gap: the light part of the gap's profile this many levels over the wall's ...
WALL_OFF = (0.25, 1.0, 2.0)  # ... the wall's measured a thickness long, this many thicknesses off either jamb


P_DOOR_SILL = 0.5  # docs/adr/0006 R46: plans with sills in door gaps, drawn as the plan's windows ...


DOOR_SILL_GAPS = 0.6  # ... in this share of the gaps of their swing doors


P_DOOR_TEXT = 0.6  # share of plans with room labels lying over door swings (each door then 0.35)


P_ENTRY = 0.5  # docs/adr/0006 R68: plans with the mark of an entrance (a step, an arrow in) at an outer gap ...


ENTRY_TWO = 0.3  # ... two marks in this share of them, else one ...


ENTRY_STEP_ALONG = (1.0, 1.6)  # ... the step this many gap lengths along the face ...


ENTRY_STEP_DEPTH = (0.3, 0.8)  # ... this many gap lengths deep (a wall thickness at least) ...


ENTRY_AT_DOOR = 0.4  # ... this share of the marks at an outer swing door (labelled as ever), the rest at an empty gap


DOOR_STICK = 0.0  # R71, withdrawn 2026-12-09 (0.3 in v87-v88): share of the fully open swing doors drawn as the leaf alone, no arc


P_DOOR2_SWEEP = 0.5  # share of partially open double doors drawn with the whole sweep back to the gap centre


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
            tip = h if kind != "empty" or rnd.random() < 0.5 else h * rnd.uniform(0.2, 1.0)  # at the face or in the gap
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


def draw_sliding(img, wl, a, b, style, ink, rnd, hair_ink=None, sub=None):
    """door-s as on real plans, spec_simulator_sliding_doors. sub, the plan's subtype (slide_subtype()): "snake" -- n
    leaves of equal length along the gap, each overlapping the next, every leaf on the next track across the wall (two
    tracks, or three: 0, 1, 2, 1, 0 ...); "step" -- the leaves as one stroke stepping from track to track; "mark" --
    one hair line from jamb to jamb with the stile box in the middle; "mirror" -- four leaves on the tracks 0, 1, 1, 0,
    the middle two meeting; "face" -- one or two leaves off the wall along a face, past the jambs (only on paper); "pocket"
    -- one leaf whose tail runs into a slot in the wall beside a jamb, a box at the other jamb. The face and the pocket
    fall back to the snake where they find no room, and look-alikes (sub None) draw the snake.
    style 0: 2-4 leaves (SLIDE_N_W); style 3: a wardrobe slider, 2-4 leaves along a long gap and a ROBE / LINEN label
    beside it. The texture, one a door (SLIDE_TEX_W): outline, outline filled grey, the ink, one hair line, two hair
    lines; white jamb squares in SLIDE_JAMB_BOX (SLIDE_JAMB_SIZE), the jamb lines across the wall otherwise in 0.6; the
    faces drawn across the gap (the frame, unlabelled) in SLIDE_FRAME, pale only. No lone leaf (R60). -> (j0, j1, lo,
    hi): the label (R67), along between the jamb squares, across the band of the leaves (past a face on "face")"""
    t, L = wl.t, b - a
    sub = sub or "snake"
    hair_ink = seen_ink(img, wl, a, b, ink if hair_ink is None else hair_ink)  # R62
    paper = seen_ink(img, wl, a, b, 255) + INK_CONTRAST  # the paper of the gap before the snake (R61, the frame)
    n = rnd.choice([2, 3, 4]) if style == 3 else rnd.choices([2, 3, 4], SLIDE_N_W)[0]
    tex = rnd.choices(range(5), SLIDE_TEX_W)[0]
    if sub == "mark":
        tex = 3
    elif sub == "face" and tex == 3:  # a leaf off the face is never one hair line (R60)
        tex = 0
    elif sub == "pocket":  # the pocket's leaf: an outline or two hair lines, half the wall wide (a hair or a bar is a window)
        tex = rnd.choice([0, 4])
    hair = tex >= 3
    lt = (float(_GAP_HAIR) if tex == 3 else rnd.uniform(2.0, 4.0) * _GAP_HAIR if tex == 4
          else max(1.5 * PX, t * rnd.uniform(0.15, 0.45)))
    m = 3 if sub == "snake" and n >= 3 and rnd.random() < SLIDE_TRACK3 else 2
    if m == 3 and 3 * min(lt, 2.0) + 2 > t - 2:  # three tracks do not fit: two
        m = 2
    lt_wall = max(float(_GAP_HAIR), min(lt, (t - 2 - (m - 1) * _GAP_HAIR) / m))  # the tracks never merge into one bar (R60)
    if sub == "face":  # a leaf, not a share of the wall
        lt = max(2.0 * _GAP_HAIR + 1, rnd.uniform(2.0, 4.0) * PX)
    else:
        lt = lt_wall
    if tex == 4 and lt < 2.0 * _GAP_HAIR:  # two hair lines need paper between them
        tex, lt = 3, float(_GAP_HAIR)
        hair = True
    room = max(0.0, t / 2 - lt / 2 - 1)  # the outer tracks stay off the faces
    Q = max((lt + _GAP_HAIR) / 2 * (m - 1), room * rnd.uniform(0.6, 1.0))  # past the faces only on a wall too thin
    qs = [-Q + 2 * Q * j / (m - 1) for j in range(m)]
    if rnd.random() < 0.5:
        qs = qs[::-1]
    box = max(3.0, rnd.uniform(*SLIDE_BOX) * t)
    box = min(box, max(3.0, t - 2))  # the mark's stile never a dot
    if style == 3:
        robe_label(img, wl, a, b, rnd)
    fill = rnd.randint(140, 215) if tex == 1 else ink if tex == 2 else None
    ov = rnd.uniform(*SLIDE_OVER)

    def leaf(s0, s1, q, w_=None):  # one leaf from s0 to s1 along, its axis q across, in the door's texture
        w_ = lt if w_ is None else w_
        if tex == 3:
            cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, q)])[0], ipoly([at(wl.p0, wl.p1, s1, q)])[0], hair_ink, _GAP_HAIR,
                     cv2.LINE_AA)
        elif tex == 4:
            for e in (-w_ / 2, w_ / 2):
                cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, q + e)])[0], ipoly([at(wl.p0, wl.p1, s1, q + e)])[0],
                         hair_ink, _GAP_HAIR, cv2.LINE_AA)
        else:
            r = seg_rect(wl.p0, wl.p1, w_, a=s0, b=s1, n0=q - w_ / 2, n1=q + w_ / 2)
            if fill is not None:
                cv2.fillPoly(img, [ipoly(r)], fill, cv2.LINE_AA)
            cv2.polylines(img, [ipoly(r)], True, ink, _GAP_HAIR, cv2.LINE_AA)

    e_ = lt / 2 + (_GAP_HAIR / 2 if tex in (3, 4) else 0)  # a leaf stands this far past its axis
    plan = None  # the face or the pocket, where it finds room: (side, along [u0, u1] of the leaves, extra)
    if sub == "face":
        n_f = 2  # one bar off a face is a line (R60)
        off = rnd.uniform(1.0, 3.0)
        depth = off + n_f * lt + (n_f - 1) * (1 + _GAP_HAIR)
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
    if sub == "pocket":
        P = rnd.uniform(*SLIDE_POCKET) * L
        prev = max([c[1] for c in wl.cuts if c[1] <= a + 1e-6 and (c[0], c[1]) != (a, b)] + [0.0])
        nxt = min([c[0] for c in wl.cuts if c[0] >= b - 1e-6 and (c[0], c[1]) != (a, b)] + [wl.len])
        sides = [sd for sd in (-1, 1) if (a - prev if sd < 0 else nxt - b) >= P + 2 * t]
        if sides and t >= 7:  # a slot with a leaf in it needs the room
            plan = (rnd.choice(sides), P)
        sub = "pocket" if plan else "snake"
    jbox = sub in ("snake", "step", "mark", "mirror") and style != 3 and rnd.random() < SLIDE_JAMB_BOX
    jb = min(max(3.0, rnd.uniform(*SLIDE_JAMB_SIZE) * t), max(1.0, t - 1)) if jbox else 0.0
    q0 = rnd.uniform(-0.15, 0.15) * t * 0.5 if hair and sub != "face" else 0.0
    j0, j1 = (a + jb, b - jb) if jbox else (a, b)
    mid = (a + b) / 2
    if sub == "mark":  # one line, the meeting stile in the middle
        cv2.line(img, ipoly([at(wl.p0, wl.p1, j0, q0)])[0], ipoly([at(wl.p0, wl.p1, j1, q0)])[0], hair_ink, _GAP_HAIR,
                 cv2.LINE_AA)
        if rnd.random() < SLIDE_TICK:  # two short dark ticks across the line (Q7)
            tw, gp = max(1.5, 0.2 * box), max(1.0, 0.15 * box)
            for s_ in (mid - gp / 2 - tw, mid + gp / 2):
                cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, box, a=s_, b=s_ + tw, n0=q0 - box / 2,
                                                  n1=q0 + box / 2))], ink, cv2.LINE_AA)
        else:  # a white box
            r = seg_rect(wl.p0, wl.p1, box, a=mid - box / 2, b=mid + box / 2, n0=q0 - box / 2, n1=q0 + box / 2)
            cv2.fillPoly(img, [ipoly(r)], 255, cv2.LINE_AA)
            cv2.polylines(img, [ipoly(r)], True, hair_ink, _GAP_HAIR, cv2.LINE_AA)
        lo, hi = q0 - box / 2, q0 + box / 2
    elif sub == "step":  # one stroke stepping from track to track where the leaves meet
        k = 1 if n == 2 or rnd.random() < 0.6 else 2
        qa, qb = q0 + qs[0], q0 + qs[-1]
        xs = [j0 + (j1 - j0) * (i + 1) / (k + 1) for i in range(k)]
        pts, q = [at(wl.p0, wl.p1, j0, qa)], qa
        for x in xs:
            pts.append(at(wl.p0, wl.p1, x, q))
            q = qb if q == qa else qa
            pts.append(at(wl.p0, wl.p1, x, q))
        pts.append(at(wl.p0, wl.p1, j1, q))
        th = _GAP_HAIR if hair else max(_GAP_HAIR, int(round(min(lt, 3.0 * PX))))
        cv2.polylines(img, [ipoly(pts)], False, hair_ink if hair else (fill if fill is not None else ink), th, cv2.LINE_AA)
        lo, hi = min(qa, qb) - th / 2 - 0.5, max(qa, qb) + th / 2 + 0.5
    elif sub == "face":  # off the wall along a face, past the jambs
        sd, n_f, off, el, er = plan
        qq = [sd * (t / 2 + off + lt / 2 + j * (lt + 1 + _GAP_HAIR)) for j in range(n_f)]
        w_ = (L + el + er) / (2 - ov)
        leaf(a - el, a - el + w_, qq[1])
        leaf(b + er - w_, b + er, qq[0])
        far = max(abs(q) for q in qq) + e_
        lo, hi = (-t / 2, far) if sd > 0 else (-far, t / 2)
    elif sub == "pocket":  # the leaf's tail in a slot of the wall beside a jamb, a box at the other jamb
        sd, P = plan
        bw = max(3.0, t - 2)  # the slot, hollow, nearly the wall
        lt = max(2.0 * _GAP_HAIR + 1, 0.5 * t)
        e_ = lt / 2 + (_GAP_HAIR / 2 if tex == 4 else 0)
        jb = min(max(3.0, rnd.uniform(*SLIDE_JAMB_SIZE) * t), max(1.0, t - 1))
        s0, s1 = (a - P, a) if sd < 0 else (b, b + P)
        slot = seg_rect(wl.p0, wl.p1, bw, a=s0, b=s1, n0=q0 - bw / 2, n1=q0 + bw / 2)
        cv2.fillPoly(img, [ipoly(slot)], 255, cv2.LINE_AA)
        cv2.polylines(img, [ipoly(slot)], True, hair_ink if hair else ink, _GAP_HAIR, cv2.LINE_AA)
        bx = (b - jb, b) if sd < 0 else (a, a + jb)
        r = seg_rect(wl.p0, wl.p1, jb, a=bx[0], b=bx[1], n0=-jb / 2, n1=jb / 2)
        cv2.fillPoly(img, [ipoly(r)], 255, cv2.LINE_AA)
        cv2.polylines(img, [ipoly(r)], True, hair_ink if hair else ink, _GAP_HAIR, cv2.LINE_AA)
        tail = rnd.uniform(0.3, 0.9) * P
        if sd < 0:
            leaf(a - tail, b - jb, q0)
            j0, j1 = a, b - jb
        else:
            leaf(a + jb, b + tail, q0)
            j0, j1 = a + jb, b
        lo, hi = q0 - max(e_, bw / 2), q0 + max(e_, bw / 2)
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
        qq = [q0 + qs[o] for o in order]
        lo, hi = min(qq) - e_, max(qq) + e_
        for (s0, s1), q in zip(spans, qq):
            leaf(s0, s1, q)
    if jbox:  # white squares at the jambs, the leaves between them
        for s_ in (a, b - jb):
            r = seg_rect(wl.p0, wl.p1, jb, a=s_, b=s_ + jb, n0=-jb / 2, n1=jb / 2)
            cv2.fillPoly(img, [ipoly(r)], 255, cv2.LINE_AA)
            cv2.polylines(img, [ipoly(r)], True, hair_ink if hair else ink, _GAP_HAIR, cv2.LINE_AA)
    elif sub != "pocket" and rnd.random() < 0.6:
        for s_ in (a, b):
            cv2.line(img, ipoly([at(wl.p0, wl.p1, s_, -t / 2)])[0], ipoly([at(wl.p0, wl.p1, s_, t / 2)])[0], ink, _GAP_HAIR,
                     cv2.LINE_AA)
    if SLIDE_FRAME and sub != "face" and rnd.random() < SLIDE_FRAME:  # R61: the pale frame, the faces across the gap
        tone = paper - rnd.randint(*SLIDE_FRAME_PALE)
        if tone >= max(ink, hair_ink) + SLIDE_FRAME_GAP:  # else the snake is too light for a pale frame: none
            for e in (-t / 2 + 0.5, t / 2 - 0.5):
                cv2.line(img, ipoly([at(wl.p0, wl.p1, a, e)])[0], ipoly([at(wl.p0, wl.p1, b, e)])[0], tone, _GAP_HAIR,
                         cv2.LINE_AA)
    if not hasattr(wl, "ssub"):
        wl.ssub = {}
    wl.ssub[(a, b)] = sub  # as drawn (the face and the pocket fall back to the snake), for the image entry
    if sub == "face":
        return j0, j1, lo, hi
    return j0, j1, max(-t / 2, lo), min(t / 2, hi)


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


def open_fits(L):
    """spec_simulator_openings: a gap L long holds OPEN_DASHES dashes and their gaps of OPEN_DASH_MIN hair widths each"""
    return L >= OPEN_DASHES * 2 * OPEN_DASH_MIN * _GAP_HAIR


def short_openings(walls):
    """spec_simulator_openings: an opening too short for OPEN_DASHES dashes, or whose gap breaks the rule of the gap
    (render()'s measure, wl.greyfail), becomes wall -> how many"""
    n = 0
    for wl in walls:
        bad = getattr(wl, "greyfail", {})
        for c in [c for c in wl.cuts if c[2] == "opening" and (not open_fits(c[1] - c[0]) or (c[0], c[1]) in bad)]:
            wl.cuts = [x for x in wl.cuts if x is not c]
            n += 1
    return n


def draw_opening(img, wl, a, b, ink, rnd):
    """spec_simulator_openings: a doorless passage, dashed lines across the gap from jamb to jamb -- single (one line,
    along a face or the axis) or double (both faces); OPEN_DASHES dashes at least a line, shorter on a short gap; no
    solid line (a window's), no hatching, no end ticks, no cross"""
    t, L = wl.t, b - a
    ink = seen_ink(img, wl, a, b, ink)  # R62: the dashes darker than the paper of the gap, as a window's lines
    if not hasattr(wl, "wink"):
        wl.wink = {}
    wl.wink[(a, b)] = ink  # drawn: its gap measured (render(), gap_breaks())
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


def gap_breaks(gap, walls):
    """spec_simulator_openings, its gap: True when the light_mean() of the gap's profile (profile_at()) is not
    GAP_LIGHT_OVER over the wall's -- the darkest of the profiles across the wall's body beside it (walls)"""
    return light_mean(gap) < min(light_mean(p) for p in walls) + GAP_LIGHT_OVER


def measure_gaps(img, walls):
    """spec_simulator_openings, its gap: every opening drawn (wl.wink) measured on the finished drawing img shrunk to
    the network's input (_TSCALE); the ones whose gap breaks the rule into wl.greyfail, for short_openings()"""
    net = None
    for wl in walls:
        wl.greyfail = {}
        for a, b, kind, _, _ in wl.cuts:
            if kind != "opening" or (a, b) not in getattr(wl, "wink", {}):
                continue
            st = wall_stretches(wl, a, b)
            if not st:
                continue  # no wall beside it to measure against
            if net is None:
                g = _TSCALE
                net = cv2.resize(img, (max(1, round(img.shape[1] * g)), max(1, round(img.shape[0] * g))),
                                 interpolation=cv2.INTER_AREA)
            pts = [cross_points(g, wl.p0, wl.p1, s0, s1, wl.t) for s0, s1 in [(a, b)] + st]
            if gap_breaks(profile_at(net, pts[0]), [profile_at(net, q) for q in pts[1:]]):
                wl.greyfail[(a, b)] = True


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


def door_label(wl, a, b, kind, side, hinge):
    """docs/adr/0006 R57: the label of a swing or a folding door as it is drawn -- the gap across the wall and in
    front of it the swing of every leaf (from the leaf closed along the wall round the arc to its tip, back along the
    leaf to the hinge; the chord where the arc is drawn as a straight line, arc mode 3), or the zigzag of a folding
    door; not the box of them (door_geom()'s polygon, kept for every other use)"""
    t = wl.t

    def far(u):
        return at(wl.p0, wl.p1, u, -side * t / 2)

    code, _, mode = door_code(hinge)
    if kind == "door2" and code == 2:
        return [far(a), far(b), *reversed(fold_points(wl, a, b, side))]
    leaves = door_geom(wl, a, b, kind, side, hinge)[2]

    def swing(lf):  # the closed position, round to the tip, the hinge
        h, tip, arc = lf
        return [arc[-1], tip, h] if mode == 3 else [*reversed(arc), h]

    if kind == "door":
        hs, es = (a, b) if code == 0 else (b, a)
        return [far(hs), far(es), *swing(leaves[0])]
    return [far(a), far(b), *reversed(swing(leaves[1])), *swing(leaves[0])]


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


def _dashed(img, p, q, ink, dash, gap, rnd, dot=False):
    L = math.dist(p, q)
    if L < 1:
        return
    u = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    s = rnd.uniform(0, gap)
    while s < L:
        e = min(s + dash, L)
        cv2.line(img, (int(round(p[0] + u[0] * s)), int(round(p[1] + u[1] * s))),
                 (int(round(p[0] + u[0] * e)), int(round(p[1] + u[1] * e))), ink, 1, cv2.LINE_AA)
        s = e + gap
        if dot and s < L:  # dash-dot (centre / axis line)
            c = p[0] + u[0] * (s + gap / 2), p[1] + u[1] * (s + gap / 2)
            cv2.circle(img, (int(round(c[0])), int(round(c[1]))), 0, ink, -1)
            s += gap
