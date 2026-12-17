"""The stand of the walls (tools/stand.py walls): every look the walls' spec keeps, drawn by the generator's own
draw_wall_style() and faint_fill() on a small piece of a plan -- a wall across the top, one joining it at a corner and
one at a T -- and by stripe_walls() for the grey ones with stripes (R95), labelled by annotate(), the plan's own (a wall's labels end at its joints, e0 and e1). The author, 2026-12-16:
one class, one stand; the walls had none. The sheet: docs/specs/simulator/images/walls/stand.png, under "The stand" of
the walls' spec.

Not here: where the walls stand on a plan, the gaps in them (the stands of the classes in a gap)."""
import random

import cv2
import numpy as np

import synth_plans as sp

IMAGES = "walls"
W, H = 300, 120
Y = 30.0  # the axis of the wall across the top

# name: (style, thickness, tone of a grey style, faint pattern of a solid one, shape, seed, what it is); shape:
# "corner_tee" the wall across with one at a corner and one at a T, "pillar" a free square pillar beside it, "tilted"
# a wall at 30 degrees off the drawing's axes
CASES = {
    "solid": ("solid", 10, None, None, "corner_tee", 1, "solid, the ink"),
    "grey": ("grey", 10, 130, None, "corner_tee", 2, "grey, no frame (110-150)"),
    "grey_framed": ("grey-framed", 10, 190, None, "corner_tee", 3, "grey with a dark frame (up to 210)"),
    "faint_grain": ("solid", 12, None, ("grain", 30), "corner_tee", 4, "solid with a faint grain in its fill"),
    "faint_mottle": ("solid", 12, None, ("mottle", 30), "corner_tee", 5, "solid with faint blotches in its fill"),
    "thin": ("solid", 3, None, None, "corner_tee", 6, "the thinnest wall, 3 px"),
    "thick": ("solid", 30, None, None, "corner_tee", 7, "a thick wall, 30 px"),
    "pillar": ("solid", 10, None, None, "pillar", 8, "a free square pillar"),
    "tilted": ("solid", 10, None, None, "tilted", 9, "a wall 30 degrees off the drawing's axes"),
    "stripes_along": ("grey", 16, 140, None, "corner_tee", 10, "R95: grey, stripes along the walls"),
    "stripes_diagonal": ("grey-framed", 16, 190, None, "corner_tee", 11, "R95: grey-framed, stripes at 45 degrees, the frame left"),
    "stripes_diagonal_pillar": ("grey", 16, 140, None, "pillar", 12, "R95: 45-degree stripes, never on a pillar"),
    "stripes_along_tilted": ("grey", 16, 140, None, "tilted", 13, "R95: stripes along a tilted wall"),
    "stripes_diagonal_tilted": ("grey", 16, 140, None, "tilted", 14, "R95: no 45-degree stripes on a tilted wall"),
}
STRIPED = {"stripes_along": "along", "stripes_diagonal": "diagonal", "stripes_diagonal_pillar": "diagonal",
           "stripes_along_tilted": "along", "stripes_diagonal_tilted": "diagonal"}  # R95: the kind, made one-hot


def _walls(t, shape):
    """the walls of a case, their ends at the joints as a plan sets them"""
    h = t / 2
    if shape == "tilted":
        a = np.radians(30.0)
        p0 = (40.0, 20.0)
        return [sp.Wall(p0, (p0[0] + 220.0 * np.cos(a), p0[1] + 220.0 * np.sin(a)), float(t))]
    across = sp.Wall((20.0, Y), (280.0, Y), float(t), e0=h, e1=h)
    out = [across]
    if shape == "pillar":
        pl = sp.Wall((150.0 - h, 85.0), (150.0 + h, 85.0), float(t))
        pl.pillar = True
        return out + [pl]
    out.append(sp.Wall((20.0, Y + h), (20.0, 110.0), float(t)))  # the corner: from the face of the wall across
    out.append(sp.Wall((180.0, Y + h), (180.0, 110.0), float(t)))  # the T
    return out


def draw_case(name):
    """-> (the image of the case, [the label polygons of the walls])"""
    style, t, tone, faint, shape, seed = CASES[name][:6]
    rnd = random.Random(f"walls:{seed}")
    img = np.full((H, W), 255, np.uint8)
    walls = _walls(t, shape)
    mask = np.zeros((H, W), np.uint8)
    for wl in walls:
        cv2.fillPoly(mask, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
        wl.style = style
    sp.draw_wall_style(img, mask, style, 0, rnd, walls, tone)
    if faint:
        sp.faint_fill(img, mask, 0, faint[0], faint[1], rnd)
    if name in STRIPED:  # R95: stripe_walls() with its kind one-hot, its own dice of the case, at the network's scale
        keep = sp.STRIPE_KIND_W, sp._STRIPES, sp._TSCALE
        sp.STRIPE_KIND_W = tuple(float(k == STRIPED[name]) for k in sp.STRIPE_KINDS)
        sp._STRIPES, sp._TSCALE = f"walls:{seed}:stripes", 1.0
        try:
            sp.stripe_walls(img, walls, [(mask, style)], [tone])
        finally:
            sp.STRIPE_KIND_W, sp._STRIPES, sp._TSCALE = keep
    return img, [pp for kind, pp, _ in sp.annotate(walls) if kind == "wall"]
