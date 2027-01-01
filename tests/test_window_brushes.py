"""docs/adr/0043, spec_simulator_windows "One look a plan": the table of window looks by wall
(tools/training/generator/windows/window_brushes.json) is what the generator's own reckoning gives, every pair reads at both ends of its range,
and a look taken from the table is the one the plan draws."""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import window_brushes as wb  # noqa: E402

# the walls that hold no look under the spec as it stands (key: thickness|hair|grid at the network's input): 4-5 px
# at a thick hair (two lines do not stand apart; the box of a thin wall reads there in a sliver of its range only,
# left out), and 7-9 px on the input's pixels at a hair from 1.1 px (two lines only in thin walls, three flush lines
# do not stand), and 6 px and up where two lines at the faces were the only look (type 2 is never a white box in a
# thick wall); the dictionary of the walls' thicknesses never gives an outer wall one of them where another is near
NO_WINDOW = {"3|1.9|grid", "3|1.9|free", "3|2|grid", "3|2|free"}  # a wall of 3 px at the thickest lines: the paper of
# its box would merge (2026-12-30, walls of 3 px in the table); every other wall holds a window since type 2 stands in walls of any thickness (the author,
# 2026-12-22); ~~the walls of 6-9 px no look held~~
# ~~4-5 px at a thick hair~~: since 2026-12-21 they hold type 2's box of a thin wall (the author); 72 walls -> 56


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
        self.assertAlmostEqual(sum(w.values()), sum(sp.WIN_TYPES_W) - sp.WIN_TYPES_W[0] * sp.WIN1_MID_W[2], places=9)

    def test_the_types_alike_the_sunk_window_one_of_them(self):
        """the author, 2026-12-29 (docs/adr/0099): the window sunk into its wall is a type of its own, thrown by the
        same coin as the others -- five types a fifth of the plans each, every brush of a type alike"""
        w = wb.weights(sp)
        by = {}
        for name in self.looks:
            by.setdefault(wb.author_type(name), []).append(name)
        self.assertEqual(sorted(by), [1, 2, 3, 4, 5])
        self.assertEqual(sorted(by[5]), sorted(n for n, (f, _, _) in self.looks.items()
                                               if f["type"] == 4 and not f["rims"]))
        self.assertTrue(by[5])
        for g, names in by.items():
            self.assertAlmostEqual(sum(w[n] for n in names), 0.2, places=9, msg=f"type {g}")
            self.assertEqual(len({round(w[n], 12) for n in names}), 1, f"type {g}: its brushes not alike")
        thrown = [wb.author_type(sp.look_name(sp.window_look(random.Random(i)))) for i in range(2000)]
        for g in by:
            self.assertTrue(0.17 <= thrown.count(g) / len(thrown) <= 0.23, (g, thrown.count(g)))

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

    def test_the_lines_at_an_even_step(self):
        """the author, 2026-12-31 (docs/adr/0115): no distances between a window's lines thrown at random"""
        self.assertNotIn("t3_k3_free", self.looks)
        seen = 0
        for name in ("t3_k3", "t3_k4", "t3_k5"):
            for seed in range(20):
                look = sp.window_look(random.Random(seed), self.looks[name])
                got = sp._reckon(look, 20.0, 20.0, 1.0, 0.0)
                if got is None:
                    continue
                xs = [x for x, _, _ in got["lines"]]
                steps = [b - a for a, b in zip(xs, xs[1:])]
                self.assertAlmostEqual(min(steps), max(steps), places=6, msg=f"{name}, {seed}")
                seen += 1
        self.assertGreater(seen, 20)

    def test_no_table_the_same_dice(self):
        """window_look(rnd) without the table throws as before it: the same looks from the same seed"""
        a, b = random.Random(5), random.Random(5)
        self.assertEqual([sp.window_look(a) for _ in range(50)], [sp.window_look(b, None) for _ in range(50)])


class TestSunkProfile(unittest.TestCase):
    def test_a_sunk_profile_keeps_its_pale_lines(self):
        """ADR 0099: the label of a sunk profile runs from its first line to its last, a pale line one of them
        (2026-12-30: labelled by the dark line alone, down to 0.8 px, v222)"""
        from unittest import mock
        import numpy as np
        import stand_windows
        col = [255] * 4 + [215, 255, 255, 60, 60, 255, 255, 215] + [255] * 4  # thin and pale, dark, thin and pale
        look = dict(stand_windows.BASE, cols=0)
        wl = sp.Wall((0.0, 80.0), (400.0, 80.0), 16.0)
        wl.cuts = [(120.0, 280.0, "window", 0, 0)]
        band = sp.window_band(16.0, look)
        wl.win = {(120.0, 280.0): band}
        with mock.patch.object(sp, "win_brush", lambda *a: (col, [])):
            sp.draw_window(np.full((160, 400), 255, np.uint8), wl, 120.0, 280.0, 0, random.Random(1), look, band, room=1)
        q0, q1 = wl.wext[(120.0, 280.0)]
        self.assertAlmostEqual(abs(q1 - q0), 8.0, delta=0.6)


if __name__ == "__main__":
    unittest.main()
