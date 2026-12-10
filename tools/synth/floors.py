"""
=== panedrone: part of the synthetic plan generator (tools/synth_plans.py) -- floors: tiles, parquet, floor tones.

Not a module of its own: tools/synth_plans.py runs every part of tools/synth/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

# v29: share of plans whose rooms have their own floor tones (floor_fills(): the tone changes in the door gaps)
P_FLOOR = 0.3  # 2026-12-10: by the real set, 15% of all plans (was 1.0, R35; 0.4 before)


P_ZONES = 0.4
# the share of toned rooms with a faint tile grid (floor_fills()): switched off 2026-12-10 (was 0.2)
FILL_TILES = 0.0


# v38 (docs/adr/0006): share of plans with tiled floors -- a grey grid on a white / light floor right up to the walls
# (wet rooms, kitchens, dining), as on example5 of the viewer pool, where the tiles cost 4-7 walls; 0 == none
P_TILES = 0.0  # switched off 2026-12-10: a floor plan, not a tiling drawing (was 0.3)
TILE_DIAG = 0.0  # the share of tiled rooms with a diagonal grid -- a hatch both ways, withdrawn 2026-12-10 (was 0.2)


# docs/adr/0006 R36: share of the clean white plans -- no floor tones, tiles, parquet or sheet in the air
P_CLEAN = 0.5


# docs/adr/0006 R33: share of the plans without tiles that get parquet floors (unlabelled), the cell size (x PX)
P_PARQUET = 0.0  # withdrawn 2026-12-10: a hatch in cells (was 0.25)


PARQUET_CELL = (10, 30)


def tile_floors(img, rooms, poly, rnd):
    """v38 (docs/adr/0006): tiled floors, NOT annotated -- in 30..70% of the rooms (at least one) a grid of 1-px grey
    lines, 6..16 px apart (x PX), on a white or light floor, from wall to wall: the walls are drawn later, on top, so
    the grid ends right at them. The grid tone 150..220 reaches the grey of the "grey" walls (110..190) -- the
    confusion example5 shows. One grid per plan; some rooms get a diagonal one."""
    plan = np.zeros_like(img)
    cv2.fillPoly(plan, [ipoly(poly)], 1)
    st = rnd.uniform(6, 16) * PX
    ink = rnd.randint(150, 220)
    share = rnd.uniform(0.3, 0.7)
    picked = [r for r in rooms if rnd.random() < share] or [rnd.choice(rooms)]
    for (x0, y0, x1, y1) in picked:
        m = np.zeros_like(img)
        cv2.rectangle(m, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), 1, -1)
        m &= plan
        floor = rnd.randint(238, 255)
        img[m > 0] = np.maximum(img[m > 0], floor) if rnd.random() < 0.5 else floor
        grid = np.zeros_like(img)
        if rnd.random() >= TILE_DIAG:  # square grids only since 2026-12-10
            for x in np.arange(x0 + rnd.uniform(0, st), x1, st):
                cv2.line(grid, (int(x), int(y0)), (int(x), int(y1)), 1, 1)
            for y in np.arange(y0 + rnd.uniform(0, st), y1, st):
                cv2.line(grid, (int(x0), int(y)), (int(x1), int(y)), 1, 1)
        else:  # diagonal tiles
            d = st * 1.41
            for c in np.arange(x0 - (y1 - y0), x1, d):
                cv2.line(grid, (int(c), int(y0)), (int(c + (y1 - y0)), int(y1)), 1, 1)
                cv2.line(grid, (int(c), int(y1)), (int(c + (y1 - y0)), int(y0)), 1, 1)
        img[(grid > 0) & (m > 0)] = ink


def parquet_floors(img, rooms, poly, rnd):
    """docs/adr/0006 R33: parquet floors, NOT annotated -- in some rooms square cells PARQUET_CELL px (x PX) with
    hatch lines inside, alternating in direction cell by cell (basketweave) or all the same way, the cell borders
    drawn or not, square to the room or turned by 45 degrees; thin lines from the walls' ink to light grey, drawn
    before the walls, so the pattern ends under them. One pattern per plan."""
    plan = np.zeros_like(img)
    cv2.fillPoly(plan, [ipoly(poly)], 1)
    c = max(12.0, rnd.uniform(*PARQUET_CELL) * PX)
    s = max(3.0, c / rnd.randint(3, 6))  # the hatch pitch: 3..6 lines a cell, never under 3 px (no moire)
    ink = rnd.randint(0, 200)
    alternate = rnd.random() < 0.6
    borders = not alternate or rnd.random() < 0.6  # one hatch without borders is no parquet, only a hatched floor
    ang = math.radians(45 if rnd.random() < 0.6 else 0)
    ca, sa = math.cos(ang), math.sin(ang)
    share = rnd.uniform(0.3, 1.0)
    picked = [r for r in rooms if rnd.random() < share] or [rnd.choice(rooms)]
    ox, oy = rnd.uniform(0, c), rnd.uniform(0, c)
    for (x0, y0, x1, y1) in picked:
        xa, ya = max(0, int(x0)), max(0, int(y0))
        xb, yb = min(img.shape[1], int(math.ceil(x1)) + 1), min(img.shape[0], int(math.ceil(y1)) + 1)
        if xb - xa < 2 or yb - ya < 2:
            continue
        yy, xx = np.mgrid[ya:yb, xa:xb].astype(np.float32)
        u = xx * ca + yy * sa + ox
        v = -xx * sa + yy * ca + oy
        i, j = np.floor(u / c), np.floor(v / c)
        du, dv = u - i * c, v - j * c  # inside the cell
        across = ((i + j) % 2 == 1) if alternate else np.zeros_like(u, bool)
        t = np.where(across, du, dv)  # the hatch runs along u in one cell, along v in the next
        line = (t % s) < 1.0
        if borders:
            line |= (du < 1.0) | (dv < 1.0)
        m = line & (plan[ya:yb, xa:xb] > 0)
        img[ya:yb, xa:xb][m] = ink


def floor_fills(img, walls, rooms, poly, rnd):
    """v29 (docs/adr/0001, plan9_): room floors in their own light tones, NOT annotated. The rooms run along the wall
    axes, so the tone changes right in the door gaps, on the wall axis -- one edge along the gap, exactly the "one line"
    window look; v28 (no real plans) found windows at every such threshold. Some rooms get a faint tile grid, some door
    gaps a drawn threshold line along the axis (both belong to the door: its label covers the gap)."""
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
        if rnd.random() < FILL_TILES:  # tiles: a faint grid a little darker than the floor
            st, ink = rnd.uniform(7, 16) * PX, max(0, tone - rnd.randint(12, 40))
            grid = np.zeros_like(img)
            for x in np.arange(x0, x1, st):
                cv2.line(grid, (int(x), int(y0)), (int(x), int(y1)), 1, 1)
            for y in np.arange(y0, y1, st):
                cv2.line(grid, (int(x0), int(y)), (int(x1), int(y)), 1, 1)
            img[(grid > 0) & (m > 0)] = ink
    if rnd.random() < 0.3:  # threshold lines along the axis of door gaps
        ink = rnd.randint(90, 200)
        for wl in walls:
            for a, b, kind, side, hinge in wl.cuts:
                gap = kind in ("door", "door2") or GAP_BALANCE and kind == "empty" and not wl.outer
                if gap and rnd.random() < 0.6:
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, a)])[0], ipoly([at(wl.p0, wl.p1, b)])[0], ink, 1, cv2.LINE_AA)
                    _look("window")
