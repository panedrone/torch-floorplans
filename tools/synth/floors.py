"""
=== panedrone: part of the synthetic plan generator (tools/synth_plans.py) -- floors: tiles, parquet, floor tones.

Not a module of its own: tools/synth_plans.py runs every part of tools/synth/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

# v29: share of plans whose rooms have their own floor tones (floor_fills(): the tone changes in the door gaps)
P_FLOOR = 0.5  # R98 (2026-12-14): floors of many tones (0.3 from 2026-12-10, by the real set)
FLOOR_PLAN = 0.6  # R98: share of those plans whose rest (the corridors) takes a tone of its own
FLOOR_TONE = (185, 248)  # R98: the rooms' tones, from its dark and its light half in turn


P_ZONES = 0.4
FLOOR_GAPS_PAPER = 0.5  # plans with floors whose fill stops at the faces of the empty gaps, the gap left the paper's
# own white: one coin a drawing, its style (the author, 2026-12-22: "their fill does not go into the empty gaps")


# docs/adr/0006 R36: share of the clean white plans -- no floor tones, tiles, parquet or sheet in the air
P_CLEAN = 0.5




_GAPS_PAPER = [False]  # FLOOR_GAPS_PAPER thrown for the plan being drawn (render())


def gaps_paper(walls):
    """the empty gaps of the plan as a mask, where its coin left them the paper's white (FLOOR_GAPS_PAPER), else None:
    the floor fills and the zones of colourize() alike"""
    if not _GAPS_PAPER[0]:
        return None
    m = np.zeros((SIZE, SIZE), np.uint8)
    for wl in walls:
        for c in wl.cuts:
            if c[2] == "empty":
                cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=c[0], b=c[1]))], 1, cv2.LINE_8)
    return m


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
    for (x0, y0, x1, y1) in rooms:
        if rnd.random() < 0.25:
            continue
        m = np.zeros_like(img)
        cv2.rectangle(m, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), 1, -1)
        m &= plan
        img[m > 0] = rnd.randint(low, mid) if dark else rnd.randint(mid, t1)  # R98: the dark and the light half in turn
        dark = not dark
    paper = gaps_paper(walls) is not None
    if paper:  # the empty gaps the paper's white, the fill on either side ending at the wall's faces
        img[gaps_paper(walls) > 0] = 255
    if rnd.random() < 0.3:  # threshold lines along the axis of door gaps
        ink = rnd.randint(90, 200)
        for wl in walls:
            for a, b, kind, side, hinge in wl.cuts:
                gap = kind in ("door", "door2") or kind == "empty" and not wl.outer and not paper
                if gap and rnd.random() < 0.6:
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, a)])[0], ipoly([at(wl.p0, wl.p1, b)])[0], ink, lw_(1), cv2.LINE_AA)
                    _look("window")
