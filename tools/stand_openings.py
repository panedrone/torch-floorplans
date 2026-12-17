"""The stand of the openings (tools/stand.py): every look their spec keeps, drawn by the generator's own draw_opening()
in a fixed gap of a fixed wall, by its brush (docs/adr/0043, spec_simulator_openings "The brushes"); the label by
opening_label(), the plan's own (R64, R102). The sheet:
docs/specs/simulator/images/openings/stand.png, under "The stand" of the spec."""
import random

import cv2
import numpy as np

import synth_plans as sp

IMAGES = "openings"
W, H = 300, 72  # a case: a wall across the middle, the gap in its middle

# name: (opening brush, wall thickness, gap length, seed, what it is) -- the stand's px are the network's input's
CASES = {
    "axis_thin": ("axis", 6, 90, 1, "a thin wall: one dashed line on the axis"),
    "face_thin": ("face", 6, 90, 2, "a thin wall: one dashed line on a face"),
    "double_thinnest": ("double", 4, 90, 3, "the thinnest wall: a dashed line on each face"),
    "double_thin": ("double", 8, 90, 4, "a thin wall: a dashed line on each face, 1 px lines"),
    "double_middle": ("double", 10, 90, 5, "a middle wall: a dashed line on each face, 2 px lines"),
    "face_middle": ("face", 12, 90, 6, "a middle wall: one dashed line on a face"),
    "double_thick": ("double", 20, 90, 7, "a thick wall: the dashes as thin as in any wall"),
    "short": ("axis", 6, 30, 8, "a short gap: its dashes drawn shorter, five at least"),
    "long": ("double", 12, 180, 9, "a long gap"),
}


def draw_case(name):
    """-> (the image of the case, [its label polygon])"""
    brush, t, L, seed = CASES[name][:4]
    keep = sp._TSCALE
    sp._TSCALE = 1.0
    try:
        img = np.full((H, W), 255, np.uint8)
        wl = sp.Wall((0.0, H / 2), (float(W), H / 2), float(t))
        a = (W - L) / 2
        b = a + L
        wl.cuts = [(a, b, "opening", 0, 0)]
        for s0, s1 in ((0.0, a), (b, float(W))):
            cv2.fillPoly(img, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1))], 0, cv2.LINE_AA)
        sp.draw_opening(img, wl, a, b, 0, random.Random(f"openings:{seed}"), sub=brush)
        label = sp.opening_label(wl, a, b)  # the plan's own label (R64, R102)
    finally:
        sp._TSCALE = keep
    return img, [label]
