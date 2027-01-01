"""The stand of the sliding doors (tools/training/generator/common/stand.py): every slider brush of the spec ("The brushes in numbers", docs/adr/0043)
drawn by the generator's own draw_sliding() in a fixed gap of a fixed wall, its brush, leaves and texture forced. The
sheet: docs/specs/simulator/images/sliding_doors/stand.png, under "The stand" of the spec."""
import random

import cv2
import numpy as np

import synth_plans as sp

IMAGES = "sliding_doors"
W, H = 300, 80  # a case: a wall across the middle, the gap in its middle

# name: (brush, (leaf px, tracks, texture), wall thickness, style, seed, the sunk band's place, what it is)
CASES = {
    "snake_outline": ("snake", (4.0, 2, "outline"), 14, 0, 2, None, "the snake on two tracks, outlined (14 px: 4 px leaves)"),
    "snake_grey": ("snake", (3.0, 2, "grey"), 12, 0, 3, None, "the snake on two tracks, filled grey"),
    "slid": ("slid", (4.0, 1, "outline"), 12, 0, 5, None, "a leaf slid past the jamb along a face"),
    "sunk_middle": ("sunk", (4.0, 2, "outline"), 22, 0, 6, 0.5, "a thick wall: the thin snake sunk in the middle"),
    "sunk_face": ("sunk", (3.0, 2, "grey"), 22, 0, 7, 0.0, "a thick wall: the thin snake by a face"),
    "wide_two": ("wide", (4.0, 2, "outline"), 22, 0, 9, None, "a thick outer wall: wide door on two tracks"),
    "wardrobe": ("snake", (3.0, 2, "grey"), 12, 3, 11, None, "a wardrobe slider with its name"),
    "halves": ("halves", (1.0, 2, "ink"), 6, 0, 12, None, "a thin wall: two hair leaves about the axis, overlapping"),
    "halves_2px": ("halves", (2.0, 2, "ink"), 8, 0, 13, None, "a thin wall: two leaves of 2 px about the axis"),
    "snake_real": ("snake", (4.0, 2, "outline"), 14, 0, 2, None, "the snake, its leaves real (ADR 0074): grey lines"),
    "snake_real_dark": ("snake", (3.0, 2, "outline"), 12, 0, 3, None, "the snake, its leaves real: dark lines"),
    "wide_real": ("wide", (4.0, 2, "outline"), 22, 0, 9, None, "the wide door, its leaves real: pale lines"),
}
REAL = {"snake_real": 13, "snake_real_dark": 26, "wide_real": 0}  # the case's drawing of real
# leaves (slide_leaves.json, ADR 0074); the rest by the formulas


def draw_case(name):
    """-> (the image of the case, [its label polygon])"""
    brush, way, t, style, seed, at_ = CASES[name][:6]
    keep = sp._TSCALE
    sp._TSCALE = 1.0  # the stand's px are the network's input's
    sp._SLIDE_REAL[:] = [REAL[name]] if name in REAL else []  # the formulas, but where the case's leaves are real
    try:
        img = np.full((H, W), 255, np.uint8)
        wl = sp.Wall((0.0, H / 2), (float(W), H / 2), float(t))
        a, b = 105.0, 195.0
        wl.cuts = [(a, b, "door-s", 0, style)]
        for s0, s1 in ((0.0, a), (b, float(W))):
            cv2.fillPoly(img, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1))], 0, cv2.LINE_AA)
        wl.slide = {(a, b): sp.draw_sliding(img, wl, a, b, style, 0, random.Random(f"sliding:{seed}"), sub=brush,
                                            way=way, at_=at_)}
        label = sp.slide_label(wl, a, b)  # the plan's own label (R67, R102)
    finally:
        sp._TSCALE = keep
        sp._SLIDE_REAL[:] = []
    return img, [label]
