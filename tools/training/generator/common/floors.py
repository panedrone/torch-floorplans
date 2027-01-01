"""
=== panedrone: part of the synthetic plan generator (tools/training/generator/common/synth_plans.py) -- floors: tiles, parquet, floor tones.

Not a module of its own: tools/training/generator/common/synth_plans.py runs every part of tools/training/generator/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

# v29: share of plans whose rooms have their own floor tones (floor_fills(): the tone changes in the door gaps)
P_FLOOR = 0.5  # R98 (2026-12-14): floors of many tones (0.3 from 2026-12-10, by the real set)
FLOOR_PLAN = 0.6  # R98: share of those plans whose rest (the corridors) takes a tone of its own
FLOOR_TONE = (185, 248)  # R98: the rooms' tones, from its dark and its light half in turn


P_ZONES = 0.4
# ~~FLOOR_GAPS_PAPER = 0.5~~ (2026-12-22, the author: the floors filled as soon as the walls stand, the gaps cut out
# of them after -- every gap of every drawing the paper's colour, the fill stopping at the faces; no coin) -- but the
# sliders' and the openings' since 2026-12-25 (the author, FLOOR_GAPS: their room's floor runs on through them)


# tiles (the author, 2026-12-24, ADR 0063: the real windows of a toilet with its tiles run up to them were missed): of
# the plans that are not clean, this share draw the small rooms' floors as a grid of thin lines, square tiles, the grid
# run to the walls' faces and to the windows' inner lines (the gaps cut out after, render()); unlabelled
P_TILES = 0.0  # off (the author, 2026-12-24, after v197: "we brought it in too harshly"); ~~0.3, not the author's number~~
TILE_ROOMS = 0.6  # ... of the small rooms of such a plan, this share tiled (not the author's number)
TILE_ROOM_MAX = 0.02  # ... a room of this share of the sheet's area at most is small, the small rooms of the plan too
TILE_DOORS = (2.5, 4.5)  # ... a tile this many times narrower than the plan's single door (the real ones: about 3.5)
TILE_INK = (110, 190)  # ... its lines this grey, one tone a plan


# docs/adr/0006 R36: share of the clean white plans -- no floor tones, tiles, parquet or sheet in the air
P_CLEAN = 0.5




def tile_floors(img, rooms, poly, rnd):
    """P_TILES: the small rooms' floors as a grid of thin lines (square tiles of one size a plan, from the plan's door),
    each room's grid from a corner of its own; drawn over the floor tones, under everything else -> rooms tiled"""
    if not (P_TILES and rnd.random() < P_TILES):
        return 0
    door = (_DOOR_W if globals().get("_DOOR_W") is not None else sum(DOOR_LEN) / 2) * SIZE * _DK
    step = max(4.0, door / rnd.uniform(*TILE_DOORS))
    ink = rnd.randint(*TILE_INK)
    small = {tuple(round(v, 3) for v in c[0]) for c in _CELLS}
    plan = np.zeros_like(img)
    cv2.fillPoly(plan, [ipoly(poly)], 1)
    n = 0
    for r in rooms:
        x0, y0, x1, y1 = r
        if tuple(round(v, 3) for v in r) not in small and (x1 - x0) * (y1 - y0) > TILE_ROOM_MAX * SIZE * SIZE:
            continue
        if rnd.random() >= TILE_ROOMS:
            continue
        m = np.full(img.shape, 255, np.uint8)
        ox, oy = rnd.uniform(0, step), rnd.uniform(0, step)
        x = x0 + ox
        while x < x1:
            cv2.line(m, (int(round(x)), int(round(y0))), (int(round(x)), int(round(y1))), ink, lw_(1), cv2.LINE_AA)
            x += step
        y = y0 + oy
        while y < y1:
            cv2.line(m, (int(round(x0)), int(round(y))), (int(round(x1)), int(round(y))), ink, lw_(1), cv2.LINE_AA)
            y += step
        box = np.zeros_like(img)
        cv2.rectangle(box, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), 1, -1)
        keep = (box > 0) & (plan > 0)
        img[keep] = np.minimum(img[keep], m[keep])
        n += 1
    return n


def gaps_paper(walls):
    """the gaps of the plan, every kind, as a mask: cut out of the floor fills (render()) and kept out of the zones of
    colourize() -- the paper's colour (the author, 2026-12-22)"""
    m = np.zeros((SIZE, SIZE), np.uint8)
    for wl in walls:
        for c in wl.cuts:  # every gap (2026-12-22) but a slider's or an opening's on its room's floor (slide_floors())
            if (c[0], c[1]) not in getattr(wl, "slide_floor", ()):
                cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=c[0], b=c[1]))], 1, cv2.LINE_8)
    return m


SLIDE_FLOOR = True  # the author, 2026-12-25 (his real drawing: the grey floor of a room runs on under a sliding door
# to the street face): a sliding door has no ground of its own -- its gap takes the floor of the room beside it, face
# to face; of two rooms with a floor the one by a coin; paper where both sides are paper. The openings alike (the
# author, 2026-12-25, on the real openings: the floor runs on through them)
FLOOR_GAPS = ("door-s", "opening")  # the gaps on their room's floor


def slide_floors(img, pre, walls, rnd):
    """SLIDE_FLOOR: every sliding door's and opening's gap (FLOOR_GAPS), cut to paper by render(), filled face to face with the floor `pre` holds
    beside it (the image before the gaps were cut: the floors alone); records wl.slide_floor"""
    if not SLIDE_FLOOR:
        return
    for wl in walls:
        wl.slide_floor = set()
        for a, b, kind, *_ in wl.cuts:
            if kind not in FLOOR_GAPS:
                continue
            tones = []
            for s in (-1, 1):  # the floor a few px off each face, the tone most of the gap's length shows
                seen = []
                for k in range(1, 8):
                    x, y = (int(round(v)) for v in at(wl.p0, wl.p1, a + (b - a) * k / 8, s * (wl.t / 2 + 2)))
                    if 0 <= x < SIZE and 0 <= y < SIZE:
                        seen.append(int(pre[y, x]))
                if seen:
                    tones.append(max(set(seen), key=seen.count))
            floors = [v for v in tones if v < 255]
            if not floors:
                continue
            tone = floors[0] if len(floors) == 1 else rnd.choice(floors)
            cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b))], tone, cv2.LINE_8)
            wl.slide_floor.add((a, b))


def floor_fills(img, walls, rooms, poly, rnd):
    """v29 (docs/adr/0001, plan9_): room floors in their own light tones, NOT annotated. The rooms run along the wall
    axes, so the tone changes right in the door gaps, on the wall axis -- one edge along the gap, exactly the "one line"
    window look; v28 (no real plans) found windows at every such threshold. Some door gaps get a drawn threshold line
    along the axis (it belongs to the door: its label covers the gap). R98: the rooms in turn from the dark and the
    light half of FLOOR_TONE, so that rooms side by side differ sharply."""
    plan = np.zeros_like(img)
    cv2.fillPoly(plan, [ipoly(poly)], 1)
    # v40 (docs/adr/0006 R14): a floor is lighter than every wall tone of its plan by 40 levels
    lo = min(248, max(_WLOOK["tones"] + [0]) + 40)
    t0, t1 = FLOOR_TONE
    low = max(lo, t0)
    mid = (low + t1) // 2
    if rnd.random() < FLOOR_PLAN:  # the whole plan on a tone, the rooms on others
        img[plan > 0] = rnd.randint(max(228, lo), 250)
    dark = rnd.random() < 0.5
    for q in rooms:
        if rnd.random() < 0.25:
            continue
        m = np.zeros_like(img)
        x0, y0, x1, y1 = q
        cv2.rectangle(m, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), 1, -1)
        m &= plan
        img[m > 0] = rnd.randint(low, mid) if dark else rnd.randint(mid, t1)  # R98: the dark and the light half in turn
        dark = not dark
    paper = True  # the gaps cut out after (render()): an empty gap takes no threshold line
    if rnd.random() < 0.3:  # threshold lines along the axis of door gaps
        ink = rnd.randint(90, 200)
        for wl in walls:
            for a, b, kind, side, hinge in wl.cuts:
                gap = kind in ("door", "door2") or kind == "empty" and not wl.outer and not paper
                if gap and rnd.random() < 0.6:
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, a)])[0], ipoly([at(wl.p0, wl.p1, b)])[0], ink, lw_(1), cv2.LINE_AA)
                    _look("window")
