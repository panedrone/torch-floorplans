"""R95 (spec_simulator_walls): stripes in the grey walls, one micro-scene a point of the rule (docs/adr/0030)."""
import math
import os
import sys
import unittest

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402

H, W = 200, 300


def scene(walls, style="grey", tone=140, kind="along", pitch=None, tscale=1.0, seed=0):
    """the walls filled in one group of the style, then striped by stripe_walls() with the kind one-hot ->
    (the image before, after, the group's mask)"""
    img = np.full((H, W), 255, np.uint8)
    mask = np.zeros((H, W), np.uint8)
    for wl in walls:
        cv2.fillPoly(mask, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
    sp.draw_wall_style(img, mask, style, 0, None, walls, tone)
    before = img.copy()
    keep = sp.STRIPE_KIND_W, sp._STRIPES, sp._TSCALE, sp.STRIPE_PITCH
    sp.STRIPE_KIND_W = tuple(float(k == kind) for k in sp.STRIPE_KINDS)
    sp._STRIPES, sp._TSCALE = f"r95:{seed}", tscale
    if pitch:
        sp.STRIPE_PITCH = (pitch, pitch)
    try:
        sp.stripe_walls(img, walls, [(mask, style)], [None if style == "solid" else tone])
    finally:
        sp.STRIPE_KIND_W, sp._STRIPES, sp._TSCALE, sp.STRIPE_PITCH = keep
    return before, img, mask


def across(t=40):
    return sp.Wall((20.0, 100.0), (280.0, 100.0), float(t))


class TestR95StripedWalls(unittest.TestCase):
    def test_r95_half_none_half_diagonal(self):
        """2026-12-17 (docs/adr/0051): no lengthwise stripes; half the plans smooth, half at 45 degrees"""
        self.assertEqual(sp.STRIPE_KINDS, ("none", "along", "diagonal"))
        self.assertEqual(dict(zip(sp.STRIPE_KINDS, sp.STRIPE_KIND_W)), {"none": 1, "along": 0, "diagonal": 1})

    def test_r95_none_leaves_the_wall_smooth(self):
        before, after, _ = scene([across()], kind="none")
        self.assertTrue((before == after).all())

    def test_r95_along_runs_with_the_wall(self):
        _, img, _ = scene([across()], kind="along")
        body = img[85:116, 40:260].astype(int)  # inside the wall, off its ends
        self.assertGreater(np.ptp(body[:, 0]), 5)  # striped across the wall
        self.assertTrue((np.ptp(body, axis=1) <= 1).all())  # every row one tone along it

    def test_r95_diagonal_at_45_degrees(self):
        _, img, _ = scene([across()], kind="diagonal", seed=1)
        body = img[85:116, 40:260].astype(int)
        self.assertGreater(np.ptp(body[5]), 5)  # varies along a row too
        d = body[3:, 3:] - body[:-3, :-3]  # constant along the 45-degree way (down and right on the sheet)
        self.assertLessEqual(np.abs(d).max(), 2)

    def test_r95_depth_6_to_40_under_the_fill(self):
        for seed in range(20):
            _, img, mask = scene([across()], tone=150, seed=seed)
            v = img[mask > 0].astype(int)
            self.assertLessEqual(v.max(), 150)
            self.assertGreaterEqual(v.min(), 150 - 40)
            self.assertLessEqual(v.min(), 150 - 6 + 1)

    def test_r95_pitch_at_the_network_input(self):
        for tscale, period in ((1.0, 6), (0.5, 12)):
            _, img, _ = scene([across(t=60)], kind="along", pitch=6.0, tscale=tscale)
            col = img[72:129, 150].astype(int)
            dark = [i for i in range(1, len(col) - 1) if col[i] < col.max() - 3 and col[i] <= col[i - 1] and col[i] < col[i + 1]]
            self.assertGreater(len(dark), 2)
            gaps = np.diff(dark)
            self.assertTrue((np.abs(gaps - period) <= 1).all(), (tscale, gaps))

    def test_r95_never_on_the_frame(self):
        before, after, mask = scene([across()], style="grey-framed", tone=190)
        frame = before == 0
        self.assertTrue(frame.any())
        self.assertTrue((after[frame] == 0).all())
        self.assertTrue((after[(mask > 0) & ~frame] < 190).any())

    def test_r95_never_on_a_solid_wall(self):
        before, after, _ = scene([across()], style="solid")
        self.assertTrue((before == after).all())

    def test_r95_diagonal_never_on_a_pillar(self):
        pl = sp.Wall((140.0, 100.0), (160.0, 100.0), 20.0)
        pl.pillar = True
        before, after, _ = scene([pl], kind="diagonal")
        self.assertTrue((before == after).all())
        _, after, _ = scene([pl], kind="along")
        self.assertFalse((before == after).all())  # the lengthwise ones go on pillars

    def test_r95_diagonal_never_on_a_tilted_wall(self):
        a = math.radians(30.0)
        wl = sp.Wall((40.0, 40.0), (40.0 + 200 * math.cos(a), 40.0 + 200 * math.sin(a)), 30.0)
        before, after, _ = scene([wl], kind="diagonal")
        self.assertTrue((before == after).all())
        _, after, _ = scene([wl], kind="along")
        self.assertFalse((before == after).all())
        a = math.radians(2.0)  # within STRIPE_TILT: not tilted
        wl = sp.Wall((40.0, 100.0), (40.0 + 200 * math.cos(a), 100.0 + 200 * math.sin(a)), 30.0)
        before, after, _ = scene([wl], kind="diagonal")
        self.assertFalse((before == after).all())

    def test_r95_a_joint_striped_once(self):
        top = sp.Wall((20.0, 60.0), (280.0, 60.0), 30.0, e0=15.0, e1=15.0)
        down = sp.Wall((150.0, 75.0), (150.0, 190.0), 30.0)
        _, img, _ = scene([top, down], kind="along")
        joint = img[46:75, 136:165].astype(int)  # the T's square, inside the top wall
        self.assertTrue((np.ptp(joint, axis=1) <= 1).all())  # striped by the wall across alone

    def test_r95_labels_unchanged(self):
        wl = across()
        before = [pp for k, pp, _ in sp.annotate([wl]) if k == "wall"]
        scene([wl], kind="along")
        self.assertEqual(before, [pp for k, pp, _ in sp.annotate([wl]) if k == "wall"])


if __name__ == "__main__":
    unittest.main()
