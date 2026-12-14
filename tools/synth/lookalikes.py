"""
=== panedrone: part of the synthetic plan generator (tools/synth_plans.py) -- what looks like a labelled object and is none: unlabelled doors and gap objects, glued look-alikes, phantoms, negative pieces, distractors.

Not a module of its own: tools/synth_plans.py runs every part of tools/synth/ in its own namespace, in the order of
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


P_DOOR_GLUED = 0.0  # switched off 2026-12-10: real classes drawn where they never stand (was 1.0); docs/adr/0006 R51: plans with door look-alikes glued to a wall face ...


GLUED_DOORS_N = (2, 4)  # ... this many tried a plan ...


GLUED_DOOR_F = 0.5  # ... of the swing doors' rest this share folding (a zigzag on the face), the rest sliding; unlabelled
GLUED_DOOR_SWING = 0.5  # R51 (2026-12-09): this share of them a swing door, its leaf and sweep on the face ...
GLUED_SWING_DOUBLE = 0.35  # ... this share of those a double door, two leaves and two sweeps


# docs/adr/0006 R24: there is no door without an opening -- the share of the plans that get 2-6 tries of an unlabelled
# door drawn as their real doors, in the air, on a blank wall or in a corner (equally)
P_NOGAP_DOOR = 0.0  # R24, R65 # switched off 2026-12-10: real classes drawn where they never stand (was 1.0, R35); with it the gap objects of R65


# v30 (docs/adr/0007): look-alikes -- unlabelled drawings that resemble a class -- counted per plan (_LOOK, filled by
# every place that draws one; counting draws no random numbers) and, with LOOK_BALANCE, topped up to the number of
# labelled objects of that class (balance_lookalikes())
LOOK_BALANCE = False  # switched off 2026-12-10: real classes drawn where they never stand (the phantoms of 0007)


# v34: share of plans with a solid thin patio / porch outline outside the plan (distract()); 0 == none
P_PATIO = 1.0  # docs/adr/0006 R35: every plan (was 0.3)
# the dashed background (distract()'s beams, cabinets, dashed X and porch outline; the dash-dot axis lines of
# text.py): switched off 2026-12-10, a dashed line is drawn only as a labelled opening
P_DASH_BG = 0.0


_LOOK = {}


_OFFGAP = []  # R65: (class, gap rectangle) of the objects drawn unlabelled off the openings, for tools/audit_synth.py


_GLUED = []  # R50, R51: (class, outline) of the look-alikes glued to walls in the current plan, for tools/eval_glued.py


def _look(cls, n=1):
    _LOOK[cls] = _LOOK.get(cls, 0) + n


# v30: negative pieces (tools/neg_review.py cut) pasted in P_NEG of the plans; a folder that is not there is skipped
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
    """[grey image] of the negative pieces (tools/neg_review.py cut): real drawing fragments a checkpoint mistook for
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
    return cv2.dilate(wm, np.ones((k, k), np.uint8)) > 0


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
        sc = rnd.uniform(0.7, 1.5)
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
    ts = [w.t for w in walls if not w.pillar and (cls != "door-s" or slide_fits(w.t))]  # a snake only where it fits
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
            draw_window(lay, wl, 0, L, ink, rnd, look, window_band(t, look))
        elif cls == "door-s":
            draw_sliding(lay, wl, 0, L, 0, ink, rnd)
        elif cls == "opening":
            draw_opening(lay, wl, 0, L, ink, rnd)
        else:
            draw_door(lay, wl, 0, L, cls, side, hinge, ink, 1)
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


def _nogap_door_kind(rnd):
    """a door as label_doors-time doors are drawn (the same kinds and shares as the real ones): -> kind, hinge field"""
    double = rnd.random() < 0.35
    hinge = (2 if rnd.random() < 0.25 else 0) if double else rnd.choice([0, 1])
    if hinge != 2 and rnd.random() < (0.5 if double else 0.35):
        mode = 1 if rnd.random() < 0.3 else 0
        if double and mode == 0 and rnd.random() < P_DOOR2_SWEEP:
            mode = rnd.choice([2, 3])
        hinge += 100 * rnd.randint(20, 70) + 10000 * mode
    return ("door2" if double else "door"), hinge


def doors_without_opening(img, walls, rooms, poly, ink, lw, rnd, win_ink, win_look):
    """docs/adr/0006 R24: unlabelled doors drawn exactly as the plan's real doors (the walls' ink, the same weight),
    where no wall has a gap: in the air, in a corner or outside the outline, equally (no longer on a blank wall); as many
    as the plan's labelled swing doors, at least two. Never over a labelled object, a drawn thing or text; outside the
    outline only in the third place."""
    wall_px = np.zeros(img.shape, np.uint8)
    for wl in walls:
        cv2.fillPoly(wall_px, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
    lab = np.zeros(img.shape, np.uint8)
    for kind, pp, _ in annotate(walls):
        if kind != "wall":
            cv2.fillPoly(lab, [ipoly(pp)], 1)
    n_swing = sum(kind in ("door", "door2") for kind, _, _ in annotate(walls))
    lab = cv2.dilate(lab, np.ones((3, 3), np.uint8), iterations=max(2, round(3 * PX))) > 0
    near_wall = _wall_zone(walls)
    straight = [w for w in walls if not w.pillar and w.len > 40 * PX]
    goal, done = max(2, n_swing), 0
    for _ in range(20 * goal):  # up to 20 tries a door
        if done >= goal:
            break
        kind, hinge = _nogap_door_kind(rnd)
        place = rnd.choice(("air", "corner", "outside"))  # R24: no longer on a blank wall (it taught walls through doors)
        L = rnd.uniform(*PHANTOM_LEN[kind]) * SIZE
        side = rnd.choice([-1, 1])
        if place == "air":
            if not rooms:
                continue
            x0, y0, x1, y1 = rnd.choice(rooms)
            t = rnd.choice([w.t for w in straight] or [6 * PX])
            mg = 20 * PX + t
            if rnd.random() < 0.5:
                if x1 - x0 < L + 2 * mg or y1 - y0 < 2 * mg + L:
                    continue
                x, y = rnd.uniform(x0 + mg, x1 - mg - L), rnd.uniform(y0 + mg + L, y1 - mg - L)
                wl, a = Wall((x, y), (x + L, y), t), 0.0
            else:
                if y1 - y0 < L + 2 * mg or x1 - x0 < 2 * mg + L:
                    continue
                x, y = rnd.uniform(x0 + mg + L, x1 - mg - L), rnd.uniform(y0 + mg, y1 - mg - L)
                wl, a = Wall((x, y), (x, y + L), t), 0.0
        elif place == "outside":  # on the free paper around the plan
            if CW < 3 * L or CH < 3 * L:
                continue
            t = rnd.choice([w.t for w in straight] or [6 * PX])
            x, y = rnd.uniform(L, CW - 2 * L), rnd.uniform(L, CH - 2 * L)
            wl, a = (Wall((x, y), (x + L, y), t) if rnd.random() < 0.5 else Wall((x, y), (x, y + L), t)), 0.0
        else:
            if not straight:
                continue
            wl = rnd.choice(straight)
            if wl.len < L + 4 * wl.t:
                continue
            # the hinge at an end of the wall, in its corner with the next wall
            e = max(w.t for w in straight) / 2 + rnd.uniform(1, 4)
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
        foot = np.zeros(img.shape, np.uint8)
        cv2.fillPoly(foot, [ipoly(door_geom(wl, a, a + L, kind, side, hinge)[0])], 1)
        own = np.zeros(img.shape, np.uint8)
        if place == "corner":
            cv2.fillPoly(own, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
        out = (foot > 0) & (own == 0)  # the sweep, off its own wall
        if not out.any():
            continue
        if place != "corner" and (out & near_wall).any():
            continue
        others = cv2.dilate(wall_px * (own == 0), np.ones((3, 3), np.uint8)) > 0
        if place == "corner" and (out & others).any():
            continue  # the sweep would cross another wall (or the wall goes on through a junction)
        if (out & lab).any() or (img[out] < np.median(img[out]) - 40).mean() > 0.01:  # a floor tone is no thing
            continue
        ys, xs = np.nonzero(out)
        corners = ((xs.min(), ys.min()), (xs.max(), ys.min()), (xs.min(), ys.max()), (xs.max(), ys.max()))
        if place == "outside":
            if xs.min() < 2 or ys.min() < 2 or xs.max() >= CW - 2 or ys.max() >= CH - 2:
                continue  # the sheet is cut to the frame (R27)
            if poly is not None and any(inside(poly, c, -2 * PX) for c in corners):
                continue
        elif poly is not None and not all(inside(poly, c, 2 * PX) for c in corners):
            continue
        draw_door(img, wl, a, a + L, kind, side, hinge, ink, lw)
        _look("door2" if kind == "door2" else "door")
        _OFFGAP.append((kind, np.array(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=a + L), np.float32)))
        done += 1
    gap_objects_without_opening(img, walls, poly, ink, lw, rnd, win_ink, win_look, lab, near_wall, straight)


def gap_objects_without_opening(img, walls, poly, ink, lw, rnd, win_ink, win_look, lab, near_wall, straight):
    """docs/adr/0006 R65 (and R24 for the snakes): every gap class but the swing doors drawn unlabelled, exactly as
    the plan's labelled ones (draw_sliding(), draw_window(), draw_opening(), a bi-fold draw_door()), on an invisible
    wall of the plan's thickness, in the air or outside the outline equally, clear of every wall; per class as many as
    the plan's labelled objects of it, at least one, the lengths of the plan's own cuts"""
    def is_fold(c):
        return c[2] == "door2" and door_code(c[4])[0] == 2
    cuts = [c for w in walls for c in w.cuts]
    lens = {"door-s": [c[1] - c[0] for c in cuts if c[2] == "door-s"],
            "window": [c[1] - c[0] for c in cuts if c[2] == "window"],
            "opening": [c[1] - c[0] for c in cuts if c[2] == "opening"],
            "door-f": [c[1] - c[0] for c in cuts if is_fold(c)]}
    span = {"door-s": "door-s", "window": "window", "opening": "window", "door-f": "door2"}
    for cls in ("door-s", "window", "opening", "door-f"):
        goal, done = max(1, len(lens[cls])), 0
        for _ in range(20 * goal):  # up to 20 tries an object
            if done >= goal:
                break
            L = rnd.choice(lens[cls]) if lens[cls] else rnd.uniform(*PHANTOM_LEN[span[cls]]) * SIZE
            ts = [w.t for w in straight] or [6 * PX]
            if cls == "door-s":  # a snake only in a wall it fits inside, as the labelled ones
                ts = [x for x in ts if slide_fits(x)]
                if not ts:
                    break
            t = rnd.choice(ts)
            place = rnd.choice(("air", "outside"))
            m_ = 0.25 * L + 2 * t
            if CW < L + 2 * m_ or CH < L + 2 * m_:
                continue
            x, y = rnd.uniform(m_, CW - m_ - L), rnd.uniform(m_, CH - m_ - L)
            wl = Wall((x, y), (x + L, y), t) if rnd.random() < 0.5 else Wall((x, y), (x, y + L), t)
            side = rnd.choice([-1, 1])
            foot = np.zeros(img.shape, np.uint8)
            if cls == "door-f":
                cv2.fillPoly(foot, [ipoly(door_geom(wl, 0, L, "door2", side, 2)[0])], 1)
            cv2.fillPoly(foot, [ipoly(seg_rect(wl.p0, wl.p1, t + 4))], 1)
            out = foot > 0
            if (out & near_wall).any() or (out & lab).any() or (img[out] < np.median(img[out]) - 40).mean() > 0.01:
                continue
            ys, xs = np.nonzero(out)
            corners = ((xs.min(), ys.min()), (xs.max(), ys.min()), (xs.min(), ys.max()), (xs.max(), ys.max()))
            if poly is not None:
                if place == "air" and not all(inside(poly, c, 2 * PX) for c in corners):
                    continue
                if place == "outside" and any(inside(poly, c, -2 * PX) for c in corners):
                    continue
            if cls == "door-s":
                draw_sliding(img, wl, 0, L, 0, ink, rnd, win_ink)
            elif cls == "window":
                draw_window(img, wl, 0, L, win_ink, rnd, dict(win_look, sill=False, wide=0.0),
                            window_band(t, dict(win_look, wide=0.0)))
            elif cls == "opening":
                draw_opening(img, wl, 0, L, ink, rnd)
            else:
                draw_door(img, wl, 0, L, "door2", side, 2, ink, lw)
            _look("door2" if cls == "door-f" else cls)
            _OFFGAP.append(("door2" if cls == "door-f" else cls,  # ADR 0001: a folding door is labelled door2
                            np.array(seg_rect(wl.p0, wl.p1, t, a=0, b=L), np.float32)))
            lab |= out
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
    forbid = (gap_mask > 0).astype(np.uint8) | passage_clearance(walls)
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
    m = np.zeros_like(forbid)
    q0, q1 = sorted((sgn * (h + start), sgn * (h + d + 1)))
    cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a - 1, b=a + L + 1, n0=q0, n1=q1))], 1, cv2.LINE_8)
    v = img[m > 0]
    if (m & forbid).any() or v.size == 0 or int(v.max()) - int(v.min()) > 25:
        return None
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
    """R51: GLUED_DOORS_N door look-alikes glued along a wall face, unlabelled -- GLUED_DOOR_F of them the zigzag of a
    bi-fold door standing on the face of the whole wall, the rest the staggered leaves of a sliding door in a strip a
    wall thick laid against the face. As long as a door of that kind; only on free paper, as R50. -> how many drawn"""
    cand = [w for w in walls if not w.pillar and w.len >= 6 * w.t]
    if not cand:
        return 0
    forbid = _glued_forbid(walls, gap_mask)
    lens = {"door-s": [c[1] - c[0] for w in walls for c in w.cuts if c[2] == "door-s"],
            "door-f": [c[1] - c[0] for w in walls for c in w.cuts if c[2] == "door2" and door_code(c[4])[0] == 2],
            "door": [c[1] - c[0] for w in walls for c in w.cuts if c[2] == "door"],
            "door2": [c[1] - c[0] for w in walls for c in w.cuts if c[2] == "door2" and door_code(c[4])[0] != 2]}
    need, drawn = rnd.randint(*GLUED_DOORS_N), 0
    for _ in range(need * 10):
        if drawn >= need:
            break
        cls = "door" if rnd.random() < GLUED_DOOR_SWING else "door-f" if rnd.random() < GLUED_DOOR_F else "door-s"
        if cls == "door" and rnd.random() < GLUED_SWING_DOUBLE:
            cls = "door2"  # two leaves, two sweeps
        wl = rnd.choice(cand)
        t, h = wl.t, wl.t / 2
        L = rnd.choice(lens[cls]) if lens[cls] else rnd.uniform(*PHANTOM_LEN["door2" if cls == "door-f" else cls]) * SIZE
        if L > wl.len - 2 * t:
            continue
        sgn = rnd.choice([-1, 1])
        d = 0.18 * L if cls == "door-f" else L if cls == "door" else L / 2 if cls == "door2" else max(2 * SLIDE_LEAF_MIN + _GAP_HAIR + 2, t)
        runs = [(s0, s1) for s0, s1 in _free_runs(forbid, wl, sgn, d + 3) if s1 - s0 >= L + 2]
        if not runs:
            continue
        s0, s1 = rnd.choice(runs)
        a = rnd.uniform(s0 + 1, s1 - 1 - L)
        m = _glued_place(img, forbid, wl, a, L, sgn, d + 3)
        if m is None:
            continue
        if cls == "door":  # R51 (2026-12-09): a swing door's leaf and sweep on the face, the wall whole behind it
            draw_door(img, wl, a, a + L, "door", sgn, rnd.randint(0, 1), ink, lw)
            _look("door")
        elif cls == "door2":  # R51: a double swing door, both leaves and sweeps on the face of the whole wall
            draw_door(img, wl, a, a + L, "door2", sgn, 0, ink, lw)
            _look("door2")
        elif cls == "door-f":  # the bi-fold zigzag on the face, the wall whole behind it
            draw_door(img, wl, a, a + L, "door2", sgn, 2, ink, lw)
            _look("door2")
        else:  # sliding leaves in a strip d thick laid against the face
            q = sgn * (h + 1 + d / 2)  # 1 px off the face: the grey leaves antialiased stay off the wall
            vw = Wall(at(wl.p0, wl.p1, a, q), at(wl.p0, wl.p1, a + L, q), d)
            draw_sliding(img, vw, 0, L, 0, ink, rnd)
            _look("door-s")
        n0, n1 = sorted((sgn * h, sgn * (h + d)))
        _GLUED.append((cls, np.array(seg_rect(wl.p0, wl.p1, t, a=a, b=a + L, n0=n0, n1=n1), np.float32)))
        forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
        drawn += 1
    return drawn


def distract(img, rooms, poly, gap_mask, rnd, win_gaps=None):
    """NOT annotated look-alikes, so that not every dashed line is an opening and not every long line a wall. In rooms: ceiling / beam / axis lines (dashed,
    sometimes double or dash-dot), overhead cabinets (dashed line along a wall), a dashed X; outside the plan: a dashed
    porch / deck outline, a title with a solid underline, a scale bar. Drawn on their own layer and erased in and
    around the wall gaps, so a dashed line never crosses a gap (a dashed line in a gap IS an opening)."""
    lay = np.full_like(img, 255)
    ink = rnd.randint(0, 110)

    def dsh():
        return rnd.uniform(3, 9) * PX, rnd.uniform(2, 5) * PX

    for (x0, y0, x1, y1) in rooms:
        w, h = x1 - x0, y1 - y0
        if w < 30 * PX or h < 30 * PX:
            continue
        m = rnd.uniform(1, 4) * PX
        if rnd.random() < P_DASH_BG and rnd.random() < 0.3:  # ceiling / beam / axis line across the room
            d, g = dsh()
            dot = rnd.random() < 0.3
            k = rnd.uniform(0.15, 0.85)
            off = [0.0] if rnd.random() < 0.6 else [0.0, rnd.uniform(3, 9) * PX]
            for o in off:
                if rnd.random() < 0.5:
                    y = y0 + k * h + o
                    _dashed(lay, (x0 + m, y), (x1 - m, y), ink, d, g, rnd, dot)
                else:
                    x = x0 + k * w + o
                    _dashed(lay, (x, y0 + m), (x, y1 - m), ink, d, g, rnd, dot)
            _look("opening", len(off))
        if rnd.random() < P_DASH_BG and rnd.random() < 0.2:  # overhead cabinets: a dashed line along one wall at cabinet depth, closed at the ends
            d, g = dsh()
            side = rnd.randint(0, 3)
            dep = rnd.uniform(0.08, 0.18) * (h if side < 2 else w)
            f0, f1 = sorted((rnd.uniform(0.0, 0.4), rnd.uniform(0.6, 1.0)))
            if side < 2:
                y = y0 + dep if side == 0 else y1 - dep
                yw = y0 + m if side == 0 else y1 - m
                xa, xb = x0 + f0 * w, x0 + f1 * w
                for p, q in (((xa, y), (xb, y)), ((xa, yw), (xa, y)), ((xb, yw), (xb, y))):
                    _dashed(lay, p, q, ink, d, g, rnd)
                _look("opening")
            else:
                x = x0 + dep if side == 2 else x1 - dep
                xw = x0 + m if side == 2 else x1 - m
                ya, yb = y0 + f0 * h, y0 + f1 * h
                for p, q in (((x, ya), (x, yb)), ((xw, ya), (x, ya)), ((xw, yb), (x, yb))):
                    _dashed(lay, p, q, ink, d, g, rnd)
            _look("opening")
        if rnd.random() < P_DASH_BG and rnd.random() < 0.06:  # dashed X (ceiling feature, void, skylight)
            d, g = dsh()
            ix, iy = rnd.uniform(0.05, 0.3) * w, rnd.uniform(0.05, 0.3) * h
            _dashed(lay, (x0 + ix, y0 + iy), (x1 - ix, y1 - iy), ink, d, g, rnd)
            _dashed(lay, (x1 - ix, y0 + iy), (x0 + ix, y1 - iy), ink, d, g, rnd)
            _look("opening", 2)
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)

    def outside(pts):
        return all(4 < x < SIZE - 4 and 4 < y < SIZE - 4 and not inside(poly, (x, y), -3 * PX) for x, y in pts)

    if rnd.random() < P_DASH_BG and rnd.random() < 0.25:  # dashed porch / deck / patio outline outside the plan
        d, g = dsh()
        side = rnd.randint(0, 3)
        dep = rnd.uniform(0.04, 0.1) * SIZE
        if side < 2:
            f0, f1 = sorted((rnd.uniform(bx0, bx1), rnd.uniform(bx0, bx1)))
            y = by0 - dep if side == 0 else by1 + dep
            yb = by0 if side == 0 else by1
            pts = [(f0, yb), (f0, y), (f1, y), (f1, yb)]
        else:
            f0, f1 = sorted((rnd.uniform(by0, by1), rnd.uniform(by0, by1)))
            x = bx0 - dep if side == 2 else bx1 + dep
            xb = bx0 if side == 2 else bx1
            pts = [(xb, f0), (x, f0), (x, f1), (xb, f1)]
        if math.dist(pts[0], pts[3]) > 25 * PX and outside(pts[1:3]):
            for p, q in zip(pts[:-1], pts[1:]):
                _dashed(lay, p, q, ink, d, g, rnd)
            _look("opening")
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
                    cv2.line(lay, ipoly([p_])[0], ipoly([q_])[0], tone, 1, cv2.LINE_AA)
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
                        cv2.line(lay, ipoly([a_])[0], ipoly([b_])[0], tone if rnd.random() < 0.5 else ink, 1,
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
                cv2.line(lay, (int(x - ext), yy), (int(x + tw + ext), yy), ink, 1 + (rnd.random() < 0.3), cv2.LINE_AA)
                _look("wall")
    if rnd.random() < 0.15:  # scale bar: a long thin line with ticks and numbers
        L = rnd.uniform(0.15, 0.35) * SIZE
        x, y = rnd.uniform(8, SIZE - L - 8), (by1 + rnd.uniform(15, 50) * PX) if rnd.random() < 0.5 else \
            (by0 - rnd.uniform(15, 50) * PX)
        if outside([(x, y - 8 * PX), (x + L, y + 8 * PX)]):
            cv2.line(lay, (int(x), int(y)), (int(x + L), int(y)), ink, 1, cv2.LINE_AA)
            _look("wall")
            n = rnd.randint(2, 5)
            for k in range(n + 1):
                xx = int(x + L * k / n)
                cv2.line(lay, (xx, int(y - 4 * PX)), (xx, int(y)), ink, 1, cv2.LINE_AA)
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
    np.minimum(img, lay, out=img)


def _arc_symbol(P, kind, ink, rnd):
    """docs/adr/0006 R23: arcs that are no door, on the canvas P (back at the top), one-pixel lines"""
    h, w = P.shape

    def A(c, r, a0, a1):
        cv2.ellipse(P, (int(c[0]), int(c[1])), (max(1, int(r)), max(1, int(r))), 0, a0, a1, ink, 1, cv2.LINE_AA)

    def Ln(p, q):
        cv2.line(P, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), ink, 1, cv2.LINE_AA)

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
            cv2.rectangle(P, (1, 1), (1 + t, 1 + R), ink, 1, cv2.LINE_AA)
