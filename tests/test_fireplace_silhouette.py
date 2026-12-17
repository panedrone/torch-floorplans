"""Fireplaces, "How it is labelled" (spec_simulator_fireplaces): the label is the silhouette of what is drawn, one
micro-scene a point of the rule (docs/adr/0030)."""
import os
import random
import sys
import unittest

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import H, W, sp  # noqa: E402

A, B = 160.0, 240.0


def scene(t, sub, **over):
    """a wall across the strip, a fireplace of the subtype at [A, B] on its room side (below) -> (the ink mask of the
    fireplace alone, the label mask)"""
    wl = sp.Wall((0.0, H / 2), (float(W), H / 2), float(t))
    k = sp.fire_look(wl, B - A, sub, random.Random(sub))
    k.update({"flame": False, "fp": False, **over})
    f = (A, B, 1, k)
    img = np.full((H, W), 255, np.uint8)
    sp.draw_fireplace(img, wl, f, 0)
    wall = np.zeros((H, W), np.uint8)
    cv2.fillPoly(wall, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t))], 1)
    ink = (img < 200) & (wall == 0)  # the wall itself drawn apart; what is inked here is the fireplace's
    lab = np.zeros((H, W), np.uint8)
    cv2.fillPoly(lab, [sp.ipoly(sp.fire_label(wl, f))], 1)
    return ink, lab > 0


class TestFireplaceSilhouette(unittest.TestCase):
    def test_the_ink_inside_the_label(self):
        for sub in (0, 1, 2):
            for hearth in ("none", "outline", "tiles"):
                ink, lab = scene(12, sub, hearth=hearth, tone=150 if sub < 2 else None)
                out = ink & ~cv2.dilate(lab.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
                self.assertEqual(int(out.sum()), 0, (sub, hearth))

    def test_no_paper_beside_a_narrower_breast(self):
        """a hearth wider than the breast: the corners between the wall's face and the hearth stay out"""
        ink, lab = scene(12, 0, hearth="outline", he=10.0, hd=12.0, D=30.0, tone=150)
        y = int(H / 2 + 6 + 15)  # half way down the breast
        self.assertFalse(lab[y, int(A) - 6], "paper left of the breast")
        self.assertFalse(lab[y, int(B) + 6], "paper right of the breast")
        self.assertTrue(lab[y, int((A + B) / 2)])

    def test_no_paper_past_the_box_sides(self):
        """the outlined box: the corners outside its splayed sides stay out"""
        ink, lab = scene(12, 2, hearth="none", box=40.0, inset=20.0, lw=5.0)
        y = int(H / 2 - 6 - 30)  # near the box's back
        self.assertFalse(lab[y, int(A) + 3], "paper outside the left side")
        self.assertFalse(lab[y, int(B) - 3], "paper outside the right side")
        self.assertTrue(lab[y, int((A + B) / 2)])

    def test_the_label_hugs_the_ink(self):
        """the paper in the label is the firebox and the hearth's inside, never a band round the outline"""
        for sub in (0, 1, 2):
            ink, lab = scene(12, sub, hearth="outline", tone=150 if sub < 2 else None)
            rim = lab & ~cv2.erode(lab.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
            covered = rim & cv2.dilate(ink.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
            wall_rim = rim[int(H / 2 - 6):int(H / 2 + 7)]  # the rim along the wall's face is the wall's, not the ink's
            share = covered.sum() / max(1, rim.sum() - wall_rim.sum())
            self.assertGreater(share, 0.8, sub)


if __name__ == "__main__":
    unittest.main()
