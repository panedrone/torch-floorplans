"""
=== panedrone: part of the synthetic plan generator (tools/synth_plans.py) -- floors: tiles, parquet, floor tones.

Not a module of its own: tools/synth_plans.py runs every part of tools/synth/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

# v29: share of plans whose rooms have their own floor tones (floor_fills(): the tone changes in the door gaps)
P_FLOOR = 0.3  # 2026-12-10: by the real set, 15% of all plans (was 1.0, R35; 0.4 before)


# v38 (docs/adr/0006): share of plans with tiled floors -- a grey grid on a white / light floor right up to the walls
# (wet rooms, kitchens, dining), as on example5 of the viewer pool, where the tiles cost 4-7 walls; 0 == none
P_TILES = 0.3  # R92 (2026-12-11): the tiled wet rooms back (switched off 2026-12-10, 0.3 before)
TILE_ROOMS = (1, 3)  # R92: the smallest rooms with a swing door tiled, this many
TILE_DOOR_IN = 0.9  # R92: a swing door in a wall of a tiled room opens into it in this share


# docs/adr/0006 R36: share of the clean white plans -- no floor tones, tiles, parquet or sheet in the air
P_CLEAN = 0.5




def tiled_rooms(walls, rooms, rnd):
    """R92: the wet rooms -- the TILE_ROOMS smallest rooms with a swing door in a wall (the smallest of all where none
    has one)"""
    def has_door(r):
        x0, y0, x1, y1 = r
        for wl in walls:
            for c in wl.cuts:
                if len(c) >= 5 and c[2] == "door":
                    for sd in (-1, 1):
                        x, y = at(wl.p0, wl.p1, (c[0] + c[1]) / 2, sd * (wl.t / 2 + (c[1] - c[0]) / 2))
                        if x0 <= x <= x1 and y0 <= y <= y1:
                            return True
        return False
    by_area = sorted(rooms, key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
    return ([r for r in by_area if has_door(r)] or by_area)[:rnd.randint(*TILE_ROOMS)]


def doors_into(walls, tiled, rnd):
    """R92: a swing door in a wall of a tiled room opens into it (TILE_DOOR_IN), its leaf and arc over the tiles;
    run before anything of the doors is drawn or labelled"""
    def in_tiled(wl, u, q):
        x, y = at(wl.p0, wl.p1, u, q)
        return any(x0 <= x <= x1 and y0 <= y <= y1 for (x0, y0, x1, y1) in tiled)
    for wl in walls:
        cuts = []
        for c in wl.cuts:
            if len(c) >= 5 and c[2] == "door":
                a, b, kind, side, hinge = c[:5]
                q = wl.t / 2 + (b - a) / 2
                if in_tiled(wl, (a + b) / 2, -side * q) and not in_tiled(wl, (a + b) / 2, side * q) \
                        and rnd.random() < TILE_DOOR_IN:
                    c = (a, b, kind, -side, hinge) + tuple(c[5:])
            cuts.append(c)
        wl.cuts = cuts


def tile_floors(img, rooms, poly, rnd):
    """v38 (docs/adr/0006): tiled floors, NOT annotated -- in 30..70% of the rooms (at least one) a grid of 1-px grey
    lines, 6..16 px apart (x PX), on a white or light floor, from wall to wall: the walls are drawn later, on top, so
    the grid ends right at them. The grid tone 150..220 reaches the grey of the "grey" walls (110..190) -- the
    confusion example5 shows. One grid per plan, square (the diagonal one withdrawn 2026-12-10 with the hatching)."""
    plan = np.zeros_like(img)
    cv2.fillPoly(plan, [ipoly(poly)], 1)
    st = rnd.uniform(6, 16) * PX
    ink = rnd.randint(150, 220)
    for (x0, y0, x1, y1) in rooms:  # R92: the rooms tiled_rooms() picked
        m = np.zeros_like(img)
        cv2.rectangle(m, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), 1, -1)
        m &= plan
        floor = rnd.randint(238, 255)
        img[m > 0] = np.maximum(img[m > 0], floor) if rnd.random() < 0.5 else floor
        grid = np.zeros_like(img)
        for x in np.arange(x0 + rnd.uniform(0, st), x1, st):
            cv2.line(grid, (int(x), int(y0)), (int(x), int(y1)), 1, lw_(1))
        for y in np.arange(y0 + rnd.uniform(0, st), y1, st):
            cv2.line(grid, (int(x0), int(y)), (int(x1), int(y)), 1, lw_(1))
        img[(grid > 0) & (m > 0)] = ink


def floor_fills(img, walls, rooms, poly, rnd):
    """v29 (docs/adr/0001, plan9_): room floors in their own light tones, NOT annotated. The rooms run along the wall
    axes, so the tone changes right in the door gaps, on the wall axis -- one edge along the gap, exactly the "one line"
    window look; v28 (no real plans) found windows at every such threshold. Some door gaps get a drawn threshold line
    along the axis (it belongs to the door: its label covers the gap)."""
    plan = np.zeros_like(img)
    cv2.fillPoly(plan, [ipoly(poly)], 1)
    # v40 (docs/adr/0006 R14): a floor is lighter than every wall tone of its plan by 40 levels
    lo = min(248, max(_WLOOK["tones"] + [0]) + 40)
    if rnd.random() < 0.4:  # the whole plan on a tone, the rooms on others
        img[plan > 0] = rnd.randint(max(228, lo), 250)
    for (x0, y0, x1, y1) in rooms:
        if rnd.random() < 0.25:
            continue
        m = np.zeros_like(img)
        cv2.rectangle(m, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), 1, -1)
        m &= plan
        tone = rnd.randint(max(185, lo), 248)
        img[m > 0] = tone
    if rnd.random() < 0.3:  # threshold lines along the axis of door gaps
        ink = rnd.randint(90, 200)
        for wl in walls:
            for a, b, kind, side, hinge in wl.cuts:
                gap = kind in ("door", "door2") or GAP_BALANCE and kind == "empty" and not wl.outer
                if gap and rnd.random() < 0.6:
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, a)])[0], ipoly([at(wl.p0, wl.p1, b)])[0], ink, lw_(1), cv2.LINE_AA)
                    _look("window")
