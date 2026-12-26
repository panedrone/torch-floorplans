"""The stand of the openings (tools/training/generator/common/stand.py): every look their spec keeps, drawn by the generator's own draw_opening()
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
    "double_thinnest": ("double", 5, 90, 3, "the thinnest wall that holds the double line (5 px; thinner: an empty passage)"),
    "double_thin": ("double", 8, 90, 4, "a thin wall: a dashed line on each face, the drawing's thin line"),
    "double_middle": ("double", 10, 90, 5, "a middle wall: a dashed line on each face, the same thin line"),
    "double_thick": ("double", 20, 90, 7, "a thick wall: the dashes as thin as in any wall"),
    "short": ("double", 8, 60, 8, "a short gap: the drawing's dashes, never shortened"),
    "long": ("double", 12, 180, 9, "a long gap"),
    "pale": ("double", 10, 90, 5, "the plan's pale lines (the author, 2026-12-25: P_OPEN_PALE), the real openings' median tone"),
    "dots": ("double", 10, 90, 5, "the plan's dots, 1-2 px (the author, 2026-12-25: P_OPEN_DOTS)"),
    "dots_pale": ("double", 10, 90, 6, "dots and pale, as many real openings are"),
}
PALE = {"pale": 168, "dots_pale": 168}  # the case's pale tone (OPEN_PALE)
DOTS = ("dots", "dots_pale")  # the cases dotted (P_OPEN_DOTS)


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
        sp._OPEN_DASH.clear()  # the case's own pitch, thrown by its dice
        sp._OPEN_PALE[:] = [PALE[name]] if name in PALE else []  # the ink, but where the case is pale
        sp._OPEN_DOTS[:] = [True] if name in DOTS else []
        sp.draw_opening(img, wl, a, b, 0, random.Random(f"openings:{seed}"), sub=brush)
        label = sp.opening_label(wl, a, b)  # the plan's own label (R64, R102)
    finally:
        sp._TSCALE = keep
    return img, [label]
