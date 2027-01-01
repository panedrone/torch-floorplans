"""The stand of the folding doors (tools/training/generator/common/stand.py folding_doors): every look the double doors' spec keeps for the
bi-fold door, `door-f`, drawn by the generator's own draw_door() and door_label() for "door2" with the hinge field 2
in a fixed gap of a fixed wall: the zigzag W in front of the gap, the knobs at its folds on some of them, its middle
off the wall line. Until 2026-12-16 one case of the double doors' stand ("bifold"); the author, the same day: one class,
one stand. The sheet: docs/specs/simulator/images/folding_doors/stand.png, under "The stand" of the double doors' spec.

Not here: where the folding doors stand on a plan."""
import numpy as np

import stand_doors
import synth_plans as sp

IMAGES = "folding_doors"
W, H = 360, 130  # a case: a wall across the middle, the W on either side of it
Y = 50.0

# name: (wall thickness, gap start, gap end, side, what it is); the knobs and the depth of the W's middle follow the
# gap's place as on a plan (draw_door(), fold_points())
CASES = {
    "knobs": (10, 110.0, 230.0, 1, "the W with knobs at its folds"),
    "plain": (10, 111.0, 230.5, 1, "the W with no knobs, its middle deeper"),
    "thin_wall": (5, 110.0, 230.0, 1, "in a thin wall"),
    "thick_wall": (20, 111.0, 231.0, 1, "in a thick wall"),
    "narrow": (10, 140.0, 200.0, 1, "a narrow gap: a shallow W"),
    "wide": (10, 81.0, 281.0, 1, "a wide gap: a deep W"),
    "other_side": (10, 110.0, 230.0, -1, "folded to the other side of the wall"),
    "hollow": (10, 110.0, 230.0, 1, "the plan's leaves hollow (the author, 2026-12-24): each panel an outline toward the wall"),
}
# ~~"apart", "hollow_apart": a V at each jamb, two fifths of the gap empty between them~~ (the author, 2026-12-25: the
# folding door's leaves always meet, door_brush(); a double door apart is the swing one, labelled two single doors)
HOLLOW = ("hollow",)
HINGE = {}  # the hinge field where it is not the plain bi-fold 2 (door_apart(): the paper between the leaves, per cent
# of the gap, x 1000000)


def draw_case(name):
    """-> (the image of the case, [the label polygons of the door: two, a half of the zigzag each, docs/adr/0101])"""
    t, a, b, side = CASES[name][:4]
    img = np.full((H, W), 255, np.uint8)
    y = Y if side > 0 else H - Y
    wl = sp.Wall((0.0, y), (float(W), y), float(t))
    h = HINGE.get(name, 2)
    wl.cuts = [(a, b, "door2", side, h)]
    stand_doors._wall(img, wl, wl.cuts, 0)
    with stand_doors.hollow({"hollow": name in HOLLOW}):
        sp.draw_door(img, wl, a, b, "door2", side, h, 0, 1)
    return img, [pp for _, pp, _ in sp.door_labels(wl, a, b, "door2", side, h)]
