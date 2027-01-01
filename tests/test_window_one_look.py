"""spec_simulator_windows, "One look a plan, reckoned before it is drawn" (the author, 2026-12-16): the band of a
window is the plan's look reckoned at the network's input before drawing -- none given up, none redrawn; a wall that
cannot hold the look gets no window; pale is a whole plan"""
import os
import random
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(__file__), "..", "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
sys.path.insert(0, os.path.dirname(__file__))
import synth_plans as sp  # noqa: E402
import micro  # noqa: E402


class TestOneLook(unittest.TestCase):
    def setUp(self):
        saved = {k: getattr(sp, k) for k in ("_HAIR", "_TSCALE", "_PALE_SHARE", "_GX", "_GY")}
        self.addCleanup(lambda: [setattr(sp, k, v) for k, v in saved.items()])
        sp._HAIR, sp._TSCALE, sp._GX, sp._GY = 1, 1.0, 0.0, 0.0

    def _lines(self, wl, look):
        """the lines of the look across wl as draw_window() puts them: [(from, to)] in px at the network's input"""
        T, h, whole, q = sp._across(wl, -wl.t / 2, wl.t / 2)
        lay = sp._reckon(look, T, wl.t * sp._TSCALE, h, whole)
        self.assertIsNotNone(lay, "window_band() gave a band where the wall as it stands holds none")
        return [((sp._r(x / whole) * whole if whole else x), (sp._r(x / whole) * whole if whole else x) + w)
                for x, w, _ in lay["lines"]]

    def test_every_line_keeps_the_three_measures(self):
        """2: wherever the wall stands, on a sheet with a grid or without, straight or tilted -- the lines 2 px apart
        at the network's input at least, each 0.9 px wide at least, the paper between two neighbours within three
        widths of the thicker (docs/adr/0026); the faces, the middle of type 1, a band, the faces beside it"""
        rnd, kept = random.Random(3), 0
        for i in range(4000):
            g = rnd.uniform(0.3, 1.0)
            sp._TSCALE, sp._HAIR = g, sp._hair(g)
            sp._GX, sp._GY = rnd.choice([(0.0, 0.0), (g * rnd.uniform(0.995, 1.005), g * rnd.uniform(0.995, 1.005))])
            look, t = sp.window_look(rnd), rnd.uniform(3.0, 40.0)
            if sp.window_band(t, look) is None:
                continue
            kept += 1
            x, y = rnd.uniform(100.0, 110.0), rnd.uniform(100.0, 110.0)
            u = rnd.choice([(1, 0), (-1, 0), (0, 1), (0, -1), (0.8, 0.6)])
            wl = sp.Wall((x, y), (x + 200.0 * u[0], y + 200.0 * u[1]), t)
            lines = self._lines(wl, look)
            with self.subTest(i=i, look=look["type"], t=round(t, 2), g=round(g, 3), grid=bool(sp._GX), u=u):
                for a, b in lines:
                    self.assertGreaterEqual(b - a, sp.HAIR_SEEN - 1e-9, "a line under a hair")
                for (a0, a1), (b0, b1) in zip(lines, lines[1:]):
                    self.assertGreaterEqual((b0 + b1) / 2 - (a0 + a1) / 2, sp.WIN_STEP_NET - 1e-9, "lines too close")
                    sym = look["type"] == 2 or look["type"] == 3 and look["k"] == 3 \
                        and not look.get("wide") and not look.get("uneven") \
                        or look["type"] == 4 and look["k"] == 2 and not look["rims"]  # type 2, the three
                    # symmetric lines and two lines sunk into the wall: hairs, any paper (the author, 2026-12-22, 2026-12-31)
                    if look["type"] != 5 and not sym:  # the cluster: hair faces with wide paper to it, as its
                        # originals (spec_simulator_windows_from_pictures, type 5; the author, 2026-12-20)
                        self.assertLessEqual(b0 - a1, sp.WIN_GAP_MAX * max(a1 - a0, b1 - b0) + 1e-9,
                                             "paper over 3 lines")
                    self.assertGreater(b0 - a1, 0.0, "no paper between two lines")
        self.assertGreater(kept, 1000)

    def test_two_lines_sunk_into_a_thick_wall_are_hairs(self):
        """docs/adr/0026, the author, 2026-12-31: his drawing, a wall of 24 px, two hairs 11 px apart off both faces"""
        lay = sp._reckon(dict(type=4, k=2, inset=0.55, face=0.0, rims=False), 24.0, 24.0, 1.0, 1.0)
        (x0, w0, _), (x1, w1, _) = lay["lines"]
        self.assertEqual((w0, w1), (1.0, 1.0))
        self.assertGreater(x1 - x0 - w0, 9.0)
        self.assertLessEqual(x1 - x0 - w0, sp.WIN2_PAPER_MAX)
        self.assertGreater(min(x0, 24.0 - x1 - w1), 2.0)

    def test_the_look_s_own_lines(self):
        """1, 5: the band holds the look's own lines, none given up -- three for type 1, two for type 2, the look's
        count for the equal lines of type 3 and for the band"""
        rnd = random.Random(4)
        for i in range(600):
            sp._TSCALE = rnd.uniform(0.3, 1.0)
            sp._HAIR = sp._hair(sp._TSCALE)
            look, t = sp.window_look(rnd), rnd.uniform(3.0, 40.0)
            band = sp.window_band(t, look)
            if band is None:
                continue
            with self.subTest(i=i, look=look["type"], t=round(t, 1)):
                self.assertIn(band[2], (look["k"], look["k"] + 2) if look["type"] == 4 else
                              (3,) if look["type"] == 1 else (look["k"],))

    def test_no_window_where_the_look_does_not_fit(self):
        """3: type 4 never in a thin wall, the knots never in a wall too thin; two lines in a wall of any thickness
        (the author, 2026-12-22; ~~never in a thick wall~~)"""
        self.assertIsNotNone(sp.window_band(10.0, {"type": 2, "k": 2}))
        self.assertIsNotNone(sp.window_band(5.0, {"type": 2, "k": 2}))
        four = {"type": 4, "k": 2, "inset": 0.3, "face": 0.0, "rims": False}
        self.assertIsNone(sp.window_band(5.0, four))
        self.assertIsNotNone(sp.window_band(20.0, four))
        knots = {"type": 1, "k": 3, "thick": True, "knots": True}
        self.assertIsNone(sp.window_band(sp.WIN_THICK_T - 1.0, knots))
        self.assertEqual(sp.window_band(sp.WIN_THICK_T + 2.0, knots)[2], 3)
        self.assertIsNone(sp.window_band(7.0, {"type": 3, "k": 5}), "five lines 2 px apart need 8 px")

    def test_no_redraw(self):
        """4: the checks "is it seen" and the lines taken off one by one are gone"""
        for name in ("window_unseen", "seen_lines", "window_breaks", "win_lines_cap", "WIN_PALE_SHARES"):
            self.assertFalse(hasattr(sp, name), name)

    def test_pale_is_a_whole_plan(self):
        """1: a pale plan draws every window pale, whatever its wall"""
        sp._PALE_SHARE = 1.0
        self.assertTrue(all(sp.pale_wall(t) for t in np.linspace(4.0, 30.0, 27)))
        sp._PALE_SHARE = 0.0
        self.assertFalse(any(sp.pale_wall(t) for t in np.linspace(4.0, 30.0, 27)))

    def test_knotted_middle_is_a_line_as_the_faces(self):
        """2, docs/adr/0026: the knotted middle of type 1 is let off nothing -- on the axis, as wide as the faces, the
        paper to each face within WIN_GAP_MAX of the line; its knots where its sections meet"""
        look = {"type": 1, "k": 3, "thick": True, "knots": True, "knot": 2.0, "dash": False, "inset": None,
                "rims": True, "ends": False, "boss": False, "sill": False, "wide": 0.0}
        for seed in range(20):
            t = 12.0 + seed
            wl = micro.wall(t, [(40.0, 100.0, "window", 0, 0)])
            micro.draw(wl, seed, window_look=look)
            c, w, knots, side = wl.thick[(40.0, 100.0)]
            (a0, a1), (m0, m1), (b0, b1) = self._lines(wl, look)
            with self.subTest(t=t):
                self.assertLessEqual(abs(c), 0.5 + 1e-9, "the middle off the axis")
                self.assertAlmostEqual(m1 - m0, a1 - a0)
                self.assertAlmostEqual(m1 - m0, w)
                self.assertLessEqual(max(m0 - a1, b0 - m1), sp.WIN_GAP_MAX * w + 1e-9)
                n = round(61.0 / (2.0 * t)) - 1  # the gap as drawn: 61 px, sections of two thicknesses
                self.assertEqual(knots, n if n > 0 else 2, "one section: the knots at the jambs")
                self.assertAlmostEqual(side, 3 * w)

    def test_no_bays(self):
        """the bay windows of R72, stuck on a wall, withdrawn by the author, 2026-12-17: nothing of them in the generator;
        the bay of the outline (2026-12-31, docs/adr/0117) is tests/test_bays.py's"""
        for name in ("add_bays", "bay_legs", "draw_bay", "bay_posts"):
            self.assertFalse(hasattr(sp, name), name)


if __name__ == "__main__":
    unittest.main()
