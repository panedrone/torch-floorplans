"""
=== panedrone: the walls of tools/training/generator/walls/walls_gen.py drawn by the plan generator itself (the author, 2026-12-23: "we had a full
and ready set of brushes; it only had to be reused, with no inventions"). The walls drawing gives the geometry -- the
walls, their gaps and the kind of each -- and nothing else; from there the plan generator's own steps run as
_one_plan_try() runs them: the windows' look by the table (table_look(), ink_offsets()), the small walls (pillars,
stubs), the sidelights and the French pairs of the doors, the fireplaces by their switch, then render() whole (the
walls' look, the floors, the text, the furniture, the look-alikes, the windows, the doors, the sliders, the openings,
the balconies, the framed walls, the face lines, the entry marks, the sheet in the air, the blur and the JPEG of R20,
the colour of R30) and annotate() for the labels.

What a plan has and a walls drawing has not, given here:
- the outline (poly): the canvas's frame -- everything on the drawing is inside the plan;
- the rooms: the whole canvas, then every piece of paper the whole walls cut it into that fills its box (ROOM_FILL;
  a piece under 40 px a side left out) -- a box round a piece of slanted walls would run its floor past them.
A gap the plan generator would not cut is given the kind it would: a slider with no brush for its wall or shorter than
its rule an opening, an opening whose dashes do not fit a door. The small marks of R34 stay off (the author,
2026-12-23: the pseudo-pillars "may be harmful, we risk killing the idea").
"""
import random

import cv2
import numpy as np

import synth_plans as sp

ROOM_MIN = 40  # px: a piece of paper narrower than this is no room
ROOM_FILL = 0.9  # a piece of paper is a room where it fills this share of its box


def _setup(rnd, key):
    """the plan generator's per-drawing state, as _one_plan_try() sets it, for a 1024 canvas at the network's input"""
    sp.SIZE, sp.LW = 1024, 1.0
    sp._HAIR = sp._GAP_HAIR = 1
    sp.CW = sp.CH = 1024
    sp._TSCALE, sp._NET_LONG, sp._F = 1.0, 1024.0, 1.0
    sp._GX = sp._GY = 0.0  # the walls at any angle: their lines on no pixel grid
    sp._DK = 1.0
    sp._GRAND = False
    sp.PX = rnd.uniform(1.0, sp.SIZE / 640)
    sp._CLUTTER = bool(sp.P_CLUTTER) and rnd.random() < sp.P_CLUTTER
    sp._SLIDE_PICK.clear()
    sp._OPEN_PICK.clear()
    sp._OPEN_DASH[:] = list(sp.OB.throw(random.Random(f"{key}:open")))
    sp._STRIPES = f"{key}:stripes"
    sp._PALE_SHARE = 1.0 if rnd.random() < sp.P_WIN_PALE else 0.0
    sp._JOGS.clear()
    sp.P_MARKS = 0.0  # R34 off on the walls drawings (the author, 2026-12-23)


def _wall(w, outer):
    return sp.Wall(tuple(w.at(w.a)), tuple(w.at(w.b)), w.t, outer=outer)


def _hits(mask, poly):
    m = np.zeros_like(mask)
    cv2.fillPoly(m, [np.round(np.asarray(poly)).astype(np.int32)], 1)
    return bool((m & mask).any())


def _rooms(d):
    """the canvas, then the boxes of the pieces of paper the whole walls cut it into that fill them"""
    wm = np.zeros((1024, 1024), np.uint8)
    for w in d.walls:
        cv2.fillPoly(wm, [np.round(np.asarray(w.quad(w.a, w.b))).astype(np.int32)], 1)
    n, _, st, _ = cv2.connectedComponentsWithStats((1 - wm).astype(np.uint8), connectivity=4)
    return [(0.0, 0.0, 1023.0, 1023.0)] + [(float(x), float(y), float(x + w - 1), float(y + h - 1))
                                          for x, y, w, h, a in st[1:n]
                                          if w >= ROOM_MIN and h >= ROOM_MIN and a >= ROOM_FILL * w * h]


def _held_look(walls, need, rnd):
    """the windows' look thrown among the brushes the drawing's window walls hold (the author, 2026-12-23: "what kept the
    coin of the brushes from being thrown under the walls chosen for the drawing?"): table_look()'s candidates (held in
    `need` of the walls, the continuous key in the range they all hold), the author's types alike among those held, a
    brush alike within its type -- as window_look() throws them; ~~the plan's coin over every brush, thrown again by the
    brushes' weights where the walls did not hold it~~ (type 3 one brush with a whole quarter, type 4 ten brushes of
    which the thin walls hold one to four: 4 drawings of 56 with type 4) -> want, or None"""
    looks = sp._table()[0]
    cand = {}
    for name, (fixed, ckey, rng) in looks.items():
        held = [r for r in (sp.held_range(wl, name) for wl in walls) if r is not None]
        if len(held) < need:
            continue
        held = [r for r in held if r]  # [] -- held, no range of the key there
        if ckey is not None and held:
            lo, hi = max(r[0] for r in held), min(r[1] for r in held)
            if lo > hi:
                continue
            rng = (lo, hi)
        cand[name] = (fixed, ckey, rng)
    if not cand:
        return None
    g = rnd.choice(sorted({sp.WB.author_type(n) for n in cand}))
    return cand[rnd.choice(sorted(n for n in cand if sp.WB.author_type(n) == g))]


def render(d, rnd, key):
    """drawing d (laid out and filled by tools/training/generator/walls/walls_gen.py) drawn and labelled by the plan generator -> (image grey,
    [(class, [ring])])"""
    _setup(rnd, key)
    t_out = max(w.t for w in d.walls)  # the outer walls: the thickest of the drawing (a plan always has some)
    olds = {id(w): _wall(w, w.t == t_out) for w in d.walls}
    masks = {}
    for w in d.walls:  # every other wall, for a door whose leaf would swing into one
        m = np.zeros((1024, 1024), np.uint8)
        for o in d.walls:
            if o is not w:
                cv2.fillPoly(m, [np.round(np.asarray(o.quad(o.a, o.b))).astype(np.int32)], 1)
        masks[id(w)] = m
    walls = list(olds.values())
    room = sp.Room(walls)
    sp._WINLOOK = sp.window_look(rnd)  # the windows' type first, as _one_plan_try() throws it
    pairs = []  # the doors that may take sidelights or a French pair, once the looks are known
    for w, a, b, kind, side, hand in d.gaps:
        W = olds[id(w)]
        a, b = a - w.a, b - w.a
        L = b - a
        if kind == "door-s" and not (L >= sp.SLIDE_MIN_T * W.t and sp.slide_ok(W, a, b, rnd)):
            kind = "opening"
        if kind == "opening" and not sp.open_fits(L, W.t):
            kind = "door"
        if kind in ("door", "door2"):
            hinge = sp.door_look(rnd, kind == "door2")
            if kind == "door" and hand < 0:
                hinge = hinge - hinge % 100 + 1  # the hinge at the far jamb, as the walls drawing chose
            if _hits(masks[id(w)], sp.door_geom(W, a, b, kind, side, hinge)[0]):
                hinge = hinge % 100 + 100 * rnd.randint(sp.DOOR_OPEN[0], 90) + 200000  # wide open against a wall: 90 at
                # most, the sweep the walls drawing kept free
            cut = (a, b, kind, side, hinge)
        elif kind == "door-s":
            cut = (a, b, kind, 0, 3 if not W.outer and rnd.random() < 0.45 else 0)  # a wardrobe's (try_pass())
        else:
            cut = (a, b, kind, 0, 0)
        W.cuts = sorted(W.cuts + [cut])
        if kind in ("door", "door2"):
            room.swings.append(sp.door_geom(W, a, b, kind, cut[3], cut[4])[0])
        if kind in ("door", "door2"):
            pairs.append((W, cut))
    poly = [(0.0, 0.0), (1023.0, 0.0), (1023.0, 1023.0), (0.0, 1023.0)]
    rooms = _rooms(d)
    sp.add_small_walls(walls, rooms, poly, rnd)  # pillars and stubs, as after a plan's gaps
    wins = [wl for wl in walls if any(c[2] == "window" for c in wl.cuts)]
    sp._WALLS = sp.wall_look(walls, rnd)
    sp.dress_walls(walls, sp._WALLS)
    need = min(sp.WIN_WALLS_MIN, len(wins))
    want = _held_look(wins, need, rnd) or _held_look(wins, 1, rnd)  # the coin among the brushes these walls hold
    if want:
        sp._WINLOOK = sp.window_look(rnd, want)
    if need and sum(1 for wl in wins if sp.window_in(wl, sp._WINLOOK) is not None) < need:  # R78
        inks = sp.ink_offsets(wins, sp._WINLOOK, need) or sp.ink_offsets(wins, sp._WINLOOK, 1)
        if inks:
            sp._WINLOOK = dict(sp._WINLOOK, ink=random.Random(f"{key}:winink").choice(inks))
    for W, cut in pairs:  # try_pass()
        if cut[2] == "door" and rnd.random() < sp.P_SIDELIGHT:
            sp.sidelights(W, cut, rnd)
        elif cut[2] == "door2" and cut[4] % 100 != 2 and rnd.random() < 0.4:
            sp.french_pair(W, cut, rnd, room)
    if rnd.random() < sp.P_FIRE:
        sp.add_fireplaces(walls, rooms, poly, rnd)
    img = sp.render(walls, rooms, poly, rnd)
    if img.ndim == 3:  # R30's colour: the network sees grey (BT.601, the brightness kept)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return img, [(k, [np.asarray(p, float)]) for k, p, _ in sp.annotate(walls) if k in d.classes]
