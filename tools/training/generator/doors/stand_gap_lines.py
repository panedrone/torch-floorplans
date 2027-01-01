"""The stand of the gate's lines (tools/training/generator/common/stand.py gap_lines): one thin line across a gap,
anywhere across the wall (docs/adr/0103), drawn by the generator's own draw_gap_line(), with no label (docs/adr/0109).
The sheet: docs/specs/simulator/images/gap_lines/stand.png."""
import cv2
import numpy as np

import synth_plans as sp

IMAGES = "gap_lines"
W, H = 300, 72  # a case: a wall across the middle, the gap in its middle

# name: (wall thickness, gap length, the line's place: -1 one face, 1 the other, anything between, what it is)
CASES = {
    "face_out": (12, 140, -1.0, "the line at one face of the wall"),
    "face_in": (12, 140, 1.0, "the line at the other face"),
    "middle": (12, 140, 0.0, "the line in the middle of the wall"),
    "between": (20, 140, 0.45, "a thick wall: the line between the middle and a face"),
    "off_face": (20, 140, -0.75, "a thick wall: the line a step off the face"),
    "narrow": (10, 80, -0.3, "a narrow gap"),
    "wide": (10, 200, 0.6, "a wide gap: a garage front"),
}


def draw_case(name):
    """-> (the image of the case, []: no label)"""
    t, L, side = CASES[name][:3]
    keep = sp._TSCALE
    sp._TSCALE = 1.0
    try:
        img = np.full((H, W), 255, np.uint8)
        wl = sp.Wall((0.0, H / 2), (float(W), H / 2), float(t))
        a, b = (W - L) / 2, (W + L) / 2
        wl.cuts = [(a, b, "empty", side, sp.GAP_LINE)]
        for s0, s1 in ((0.0, a), (b, float(W))):
            cv2.fillPoly(img, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1))], 0, cv2.LINE_AA)
        sp.draw_gap_line(img, wl, a, b, side, 0)
        return img, [pp for kind, pp, _ in sp.annotate([wl]) if kind != "wall"]
    finally:
        sp._TSCALE = keep
