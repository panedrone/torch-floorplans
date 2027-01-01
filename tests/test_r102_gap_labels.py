"""spec_simulator_plan R102 struck (the author, 2026-12-21: "take the crutch of grabbing the wall out"), on
micro-scenes: the label of everything that lives in a gap is the gap alone, never a piece of the wall at its ends
(GAP_GRIP 0); a sliding door's the rectangle of its leaves alone, never its jamb squares nor its frames; the wall's
label stays. Every door -- swing, double, folding, sliding -- takes DOOR_GRIP px of the wall at each end (the author, 2026-12-21).
~~3 px of the wall at each end (docs/adr/0030)~~ (2026-12-16 to 2026-12-21)"""
import os
import random
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import micro  # noqa: E402
from micro import sp  # noqa: E402

A, B = 160.0, 240.0  # a gap in the middle of the wall, far from its ends
TOL = 1e-3


class TestGapLabels(unittest.TestCase):
    def setUp(self):  # a sliding door, an opening as drawn when drawn (SLIDE_DRAWN, OPEN_DRAWN off from v101.18)
        self._keep = sp.SLIDE_DRAWN, sp.OPEN_DRAWN
        sp.SLIDE_DRAWN = sp.OPEN_DRAWN = True

    def tearDown(self):
        sp.SLIDE_DRAWN, sp.OPEN_DRAWN = self._keep

    def assert_gap(self, wl, kind, a=A, b=B, grip=0.0):
        """the label of the gap [a, b] runs from jamb to jamb, no further (grip: so much further at each end)"""
        runs = [micro.run_along(wl, pts) for _, pts in micro.labels(wl, kind)]
        sunk = getattr(wl, "sunk", {}).get((a, b), 0.0)  # R66: a frame sunk into the wall ends is the window's
        self.assertAlmostEqual(min(r[0] for r in runs), a - sunk - grip, delta=TOL, msg=f"{kind}: the start")
        self.assertAlmostEqual(max(r[1] for r in runs), b + sunk + grip, delta=TOL, msg=f"{kind}: the end")

    def test_no_grip(self):
        self.assertEqual(sp.grip(), 0.0)

    def test_window_every_look(self):
        for seed in range(40):
            rnd = random.Random(seed)
            wl = micro.wall(rnd.uniform(4.0, 20.0), [(A, B, "window", 0, 0)])
            micro.draw(wl, seed)
            if (A, B) in wl.win:  # else the wall cannot hold the look: no window ("One look a plan", 3)
                self.assert_gap(wl, "window")

    def test_opening(self):
        for seed in range(12):
            wl = micro.wall(10.0, [(A, B, "opening", 0, 0)])
            micro.draw(wl, seed)
            if sp.open_lines(wl, A, B) == 2:
                self.assert_gap(wl, "opening")
            else:  # one dashed line has no label (docs/adr/0109)
                self.assertEqual(micro.labels(wl, "opening"), [])

    def test_gate_line_has_no_label(self):
        """ADR 0109: the gate's line, anywhere across the wall, is drawn with no label; the placement still sees it, from
        jamb to jamb and by the line alone (ADR 0103)"""
        for k in range(21):
            side = k / 10 - 1
            wl = micro.wall(16.0, [(A, B, "empty", side, sp.GAP_LINE)])
            micro.draw(wl)
            self.assertEqual({k for k, _ in micro.labels(wl)}, {"wall"})
            pts, = [np.float64(p).reshape(-1, 2) for k, p, _ in sp.annotate([wl], objects=True) if k == "gap-line"]
            runs = micro.run_along(wl, pts)
            self.assertAlmostEqual(runs[0], A, delta=TOL)
            self.assertAlmostEqual(runs[1], B, delta=TOL)
            across = pts[:, 1] - micro.H / 2
            self.assertAlmostEqual((across.min() + across.max()) / 2, side * 7.5, delta=TOL)
            self.assertLessEqual(across.max() - across.min(), 3.0 + TOL, "the line and a px on either side, no gap")

    def test_doors(self):
        for kind, hinge in (("door", 0), ("door", 1), ("door2", 0), ("door2", 2)):
            for side in (1, -1):
                wl = micro.wall(10.0, [(A, B, kind, side, hinge)])
                micro.draw(wl)
                # a swing double door is two single doors (DOOR2_MEET_SINGLES): the two of them from jamb to jamb
                (cls,) = {c for c, _, _ in sp.door_labels(wl, A, B, kind, side, hinge)}
                self.assert_gap(wl, cls, grip=sp.grip(sp.DOOR_GRIP))

    def test_sliding_door_the_leaves_alone(self):
        """along from wall to wall and DOOR_GRIP further, the jamb squares under it; across the band of the leaves alone"""
        for seed in range(30):  # micro.draw() draws the snake: its jamb squares in SLIDE_JAMB_BOX of them
            wl = micro.wall((12.0, 16.0, 20.0)[seed % 3], [(A, B, "door-s", 0, 0)])
            micro.draw(wl, seed)
            sub = getattr(wl, "ssub", {}).get((A, B))
            if sub is None or sub == "slid":  # a leaf run out past a jamb: its run, not the gap's
                continue
            j0, j1, _, _ = wl.slide[(A, B)]
            (_, pts), = micro.labels(wl, "door-s")
            s0, s1 = micro.run_along(wl, pts)
            g = sp.grip(sp.DOOR_GRIP)  # every door takes the wall alike (the author, 2026-12-21)
            self.assertAlmostEqual(s0, j0 - g, delta=TOL, msg=sub)
            self.assertAlmostEqual(s1, j1 + g, delta=TOL, msg=sub)
            self.assertAlmostEqual(s0, A - g, delta=TOL, msg=sub)
            self.assertAlmostEqual(s1, B + g, delta=TOL, msg=sub)

    def test_the_walls_label_stays(self):
        """the wall's label is broken at the gap as before: its pieces end at the jambs"""
        wl = micro.wall(10.0, [(A, B, "window", 0, 0)])
        micro.draw(wl)
        runs = sorted(micro.run_along(wl, p) for k, p in micro.labels(wl, "wall"))
        self.assertEqual(len(runs), 2)
        self.assertAlmostEqual(runs[0][1], A, delta=TOL)
        self.assertAlmostEqual(runs[1][0], B, delta=TOL)


if __name__ == "__main__":
    unittest.main()
