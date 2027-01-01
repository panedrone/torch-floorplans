"""docs/adr/0074, spec_simulator_sliding_doors "The leaves by real profiles": the real leaves' file, the coin a plan
(P_SLIDE_LEAVES of the plans), and a leaf drawn by them keeps its darkest row as drawn."""
import os
import random
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import synth_plans as sp  # noqa: E402


class TestSlideLeaves(unittest.TestCase):
    def test_the_file(self):  # one list a drawing, each leaf 2-8 rows, none paler than SLIDE_PALE_MAX
        d = sp.slide_leaves()
        self.assertGreater(len(d), 10)
        for leaves in d:
            self.assertTrue(leaves)
            for p in leaves:
                self.assertTrue(2 <= len(p) <= 8, p)
                self.assertLessEqual(min(p), sp.SLIDE_PALE_MAX)

    def test_half_the_plans(self):  # the coin a plan, its own dice: about P_SLIDE_LEAVES of the plans
        n = sum(random.Random(f"{k}:slide_leaves").random() < sp.P_SLIDE_LEAVES for k in range(2000))
        self.assertAlmostEqual(n / 2000, sp.P_SLIDE_LEAVES, delta=0.04)

    def test_darkest_row_kept(self):  # a snake drawn by a drawing's leaves: its darkest pixel as dark as its leaf
        keep, real, box = sp._TSCALE, list(sp._SLIDE_REAL), sp.SLIDE_JAMB_BOX
        try:
            sp._TSCALE, sp.SLIDE_JAMB_BOX = 1.0, 0.0  # no jamb squares: their outline is the ink
            for i in range(len(sp.slide_leaves())):
                sp._SLIDE_REAL[:] = [i]
                img = np.full((80, 300), 255, np.uint8)
                wl = sp.Wall((0.0, 40.0), (300.0, 40.0), 14.0)
                wl.cuts = [(105.0, 195.0, "door-s", 0, 0)]
                rnd = random.Random(f"leaves:{i}")
                sp.draw_sliding(img, wl, 105.0, 195.0, 0, 0, rnd, sub="snake", way=(4.0, 2, "outline"))
                darkest = min(min(p) for p in sp.slide_leaves()[i])
                self.assertLessEqual(int(img[:, 110:190].min()), max(p for p in [min(q) for q in sp.slide_leaves()[i]]) + 2,
                                     f"drawing {i}: the leaves paled")
                self.assertGreaterEqual(int(img[:, 110:190].min()), darkest - 2)
        finally:
            sp._TSCALE, sp.SLIDE_JAMB_BOX = keep, box
            sp._SLIDE_REAL[:] = real


if __name__ == "__main__":
    unittest.main()
