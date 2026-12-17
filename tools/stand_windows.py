"""The stand of the windows (tools/stand.py): every look their spec keeps, drawn by the generator's own
window_band(), draw_window() and window_label() in a fixed gap of a fixed wall, the look of the plan set by the case
(the keys window_look() deals), at the scale of the network's input. The sheet:
docs/specs/simulator/images/windows/stand.png, under "The stand" of the spec.

Not here: where windows stand (rows through piers, flush to a corner, the length by the deciles, the thin walls'
share), the inks a plan deals and the pale share; those are the plan's."""
import random

import cv2
import numpy as np

import synth_plans as sp

IMAGES = "windows"
W, H = 320, 64  # a case: a wall across the middle, the gap in its middle
A, B = 100.0, 220.0

BASE = {"type": 3, "k": 3, "inset": None, "face": 0, "rims": True, "ends": False, "boss": False, "bhollow": False,
        "sill": False, "sill_d": 0.0, "sill_over": 0.0, "sunk": False, "sunk_d": 0.0, "thick": False, "knots": False,
        "dash": False, "knot": 0.0, "mull": 0, "mbox": False, "wide": 0.0, "pale": 60.0, "ink": 1, "balcony": False}

# name: (wall thickness, the look (over BASE), the type it is drawn as, seed, extra, what it is); extra:
# "wall": the walls' tone (else 0), "pale": the plan draws its windows pale, "balcony": an outline off its face,
# "posts": (windows, post in thicknesses): a row of windows through posts in the gap
CASES = {
    "t1_knots": (14, {"type": 1, "thick": True, "knots": True, "knot": 2.0}, 1, 1, {},
                 "type 1: the faces and a hair line with knots between"),
    "t1_dash": (10, {"type": 1, "dash": True}, 1, 2, {}, "type 1: the faces and a dashed middle"),
    "t2_thin": (5, {"type": 2, "k": 2}, 2, 3, {}, "type 2: two lines at the faces, a thin wall only"),
    "t3_three": (10, {"k": 3}, 3, 4, {}, "type 3: three equal lines, flush"),
    "t3_four": (12, {"k": 4}, 3, 5, {}, "type 3: four equal lines"),
    "t3_five": (14, {"k": 5}, 3, 6, {}, "type 3: five equal lines"),
    "t3_ends": (10, {"k": 3, "ends": True}, 3, 7, {}, "type 3: lines across the band at its ends"),
    "t3_uneven2": (20, {"k": 2, "inset": 0.0, "uneven": True, "r": 2.5}, 3, 8, {},
                   "type 3: wide paper at the faces, two inner lines"),
    "t3_uneven3": (20, {"k": 3, "inset": 0.0, "uneven": True, "r": 2.0}, 3, 9, {},
                   "type 3: wide paper at the faces, three inner lines"),
    "t3_wide": (5, {"k": 3, "wide": 1.8}, 3, 10, {}, "type 3 wider than its thin wall: a box out past both faces"),
    "t3_joints_lines": (10, {"k": 3, "mull": 3.0}, 3, 11, {}, "type 3, joints: two close lines across"),
    "t3_joints_box": (10, {"k": 3, "mull": 3.0, "mbox": True}, 3, 12, {}, "type 3, joints: an outlined box across"),
    "posts_four": (10, {"k": 3}, 3, 13, {"posts": (4, 1.0)},
                   "windows through posts: four windows, posts as long as the wall is thick, each window apart"),
    "posts_short": (12, {"k": 4}, 3, 24, {"posts": (3, 0.4)},
                    "windows through posts: three windows, the shortest posts"),
    "t3_band_at_face": (20, {"type": 4, "k": 2, "inset": 0.3, "face": -1}, 3, 14, {},
                       "type 3, a band between the faces across the gap: a band of two pressed to a face, the faces across"),
    "t3_band_blocks": (20, {"type": 4, "k": 3, "inset": 0.3, "face": 0.0, "boss": True}, 3, 15, {},
                        "type 3, a band between the faces across the gap: three lines, ink blocks of the frame at the ends"),
    "t3_band_hollow_blocks": (20, {"type": 4, "k": 3, "inset": 0.3, "face": 0.3, "boss": True, "bhollow": True}, 3, 16, {},
                         "type 3, a band between the faces across the gap: frame blocks as outlined boxes"),
    "t4_no_faces": (20, {"type": 4, "k": 2, "inset": 0.4, "face": 0.0, "rims": False}, 4, 17, {},
                    "type 4: the window sunk into the gap, nothing across it at the wall's level"),
    "t3_band_sill": (20, {"type": 4, "k": 2, "inset": 0.3, "face": 1, "sill": True, "sill_d": 0.4, "sill_over": 0.15}, 3, 18, {},
                "type 3, a band between the faces across the gap: a sill box off one face, past the jambs"),
    "t3_band_sunk": (20, {"type": 4, "k": 2, "inset": 0.3, "face": -1, "sunk": True, "sunk_d": 0.75}, 3, 19, {},
                "type 3, a band between the faces across the gap: the frame sunk into the wall ends"),
    "t3_band_joints": (20, {"type": 4, "k": 3, "inset": 0.3, "face": 0.0, "boss": True, "mull": 3.0, "mbox": True}, 3, 20, {},
                  "type 3, a band between the faces across the gap: joints across the band"),
    "pale": (10, {"k": 3}, 3, 21, {"pale": True}, "a pale window: its lines 40-80 levels under the paper"),
    "grey_wall": (10, {"k": 3}, 3, 22, {"wall": 150},
                  "on a grey wall: the lines in the wall's tone, capped under the paper"),
    "balcony": (12, {"k": 3}, 3, 23, {"balcony": True},
                "a balcony outline off the outer face: no window, unlabelled"),
}


def draw_case(name):
    """-> (the image of the case, [the label polygon of each window])"""
    t, over, typ, seed = CASES[name][:4]
    extra = CASES[name][4]
    look = dict(BASE, **over)
    rnd = random.Random(f"windows:{seed}")
    ink = extra.get("wall", 0)
    h = 110 if extra.get("balcony") else H
    y = h - 24.0 if extra.get("balcony") else h / 2  # a balcony stands out front: room above the wall
    a, b = (A + 30, B - 30) if extra.get("balcony") else (A, B)
    if extra.get("pale"):
        sp._PALE_SHARE = 1.0
    img = np.full((h, W), 255, np.uint8)
    wl = sp.Wall((0.0, y), (float(W), y), float(t))
    n, post = extra.get("posts", (1, 0.0))
    post = max(sp.WIN_POST_MIN, post * t) if n > 1 else 0.0
    L = (b - a - (n - 1) * post) / n
    gaps = [(a + j * (L + post), a + j * (L + post) + L) for j in range(n)]
    wl.cuts = [(g0, g1, "window", 0, 0) for g0, g1 in gaps]
    ends = [0.0] + [x for g in gaps for x in g] + [float(W)]
    for s0, s1 in zip(ends[::2], ends[1::2]):  # the wall: its ends and the posts
        cv2.fillPoly(img, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1))], ink, cv2.LINE_AA)
    band = sp.window_band(float(t), look)
    wl.win = {g: band for g in gaps}
    got = sp.window_type(float(t), look, band)
    if got != typ:  # a look with no room falls to another type
        raise RuntimeError(f"{name}: drawn as type {got}, not {typ}")
    for g0, g1 in gaps:
        sp.draw_window(img, wl, g0, g1, ink, rnd, look, band)
    if extra.get("balcony"):
        poly = [(0.0, y), (float(W), y), (float(W), float(h)), (0.0, float(h))]  # the plan: below the wall
        sp.draw_balcony(img, wl, a, b, ink, rnd, poly, np.zeros(img.shape, np.uint8))
    return img, [sp.window_label(wl, g0, g1) for g0, g1 in gaps]
