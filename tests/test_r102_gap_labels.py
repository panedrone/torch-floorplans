"""spec_simulator_plan R102 on micro-scenes (docs/adr/0030): the label of everything that lives in a gap takes a piece
of the wall at each end, 3 px at the network's input (GAP_GRIP) for every class and wall; never past its wall's end,
never past the middle of a pier; the wall's label stays."""
import math
import os
import random
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import micro  # noqa: E402
from micro import sp  # noqa: E402

A, B = 160.0, 240.0  # a gap in the middle of the wall, far from its ends
NO_SILL = {"type": 3, "k": 3, "inset": None, "face": 0, "rims": True, "ends": False, "boss": False, "bhollow": False,
           "sill": False, "sunk": False, "thick": False, "knots": False, "dash": False,
           "wide": 0.0, "balcony": False}
TOL = 1e-3


class TestR102(unittest.TestCase):
    def setUp(self):  # R102 of a sliding door, an opening as drawn when drawn (SLIDE_DRAWN, OPEN_DRAWN off from v101.18)
        self._keep = sp.SLIDE_DRAWN, sp.OPEN_DRAWN, sp.WIN_GROWN
        sp.SLIDE_DRAWN = sp.OPEN_DRAWN = sp.WIN_GROWN = True  # WIN_GROWN off from v101.20: the rule as when on

    def tearDown(self):
        sp.SLIDE_DRAWN, sp.OPEN_DRAWN, sp.WIN_GROWN = self._keep

    def test_windows_alone_keep_to_their_gap(self):
        """the author, 2026-12-17 (v101.20): with WIN_GROWN off a window's label is its gap alone; a door beside it
        in the same wall still takes its piece of the wall"""
        self.assertFalse(self._keep[2], "the generator's own setting: the windows not grown")
        sp.WIN_GROWN = False
        wl = micro.wall(10.0, [(A, B, "window", 0, 0), (300.0, 360.0, "door", 1, 0)])
        micro.draw(wl, 1, window_look={"type": 3, "k": 3, "inset": None, "face": 0, "rims": True, "ends": False,
                                       "boss": False, "bhollow": False, "sill": False, "sunk": False, "thick": False,
                                       "knots": False, "dash": False, "wide": 0.0,
                                       "balcony": False})
        (_, pts), = micro.labels(wl, "window")
        s0, s1 = micro.run_along(wl, pts)
        self.assertAlmostEqual(s0, A, delta=TOL)
        self.assertAlmostEqual(s1, B, delta=TOL)
        self.assert_grown(wl, "door", 300.0, 360.0)

    def assert_grown(self, wl, kind, a=A, b=B):
        """the label of the gap [a, b] runs past it by GAP_GRIP at each end"""
        runs = [micro.run_along(wl, pts) for _, pts in micro.labels(wl, kind)]  # a window: its sections (2026-12-20)
        th = sp.grip()
        s0, s1 = min(r[0] for r in runs), max(r[1] for r in runs)
        sunk = getattr(wl, "sunk", {}).get((a, b), 0.0)  # R66: a frame sunk deeper keeps its strip
        self.assertAlmostEqual(s0, min(a - th, a - sunk), delta=TOL, msg=f"{kind}: the start")
        self.assertAlmostEqual(s1, max(b + th, b + sunk), delta=TOL, msg=f"{kind}: the end")
        return th

    def test_r102_window_every_look(self):
        """windows of every look the plan deals, in walls thin and thick"""
        for seed in range(40):
            rnd = random.Random(seed)
            t = rnd.uniform(4.0, 20.0)
            wl = micro.wall(t, [(A, B, "window", 0, 0)])
            micro.draw(wl, seed)
            if (A, B) in wl.win:  # else the wall cannot hold the look: no window ("One look a plan", 3)
                self.assert_grown(wl, "window")

    def test_r102_sliding_door(self):
        for t in (12.0, 16.0, 20.0):
            wl = micro.wall(t, [(A, B, "door-s", 0, 0)])
            micro.draw(wl, int(t))
            self.assert_grown(wl, "door-s")

    def test_r102_opening(self):
        for seed in range(12):
            wl = micro.wall(10.0, [(A, B, "opening", 0, 0)])
            micro.draw(wl, seed)
            self.assert_grown(wl, "opening")

    def test_r102_doors_by_the_wall(self):
        """a door, a double door and a folding door: their part in the wall is the gap face to face, so their
        thickness is the wall's"""
        for kind, hinge, cls in (("door", 0, "door"), ("door", 1, "door"), ("door2", 0, "door2"),
                                 ("door2", 2, "door-f")):
            for side in (1, -1):
                wl = micro.wall(10.0, [(A, B, kind, side, hinge)])
                micro.draw(wl)
                (k, pts), = micro.labels(wl, sp.cut_class(kind, hinge))
                self.assertAlmostEqual(micro.thickness(wl, pts), 10.0, delta=TOL, msg=f"{cls} {side}")
                self.assert_grown(wl, k)

    def test_r102_door_swing_stays(self):
        """what stands off the wall stays where it is: the swing's far point is the leaf's length off the face"""
        wl = micro.wall(10.0, [(A, B, "door", 1, 0)])
        micro.draw(wl)
        (_, pts), = micro.labels(wl, "door")
        self.assertAlmostEqual(float(pts[:, 1].max()), micro.H / 2 + 5.0 + (B - A), delta=0.5)

    def test_r102_stops_at_the_walls_end(self):
        for e0 in (0.0, 1.0):  # the gap 1 px off the wall's end, nearer than the grip
            wl = micro.wall(10.0, [(1.0, 60.0, "opening", 0, 0)], e0=e0)
            micro.draw(wl)
            (_, pts), = micro.labels(wl, "opening")
            self.assertAlmostEqual(micro.run_along(wl, pts)[0], -e0, delta=TOL)

    def test_r102_stops_at_the_middle_of_a_pier(self):
        """two gaps with a pier of 6 px: each label stops at its middle, the two never overlap"""
        for kinds in (("window", "window"), ("door", "opening"), ("door-s", "window")):
            cuts = [(100.0, 180.0, kinds[0], 1, 0), (186.0, 260.0, kinds[1], 1, 1)]
            wl = micro.wall(14.0, cuts)
            micro.draw(wl, 3, window_look=NO_SILL)  # a sill box: the gap's rectangle, never grown (2026-12-17)
            first = [p for k, p in micro.labels(wl) if k != "wall" and micro.run_along(wl, p)[0] < 183]
            second = [p for k, p in micro.labels(wl) if k != "wall" and micro.run_along(wl, p)[0] >= 183]
            end = micro.run_along(wl, first[0])[1]
            start = micro.run_along(wl, second[0])[0]
            self.assertAlmostEqual(end, min(183.0, 180.0 + sp.grip()), delta=TOL, msg=str(kinds))
            self.assertAlmostEqual(start, max(183.0, 186.0 - sp.grip()), delta=TOL, msg=str(kinds))
            self.assertLessEqual(end, start + TOL)

    def test_r102_the_same_grip_whatever_the_wall(self):
        """walls of 4 to 24 px, every class: each end takes 3 px at the network's input, and on a sheet drawn twice as
        big (the loader halves it) 6 px of the drawing"""
        keep = sp._TSCALE
        try:
            for scale in (1.0, 0.5):
                sp._TSCALE = scale
                self.assertAlmostEqual(sp.grip(), 3.0 / scale, delta=TOL)
                for t in (4.0, 12.0, 24.0):
                    for kind, side, hinge in (("opening", 0, 0), ("door", 1, 0), ("door2", 1, 2)):
                        wl = micro.wall(t, [(A, B, kind, side, hinge)])
                        micro.draw(wl)
                        self.assert_grown(wl, sp.cut_class(kind, hinge))
        finally:
            sp._TSCALE = keep

    def test_r102_the_walls_label_stays(self):
        """the wall's label is broken at the gap as before: its pieces end at the jambs"""
        wl = micro.wall(10.0, [(A, B, "window", 0, 0)])
        micro.draw(wl)
        runs = sorted(micro.run_along(wl, p) for k, p in micro.labels(wl, "wall"))
        self.assertEqual(len(runs), 2)
        self.assertAlmostEqual(runs[0][1], A, delta=TOL)
        self.assertAlmostEqual(runs[1][0], B, delta=TOL)


if __name__ == "__main__":
    unittest.main()
