"""spec_simulator_windows, the label of a window with a sill box (the author, 2026-12-17): strictly a rectangle, along
the gap's own bounds (jamb to jamb), across from the window's far line to the sill's outer line"""
import random
import unittest

import numpy as np

from micro import sp, wall, draw, run_along  # noqa: E402

A, B = 160.0, 240.0


class TestSillLabel(unittest.TestCase):
    def test_rectangle_jamb_to_jamb_far_line_to_sill(self):
        rnd = random.Random(4)
        seen = 0
        for i in range(300):
            look = sp.window_look(rnd)
            if look["type"] != 4:
                continue
            look = dict(look, sill=True, rims=True, sunk=False, sill_d=rnd.uniform(0.2, 0.6), sill_over=0.2)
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
                sg, q = box[0], box[1]
                o = np.float64(sp.at(wl.p0, wl.p1, 0.0, 0.0))
                nrm = np.float64(sp.at(wl.p0, wl.p1, 0.0, 1.0)) - o  # the wall's normal as at() lays it
                across = sorted(set(round(float((p - o) @ nrm), 6) for p in pts))
                self.assertEqual(len(across), 2)
                far = -t / 2 if q > 0 else t / 2
                self.assertIn(round(far, 6), [round(v, 6) for v in across], "the far line")
                self.assertIn(round(q, 6), [round(v, 6) for v in across], "the sill's line")
        self.assertGreater(seen, 20)


if __name__ == "__main__":
    unittest.main()
