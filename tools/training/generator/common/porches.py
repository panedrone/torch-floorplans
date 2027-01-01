"""
=== panedrone: part of the synthetic plan generator (tools/training/generator/common/synth_plans.py) -- the porch before a street door
(docs/adr/0127, the author, 2026-12-31): two short walls out of the house on both sides of the door, and a wall across
them, parallel to the house wall and nearer to it than a door, with one wide opening of two dashed lines. The only walls
that stand nearer than the plan's door (WALLS_APART) and the only opening to the street. Placed when the gaps are,
where the sheet and the walls round it leave it room, or not at all.
"""
P_PORCH = 1.0  # plans with a porch at one of their street doors, where one has the room (about one plan in twelve); 0: none
PORCH_DEPTH = (0.3, 1.0)  # the paper between the two walls, share of the plan's door (0.3 on the real drawing) ...
PORCH_DEPTH_T = 1.0  # ... and this many thicknesses of the wall at least
PORCH_SIDE = 1.2  # a side wall at most this many doors off the door (off the windows beside it)
PORCH_STUB = (0.5, 2.0)  # the wall left at each end of the opening, in thicknesses
PORCH_TRIES = 12


def porch_solid(wl, s, room):
    """a side wall may leave wl at s: whole wall there, no fireplace"""
    h = wl.t / 2 + 2
    return h <= s <= wl.len - h and all(s + h <= c[0] or s - h >= c[1] for c in wl.cuts + wl.fires)


def porch_spot(wl, cut, dice, room):
    """the porch before the street door `cut` of wl -> (s0, s1, the front wall's axis off the house wall's) or None"""
    a, b, t = cut[0], cut[1], wl.t
    door = door_px() or (b - a)
    lo, hi = a, b
    for c in sorted(wl.cuts, key=lambda c: abs(c[0] + c[1] - a - b)):  # the narrow windows beside the door go with it
        if c[2] == "window" and (0 <= lo - c[1] <= 1.5 * t or 0 <= c[0] - hi <= 1.5 * t) and c[1] - c[0] <= b - a:
            lo, hi = min(lo, c[0]), max(hi, c[1])
    least = max(PORCH_DEPTH[0] * door, PORCH_DEPTH_T * t)
    if least > PORCH_DEPTH[1] * door:
        return None
    for _ in range(PORCH_TRIES):
        s0 = lo - t / 2 - 2 - dice.uniform(0, PORCH_SIDE) * door
        s1 = hi + t / 2 + 2 + dice.uniform(0, PORCH_SIDE) * door
        off = t + dice.uniform(least, PORCH_DEPTH[1] * door)
        if not (porch_solid(wl, s0, room) and porch_solid(wl, s1, room)):
            continue
        if any(s0 < c[1] and c[0] < s1 and not lo - 1e-6 <= c[0] <= c[1] <= hi + 1e-6 for c in wl.cuts):
            continue  # another gap of the wall would stand in the porch
        h = t / 2 + 4
        box = [at(wl.p0, wl.p1, s, n) for s, n in ((s0 - h, -t / 2 - 1), (s1 + h, -t / 2 - 1),
                                                   (s1 + h, -off - h), (s0 - h, -off - h))]
        if not clip_ok(box):
            continue
        joined, apart, taken, _ = room.hits(box, wl, (id(wl), round(a, 3)))
        if joined + apart + taken == 0:
            return s0, s1, off
    return None


def add_porch(walls, poly, room, dice):
    """step 4's last: the porch of the plan, before one of its doors from the street that swing into the house -> the
    outline with it"""
    if not (P_PORCH and dice.random() < P_PORCH):
        return poly
    doors = [(wl, c) for wl in walls if wl.outer and not wl.bay and not wl.pillar
             for c in wl.cuts if c[2] in ("door", "door2") and c[3] > 0]
    dice.shuffle(doors)
    for wl, cut in doors:
        ends = [i for i in range(len(poly)) if math.dist(poly[i], wl.p0) < 1e-6
                and math.dist(poly[(i + 1) % len(poly)], wl.p1) < 1e-6]
        spot = porch_spot(wl, cut, dice, room) if ends else None
        if spot is None:
            continue
        (s0, s1, off), t = spot, wl.t
        p0, p1, q0, q1 = (at(wl.p0, wl.p1, s, n) for s, n in ((s0, 0), (s1, 0), (s0, -off), (s1, -off)))
        front = Wall(q0, q1, t, t / 2, t / 2, outer=True)
        for _ in range(PORCH_TRIES):
            g0, g1 = (t / 2 + dice.uniform(*PORCH_STUB) * t for _ in range(2))
            new = (g0, front.len - g1, "opening", 0, 0)
            if new[1] > new[0] and open_fits(new[1] - new[0], t) and label_free(room, front, *new):
                break
        else:
            continue
        front.cuts = [new]
        made = [Wall(p0, q0, t, t / 2, t / 2, outer=True), front, Wall(q1, p1, t, t / 2, t / 2, outer=True)]
        for o in made:
            o.porch = True
        wl.porches = [(s0, s1)]
        walls += made
        room.clears[(id(front), round(new[0], 3))] = clear_box(front, *new[:2])
        i = ends[0] + 1
        return poly[:i] + [p0, q0, q1, p1] + poly[i:]
    return poly


def in_porch(wl, a, b):
    """the gap [a, b] of wl opens into the porch: no balcony there"""
    return any(s0 < b and a < s1 for s0, s1 in getattr(wl, "porches", ()))
