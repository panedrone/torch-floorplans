"""
=== panedrone: docs/adr/0020 -- a predicted object is the polygon of its mask: four clean corners for a rectangle (a
tilted one too), the step or the splay of a figured gap kept, the outline close to the mask.

    python -m unittest tests.test_mask_poly
"""
import os
import sys
import unittest

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import plan_io  # noqa: E402


def filled(pts, shape=(400, 400)):
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.round(np.float32(pts)).astype(np.int32)], 1)
    return m


def iou(m, poly):
    p = filled(np.asarray(poly, np.float32).reshape(-1, 2), m.shape)
    return (m & p).sum() / max(1, (m | p).sum())


class TestMaskPoly(unittest.TestCase):
    def test_empty(self):
        self.assertIsNone(plan_io.mask_poly(np.zeros((50, 50), bool)))

    def test_rectangles_are_four_corners(self):
        rnd = np.random.default_rng(0)
        for i in range(30):
            c, w, t, ang = rnd.uniform(150, 250, 2), rnd.uniform(60, 300), rnd.uniform(4, 30), rnd.uniform(0, 180)
            m = filled(cv2.boxPoints(((c[0], c[1]), (w, t), ang)))
            p = plan_io.mask_poly(m > 0)
            with self.subTest(i=i):
                self.assertEqual(len(p), 8)
                cn = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea)
                old = cv2.boxPoints(cv2.minAreaRect(cn)).reshape(-1)  # the rectangle of before, as it was
                np.testing.assert_allclose(p, old)

    def test_steps_and_splays_are_kept(self):
        for t in (10, 16, 24):
            for splay in (False, True):
                # a wall piece along x, 200 long, with a niche at its right end on the bottom face
                e, q = 0.8 * t, 0.45 * t
                top, bot = 100.0, 100.0 + t
                pts = [(50, top), (250, top), (250, top + q)] + \
                    ([(250 - e, bot)] if splay else [(250 - e, top + q), (250 - e, bot)]) + [(50, bot)]
                m = filled(pts)
                p = plan_io.mask_poly(m > 0)
                with self.subTest(t=t, splay=splay):
                    self.assertGreater(len(p) // 2, 4, "the niche is lost")
                    self.assertLessEqual(len(p) // 2, 8)
                    self.assertGreater(iou(m, p), 0.92)
                    box = cv2.boxPoints(cv2.minAreaRect(np.argwhere(m > 0)[:, ::-1].astype(np.float32))).reshape(-1)
                    self.assertGreater(iou(m, p), iou(m, box), "no closer to the mask than its rectangle")


if __name__ == "__main__":
    unittest.main()


class TestPolygonForDoorsOnly(unittest.TestCase):
    """docs/adr/0021: what the backend gives out -- the polygon for a swing or folding door, the rectangle for every other
    class (a double door too, 2026-12-10)"""

    def test_by_class(self):
        # a stepped strip: the snake of a sliding door, or a window band with a step
        m = filled([(50, 100), (150, 100), (150, 106), (250, 106), (250, 116), (150, 116), (150, 110), (50, 110)])
        cn = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea)
        box = cv2.boxPoints(cv2.minAreaRect(cn)).reshape(-1)
        for cls in ("wall", "window", "opening", "door-s", "door2"):
            with self.subTest(cls=cls):
                np.testing.assert_allclose(plan_io.mask_poly(m > 0, cls), box)
        for cls in ("door", "door-f"):
            with self.subTest(cls=cls):
                self.assertGreater(len(plan_io.mask_poly(m > 0, cls)) // 2, 4, "a door keeps its polygon")
        self.assertGreater(len(plan_io.mask_poly(m > 0)) // 2, 4, "no class (labels, measures): the polygon")

    def test_fireplace_by_its_silhouette(self):
        """docs/adr/0021 amended 2026-12-17: a fireplace is given out by its contour -- the breast against the wall,
        the narrower hearth in front -- not by the rectangle round both"""
        m = filled([(100, 100), (220, 100), (220, 130), (200, 130), (200, 160), (120, 160), (120, 130), (100, 130)])
        p = plan_io.mask_poly(m > 0, "fireplace")
        self.assertGreater(len(p) // 2, 4, "the step between the breast and the hearth kept")
        self.assertGreater(iou(m, p), 0.95)
