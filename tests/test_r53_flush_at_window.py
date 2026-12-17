"""spec_simulator_furniture R53, besides (the author, 2026-12-17): a piece of any furniture right against a window's
face, inside and outside, no paper between, AT_WIN_FLUSH_ALONG of the window long"""
import random
import unittest

import numpy as np

from micro import sp, wall, W, H  # noqa: E402

A, B = 140.0, 260.0
T = 10.0


class TestFlushAtWindow(unittest.TestCase):
    def setUp(self):
        keys = ("CW", "CH", "PX", "_WLOOK", "_HAIR")
        saved = {k: getattr(sp, k) for k in keys}
        self.addCleanup(lambda: [setattr(sp, k, v) for k, v in saved.items()])
        sp.CW, sp.CH, sp.PX, sp._HAIR = W, H, 0.5, 1
        sp._WLOOK = dict(sp._WLOOK or {}, t_med=T, ink=0)

    def test_right_against_either_face(self):
        """the piece's ink starts on the row next to the face, on both sides; along it as long as asked"""
        for sgn in (-1, 1):
            with self.subTest(side=sgn):
                wl = wall(T, [(A, B, "window", 0, 0)])
                img = np.full((H, W), 255, np.uint8)
                forbid = np.zeros((H, W), np.uint8)
                along = 1.2 * (B - A)
                s0 = (A + B) / 2 - along / 2
                n = sp._piece_at(img, forbid, wl, (A + B) / 2, T / 2, sgn, "wardrobe", along, 26 * sp.PX, 0.0, s0, 0,
                                 random.Random(1))
                self.assertEqual(n, 1)
                face = int(round(H / 2 + sgn * T / 2))
                rows = img[min(face, face + sgn * 2):max(face, face + sgn * 2) + 1, int(A):int(B)]
                self.assertTrue((rows < 128).any(axis=0).mean() > 0.9, "no paper between the piece and the face")
                cols = np.where((img < 128).any(axis=0))[0]
                self.assertAlmostEqual(cols.max() - cols.min() + 1, along, delta=3)

    def test_any_furniture_not_the_classes(self):
        kinds = sp.flush_kinds()
        for k in ("bed", "wardrobe", "desk", "sofa", "nightstand", "toilet", "stairs"):
            self.assertIn(k, kinds)
        for k in ("fireplace", "arc-swing", "arc-free", "stair-arc"):
            self.assertNotIn(k, kinds)

    def test_besides_what_there_is(self):
        """the old pieces stay; the new share is apart, a window may get both"""
        self.assertEqual((sp.AT_WIN_OUT, sp.AT_WIN_TOILET), (0.3, 0.6))
        self.assertEqual((sp.AT_WIN_FLUSH, sp.AT_WIN_FLUSH_ALONG), (0.3, (0.9, 1.4)))


if __name__ == "__main__":
    unittest.main()
