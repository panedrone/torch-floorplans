"""The stand of the openings (tools/training/generator/common/stand.py): every look their spec keeps, drawn by the generator's own draw_opening()
in a fixed gap of a fixed wall, by its brush (docs/adr/0043, spec_simulator_openings "The brushes"); the label by
opening_label(), the plan's own (R64, R102); a chain of openings through posts (docs/adr/0102) in a wall of fixed
pieces. The sheet:
docs/specs/simulator/images/openings/stand.png, under "The stand" of the spec."""
import random

import cv2
import numpy as np

import synth_plans as sp

IMAGES = "openings"
W, H = 300, 72  # a case: a wall across the middle, the gap in its middle

# name: (opening brush, wall thickness, gap length, seed, what it is) -- the stand's px are the network's input's;
# a chain: in place of the gap's length the pieces along the wall, post, opening, post, ... (None: the wall runs on
# to the edge of the picture), centred
CASES = {
    # the opening of one dashed line, back 2026-12-28 (docs/adr/0091), approved by the author the same day
    "axis_thin": ("axis", 4, 90, 1, "a thin wall: one dashed line on the axis"),
    "face_middle": ("face", 12, 90, 6, "a middle wall: one dashed line on a face"),
    "axis_thick": ("axis", 20, 90, 2, "a thick wall: one dashed line on the axis"),
    "double_thinnest": ("double", 5, 90, 3, "the thinnest wall that holds the double line (5 px; thinner: one line)"),
    "double_thin": ("double", 8, 90, 4, "a thin wall: a dashed line on each face, the drawing's thin line"),
    "double_middle": ("double", 10, 90, 5, "a middle wall: a dashed line on each face, the same thin line"),
    "double_thick": ("double", 20, 90, 7, "a thick wall: the dashes as thin as in any wall"),
    "short": ("double", 8, 60, 8, "a short gap: the drawing's dashes, never shortened"),
    "long": ("double", 12, 180, 9, "a long gap"),
    # openings from post to post, in a chain (the author, 2026-12-29, docs/adr/0102)
    "chain_two": ("double", 12, (None, 100, 16, 100, None), 10, "a chain: two openings through a post, the wall on"),
    "chain_posts": ("axis", 8, (12, 108, 10, 108, 12), 11, "a chain: the wall left as three posts, no wall between"),
    "chain_three": ("face", 10, (12, 76, 14, 76, 12, 76, 12), 12, "a chain of three: a line on a face, post to post"),
}  # ~~pale, dots, dots_pale~~ (2026-12-25; withdrawn by the author 2026-12-26 with P_OPEN_PALE and P_OPEN_DOTS)


def draw_case(name):
    """-> (the image of the case, [its label polygons], none for one dashed line)"""
    brush, t, L, seed = CASES[name][:4]
    keep = sp._TSCALE
    sp._TSCALE = 1.0
    try:
        img = np.full((H, W), 255, np.uint8)
        wl = sp.Wall((0.0, H / 2), (float(W), H / 2), float(t))
        if isinstance(L, tuple):  # a chain: post, opening, post, ...
            inner = sum(L[1:-1])
            x = (W - inner) / 2
            solid = [(0.0 if L[0] is None else x - L[0], x)]
            gaps = []
            for k, v in enumerate(L[1:-1]):
                if k % 2 == 0:
                    gaps.append((x, x + v))
                else:
                    solid.append((x, x + v))
                x += v
            solid.append((x, float(W) if L[-1] is None else x + L[-1]))
        else:
            a = (W - L) / 2
            gaps, solid = [(a, a + L)], [(0.0, a), (a + L, float(W))]
        wl.cuts = [(a, b, "opening", 0, 0) for a, b in gaps]
        if len(gaps) > 1:
            wl.chain = {"cuts": list(wl.cuts), "face": None}  # as open_chain() leaves it: one face along the chain
        for s0, s1 in solid:
            cv2.fillPoly(img, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1))], 0, cv2.LINE_AA)
        sp._OPEN_DASH.clear()  # the case's own pitch, thrown by its dice
        rnd = random.Random(f"openings:{seed}")
        for a, b in gaps:
            sp.draw_opening(img, wl, a, b, 0, rnd, sub=brush)
        labels = [sp.opening_label(wl, a, b) for a, b in gaps  # the plan's own label (R64, R102)
                  if sp.open_lines(wl, a, b) == 2]  # one dashed line has none (docs/adr/0109)
    finally:
        sp._TSCALE = keep
    return img, labels
