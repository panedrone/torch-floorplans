"""docs/adr/0043, spec_simulator_openings "The brushes": every pair of a wall brush and an opening brush in the table
(tools/training/generator/doors/open_brushes.py), at every thickness of the wall it is given, keeps an opening an opening -- dashes, never a
solid line (a window's), never two lines merged into one band -- before any plan is drawn."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import open_brushes as ob  # noqa: E402

STEP = 0.25


class TestOpenBrushes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = ob.table(STEP)

    def pairs(self):
        for wc, row in self.table.items():
            for brush, (lo, hi) in row.items():
                for k in range(int(round((hi - lo) / STEP)) + 1):
                    yield wc, brush, lo + k * STEP

    def test_every_wall_takes_an_opening(self):
        """every wall class has an opening brush; the double line from a wall of 5 px (two 1 px lines, 3 px of paper)"""
        for wc, row in self.table.items():
            self.assertIn("double", row, wc)
        self.assertEqual(self.table["thin"]["double"][0], 5.0)
        self.assertIsNone(ob.section("double", 4.75))

    def test_lines_inside_the_wall(self):
        """every line stands between the faces (on a face at most)"""
        for wc, brush, T in self.pairs():
            for q0, q1 in ob.section(brush, T):
                self.assertGreaterEqual(q0, -1e-9, (wc, brush, T))
                self.assertLessEqual(q1, T + 1e-9, (wc, brush, T))

    def test_two_lines_apart(self):
        """two lines keep two px of paper between them: never one band"""
        for wc, brush, T in self.pairs():
            bands = sorted(ob.section(brush, T))
            for (a0, a1), (b0, b1) in zip(bands, bands[1:]):
                self.assertGreaterEqual(b0 - a1, ob.PAPER_MIN - 1e-9, (wc, brush, T))

    def test_dashes_never_shortened(self):
        """the drawing's dash and gap on every length that holds five of them, never shortened (2026-12-21); a shorter
        gap takes no opening"""
        for L in range(5, 400):
            for dash in ob.DASH:
                for gap in ob.GAP:
                    got = ob.dashes(float(L), dash, gap)
                    if got is None:
                        self.assertLess(L, ob.DASHES * dash + (ob.DASHES - 1) * gap)
                        continue
                    self.assertEqual(got, (dash, gap))

    def test_the_line_thin_whatever_the_wall(self):
        """a line 1 px wide at the input: the dashes never grow with the wall (2026-12-21)"""
        for wc, brush, T in self.pairs():
            for q0, q1 in ob.section(brush, T):
                self.assertIn(q1 - q0, ob.LINE_W)

    def test_dash_and_gap(self):  # the author's drawing, 2026-12-21: a dash 5-8 px, a gap 3-4 px, whole px
        import random
        r = random.Random(1)
        for _ in range(2000):
            d, g = ob.throw(r)
            self.assertTrue(5 <= d <= 8 and d == int(d))
            self.assertTrue(3 <= g <= 4 and g == int(g))

    def test_the_single_line(self):  # back 2026-12-28 as v101.35 had it (the author; withdrawn 2026-12-21, 12-26)
        self.assertEqual(list(ob.BRUSHES), ["double", "face", "axis"])
        for T in (3.0, 4.0, 8.0, 12.0, 20.0, 27.0):  # one line in any wall: on a face, on the axis
            (f0, f1), = ob.section("face", T)
            (a0, a1), = ob.section("axis", T)
            self.assertEqual((f0, f1 - f0), (0.0, ob.LINE_W[0]))
            self.assertAlmostEqual((a0 + a1) / 2, T / 2)


if __name__ == "__main__":
    unittest.main()
