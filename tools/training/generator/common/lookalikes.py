"""
=== panedrone: part of the synthetic plan generator (tools/training/generator/common/synth_plans.py) -- what looks like a labelled object and is none: unlabelled doors and gap objects, glued look-alikes, phantoms, negative pieces, distractors.

Not a module of its own: tools/training/generator/common/synth_plans.py runs every part of tools/training/generator/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

P_WIN_GLUED = 0.0  # switched off 2026-12-10: real classes drawn where they never stand (was 0.5); docs/adr/0006 R50: plans with window look-alikes glued to a wall face ...


GLUED_N = (1, 4)  # ... this many tried a plan ...


GLUED_AT_WINDOW = 0.5  # ... this share in front of a window, on its outer face ...


GLUED_DEPTH = (0.4, 1.2)  # ... this many wall thicknesses deep; unlabelled
GLUED_ACROSS = 0.5  # R50 (2026-12-09): this share of those along any wall stand across it, a band off the face ...
GLUED_ACROSS_CLOSED = 0.5  # ... its far end closed in this share


# the false swing doors, unlabelled (the author, 2026-12-27): this many a plan in all, the place of each thrown evenly --
# grown into a blank wall (R51), in a corner (R24), in the air (R24). ~~1-2 at a wall and 1-2 in a corner, in every
# plan (P_DOOR_GLUED, GLUED_DOORS_N, P_NOGAP_DOOR, NOGAP_N)~~: 2.5 a plan, one to four real ones, nearly all of them
# growing out of a whole wall to the eye
FALSE_DOORS_N = (1, 2)
FALSE_DOOR_PLACES = ("wall", "corner", "air")
FALSE_AIR_OFF = 12  # one in the air: this many px (x PX) off every wall at least


GLUED_SWING_DOUBLE = 0.33  # R51: this share of them a double door (a third, the author, 2026-12-24; ~~0.35~~), two leaves and two sweeps; unlabelled


# v30 (docs/adr/0007): look-alikes -- unlabelled drawings that resemble a class -- counted per plan (_LOOK, filled by
# every place that draws one; counting draws no random numbers) and, with LOOK_BALANCE, topped up to the number of
# labelled objects of that class (balance_lookalikes())
LOOK_BALANCE = False  # switched off 2026-12-10: real classes drawn where they never stand (the phantoms of 0007)


# v34: share of plans with a solid thin patio / porch outline outside the plan (distract()); 0 == none
P_PATIO = 1.0  # docs/adr/0006 R35: every plan (was 0.3)


_LOOK = {}


_NOGAP = []  # R24: (class, gap rectangle, place) of the doors drawn in a corner or in the air with no gap, for tools/training/generator/doors/evaluate_doors.py


_GLUED = []  # R50, R51: (class, outline) of the look-alikes glued to walls in the current plan, for tools/training/torch/eval_glued.py


def _look(cls, n=1):
    _LOOK[cls] = _LOOK.get(cls, 0) + n


# v30: negative pieces (tools/inference/neg_review.py cut) pasted in P_NEG of the plans; a folder that is not there is skipped
NEG_DIR = "negatives_internal/pool_v28s3/pieces"


# v35 (docs/adr/0007): classes whose negative pieces are left out ("wall": the pieces a checkpoint took for a wall are
# mostly pairs of thin lines -- which is also how a thin partition is drawn)
NEG_SKIP = ("wall",)


P_NEG = 0.0  # docs/adr/0006 R29: the pieces came from an old hand-labelled set -- none


_NEG = None


def _wall_weight(im, t):
    """docs/adr/0006: does a pasted piece carry a solid stroke in the weight of the plan's walls (as thick as 0.6 of the
    median wall, two thicknesses long)? Such a piece is a wall drawn unlabelled"""
    k = max(3, int(round(0.6 * t)))
    solid = cv2.morphologyEx((im < 215).astype(np.uint8), cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    n, _, st, _ = cv2.connectedComponentsWithStats(solid, 8)
    return any(max(st[j][2], st[j][3]) >= 2 * t and st[j][4] >= 2 * t * t for j in range(1, n))


def negative_pieces():
    """[grey image] of the negative pieces (tools/inference/neg_review.py cut): real drawing fragments a checkpoint mistook for
    a wall / window / door, confirmed by eye"""
    global _NEG
    if _NEG is None:
        _NEG = []
        for d in (NEG_DIR or "").split(","):
            if os.path.isfile(os.path.join(d, "index.json")):
                for e in json.load(open(os.path.join(d, "index.json"), encoding="utf-8")):
                    im = cv2.imread(os.path.join(d, e["file"]), cv2.IMREAD_GRAYSCALE)
                    seen = "door2" if e["seen_as"] == "door-f" else e["seen_as"]
                    if im is not None and seen not in NEG_SKIP:
                        _NEG.append((im, seen))
    return _NEG


def _wall_zone(walls):
    wm = np.zeros((SIZE, SIZE), np.uint8)
    for wl in walls:
        cv2.fillPoly(wm, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
    # 12 px (x PX) clear of every wall: at 4 px (up to v32) the lines of a pasted piece read as the wall going on
    # (v31s3m e050: walls found on them)
    k = 2 * int(round(12 * PX)) + 1
    wm = cv2.dilate(wm, np.ones((k, k), np.uint8)) > 0
    return wm | _PASS if _PASS is not None else wm  # R54: nor in front of a passage


def paste_negatives(lay, walls, rnd, n=None, cls=None, wm=None):
    """v30 (docs/adr/0007): 1..8 negative pieces (n of class cls) anywhere in the frame, unlabelled, turned by 0 / 90
    / 180 / 270 degrees, never touching a wall (a line running on from a wall end would read as an unlabelled wall)"""
    wm = _wall_zone(walls) if wm is None else wm
    pool = [e for e in negative_pieces() if cls is None or e[1] == cls]
    if not pool:
        return 0
    done = 0
    for _ in range(rnd.randint(1, 8) if n is None else n):
        im, seen = rnd.choice(pool)
        im = np.rot90(im, rnd.randint(0, 3))  # never mirrored: mirrored text does not exist on drawings
        sc = rnd.uniform(0.7, 1.5) * LW  # R94
        h, w = im.shape
        im = cv2.resize(np.ascontiguousarray(im), (max(2, round(w * sc)), max(2, round(h * sc))),
                        interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
        h, w = im.shape
        if h >= SIZE or w >= SIZE:
            continue
        if _wall_weight(im, _WLOOK["t_med"]):  # v40 (docs/adr/0006 R15): no unlabelled stroke of a wall's weight
            continue
        for _ in range(10):
            x, y = rnd.randint(0, SIZE - w), rnd.randint(0, SIZE - h)
            ink_ = im < 200  # never on a wall, never on another piece or a piece of furniture
            if not (wm[y:y + h, x:x + w] & ink_).any() and not (cv2.dilate(ink_.astype(np.uint8), np.ones(
                    (9, 9), np.uint8)).astype(bool) & (lay[y:y + h, x:x + w] < 200)).any():
                np.minimum(lay[y:y + h, x:x + w], im, out=lay[y:y + h, x:x + w])
                _look(seen)
                done += 1
                break
    return done


PHANTOM_LEN = {"window": (0.035, 0.17), "door": (0.025, 0.08), "door2": (0.055, 0.15), "door-s": (0.055, 0.2),
               "opening": (0.035, 0.13)}


def phantom(lay, walls, rooms, cls, ink, rnd, wm):
    """a symbol of class cls drawn by its own function on an invisible wall inside a room: a swing, a window frame,
    sliding leaves, a dashed line -- with no wall gap it is not the object (a door or a window is a gap in a wall)"""
    ts = [w.t for w in walls if not w.pillar and (cls != "door-s" or any(slide_ways(w, n) for n in SB.BRUSHES))]  # a slider brush fits (ADR 0043)
    if not ts:
        return False
    t = rnd.choice(ts)
    for _ in range(10):
        x0, y0, x1, y1 = rnd.choice(rooms)
        L = rnd.uniform(*PHANTOM_LEN[cls]) * SIZE
        mg = 20 * PX + t
        if rnd.random() < 0.5:
            if x1 - x0 < L + 2 * mg or y1 - y0 < 2 * mg + L:
                continue
            x, y = rnd.uniform(x0 + mg, x1 - mg - L), rnd.uniform(y0 + mg + L, y1 - mg - L)
            p0, p1 = (x, y), (x + L, y)
        else:
            if y1 - y0 < L + 2 * mg or x1 - x0 < 2 * mg + L:
                continue
            x, y = rnd.uniform(x0 + mg + L, x1 - mg - L), rnd.uniform(y0 + mg, y1 - mg - L)
            p0, p1 = (x, y), (x, y + L)
        wl = Wall(p0, p1, t)
        side = rnd.choice([-1, 1])
        hinge = 2 if cls == "door2" and rnd.random() < 0.25 else (rnd.choice([0, 1]) if cls == "door" else 0) + door_open(rnd)
        foot = door_geom(wl, 0, L, cls, side, hinge)[0] if cls in ("door", "door2") else seg_rect(p0, p1, t)
        m = np.zeros(lay.shape, np.uint8)
        cv2.fillPoly(m, [ipoly(foot)], 1)
        if (m.astype(bool) & wm).any():
            continue
        if cls == "window":
            look = window_look(rnd)
            look["wide"] = 0.0  # R22, G63: never in the look-alikes
            band = window_band(t, look)
            if band is None:  # "One look a plan", 3: a wall that cannot hold the look
                continue
            draw_window(lay, wl, 0, L, ink, rnd, look, band)
        elif cls == "door-s":
            draw_sliding(lay, wl, 0, L, 0, ink, rnd)
        elif cls == "opening":
            draw_opening(lay, wl, 0, L, ink, rnd)
        else:
            draw_door(lay, wl, 0, L, cls, side, hinge, ink, lw_(1))
        _look(cls)
        return True
    return False


def balance_lookalikes(lay, walls, rooms, ink, rnd):
    """v30 (docs/adr/0007): every class gets as many look-alikes as it has labelled objects in the plan: walls from
    the negative pieces seen as walls, the gap classes half from their pieces, half as phantom symbols (phantom())"""
    pos = {}
    for kind, _, _ in annotate(walls, objects=True):
        k = "door2" if kind == "door-f" else kind
        pos[k] = pos.get(k, 0) + 1
    wm = _wall_zone(walls)
    for cls in CATS:
        if cls == "door-f":
            continue
        need = pos.get(cls, 0) - _LOOK.get(cls, 0)
        if need <= 0:
            continue
        if cls == "wall":
            if P_NEG and NEG_DIR:
                paste_negatives(lay, walls, rnd, min(need, 40), "wall", wm)
            continue
        k = paste_negatives(lay, walls, rnd, need // 2, cls, wm) if P_NEG and NEG_DIR else 0
        for _ in range(need - k):
            if not rooms or not phantom(lay, walls, rooms, cls, ink, rnd, wm):
                break


FALSE_TRIES = 60  # the tries a door of doors_without_opening()
P_NOGAP_DOUBLE = 0.33  # the swings with no opening: a third double (the author, 2026-12-24: "a third, for an even
# count"; ~~0.35~~)


def _nogap_door_kind(rnd):
    """a swing door as the real ones are drawn (the same shares of single and double, of the sweeps): -> kind, hinge"""
    double = rnd.random() < P_NOGAP_DOUBLE
    hinge = 0 if double else rnd.choice([0, 1])
    if DOOR_BRUSHES:  # as door_look() (the author, 2026-12-24): the brushes; no folding one, never drawn here
        return ("door2" if double else "door"), door_brush(rnd, double, fold=False)
    if DOORS_V101:  # as door_look() (the author, 2026-12-24)
        return ("door2" if double else "door"), door_v101(rnd, double, hinge)
    ang = 90 if rnd.random() < P_DOOR_90 else rnd.randint(*DOOR_ANG)  # a coin, then even (2026-12-22)  # as door_look() (2026-12-22)
    mode = 0
    if ang < 90:
        mode = 1 if rnd.random() < 0.3 else 0
        if double and mode == 0 and rnd.random() < P_DOOR2_SWEEP:
            mode = rnd.choice([2, 3])
    hinge += 100 * ang + 100000 * mode
    return ("door2" if double else "door"), hinge


def door_on_wall(img, wl, a, b, kind, side, hinge, ink, lw):
    """draw_door() on the face of a whole wall, the wall's pixels inside its edge left as they were: the white inside of
    a hollow leaf part open nicked the wall at the hinge (2026-12-30)"""
    wall = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(wall, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
    core = cv2.erode(wall, np.ones((3, 3), np.uint8)) > 0
    kept = img[core]
    draw_door(img, wl, a, b, kind, side, hinge, ink, lw)
    img[core] = kept


def doors_without_opening(img, walls, poly, ink, lw, rnd, n=1, air=False):
    """R24: n unlabelled swing doors drawn exactly as the plan's real doors (the walls' ink, the same weight) in a
    corner: the hinge at an end of a wall, in its corner with the next, no gap under it; the sweep off its own wall,
    crossing no other wall, over no labelled object, a drawn thing or text, inside the plan. air: on an invisible wall
    along one of the plan's, FALSE_AIR_OFF off every wall"""
    wall_px = np.zeros(img.shape, np.uint8)
    for wl in walls:
        cv2.fillPoly(wall_px, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
    lab = np.zeros(img.shape, np.uint8)
    for kind, pp, _ in annotate(walls, objects=True):
        if kind != "wall":
            cv2.fillPoly(lab, [ipoly(pp)], 1)
    lab = cv2.dilate(lab, np.ones((3, 3), np.uint8), iterations=max(2, round(3 * PX))) > 0
    straight = [w for w in walls if not w.pillar and w.len > 40 * PX]
    if not straight:
        return
    off = max(1, round(FALSE_AIR_OFF * PX)) if air else 0
    xs_, ys_ = [p[0] for p in poly], [p[1] for p in poly]
    done = 0
    for _ in range(FALSE_TRIES * n):
        if done >= n:
            break
        kind, hinge = _nogap_door_kind(rnd)
        L = rnd.uniform(*PHANTOM_LEN[kind]) * SIZE
        side = rnd.choice([-1, 1])
        wl = rnd.choice(straight)
        if air:  # the invisible wall: as long as the door, along the wall thrown, anywhere over the plan
            x, y = rnd.uniform(min(xs_), max(xs_)), rnd.uniform(min(ys_), max(ys_))
            wl = Wall((x, y), (x + (wl.p1[0] - wl.p0[0]) / wl.len * L, y + (wl.p1[1] - wl.p0[1]) / wl.len * L), wl.t)
        elif wl.len < L + 4 * wl.t:
            continue
        e = 0.0 if air else max(w.t for w in straight) / 2 + rnd.uniform(1, 4)  # the hinge at an end of the wall
        if rnd.random() < 0.5:
            a = e
            if kind == "door":
                hinge = hinge - hinge % 100  # hinge side 0: at a
        else:
            a = wl.len - e - L
            if kind == "door":
                hinge = hinge - hinge % 100 + 1  # hinge side 1: at b
        m_ = wl.t + 3
        if any(not (a + L + m_ <= c[0] or a >= c[1] + m_) for c in wl.cuts):
            continue
        # every mask in a window round the door, 4 px past its box (the 7 px dilation below reaches 3): the same
        # pixels as on the whole sheet, a full sheet's masks a try were most of the plan's time (2026-12-23)
        fp = ipoly(door_geom(wl, a, a + L, kind, side, hinge)[0])
        q = 4 + off
        x0, y0 = max(int(fp[:, 0].min()) - q, 0), max(int(fp[:, 1].min()) - q, 0)
        x1, y1 = min(int(fp[:, 0].max()) + q, img.shape[1] - 1), min(int(fp[:, 1].max()) + q, img.shape[0] - 1)
        if x0 > x1 or y0 > y1:
            continue  # off the sheet: nothing of the sweep on it
        o = np.int32([x0, y0])
        foot = np.zeros((y1 - y0 + 1, x1 - x0 + 1), np.uint8)
        cv2.fillPoly(foot, [fp - o], 1)
        own = np.zeros_like(foot)
        if not air:
            cv2.fillPoly(own, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1)) - o], 1)
        out = (foot > 0) & (own == 0)  # the sweep, off its own wall
        if not out.any():
            continue
        win = (slice(y0, y1 + 1), slice(x0, x1 + 1))
        if (out & (cv2.dilate(wall_px[win] * (own == 0), np.ones((3, 3), np.uint8)) > 0)).any():
            continue  # the sweep would cross another wall (or the wall goes on through a junction)
        if air and (cv2.dilate(foot, np.ones((2 * off + 1, 2 * off + 1), np.uint8)) & wall_px[win]).any():
            continue  # in the air: clear of every wall
        v = img[win][out]
        if ((foot > 0) & lab[win]).any() or in_passage((cv2.dilate(foot, np.ones((7, 7), np.uint8)), x0, y0)) or (v < np.median(v) - 40).mean() > 0.01:  # its gap too: no label
            continue
        ys, xs = np.nonzero(out)
        ys, xs = ys + y0, xs + x0
        corners = ((xs.min(), ys.min()), (xs.max(), ys.min()), (xs.min(), ys.max()), (xs.max(), ys.max()))
        if not all(inside(poly, c, 2 * PX) for c in corners):
            continue
        (draw_door if air else door_on_wall)(img, wl, a, a + L, kind, side, hinge, ink, lw)
        _look(kind)
        _NOGAP.append((kind, np.array(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=a + L), np.float32),
                       "air" if air else "corner"))
        lab[win] |= out
        done += 1


def glued_lookalikes(img, walls, gap_mask, poly, ink, rnd):
    """R50: GLUED_N window look-alikes glued along a wall face, unlabelled -- a band of 2-4 parallel lines or an
    outline of 2-4 cells, GLUED_DEPTH thicknesses deep; GLUED_AT_WINDOW of them in front of a window of an outer wall
    (its outer face), the rest along any wall. Only on free paper: never in a gap, over a wall, a label of a door or
    an opening, or anything drawn. -> how many were drawn"""
    cand = [w for w in walls if not w.pillar and w.len >= 6 * w.t]
    if not cand:
        return 0
    forbid = _glued_forbid(walls, gap_mask)
    pg = np.array(poly, np.float32)
    wins = [(wl, c) for wl in walls if wl.outer for c in wl.cuts if c[2] == "window"]
    lens = [c[1] - c[0] for _, c in wins] or [0.06 * SIZE]
    need, drawn = rnd.randint(*GLUED_N), 0

    def line(wl, s0, q0, s1, q1):
        cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, q0)])[0], ipoly([at(wl.p0, wl.p1, s1, q1)])[0], ink, _GAP_HAIR,
                 cv2.LINE_AA)

    for _ in range(need * 10):
        if drawn >= need:
            break
        at_win = bool(wins) and rnd.random() < GLUED_AT_WINDOW
        if at_win:  # a window box: in front of a window, outside
            wl, c = rnd.choice(wins)
            h, mid = wl.t / 2, (c[0] + c[1]) / 2
            out = [s for s in (-1, 1) if cv2.pointPolygonTest(
                pg, tuple(float(v) for v in at(wl.p0, wl.p1, mid, s * (h + 3))), False) < 0]
            if not out:
                continue
            sgn, L = out[0], (c[1] - c[0]) * rnd.uniform(0.9, 1.3)
            a = mid - L / 2
        else:
            wl = rnd.choice(cand)
            L = rnd.choice(lens) * rnd.uniform(0.8, 1.2)
            if L > wl.len - 2 * wl.t:
                continue
            a, sgn = rnd.uniform(wl.t, wl.len - wl.t - L), rnd.choice([-1, 1])
        t, h = wl.t, wl.t / 2
        d = max(3.0, rnd.uniform(*GLUED_DEPTH) * t)
        if not at_win and rnd.random() < GLUED_ACROSS:
            # R50 (2026-12-09): across the face -- a band d wide running L off it, its end against the face
            w0 = a + rnd.uniform(0, max(0.0, L - d))
            m = _glued_place(img, forbid, wl, w0, d, sgn, L)
            if m is None:
                continue
            k = rnd.choice([2, 3, 4])
            for j in range(k):
                s = w0 + d * j / (k - 1)
                line(wl, s, sgn * h, s, sgn * (h + L))
            if rnd.random() < GLUED_ACROSS_CLOSED:
                line(wl, w0, sgn * (h + L), w0 + d, sgn * (h + L))
            forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
            _look("window")
            q0, q1 = sorted((sgn * h, sgn * (h + L)))
            _GLUED.append(("window", np.array(seg_rect(wl.p0, wl.p1, t, a=w0, b=w0 + d, n0=q0, n1=q1), np.float32)))
            drawn += 1
            continue
        n0, n1 = sorted((sgn * h, sgn * (h + d)))
        rect = ipoly(seg_rect(wl.p0, wl.p1, t, a=a, b=a + L, n0=n0, n1=n1))
        if rect.min() < 2 or rect[:, 0].max() > CW - 3 or rect[:, 1].max() > CH - 3:
            continue
        m = _glued_place(img, forbid, wl, a, L, sgn, d)
        if m is None:
            continue
        if rnd.random() < 0.5:  # a band of parallel lines, as a window's
            k = rnd.choice([2, 3, 4])
            for j in range(k):
                q = n0 + (n1 - n0) * j / (k - 1)
                line(wl, a, q, a + L, q)
            if rnd.random() < 0.5:
                line(wl, a, n0, a, n1)
                line(wl, a + L, n0, a + L, n1)
        else:  # an outline of cells, as a window with mullions
            cv2.polylines(img, [rect], True, ink, _GAP_HAIR, cv2.LINE_AA)
            cells = rnd.randint(2, 4)
            for j in range(1, cells):
                s = a + L * j / cells
                line(wl, s, n0, s, n1)
        forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
        _look("window")
        _GLUED.append(("window", np.array(seg_rect(wl.p0, wl.p1, t, a=a, b=a + L, n0=n0, n1=n1), np.float32)))
        drawn += 1
    return drawn


def _glued_forbid(walls, gap_mask, passages=True):
    """R50, R51, R53: where a piece glued to a wall may not stand -- the walls, the gaps, the labels of the doors and
    the openings (their swings included), the clearances of the passages (R54; passages False: not for the furniture, docs/adr/0121), dilated"""
    forbid = (gap_mask > 0).astype(np.uint8) | fire_clearance(walls)
    if passages:
        forbid |= passage_clearance(walls)
    for wl in walls:
        cv2.fillPoly(forbid, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
    for kind, pp, _ in annotate(walls, objects=True):
        if kind != "wall":
            cv2.fillPoly(forbid, [ipoly(pp)], 1, cv2.LINE_8)
    return cv2.dilate(forbid, np.ones((3, 3), np.uint8))


def _glued_place(img, forbid, wl, a, L, sgn, d, start=2.0):
    """R50, R51: the place off the face of wl (side sgn) from a to a+L, d deep -> its mask if it is free paper (inside
    the frame, off every forbidden pixel, a flat tone; checked from `start` px off the face), else None"""
    h = wl.t / 2
    rect = ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=a + L, n0=min(sgn * h, sgn * (h + d)),
                          n1=max(sgn * h, sgn * (h + d))))
    if rect.min() < 2 or rect[:, 0].max() > CW - 3 or rect[:, 1].max() > CH - 3:
        return None
    q0, q1 = sorted((sgn * (h + start), sgn * (h + d + 1)))
    pp = ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a - 1, b=a + L + 1, n0=q0, n1=q1))
    # checked in the window of the strip's box, the same pixels as on the whole sheet (2026-12-23: a sheet's mask a
    # try); the whole sheet's mask made only for a place that is free
    x0, y0 = max(int(pp[:, 0].min()), 0), max(int(pp[:, 1].min()), 0)
    x1, y1 = min(int(pp[:, 0].max()), forbid.shape[1] - 1), min(int(pp[:, 1].max()), forbid.shape[0] - 1)
    if x0 > x1 or y0 > y1:
        return None  # nothing of it on the sheet: no pixel to judge (v.size == 0)
    win = (slice(y0, y1 + 1), slice(x0, x1 + 1))
    w = np.zeros((y1 - y0 + 1, x1 - x0 + 1), forbid.dtype)
    cv2.fillPoly(w, [pp - np.int32([x0, y0])], 1, cv2.LINE_8)
    v = img[win][w > 0]
    if (w & forbid[win]).any() or v.size == 0 or int(v.max()) - int(v.min()) > 25:
        return None
    m = np.zeros_like(forbid)
    m[win] = w
    return m


def _free_runs(forbid, wl, sgn, d):
    """R51: the stretches along wall wl (side sgn) where a strip d deep off the face is clear of the forbidden
    pixels, sampled every pixel along the wall at three depths -> [(s0, s1)] in wall coordinates"""
    h = wl.t / 2
    s = np.arange(wl.t, wl.len - wl.t, 1.0)
    if s.size == 0:
        return []
    ok = np.ones(s.size, bool)
    for q in (h + 2, h + (d + 2) / 2, h + d + 1):
        pts = np.array([at(wl.p0, wl.p1, v, sgn * q) for v in s])
        x, y = np.round(pts[:, 0]).astype(int), np.round(pts[:, 1]).astype(int)
        inside = (x >= 0) & (y >= 0) & (x < forbid.shape[1]) & (y < forbid.shape[0])
        ok &= inside
        ok[inside] &= forbid[y[inside], x[inside]] == 0
    runs, start = [], None
    for i, v in enumerate(np.append(ok, False)):
        if v and start is None:
            start = i
        elif not v and start is not None:
            runs.append((float(s[start]), float(s[i - 1])))
            start = None
    return runs


def glued_doors(img, walls, gap_mask, ink, lw, rnd, n=1):
    """R51: n swing doors glued along a wall face, unlabelled -- the leaf and its sweep on the face of the
    whole wall (a door grown into a blank wall), GLUED_SWING_DOUBLE of them double, two leaves and two sweeps. As long
    as the plan's swing doors; only on free paper, as R50. -> how many drawn"""
    cand = [w for w in walls if not w.pillar and w.len >= 6 * w.t]
    if not cand:
        return 0
    forbid = _glued_forbid(walls, gap_mask)
    gaps = np.zeros_like(forbid)  # the labels of the gaps, as written: a glued door's box keeps off them (R24)
    for kind, pp, _ in annotate(walls, objects=True):
        if kind != "wall":
            cv2.fillPoly(gaps, [ipoly(pp)], 1, cv2.LINE_8)
    lens = {"door": [c[1] - c[0] for w in walls for c in w.cuts if c[2] == "door"],
            "door2": [c[1] - c[0] for w in walls for c in w.cuts if c[2] == "door2" and door_code(c[4])[0] != 2]}
    drawn = 0
    for _ in range(n * 10):
        if drawn >= n:
            break
        cls = "door2" if rnd.random() < GLUED_SWING_DOUBLE else "door"
        wl = rnd.choice(cand)
        t, h = wl.t, wl.t / 2
        L = rnd.choice(lens[cls]) if lens[cls] else rnd.uniform(*PHANTOM_LEN[cls]) * SIZE
        if L > wl.len - 2 * t:
            continue
        sgn = rnd.choice([-1, 1])
        d = L if cls == "door" else L / 2
        hinge = (rnd.randint(0, 1) if cls == "door" else 0) + door_open(rnd)
        past = d * max(0.0, -math.cos(math.radians(door_code(hinge)[1])))  # open past 90: the tip this far past the jamb
        runs = [(s0, s1) for s0, s1 in _free_runs(forbid, wl, sgn, d + 3) if s1 - s0 >= L + 2 * past + 2]
        if not runs:
            continue
        s0, s1 = rnd.choice(runs)
        a = rnd.uniform(s0 + 1 + past, s1 - 1 - past - L)
        m = _glued_place(img, forbid, wl, a - past, L + 2 * past, sgn, d + 3)
        n0, n1 = sorted((sgn * h, sgn * (h + d)))
        whole = seg_rect(wl.p0, wl.p1, t, a=a - past, b=a + L + past, n0=n0, n1=n1)
        box = np.zeros_like(gaps)
        cv2.fillPoly(box, [ipoly(whole)], 1, cv2.LINE_8)
        if m is None or (box & gaps).any():  # its box from the face on: _glued_place() looks from a few px off it
            continue
        if cls == "door":  # R51 (2026-12-09): a swing door's leaf and sweep on the face, the wall whole behind it
            door_on_wall(img, wl, a, a + L, "door", sgn, hinge, ink, lw)
            _look("door")
        else:  # R51: a double swing door, both leaves and sweeps on the face of the whole wall
            door_on_wall(img, wl, a, a + L, "door2", sgn, hinge, ink, lw)
            _look("door2")
        _GLUED.append((cls, np.array(whole, np.float32)))
        forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
        drawn += 1
    return drawn


# the stray dashed lines, unlabelled (the author, 2026-12-30, docs/adr/0108): this many a plan, the place of each thrown
# evenly -- free in a room, one end on a wall, under an arc that is no door; never across a gap
STRAY_N = (1, 2)
# ... and as many of each of these by the same rules (the author, 2026-12-31, docs/adr/0111): one solid line, a garage
# gate's; two dashed ones, an opening's; two solid ones, a window's
STRAY_KINDS = ("dash", "solid", "dash2", "solid2")
STRAY_PLACES = ("free", "wall", "arc", "out")  # "out": outside the house
STRAY_TWO_MIN = 5.0  # px at the network's input: the two lines of a pair at least this far apart, the thinnest wall that
# holds an opening of two lines
STRAY_OFF = 8.0  # px at the network's input: this far off every label and every gap ...
STRAY_WALL_OFF = 20.0  # ... and off every wall but the one it stands on: no dashed line along a whole wall (the bans)
STRAY_BESIDE = 5.0  # px at the network's input: no solid line this near beside it over STRAY_BESIDE_MAX of its length
STRAY_BESIDE_MAX = 0.3
STRAY_END = 40.0  # px at the network's input: no wall ahead of a free end nearer than this -- a line from wall to wall is
# an opening's (a chain of openings crosses a whole room, docs/adr/0102)
STRAY_OUT = 40.0  # px at the network's input: a line outside starts this far off the house's box at most
STRAY_LONG = 0.5  # of the plan's longer side at most; the openings' DASHES dashes at least
STRAY_ALONG = 0.5  # this share of them along a wall of the plan (on a wall: square to it), the rest at any angle
STRAY_TRIES = 150
_STRAY = []  # the plan's own dice and places, set by stray_plan(); empty: none (the stand)
_STRAY_LINES = []  # (place, end, end, kind) of the lines drawn in the plan, the drawing's px
# the stray shapes, unlabelled (the author, 2027-01-01, docs/adr/0132): this many of each kind a plan
SHAPE_N = (1, 3)
SHAPE_KINDS = ("triangle", "diamond", "circle")
SHAPE_PLACES = ("free", "wall", "out")  # in a room, its tip on a wall's face, outside the house
SHAPE_SIZE = (10.0, 90.0)  # px at the network's input, the long side, even by its logarithm
SHAPE_HIGH = {"triangle": (0.15, 1.0), "diamond": (0.2, 0.6), "circle": (1.0, 1.0)}  # of the long side; a diamond any
# wider is a square pillar turned
SHAPE_NARROW = 4.0  # px at the network's input: none narrower
SHAPE_THIN = 0.5  # this share an empty outline in the thin line, the rest in the walls' styles
SHAPE_WALL_OFF = 3.0  # px at the network's input: this far off every wall but the one it stands on
_SHAPES = []  # the plan's own dice and (kind, place) of each, set by stray_plan()
_SHAPES_DRAWN = []  # (kind, place, style, outline) of the ones drawn, the drawing's px


def stray_plan(seed):
    """the plan's stray lines thrown, the dashed and the solid, by dice of their own: the plan's stream untouched"""
    r = random.Random(seed)
    lines = [(r.choice(STRAY_PLACES), kind) for kind in STRAY_KINDS for _ in range(r.randint(*STRAY_N))]
    r.shuffle(lines)  # no kind the first to every place
    _STRAY[:] = [r, lines]
    _STRAY_LINES.clear()
    r = random.Random(f"{seed}:shapes")
    shapes = [(kind, r.choice(SHAPE_PLACES)) for kind in SHAPE_KINDS for _ in range(r.randint(*SHAPE_N))]
    r.shuffle(shapes)
    _SHAPES[:] = [r, shapes]
    _SHAPES_DRAWN.clear()


def shape_outline(kind, size, r):
    """a stray shape's outline, its tip at (0, 0) and its body along +x: a triangle from its sharpest corner, a diamond
    from a sharp one, a circle from its edge"""
    high = max(SHAPE_NARROW / max(_TSCALE, 1e-6), size * r.uniform(*SHAPE_HIGH[kind]))
    if kind == "circle":
        a = np.linspace(0.0, 2 * math.pi, 48, endpoint=False)
        return np.stack([size / 2 * (1 - np.cos(a)), size / 2 * np.sin(a)], 1)
    if kind == "diamond":
        return np.float64([(0, 0), (size / 2, high / 2), (size, 0), (size / 2, -high / 2)])
    pts = np.float64([(0, 0), (size, 0), (size * r.random(), high * r.choice([-1, 1]))])

    def corner(i):
        u, v = pts[i - 2] - pts[i], pts[i - 1] - pts[i]
        return math.acos(float(np.clip(u @ v / max(1e-9, math.hypot(*u) * math.hypot(*v)), -1, 1)))
    i = min(range(3), key=corner)
    u = pts[i - 2] + pts[i - 1] - 2 * pts[i]
    c, s = u / math.hypot(*u)
    return (pts - pts[i]) @ np.float64([(c, -s), (s, c)])


def draw_shape(img, pts, ink, r):
    """a stray shape: an empty outline in the thin line, or a body painted as the plan's walls would be -> its style"""
    p = ipoly(pts)
    (x0, y0), (x1, y1) = p.min(0) - 2, p.max(0) + 3
    part = img[y0:y1, x0:x1]
    m = np.zeros(part.shape, np.uint8)
    cv2.fillPoly(m, [p - np.int32([x0, y0])], 255, cv2.LINE_8)
    if r.random() < SHAPE_THIN:
        paper = float(np.median(part[m > 0]))  # as seen_ink() over a gap
        cv2.polylines(img, [p], True, int(max(0, min(thin_ink(ink), paper - OPEN_CONTRAST))), _GAP_HAIR, cv2.LINE_AA)
        return "thin"
    style = r.choice(WALL_STYLES)
    greys = [t for t in _WLOOK["tones"] if t is not None and t >= GREY_MIN]  # the plan's own grey, if its walls have one
    tone = None if style == "solid" else r.choice(greys) if greys else r.randint(GREY_MIN, GREY_MAX)
    draw_wall_style(part, m, style, ink, r, tone=tone)
    if style == "solid" and r.random() < P_FAINT_FILL:
        faint_fill(part, m, ink, r.choice(FAINT_KINDS), r.randint(*FAINT_DEPTH), r)
    elif tone is not None:
        k = (len(pts) + 1) // 2
        a, b = np.float64(pts[0]) - (x0, y0), np.float64(pts[k]) - (x0, y0)
        stripe_walls(part, [Wall(tuple(a), tuple(b), 2.0 * max(part.shape), max(part.shape), max(part.shape))], [(m, style)], [tone])
    return style


def stray_shapes(img, walls, body, house, held, box, ink):
    """docs/adr/0132: the plan's stray shapes, the last thing drawn: off what stray_dashes() keeps off (held) and off its
    lines, off one another and off the walls but the one a tip stands on"""
    r, shapes = _SHAPES
    u = 1.0 / max(_TSCALE, 1e-6)
    h, w = body.shape
    wo = max(1, round(SHAPE_WALL_OFF * u))
    near = cv2.dilate(body.astype(np.uint8), np.ones((2 * wo + 1, 2 * wo + 1), np.uint8)) > 0
    lo, hi = (math.log(v * u) for v in SHAPE_SIZE)
    for kind, place in shapes:
        size0 = math.exp(r.uniform(lo, hi))
        for k in range(STRAY_TRIES):
            size = max(SHAPE_SIZE[0] * u, size0 * (1.0 - k / STRAY_TRIES))
            pts = shape_outline(kind, size, r)
            if place == "wall":
                wl = r.choice(walls)
                side = r.choice([-1, 1])
                a = math.atan2(wl.p1[1] - wl.p0[1], wl.p1[0] - wl.p0[0]) + side * math.pi / 2 + math.radians(r.uniform(-60, 60))
                p = at(wl.p0, wl.p1, r.uniform(0, wl.len), side * (wl.t / 2 + 1.0))
            else:
                a = r.uniform(-math.pi, math.pi)
                m = (STRAY_OUT * u + size) if place == "out" else 0.0
                p = (r.uniform(box[0] - m, box[2] + m), r.uniform(box[1] - m, box[3] + m))
            c, s = math.cos(a), math.sin(a)
            pts = pts @ np.float64([(c, s), (-s, c)]) + np.float64(p)
            (x0, y0), (x1, y1) = np.floor(pts.min(0)).astype(int) - 2, np.ceil(pts.max(0)).astype(int) + 3
            if x0 < 0 or y0 < 0 or x1 > w or y1 > h:
                continue
            cut = np.s_[y0:y1, x0:x1]
            m = np.zeros((y1 - y0, x1 - x0), np.uint8)
            cv2.fillPoly(m, [ipoly(pts - np.float64([x0, y0]))], 1, cv2.LINE_8)
            m = m > 0
            if held[cut][m].any() or (house[cut][m] == (place == "out")).any() and place != "wall":
                continue
            if place == "wall":  # the tip alone by a wall
                yy, xx = np.nonzero(m & near[cut])
                if (m & body[cut]).any() or (np.hypot(xx + x0 - p[0], yy + y0 - p[1]) > max(4.0 * wo, size / 2)).any():
                    continue
            elif near[cut][m].any():
                continue
            _SHAPES_DRAWN.append((kind, place, draw_shape(img, pts, ink, r), pts))
            held[cut] |= cv2.dilate(m.astype(np.uint8), np.ones((2 * wo + 1, 2 * wo + 1), np.uint8)) > 0
            break


def stray_line(img, p, q, ink, r, kind="dash", wide=0.0):
    """a line of STRAY_KINDS from p to q, the drawing's thin line: by the openings' own dashes, or solid as a garage
    gate's; a pair's two lines are `wide` apart, the axis from p to q between them"""
    u = 1.0 / max(_TSCALE, 1e-6)
    wl = Wall(p, q, max(1.0, wide))
    if kind.startswith("solid"):
        ink = seen_ink(img, wl, 0.0, wl.len, thin_ink(ink), OPEN_CONTRAST)
    else:
        dash, gap = OB.throw(r)
    for o in (-wide / 2, wide / 2) if kind.endswith("2") else (0.0,):
        if kind.startswith("solid"):
            cv2.line(img, *(ipoly([at(p, q, s, o)])[0] for s in (0.0, wl.len)), ink, _GAP_HAIR, cv2.LINE_AA)
        else:
            dash_line(img, wl, 0.0, wl.len, o, dash * u, gap * u, ink, _GAP_HAIR)


def stray_wide(walls, r):
    """how far apart a pair's lines are: from face to face of one of the plan's walls, as an opening's and a window's"""
    ts = [wl.t for wl in walls if not wl.pillar]
    return max((r.choice(ts) if ts else 0.0) - _GAP_HAIR, STRAY_TWO_MIN / max(_TSCALE, 1e-6))


def stray_dashes(img, walls, poly, gap_mask, ink):
    """docs/adr/0108, 0111: the plan's stray lines but the ones under the free arcs (_arc_symbol()): over furniture
    and floors, off the labels, the gaps, the passages' clearances and the walls. One end on a wall at most, so that no
    line runs from wall to wall as an opening does"""
    if not _STRAY:
        return
    r, places = _STRAY
    u = 1.0 / max(_TSCALE, 1e-6)
    off = max(2, round(STRAY_OFF * u))
    kern = np.ones((2 * off + 1, 2 * off + 1), np.uint8)
    wall = np.zeros(img.shape[:2], np.uint8)
    for wl in walls:
        cv2.fillPoly(wall, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
    held = (gap_mask > 0).astype(np.uint8)
    for kind, pp, _ in annotate(walls, objects=True):
        if kind != "wall":
            cv2.fillPoly(held, [ipoly(pp)], 1, cv2.LINE_8)
    held = cv2.dilate(held, kern) > 0
    if _PASS is not None:
        held |= _PASS
    house = np.zeros_like(wall)
    cv2.fillPoly(house, [ipoly(poly)], 1, cv2.LINE_8)
    house = house > 0
    wo = max(2, round(STRAY_WALL_OFF * u))
    near = cv2.dilate(wall, np.ones((2 * wo + 1, 2 * wo + 1), np.uint8)) > 0
    body = wall > 0
    own = np.zeros_like(wall)
    h, w = wall.shape
    xs_, ys_ = [p[0] for p in poly], [p[1] for p in poly]
    least = (OB.DASHES * OB.DASH[1] + (OB.DASHES - 1) * OB.GAP[1]) * u
    most = max(least, STRAY_LONG * max(max(xs_) - min(xs_), max(ys_) - min(ys_)))
    straight = [wl for wl in walls if not wl.pillar and wl.len > 2 * wo]
    if not straight:
        return

    def clear(p, d, L, skip, wide=0.0, out=False):  # the line, a pair's two and the axis between them
        return all(clear_line((p[0] - d[1] * o, p[1] + d[0] * o), d, L, skip, out)
                   for o in ((0.0, -wide / 2, wide / 2) if wide else (0.0,)))

    def clear_line(p, d, L, skip, out):
        s = np.arange(0.0, L + 1.0, 1.0)
        x, y = np.round(p[0] + d[0] * s).astype(int), np.round(p[1] + d[1] * s).astype(int)
        if x.min() < 0 or y.min() < 0 or x.max() >= w or y.max() >= h or held[y, x].any() or body[y, x].any():
            return False
        if (house[y, x] == out).any():  # inside the house whole, or outside it whole
            return False
        if near[y, x][s > skip].any():
            return False
        for o in np.arange(-STRAY_BESIDE, STRAY_BESIDE + 0.5) * u:  # a solid line beside it, or under it
            xo = np.clip(np.round(p[0] + d[0] * s - d[1] * o).astype(int), 0, w - 1)
            yo = np.clip(np.round(p[1] + d[1] * s + d[0] * o).astype(int), 0, h - 1)
            v = img[yo, xo]
            if (v < np.median(img[y, x]) - 40).mean() > STRAY_BESIDE_MAX:
                return False
        return True

    def runs_on(p, d):  # no wall within STRAY_END ahead of a free end
        s = np.arange(0.0, STRAY_END * u + 1.0, 1.0)
        x, y = np.round(p[0] + d[0] * s).astype(int), np.round(p[1] + d[1] * s).astype(int)
        ok = (x >= 0) & (y >= 0) & (x < w) & (y < h)
        return not body[y[ok], x[ok]].any()

    def drawn(place, p, q, kind, wide):
        stray_line(img, p, q, ink, r, kind, wide)
        _STRAY_LINES.append((place, p, q, kind))
        cv2.line(own, tuple(map(int, p)), tuple(map(int, q)), 1, 2 * off + 1 + int(wide))  # the next one keeps off it
        held[own > 0] = True

    for place, kind in places:
        wide = stray_wide(walls, r) if kind.endswith("2") else 0.0
        if place == "arc":
            airs = [rect for _, rect, where in _NOGAP if where == "air"]
            if airs:  # under a false door in the air: its closed place, from the hinge to the arc's end
                c = np.float32(airs[r.randrange(len(airs))])
                p, q = (c[0] + c[3]) / 2, (c[1] + c[2]) / 2
                if np.hypot(*(p - q)) < np.hypot(*((c[0] + c[1]) / 2 - (c[2] + c[3]) / 2)):
                    p, q = (c[0] + c[1]) / 2, (c[2] + c[3]) / 2
                p, q = tuple(map(float, p)), tuple(map(float, q))
                L = math.hypot(q[0] - p[0], q[1] - p[1])
                if L > 0 and clear(p, ((q[0] - p[0]) / L, (q[1] - p[1]) / L), L, L, wide):  # FALSE_AIR_OFF off the walls already
                    drawn(place, p, q, kind, wide)
                    continue
            if any(k[0] == "free arc" and k[3] == kind for k in _STRAY_LINES):
                continue  # drawn already, with the arc
            place = "free"
        L0 = r.uniform(least, most)
        for k in range(STRAY_TRIES):
            L = max(least, L0 * (1.0 - k / STRAY_TRIES))
            wl = r.choice(straight)
            ux, uy = (wl.p1[0] - wl.p0[0]) / wl.len, (wl.p1[1] - wl.p0[1]) / wl.len
            along = r.random() < STRAY_ALONG
            if place == "wall":
                side = r.choice([-1, 1])
                turn = 0.0 if along else math.radians(r.uniform(-60, 60))
                nx, ny = -uy * side, ux * side
                d = (nx * math.cos(turn) - ny * math.sin(turn), nx * math.sin(turn) + ny * math.cos(turn))
                p = at(wl.p0, wl.p1, r.uniform(0, wl.len), side * (wl.t / 2 + 1.5))
                p, skip = (float(p[0]), float(p[1])), 2.5 * wo
            else:
                a = math.atan2(uy, ux) if along else r.uniform(0, math.pi)
                d = (math.cos(a), math.sin(a))
                m = STRAY_OUT * u if place == "out" else 0.0
                p, skip = (r.uniform(min(xs_) - m, max(xs_) + m), r.uniform(min(ys_) - m, max(ys_) + m)), -1.0
            q = (p[0] + d[0] * L, p[1] + d[1] * L)
            if clear(p, d, L, skip, wide, place == "out") and runs_on(q, d) and (place == "wall" or runs_on(p, (-d[0], -d[1]))):
                drawn(place, p, q, kind, wide)
                break
    stray_shapes(img, walls, body, house, held, (min(xs_), min(ys_), max(xs_), max(ys_)), ink)


def distract(img, rooms, poly, gap_mask, rnd, win_gaps=None):
    """NOT annotated look-alikes, so that not every long line is a wall: outside the plan a solid patio outline, a
    title with a solid underline, a scale bar. Drawn on their own layer and erased in and around the wall gaps. No
    dashed line is drawn here: a dashed line is only the labelled opening (the dashed background withdrawn 2026-12-15)."""
    lay = np.full_like(img, 255)
    ink = rnd.randint(0, 110)

    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)

    def outside(pts):
        return all(4 < x < SIZE - 4 and 4 < y < SIZE - 4 and not inside(poly, (x, y), -3 * PX) for x, y in pts)

    if P_PATIO and rnd.random() < P_PATIO:
        # v34 (docs/adr/0006, 2-Bed plan): a patio / porch / terrace outline -- three sides of a rectangle outside the
        # plan in one thin SOLID line, often faint, NOT annotated; next to one of its sides sometimes a second, shorter
        # line a few px away, joined to nothing (the leaf of an outer door lying along it). Two thin parallel lines
        # are how a hollow wall is drawn, but a hollow wall is a closed rectangle: its lines are as long as each other
        # and joined at the ends. v33s3 e040 called such a pair wall-hollow (0.67)
        for tries in range(8):  # a tight plan has room on few sides
            side = rnd.randint(0, 3)
            dep = rnd.uniform(0.04, 0.16) * SIZE
            tone = rnd.randint(150, 238) if rnd.random() < 0.6 else ink
            if side < 2:
                f0, f1 = sorted((rnd.uniform(bx0, bx1), rnd.uniform(bx0, bx1)))
                y, yb = (by0 - dep, by0) if side == 0 else (by1 + dep, by1)
                pts = [(f0, yb), (f0, y), (f1, y), (f1, yb)]
            else:
                f0, f1 = sorted((rnd.uniform(by0, by1), rnd.uniform(by0, by1)))
                x, xb = (bx0 - dep, bx0) if side == 2 else (bx1 + dep, bx1)
                pts = [(xb, f0), (x, f0), (x, f1), (xb, f1)]
            if not (math.dist(pts[0], pts[3]) > 30 * PX and outside(pts[1:3])):
                continue
            if True:
                for p_, q_ in zip(pts[:-1], pts[1:]):
                    cv2.line(lay, ipoly([p_])[0], ipoly([q_])[0], tone, lw_(1), cv2.LINE_AA)
                _look("wall")
                if rnd.random() < 0.5:  # the loose parallel line, inside the outline, along one of its three sides
                    k = rnd.randint(0, 2)
                    (ax, ay), (bx, by) = pts[k], pts[k + 1]
                    ln = math.dist((ax, ay), (bx, by))
                    ux, uy = (bx - ax) / ln, (by - ay) / ln
                    cx, cy = (pts[0][0] + pts[3][0] + pts[1][0] + pts[2][0]) / 4, (pts[0][1] + pts[3][1] + pts[1][1] +
                                                                                  pts[2][1]) / 4
                    nx, ny = -uy, ux
                    if (cx - ax) * nx + (cy - ay) * ny < 0:
                        nx, ny = -nx, -ny
                    gap = rnd.uniform(4, 11) * PX
                    t0 = rnd.uniform(0.0, 0.5) * ln
                    t1 = t0 + rnd.uniform(0.25, 0.6) * ln
                    if t1 < ln - 3 * PX and gap < 0.5 * dep:
                        a_ = (ax + ux * t0 + nx * gap, ay + uy * t0 + ny * gap)
                        b_ = (ax + ux * t1 + nx * gap, ay + uy * t1 + ny * gap)
                        cv2.line(lay, ipoly([a_])[0], ipoly([b_])[0], tone if rnd.random() < 0.5 else ink, lw_(1),
                                 cv2.LINE_AA)
            break
    if rnd.random() < 0.35:  # title with a solid underline (single or double), above or below the plan
        font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_COMPLEX])
        sc = rnd.uniform(0.45, 0.8) * PX
        txt = rnd.choice(TITLES)
        (tw, th), _ = text_size(txt, font, sc, 1)
        x = rnd.uniform(4, max(5, SIZE - tw - 8))
        below = rnd.random() < 0.6
        y = by1 + th + rnd.uniform(8, 30) * PX if below else by0 - rnd.uniform(10, 30) * PX
        u = y + rnd.uniform(3, 6) * PX
        ext = rnd.uniform(0, 30) * PX
        if outside([(x, y - th), (x + tw, y - th), (x - ext, u + 4 * PX), (x + tw + ext, u + 4 * PX)]):
            put_text(lay, txt, (int(x), int(y)), font, sc, ink, 1 + (rnd.random() < 0.3), cv2.LINE_AA)
            for k in range(1 if rnd.random() < 0.7 else 2):
                yy = int(round(u + k * 3 * PX))
                cv2.line(lay, (int(x - ext), yy), (int(x + tw + ext), yy), ink, lw_(1 + (rnd.random() < 0.3)), cv2.LINE_AA)
                _look("wall")
    if rnd.random() < 0.15:  # scale bar: a long thin line with ticks and numbers
        L = rnd.uniform(0.15, 0.35) * SIZE
        x, y = rnd.uniform(8, SIZE - L - 8), (by1 + rnd.uniform(15, 50) * PX) if rnd.random() < 0.5 else \
            (by0 - rnd.uniform(15, 50) * PX)
        if outside([(x, y - 8 * PX), (x + L, y + 8 * PX)]):
            cv2.line(lay, (int(x), int(y)), (int(x + L), int(y)), ink, lw_(1), cv2.LINE_AA)
            _look("wall")
            n = rnd.randint(2, 5)
            for k in range(n + 1):
                xx = int(x + L * k / n)
                cv2.line(lay, (xx, int(y - 4 * PX)), (xx, int(y)), ink, lw_(1), cv2.LINE_AA)
                put_text(lay, str(k * rnd.choice([1, 2, 5])), (xx - 3, int(y + 12 * PX)), cv2.FONT_HERSHEY_PLAIN,
                            0.7 * PX, ink, 1, cv2.LINE_AA)
    gm = gap_mask
    if win_gaps is not None:  # R53: the lines run up to a window's gap, not into it
        gm = gap_mask.copy()
        gm[win_gaps > 0] = 0
    keep_out = cv2.dilate(gm, np.ones((3, 3), np.uint8), iterations=max(2, round(3 * PX))) > 0
    if win_gaps is not None:
        keep_out |= cv2.dilate(win_gaps, np.ones((3, 3), np.uint8)) > 0
    lay[keep_out] = 255
    if _PASS is not None and (lay[_PASS] < 250).any():  # R54: a line in front of a passage -- none of them this plan
        lay[...] = 255
    np.minimum(img, lay, out=img)


def _arc_symbol(P, kind, ink, rnd):
    """docs/adr/0006 R23: arcs that are no door, on the canvas P (back at the top), one-pixel lines"""
    h, w = P.shape

    def A(c, r, a0, a1):
        cv2.ellipse(P, (int(c[0]), int(c[1])), (max(1, int(r)), max(1, int(r))), 0, a0, a1, ink, lw_(1), cv2.LINE_AA)

    def Ln(p, q):
        cv2.line(P, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), ink, lw_(1), cv2.LINE_AA)

    def ray(c, r, a):
        return c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))

    if kind == "stair-arc":
        m = rnd.randint(0, 2)
        if m == 2:  # a straight flight ending in a half-round landing
            R = (w - 1) / 2
            top = max(2, h - 1 - R)
            c = (w / 2, top)
            Ln((0, 0), (0, top))
            Ln((w - 1, 0), (w - 1, top))
            A(c, R, 0, 180)
            n = rnd.randint(5, 12)
            for k in range(n + 1):
                Ln((0, top * k / n), (w - 1, top * k / n))
            return
        if m == 0:  # a half ring, its centre on the wall at the back
            c, R, a0, a1 = (w / 2, 0), min(w / 2, h) - 1, 0, 180
        else:  # a quarter ring, its centre in the corner
            c, R, a0, a1 = (0, 0), min(w, h) - 1, 0, 90
        r = R * rnd.uniform(0.2, 0.45)
        A(c, R, a0, a1)
        A(c, r, a0, a1)
        n = rnd.randint(8, 16)
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            Ln(ray(c, r, a), ray(c, R, a))
    elif kind == "arc-free":
        c, R = (w / 2, h / 2), min(w, h) / 2 - 2
        span = rnd.uniform(90, 200)
        a0 = rnd.uniform(0, 360)
        A(c, R, a0, a0 + span)
        if rnd.random() < 0.5:  # a railing: two close lines
            A(c, R - rnd.randint(3, 5), a0, a0 + span)
        if rnd.random() < 0.4:  # running on into a straight line, along the tangent at its end
            a = a0 + span
            p = ray(c, R, a)
            t = math.radians(a + 90)
            L = rnd.uniform(0.3, 0.8) * R
            Ln(p, (p[0] + L * math.cos(t), p[1] + L * math.sin(t)))
        under = [kind for place, kind in _STRAY[1] if place == "arc"] if _STRAY else []
        if under:  # a stray line from end to end of the arc (docs/adr/0108, 0111)
            stray, wide = _STRAY[0].choice(under), STRAY_TWO_MIN / max(_TSCALE, 1e-6)
            p, q = ray(c, R, a0), ray(c, R, a0 + span)
            stray_line(P, p, q, ink, _STRAY[0], stray, wide if stray.endswith("2") else 0.0)
            np.maximum(P, ink, out=P)  # R11: two smoothed lines one over the other came out a grey level darker
            _STRAY_LINES.append(("free arc", p, q, stray))  # on the arc's own canvas
    else:  # arc-swing: a quarter arc and the leaf from its centre, the look of a door with no gap anywhere
        R = min(w, h) - 2
        c = (1, 1)
        A(c, R, 0, 90)
        if rnd.random() < 0.5:
            Ln(c, (1, 1 + R))
        else:  # a leaf of some thickness
            t = rnd.randint(2, 3)
            cv2.rectangle(P, (1, 1), (1 + t, 1 + R), ink, lw_(1), cv2.LINE_AA)
