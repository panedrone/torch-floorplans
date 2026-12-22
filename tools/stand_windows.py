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
        "dash": False, "knot": 0.0, "wide": 0.0, "pale": 60.0, "ink": 1, "balcony": False}

# name: (wall thickness, the look (over BASE), the type it is drawn as, seed, extra, what it is); extra:
# "wall": the walls' tone (else 0), "pale": the plan draws its windows pale, "balcony": an outline off its face,
# "posts": (windows, post in thicknesses): a row of windows through posts in the gap
CASES = {
    "t1_bar": (20, {"type": 1, "thick": True, "knots": False}, 1, 1, {"wall": 150},
               "the faces and a dark bar between: type 3 since 2026-12-21, one label face to face (t1_knots out 2026-12-20: A9 is type 3)"),
    "t2_thin": (5, {"type": 2, "k": 2}, 2, 3, {}, "type 2: two lines at the faces, a thin wall only"),
    "t3_three": (10, {"k": 3}, 3, 4, {}, "type 3: three equal lines, flush"),
    "t3_four": (12, {"k": 4}, 3, 5, {}, "type 3: four equal lines"),
    "t3_five": (14, {"k": 5}, 3, 6, {}, "type 3: five equal lines"),
    "t3_ends": (10, {"k": 3, "ends": True}, 3, 7, {}, "type 3: lines across the band at its ends"),
    "t3_uneven2": (24, {"k": 2, "inset": 0.0, "uneven": True, "r": 1.25}, 3, 8, {},
                   "type 3: wide paper at the faces, two inner lines"),
    "t3_uneven3": (24, {"k": 3, "inset": 0.0, "uneven": True, "r": 1.5}, 3, 9, {},
                   "type 3: wide paper at the faces, three inner lines"),
    "t3_wide": (5, {"k": 3, "wide": 1.8}, 3, 10, {}, "type 3 wider than its thin wall: a box out past both faces"),
    "t2_wide": (5, {"type": 2, "k": 2, "wide": 1.8}, 2, 33, {}, "type 2 wider than its thin wall: two lines out past "
                "both faces, labelled face to face of the box (the author, 2026-12-21)"),
    "t2_wide1": (5, {"type": 2, "k": 2, "wide": 1.8, "wside": 1}, 2, 34, {}, "type 2 wider than its thin wall: two "
                 "lines out past one face alone, labelled face to face of the box (the author, 2026-12-21)"),
    "t2_wide_frame": (5, {"type": 2, "k": 2, "wide": 1.8, "wside": 1, "ends": True}, 2, 35, {}, "type 2 wider than its "
                      "thin wall, out past one face, closed by a frame: lines across its ends (the author, 2026-12-21)"),
    "posts_four": (10, {"k": 3}, 3, 13, {"posts": (4, 1.0)},
                   "windows through posts: four windows, posts as long as the wall is thick, each window apart"),
    "posts_short": (12, {"k": 4}, 3, 24, {"posts": (3, 0.4)},
                    "windows through posts: three windows, the shortest posts"),
    "t1_bar_sq": (20, {"type": 1, "thick": True, "knots": False, "sq": 2.0, "sqk": 0.7}, 1, 31, {},
                  "the faces and a dark bar between with type 3's small squares on it (2026-12-21, the author's crop)"),
    "t3_joints_line": (12, {"k": 3, "joints": 2, "jkind": "line"}, 3, 27, {},
                       "type 3: two joints across, a line face to face; the whole span one label (2026-12-21)"),
    "t3_joints_ticks": (14, {"k": 4, "joints": 2, "jkind": "ticks"}, 3, 28, {},
                        "type 3: two joints, a pair of ticks across the inner lines; the whole span one label"),
    "t3_spread4": (24, {"k": 4, "spread": [0.2, 0.5, 0.3]}, 3, 29, {},
                   "type 3: four lines at random steps, each half the even step at least -- no cluster (2026-12-21)"),
    "t3_spread5": (30, {"k": 5, "spread": [0.13, 0.37, 0.2, 0.3]}, 3, 30, {},
                   "type 3: five lines at random steps, the narrowest still apart (2026-12-21)"),
    "t5_cluster": (18, {"type": 5, "k": 3, "face": 0.0, "inset": 0.0, "rims": True, "boss": True,
                        "glass": 0.5}, 5, 25, {},
                   "type 5: a cluster of three lines between the faces drawn across, frame blocks, grey glass; the cluster labelled"),
    "t5_three": (22, {"type": 5, "k": 3, "face": -0.6, "inset": 0.0, "rims": True}, 5, 26, {},
                 "type 5: a cluster of three lines off the middle, bare; the cluster labelled"),
    "t4_no_faces": (20, {"type": 4, "k": 2, "inset": 0.4, "face": 0.0, "rims": False}, 4, 17, {},
                    "type 4: the window sunk into the gap, nothing across it at the wall's level"),
    "t3_band_sill": (14, {"type": 4, "k": 2, "inset": 0.5, "face": -1, "sill": True, "sill_d": 0.4, "sill_over": 0.15}, 3, 18, {},
                "type 3, a band between the faces across the gap: a sill box off one face, past the jambs"),
    "t3_band_sunk": (14, {"type": 4, "k": 2, "inset": 0.5, "face": -1, "sunk": True, "sunk_d": 0.75}, 3, 19, {},
                "type 3, a band between the faces across the gap: the frame sunk into the wall ends"),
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
    return img, [p for g0, g1 in gaps for p in sp.window_labels(wl, g0, g1)]
