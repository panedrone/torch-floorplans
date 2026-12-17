"""docs/adr/0043: the table of the window brushes (tools/window_brushes.json) is what the generator's own _reckon()
gives, every pair reads at both ends of its range, and every wall brush takes a window -- found here, before a plan is
drawn, not in a build."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import window_brushes as wb  # noqa: E402


class TestWindowBrushes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = wb.load()
        cls.looks = wb.brushes(sp)

    def test_written_is_reckoned(self):
        """the table in the repository is the one the generator reckons now (a spec changed: write it again)"""
        self.assertEqual(self.table, wb.build(sp))

    def test_every_pair_reads_at_both_ends(self):
        for key, row in self.table.items():
            T, h, g = key.split("|")
            for name, rng in row.items():
                fixed, k, _ = self.looks[name]
                ends = [fixed] if not rng else [dict(fixed, **{k: v}) for v in rng]
                for look in ends:
                    got = wb.reads_exact(sp, look, int(T), int(h)) if g == "exact" else wb.reads(sp, look, int(T), float(h), wb.GRIDS[g])
                    self.assertIsNotNone(got, (key, name, look))

    def test_every_wall_takes_a_window(self):
        """no wall brush is left with no window (ADR 0041: no plan without windows) -- but a wall of 4 px at a hair of
        2 px, where not even two lines stand apart: a wall with windows there starts at 5 px"""
        for key, row in self.table.items():
            if key.endswith("|exact") and int(key.split("|")[1]) < sp.WIN_EDGES_T:
                continue  # a wall thinner than the least a window takes (ADR 0041 thickens the outer ones to it)
            if key.startswith("4|2|"):
                self.assertFalse(row, key)
                continue
            self.assertTrue(row, key)

    def test_no_band_in_thin_walls(self):
        """the band narrower than the wall never stands in a wall under WIN_THIN_T"""
        for key, row in self.table.items():
            if int(key.split("|")[0]) < sp.WIN_THIN_T:
                self.assertFalse([n for n in row if n.startswith("t4")], key)


if __name__ == "__main__":
    unittest.main()
