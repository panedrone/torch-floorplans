"""docs/adr/0043, spec_simulator_windows "One look a plan": the table of window looks by wall
(tools/window_brushes.json) is what the generator's own reckoning gives, every pair reads at both ends of its range,
and a look taken from the table is the one the plan draws."""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import window_brushes as wb  # noqa: E402

# the walls that hold no look under the spec as it stands (key: thickness|hair|grid at the network's input): 4-5 px
# at a thick hair (two lines do not stand apart; the box of a thin wall reads there in a sliver of its range only,
# left out), and 7-9 px on the input's pixels at a hair from 1.1 px (two lines only in thin walls, three flush lines
# do not stand), and 6 px and up where two lines at the faces were the only look (type 2 is never a white box in a
# thick wall); the dictionary of the walls' thicknesses never gives an outer wall one of them where another is near
NO_WINDOW = {"6|0.9|free", "6|1|free", "6|1.1|free", "7|1.1|free", "6|1.2|free", "7|1.2|free", "6|1.3|free",
             "7|1.3|free", "6|1.4|free", "7|1.4|free", "4|1.5|free", "6|1.5|free", "7|1.5|free", "4|1.6|free",
             "6|1.6|free", "7|1.6|free", "4|1.7|free", "6|1.7|free", "7|1.7|free", "8|1.7|free", "4|1.8|free",
             "6|1.8|free", "7|1.8|free", "8|1.8|free", "4|1.9|free", "5|1.9|free", "6|1.9|free", "7|1.9|free",
             "8|1.9|free", "9|1.9|free", "4|2|free", "5|2|free", "6|2|free", "7|2|free", "8|2|free", "9|2|free",
             "6|0.9|grid", "6|1|grid", "6|1.1|grid", "7|1.1|grid", "6|1.2|grid", "7|1.2|grid", "6|1.3|grid",
             "7|1.3|grid", "6|1.4|grid", "7|1.4|grid", "4|1.5|grid", "6|1.5|grid", "7|1.5|grid", "4|1.6|grid",
             "6|1.6|grid", "7|1.6|grid", "4|1.7|grid", "6|1.7|grid", "7|1.7|grid", "8|1.7|grid", "4|1.8|grid",
             "6|1.8|grid", "7|1.8|grid", "8|1.8|grid", "4|1.9|grid", "5|1.9|grid", "6|1.9|grid", "7|1.9|grid",
             "8|1.9|grid", "9|1.9|grid", "4|2|grid", "5|2|grid", "6|2|grid", "7|2|grid", "8|2|grid", "9|2|grid"}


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
                    self.assertIsNotNone(wb.reads(sp, look, int(T), float(h), wb.GRIDS[g]), (key, name, look))

    def test_walls_without_windows_known(self):
        """the walls no look holds are these and no others: a spec that changes it shows here"""
        self.assertEqual({k for k, row in self.table.items() if not row}, NO_WINDOW)

    def test_nothing_doubtful(self):
        """the table holds no look that reads in a sliver of its range, no box of a thin wall in a thicker one"""
        for key, row in self.table.items():
            T = int(key.split("|")[0])
            for name, rng in row.items():
                fixed, k, full = self.looks[name]
                if k == "wide":
                    self.assertLess(T, sp.WIN_THIN_T, (key, name))
                if k is not None:
                    self.assertGreaterEqual(rng[1] - rng[0], wb.RANGE_SHARE_MIN * (full[1] - full[0]) - 1e-9, (key, name))

    def test_the_dictionary_gives_walls_with_windows(self):
        """docs/adr/0043, 2026-12-18: on every sheet (hair 0.9-2.0 px, grid or not) and for every look, the outer
        wall the dictionary of the walls' thicknesses gives holds windows: the plan's look where a row near holds it,
        else some look; the inner wall whole, OBJ_PX's least at least, no thicker than the outer"""
        import random as rnd_
        for hair in wb.HAIRS:
            for grid in wb.GRIDS:
                rows = sp.wall_rows(hair, grid)
                for name, want in self.looks.items():
                    look = sp.window_look(rnd_.Random(name), want)
                    for x in (4.2, 6.5, 8.0, 12.3, 20.0, 31.0):
                        T_out, T_in = sp.wall_pair(x, x * 0.6, hair, grid, look)
                        self.assertTrue(rows[min(T_out, wb.TS[-1])], (hair, grid, name, x, T_out))
                        self.assertGreaterEqual(T_in, sp.OBJ_PX["wall"][0])
                        self.assertLessEqual(T_in, T_out)

    def test_shares_are_the_recipes(self):
        """the table's looks thrown in the recipe's shares: they sum to the whole"""
        w = wb.weights(sp)
        self.assertEqual(set(w), set(self.looks))
        self.assertAlmostEqual(sum(w.values()), sum(sp.WIN_TYPES_W) - sp.WIN_TYPES_W[0] * sp.WIN1_MID_W[0], places=9)

    def test_a_look_of_the_table_is_drawn_as_it(self):
        """window_look(rnd, want) keeps the type, the lines and the continuous key of the table's look"""
        for name, (fixed, key, rng) in self.looks.items():
            look = sp.window_look(random.Random(name), (fixed, key, rng))
            for q in ("type", "k", "uneven", "knots", "dash", "rims"):
                if q in fixed:
                    self.assertEqual(look[q], fixed[q], (name, q))
            if key is not None:
                self.assertTrue(rng[0] <= look[key] <= rng[1], (name, key, look[key]))
            if fixed.get("type") == 4 and fixed["face"] != 0:
                self.assertIn(look["face"], (-1, 1), name)

    def test_no_table_the_same_dice(self):
        """window_look(rnd) without the table throws as before it: the same looks from the same seed"""
        a, b = random.Random(5), random.Random(5)
        self.assertEqual([sp.window_look(a) for _ in range(50)], [sp.window_look(b, None) for _ in range(50)])


if __name__ == "__main__":
    unittest.main()
