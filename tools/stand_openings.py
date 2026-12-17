"""The stand of the openings (tools/stand.py): every look their spec keeps, drawn by the generator's own draw_opening()
in a fixed gap of a fixed wall, single or double and the single one's place chosen by the recipe's own constants (a
one-hot share); the label by opening_label(), the plan's own (R64, R102). The sheet:
docs/specs/simulator/images/openings/stand.png, under "The stand" of the spec."""
import random

import cv2
import numpy as np

import synth_plans as sp

IMAGES = "openings"
W, H = 300, 64  # a case: a wall across the middle, the gap in its middle

# name: (lines: "axis" / "face" / "double", wall thickness, gap length, seed, what it is)
CASES = {
    "single_axis": ("axis", 10, 90, 1, "a single dashed line along the axis"),
    "single_face": ("face", 10, 90, 2, "a single dashed line along a face"),
    "double": ("double", 10, 90, 3, "a double dashed line, along both faces"),
    "double_thin_wall": ("double", 4, 90, 4, "a double dashed line in a wall of 4 px"),
    "double_thick_wall": ("double", 20, 90, 5, "a double dashed line in a wall of 20 px"),
    "single_short": ("axis", 10, 24, 6, "a single line in a short gap: its dashes drawn shorter"),
    "double_long": ("double", 12, 180, 7, "a double line in a long gap"),
}


def draw_case(name):
    """-> (the image of the case, [its label polygon])"""
    lines, t, L, seed = CASES[name][:4]
    keep = sp.OPEN_SINGLE, sp.OPEN_SINGLE_AXIS
    sp.OPEN_SINGLE = 0.0 if lines == "double" else 1.0
    sp.OPEN_SINGLE_AXIS = 1.0 if lines == "axis" else 0.0
    try:
        img = np.full((H, W), 255, np.uint8)
        wl = sp.Wall((0.0, H / 2), (float(W), H / 2), float(t))
        a = (W - L) / 2
        b = a + L
        wl.cuts = [(a, b, "opening", 0, 0)]
        for s0, s1 in ((0.0, a), (b, float(W))):
            cv2.fillPoly(img, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1))], 0, cv2.LINE_AA)
        sp.draw_opening(img, wl, a, b, 0, random.Random(f"openings:{seed}"))
        label = sp.opening_label(wl, a, b)  # the plan's own label (R64, R102)
    finally:
        sp.OPEN_SINGLE, sp.OPEN_SINGLE_AXIS = keep
    return img, [label]
