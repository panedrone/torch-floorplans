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


P_DOOR_GLUED = 1.0  # R51 (back 2026-12-15, the author: a door that grows into a blank wall): plans with swing doors glued to a wall face ...


GLUED_DOORS_N = (1, 2)  # ... this many tried a plan ...


GLUED_SWING_DOUBLE = 0.33  # ... this share of them a double door (a third, the author, 2026-12-24; ~~0.35~~), two leaves and two sweeps; unlabelled


# R24: there is no door without an opening -- the share of the plans that get NOGAP_N tries of an unlabelled swing
# door in a corner (back 2026-12-15, the author: the most treacherous one; in the air and outside withdrawn)
P_NOGAP_DOOR = 1.0
NOGAP_N = (1, 2)


# v30 (docs/adr/0007): look-alikes -- unlabelled drawings that resemble a class -- counted per plan (_LOOK, filled by
# every place that draws one; counting draws no random numbers) and, with LOOK_BALANCE, topped up to the number of
# labelled objects of that class (balance_lookalikes())
LOOK_BALANCE = False  # switched off 2026-12-10: real classes drawn where they never stand (the phantoms of 0007)


# v34: share of plans with a solid thin patio / porch outline outside the plan (distract()); 0 == none
P_PATIO = 1.0  # docs/adr/0006 R35: every plan (was 0.3)


_LOOK = {}


_NOGAP = []  # R24: (class, gap rectangle) of the doors drawn in a corner with no gap, for tools/training/generator/doors/evaluate_doors.py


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
        hinge = 2 if cls == "door2" and rnd.random() < 0.25 else rnd.choice([0, 1]) if cls == "door" else 0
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
    for kind, _, _ in annotate(walls):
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


def doors_without_opening(img, walls, poly, ink, lw, rnd):
    """R24: NOGAP_N unlabelled swing doors drawn exactly as the plan's real doors (the walls' ink, the same weight) in
    a corner: the hinge at an end of a wall, in its corner with the next, no gap under it; the sweep off its own wall,
    crossing no other wall, over no labelled object, a drawn thing or text, inside the plan"""
    wall_px = np.zeros(img.shape, np.uint8)
    for wl in walls:
        cv2.fillPoly(wall_px, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
    lab = np.zeros(img.shape, np.uint8)
    for kind, pp, _ in annotate(walls):
        if kind != "wall":
            cv2.fillPoly(lab, [ipoly(pp)], 1)
    lab = cv2.dilate(lab, np.ones((3, 3), np.uint8), iterations=max(2, round(3 * PX))) > 0
    straight = [w for w in walls if not w.pillar and w.len > 40 * PX]
    if not straight:
        return
    goal, done = rnd.randint(*NOGAP_N), 0
    for _ in range(20 * goal):  # up to 20 tries a door
        if done >= goal:
            break
        kind, hinge = _nogap_door_kind(rnd)
        L = rnd.uniform(*PHANTOM_LEN[kind]) * SIZE
        side = rnd.choice([-1, 1])
        wl = rnd.choice(straight)
        if wl.len < L + 4 * wl.t:
            continue
        e = max(w.t for w in straight) / 2 + rnd.uniform(1, 4)  # the hinge at an end of the wall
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
        x0, y0 = max(int(fp[:, 0].min()) - 4, 0), max(int(fp[:, 1].min()) - 4, 0)
        x1, y1 = min(int(fp[:, 0].max()) + 4, img.shape[1] - 1), min(int(fp[:, 1].max()) + 4, img.shape[0] - 1)
        if x0 > x1 or y0 > y1:
            continue  # off the sheet: nothing of the sweep on it
        o = np.int32([x0, y0])
        foot = np.zeros((y1 - y0 + 1, x1 - x0 + 1), np.uint8)
        cv2.fillPoly(foot, [fp - o], 1)
        own = np.zeros_like(foot)
        cv2.fillPoly(own, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1)) - o], 1)
        out = (foot > 0) & (own == 0)  # the sweep, off its own wall
        if not out.any():
            continue
        win = (slice(y0, y1 + 1), slice(x0, x1 + 1))
        if (out & (cv2.dilate(wall_px[win] * (own == 0), np.ones((3, 3), np.uint8)) > 0)).any():
            continue  # the sweep would cross another wall (or the wall goes on through a junction)
        v = img[win][out]
        if ((foot > 0) & lab[win]).any() or in_passage((cv2.dilate(foot, np.ones((7, 7), np.uint8)), x0, y0)) or (v < np.median(v) - 40).mean() > 0.01:  # its gap too: no label
            continue
        ys, xs = np.nonzero(out)
        ys, xs = ys + y0, xs + x0
        corners = ((xs.min(), ys.min()), (xs.max(), ys.min()), (xs.min(), ys.max()), (xs.max(), ys.max()))
        if not all(inside(poly, c, 2 * PX) for c in corners):
            continue
        draw_door(img, wl, a, a + L, kind, side, hinge, ink, lw)
        _look(kind)
        _NOGAP.append((kind, np.array(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=a + L), np.float32)))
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


def _glued_forbid(walls, gap_mask):
    """R50, R51, R53: where a piece glued to a wall may not stand -- the walls, the gaps, the labels of the doors and
    the openings (their swings included), the clearances of the passages (R54), dilated"""
    forbid = (gap_mask > 0).astype(np.uint8) | passage_clearance(walls) | fire_clearance(walls)
    for wl in walls:
        cv2.fillPoly(forbid, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
    for kind, pp, _ in annotate(walls):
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


def glued_doors(img, walls, gap_mask, ink, lw, rnd):
    """R51: GLUED_DOORS_N swing doors glued along a wall face, unlabelled -- the leaf and its sweep on the face of the
    whole wall (a door grown into a blank wall), GLUED_SWING_DOUBLE of them double, two leaves and two sweeps. As long
    as the plan's swing doors; only on free paper, as R50. -> how many drawn"""
    cand = [w for w in walls if not w.pillar and w.len >= 6 * w.t]
    if not cand:
        return 0
    forbid = _glued_forbid(walls, gap_mask)
    gaps = np.zeros_like(forbid)  # the labels of the gaps, as written: a glued door's box keeps off them (R24)
    for kind, pp, _ in annotate(walls):
        if kind != "wall":
            cv2.fillPoly(gaps, [ipoly(pp)], 1, cv2.LINE_8)
    lens = {"door": [c[1] - c[0] for w in walls for c in w.cuts if c[2] == "door"],
            "door2": [c[1] - c[0] for w in walls for c in w.cuts if c[2] == "door2" and door_code(c[4])[0] != 2]}
    need, drawn = rnd.randint(*GLUED_DOORS_N), 0
    for _ in range(need * 10):
        if drawn >= need:
            break
        cls = "door2" if rnd.random() < GLUED_SWING_DOUBLE else "door"
        wl = rnd.choice(cand)
        t, h = wl.t, wl.t / 2
        L = rnd.choice(lens[cls]) if lens[cls] else rnd.uniform(*PHANTOM_LEN[cls]) * SIZE
        if L > wl.len - 2 * t:
            continue
        sgn = rnd.choice([-1, 1])
        d = L if cls == "door" else L / 2
        runs = [(s0, s1) for s0, s1 in _free_runs(forbid, wl, sgn, d + 3) if s1 - s0 >= L + 2]
        if not runs:
            continue
        s0, s1 = rnd.choice(runs)
        a = rnd.uniform(s0 + 1, s1 - 1 - L)
        m = _glued_place(img, forbid, wl, a, L, sgn, d + 3)
        n0, n1 = sorted((sgn * h, sgn * (h + d)))
        box = np.zeros_like(gaps)
        cv2.fillPoly(box, [ipoly(seg_rect(wl.p0, wl.p1, t, a=a, b=a + L, n0=n0, n1=n1))], 1, cv2.LINE_8)
        if m is None or (box & gaps).any():  # its box from the face on: _glued_place() looks from a few px off it
            continue
        if cls == "door":  # R51 (2026-12-09): a swing door's leaf and sweep on the face, the wall whole behind it
            draw_door(img, wl, a, a + L, "door", sgn, rnd.randint(0, 1), ink, lw)
            _look("door")
        else:  # R51: a double swing door, both leaves and sweeps on the face of the whole wall
            draw_door(img, wl, a, a + L, "door2", sgn, 0, ink, lw)
            _look("door2")
        _GLUED.append((cls, np.array(seg_rect(wl.p0, wl.p1, t, a=a, b=a + L, n0=n0, n1=n1), np.float32)))
        forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
        drawn += 1
    return drawn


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
    else:  # arc-swing: a quarter arc and the leaf from its centre, the look of a door with no gap anywhere
        R = min(w, h) - 2
        c = (1, 1)
        A(c, R, 0, 90)
        if rnd.random() < 0.5:
            Ln(c, (1, 1 + R))
        else:  # a leaf of some thickness
            t = rnd.randint(2, 3)
            cv2.rectangle(P, (1, 1), (1 + t, 1 + R), ink, lw_(1), cv2.LINE_AA)
