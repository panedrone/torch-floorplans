"""The stand of the sliding doors (tools/stand.py): every look their spec keeps, drawn by the generator's own
draw_sliding() in a fixed gap of a fixed wall, its subtype and texture chosen by the recipe's own constants (a one-hot
weight). The sheet: docs/specs/simulator/images/sliding_doors/stand.png, under "The stand" of the spec."""
import random

import cv2
import numpy as np

import synth_plans as sp

IMAGES = "sliding_doors"
W, H = 300, 64  # a case: a wall across the middle, the gap in its middle (room beside it for a pocket)

# name: (subtype, texture index of SLIDE_TEX_W, wall thickness, style, seed, what it is)
CASES = {
    "snake_outline": ("snake", 0, 12, 0, 1, "snake, leaves outlined"),
    "snake_grey": ("snake", 1, 12, 0, 2, "snake, leaves filled grey"),
    "snake_ink": ("snake", 2, 12, 0, 3, "snake, leaves filled with the ink"),
    "snake_thin_wall": ("snake", 0, 11, 0, 6, "snake in the thinnest wall that holds it (11 px)"),
    "step": ("step", 0, 12, 0, 7, "stepped line"),
    "mirror": ("mirror", 0, 12, 0, 8, "symmetric, four leaves"),
    "face": ("face", 0, 10, 0, 9, "on the face of the wall"),
    "pocket": ("pocket", 0, 12, 0, 10, "pocket: the leaf into a slot, pulled out over a part of the gap"),
    "slid": ("slid", 0, 10, 0, 12, "a thin leaf slid open, off one face"),
    "slid_thin_wall": ("slid", 0, 4, 0, 13, "a thin leaf slid open in a wall of 4 px"),
    "wardrobe": ("snake", 0, 10, 3, 11, "wardrobe slider with its name"),
}


def draw_case(name):
    """-> (the image of the case, [its label polygon])"""
    sub, tex, t, style, seed = CASES[name][:5]
    keep = sp.SLIDE_TEX_W
    sp.SLIDE_TEX_W = tuple(1.0 if i == tex else 0.0 for i in range(len(keep)))
    try:
        img = np.full((H, W), 255, np.uint8)
        wl = sp.Wall((0.0, H / 2), (float(W), H / 2), float(t))
        a, b = 105.0, 195.0
        wl.cuts = [(a, b, "door-s", 0, style)]
        for s0, s1 in ((0.0, a), (b, float(W))):
            cv2.fillPoly(img, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1))], 0, cv2.LINE_AA)
        wl.slide = {(a, b): sp.draw_sliding(img, wl, a, b, style, 0, random.Random(f"sliding:{seed}"), sub=sub)}
        if wl.ssub[(a, b)] != sub:  # the face and the pocket fall back to the snake where they find no room
            raise RuntimeError(f"{name}: drawn as {wl.ssub[(a, b)]}, not {sub}")
        label = sp.slide_label(wl, a, b)  # the plan's own label (R67, R102)
    finally:
        sp.SLIDE_TEX_W = keep
    return img, [label]
