"""The stand of the fireplaces (tools/training/generator/common/stand.py): every look their spec keeps, drawn by the generator's own
fire_look(), draw_fireplace() and fire_label() at a fixed place of a fixed wall, at the scale of the network's input.
The sheet: docs/specs/simulator/images/fireplaces/stand.png, under "The stand" of the spec.

Not here: where fireplaces stand (add_fireplaces(): which walls, the room's side, what they keep off); that is the
plan's."""
import random

import cv2
import numpy as np

import synth_plans as sp

IMAGES = "fireplaces"
W, H = 320, 150  # a case: a wall across the middle, the room below it
A, B = 120.0, 200.0
Y = 55.0

# name: (wall thickness, subtype, the look over the dice, seed, what it is); subtype 0 the block against the face,
# 1 the block astride the wall, 2 the outlined box in the wall's place
CASES = {
    "block_outline": (10, 0, {"hearth": "outline", "tone": 150, "flame": False, "fp": False}, 1,
                      "the block against the face, grey, the hearth outlined (F02)"),
    "block_ink": (10, 0, {"hearth": "outline", "tone": None, "flame": False, "fp": False}, 2,
                  "the block in the walls' ink"),
    "block_no_hearth": (10, 0, {"hearth": "none", "tone": 150, "flame": False, "fp": False}, 3,
                        "the block with no hearth"),
    "block_tiles": (10, 0, {"hearth": "tiles", "rows": 1, "tone": 130, "flame": False, "fp": False}, 4,
                    "the block, a hearth of one row of tiles"),
    "block_fp": (10, 0, {"hearth": "outline", "tone": 150, "flame": False, "fp": True}, 5,
                 "the block with the letters F.P. on the hearth"),
    "block_flame": (10, 0, {"hearth": "none", "tone": None, "flame": True, "fp": False}, 6,
                    "the block with a flame in the firebox"),
    "splay_20": (10, 0, {"hearth": "outline", "tone": 150, "splay": 20.0, "flame": False, "fp": False}, 7,
                 "the firebox's sides splayed 20 degrees"),
    "splay_45": (10, 0, {"hearth": "outline", "tone": 150, "splay": 45.0, "flame": False, "fp": False}, 8,
                 "the firebox's sides splayed 45 degrees"),
    "astride": (10, 1, {"hearth": "outline", "tone": 120, "flame": False, "fp": True}, 9,
                "the block astride the wall, the chimney out (F01): the wall goes on through it"),
    "astride_thin": (5, 1, {"hearth": "none", "tone": 150, "flame": False, "fp": False}, 10,
                     "astride a thin wall, no hearth"),
    "box_tiles": (12, 2, {"hearth": "tiles", "rows": 2, "flame": True, "fp": False}, 11,
                  "the outlined box in the wall's place, two rows of tiles, a flame (F03)"),
    "box_outline": (12, 2, {"hearth": "outline", "flame": False, "fp": False}, 12,
                    "the box with an outlined hearth"),
    "box_bare": (8, 2, {"hearth": "none", "flame": False, "fp": False}, 13,
                 "the box alone in a thinner wall"),
}


def draw_case(name):
    """-> (the image of the case, [the label polygon of the fireplace])"""
    t, sub, over, seed = CASES[name][:4]
    rnd = random.Random(f"fireplaces:{seed}")
    img = np.full((H, W), 255, np.uint8)
    wl = sp.Wall((0.0, Y), (float(W), Y), float(t))
    side = 1  # the room below the wall
    k = sp.fire_look(wl, B - A, sub, rnd)
    k.update(over)
    f = (A, B, side, k)
    gap = sp.fire_gap(wl, f)
    spans = [(0.0, gap[0]), (gap[1], float(W))] if gap else [(0.0, float(W))]
    for s0, s1 in spans:
        cv2.fillPoly(img, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1))], 0, cv2.LINE_AA)
    sp.draw_fireplace(img, wl, f, 0)
    return img, [sp.fire_label(wl, f)]
