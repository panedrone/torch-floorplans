"""spec_simulator_windows_from_pictures, the label of a window with a sill box (the author, 2026-12-20, M02; was
2026-12-17: across to the sill's outer line): strictly a rectangle, along from reveal to reveal, across face to face
of the wall -- the sill box no part of it"""
import random
import unittest

import numpy as np

from micro import sp, wall, draw, run_along  # noqa: E402

A, B = 160.0, 240.0


class TestSillLabel(unittest.TestCase):
    def test_rectangle_reveal_to_reveal_face_to_face(self):
        rnd = random.Random(4)
        seen = 0
        for i in range(5000):  # the band with the faces across 0.05 of the looks since 2026-12-21 (the types a quarter each; 1200, 800 before)
            look = sp.window_look(rnd)
            if look["type"] != 4:
                continue
            look = dict(look, sill=True, rims=True, sunk=False, sill_d=rnd.uniform(0.2, 0.6), sill_over=0.2,
                        brush=False, pair=False)  # the formulas, no pair
            t = rnd.uniform(12.0, 30.0)
            wl = wall(t, [(A, B, "window", 0, 0)])
            draw(wl, i, window_look=look)
            box = getattr(wl, "sillbox", {}).get((A, B))
            if box is None:
                continue
            seen += 1
            pts = np.float64(sp.window_label(wl, A, B))
            with self.subTest(i=i, t=round(t, 1)):
                self.assertEqual(len(pts), 4, "a rectangle")
                s0, s1 = run_along(wl, pts)
                self.assertAlmostEqual(s0, A, delta=1e-6)
                self.assertAlmostEqual(s1, B, delta=1e-6)
                o = np.float64(sp.at(wl.p0, wl.p1, 0.0, 0.0))
                nrm = np.float64(sp.at(wl.p0, wl.p1, 0.0, 1.0)) - o  # the wall's normal as at() lays it
                across = sorted(set(round(float((p - o) @ nrm), 6) for p in pts))
                self.assertEqual(len(across), 2)
                self.assertEqual(across, [round(-t / 2, 6), round(t / 2, 6)], "face to face of the wall")
        self.assertGreater(seen, 20)


if __name__ == "__main__":
    unittest.main()
