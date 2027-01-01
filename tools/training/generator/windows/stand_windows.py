"""The stand of the windows (tools/training/generator/common/stand.py): the brush of the windows (spec_simulator_windows_from_pictures, "The
brush", ADR 0069) -- a column of a real window stretched along the gap -- drawn by the generator's own window_band(),
draw_window() and window_label() in a fixed gap of a fixed wall, at the scale of the network's input: sample drawings
of tools/training/generator/windows/window_columns.json at three thicknesses of the wall each; a row of windows through posts, a grey wall, a
balcony, a tilted wall; and the band sunk into the gap, drawn by the formulas, with its label by its own lines, not to a face of
the wall. The sheet: docs/specs/simulator/images/windows/stand.png, under "The stand" of the spec.

Not here: where windows stand (rows through piers, flush to a corner, the lengths, the thin walls' share), which drawing
a plan takes; those are the plan's."""
import random

import cv2
import numpy as np

import synth_plans as sp

IMAGES = "windows"
W, H = 320, 64  # a case: a wall across the middle, the gap in its middle
A, B = 100.0, 220.0

BASE = {"type": 3, "k": 3, "inset": None, "face": 0, "rims": True, "ends": False, "boss": False, "bhollow": False,
        "sill": False, "sill_d": 0.0, "sill_over": 0.0, "sunk": False, "sunk_d": 0.0, "thick": False, "knots": False,
        "dash": False, "knot": 0.0, "wide": 0.0, "pale": 60.0, "ink": 1, "balcony": False, "brush": True}
THIN = {"type": 2, "k": 2}  # where three lines do not fit, the look that holds the gap (the brush draws the column all
# the same)

# the sample drawings of window_columns.json: spread over how dark their windows are inside and those richest in
# ends and joints, the last two the
# author's of 2026-12-25
DRAWINGS = (92, 82, 87, 85, 18, 148, 51, 76, 164, 165)

SUNK = {"type": 4, "rims": False, "brush": False}  # the band sunk into the gap, nothing across at the faces: by the
# formulas (a real profile is drawn and labelled face to face)

# name: (wall thickness, the look's keys over BASE, the drawing, seed, extra, what it is); extra: "wall": the walls'
# tone (else 0), "balcony": an outline off its face, "posts": (windows, post in thicknesses), "tilt": degrees, "room":
# the side of the wall the room is on (the other is the street's; room_side()'s sign: +1 below the wall)
CASES = {}
for _d in DRAWINGS:
    for _t in (6, 10, 16):
        CASES[f"d{_d}_t{_t}"] = (_t, THIN if _t < 8 else {}, _d, _d * 100 + _t, {},
                                 f"drawing {_d} of the columns, a wall {_t} px thick")
CASES.update({
    "posts_four": (10, {}, 85, 13, {"posts": (4, 1.0)},
                   "windows through posts: four windows, posts as long as the wall is thick, each window apart"),
    "posts_short": (12, {}, 18, 24, {"posts": (3, 0.4)}, "windows through posts: three windows, the shortest posts"),
    "grey_wall": (10, {}, 82, 22, {"wall": 150}, "on a grey wall"),
    "balcony": (12, {}, 148, 23, {"balcony": True}, "a balcony outline off the outer face: no window, unlabelled"),
    "tilted": (10, {}, 85, 32, {"tilt": 20.0}, "a wall tilted by 20 degrees: the column turns with it"),
    "sunk_k3_middle": (24, dict(SUNK, k=3, inset=0.35, face=0.0), 0, 41, {"room": 1, "wall": 150},
                       "three lines sunk from both faces, the room below: labelled by its lines alone"),
    "sunk_k3_by_room": (24, dict(SUNK, k=3, inset=0.35, face=0.6), 0, 42, {"room": 1, "wall": 150},
                        "three lines sunk nearer the room, below: labelled by its lines alone"),
    "sunk_k2_by_street": (16, dict(SUNK, k=2, inset=0.3, face=-0.6), 0, 43, {"room": 1},
                          "two lines sunk nearer the street, above: labelled by its lines alone"),
    "sunk_profile": (26, {}, 164, 45, {"room": 1},
                     "a real profile sunk from both faces, the room below: labelled from its first line to its last"),
    "sunk_k3_pressed": (20, dict(SUNK, k=3, inset=0.45, face=1), 0, 44, {"room": 1},
                        "three lines pressed to the room's face, a step of paper off it: labelled by its lines alone"),
})


def draw_case(name):
    """-> (the image of the case, [the label polygon of each window])"""
    t, over, drawing, seed = CASES[name][:4]
    extra = CASES[name][4]
    look = dict(BASE, **over, cols=drawing)
    rnd = random.Random(f"windows:{seed}")
    ink = extra.get("wall", 0)
    dy = np.tan(np.radians(extra.get("tilt", 0.0))) * W / 2
    h = 110 if extra.get("balcony") else int(2 * dy) + H
    y = h - 24.0 if extra.get("balcony") else h / 2  # a balcony stands out front: room above the wall
    a, b = (A + 30, B - 30) if extra.get("balcony") else (A, B)
    img = np.full((h, W), 255, np.uint8)
    wl = sp.Wall((0.0, y - dy), (float(W), y + dy), float(t))
    if dy:  # along the tilted wall: the gap in its middle
        L0 = float(np.hypot(W, 2 * dy))
        a, b = L0 / 2 - (B - A) / 2, L0 / 2 + (B - A) / 2
    n, post = extra.get("posts", (1, 0.0))
    post = max(sp.WIN_POST_MIN, post * t) if n > 1 else 0.0
    L = (b - a - (n - 1) * post) / n
    gaps = [(a + j * (L + post), a + j * (L + post) + L) for j in range(n)]
    wl.cuts = [(g0, g1, "window", 0, 0) for g0, g1 in gaps]
    ends = [0.0] + [x for g in gaps for x in g] + [float(np.hypot(*np.subtract(wl.p1, wl.p0)))]
    for s0, s1 in zip(ends[::2], ends[1::2]):  # the wall: its ends and the posts
        cv2.fillPoly(img, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1))], ink, cv2.LINE_AA)
    band = sp.window_band(float(t), look)
    wl.win = {g: band for g in gaps}
    if band is None:
        raise RuntimeError(f"{name}: the wall holds no window")
    for g0, g1 in gaps:
        sp.draw_window(img, wl, g0, g1, ink, rnd, look, band, room=extra.get("room"))
    if extra.get("balcony"):
        poly = [(0.0, y), (float(W), y), (float(W), float(h)), (0.0, float(h))]  # the plan: below the wall
        sp.draw_balcony(img, wl, a, b, ink, rnd, poly, np.zeros(img.shape, np.uint8))
    return img, [p for g0, g1 in gaps for p in sp.window_labels(wl, g0, g1)]
