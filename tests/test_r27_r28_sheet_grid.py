"""spec_simulator_sheet R27 and R28 (docs/adr/0033) on micro-scenes (docs/adr/0030): the sheet is a cell of a fixed
grid -- both sides in steps of 64, at most 3:1, the long side 640-1024 (2026-12-22; 256-1024 in steps of 256, then 640-1280 in steps of 128 before), 123 cells --, one die names the cell, every cell alike; the
cell gives the frame's aspect (R27) and the sheet's long side (R28); the object limits may still move the factor,
never past the network's input where they raise it."""
import collections
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402

STEPS = tuple(range(64, 1025, 64))


class TestR28Grid(unittest.TestCase):
    def setUp(self):
        keep = sp._CELL, sp._LT
        self.addCleanup(lambda: (setattr(sp, "_CELL", keep[0]), setattr(sp, "_LT", keep[1])))

    def test_r28_the_cells(self):
        """every pair of the steps of at most 3:1 whose long side is 640-1024, and nothing else: 123 cells"""
        want = {(w, h) for w in STEPS for h in STEPS if max(w, h) <= 3 * min(w, h) and 640 <= max(w, h) <= 1024}
        self.assertEqual(set(sp.SHEET_CELLS), want)
        self.assertEqual(len(sp.SHEET_CELLS), 123)
        self.assertIn((640, 640), sp.SHEET_CELLS)
        self.assertIn((1024, 960), sp.SHEET_CELLS)
        self.assertNotIn((512, 512), sp.SHEET_CELLS)
        self.assertNotIn((1024, 320), sp.SHEET_CELLS)
        self.assertEqual(sp.SHEET_LONG, (640, 1024))

    def test_r28_the_die_every_cell_alike(self):
        rnd = random.Random(5)
        n = 123000
        got = collections.Counter(sp.sheet_cell(rnd) for _ in range(n))
        self.assertEqual(set(got), set(sp.SHEET_CELLS))
        for cell, k in got.items():
            self.assertLess(abs(k - n / 123), 0.15 * n / 123, cell)

    def test_r28_the_long_side_of_the_cell(self):
        """with no object limit to keep, the sheet's long side is the cell's, upright or turned"""
        for cell in sp.SHEET_CELLS:
            for lt in (1024.0, 1300.0):  # the long side of the drawing, upright and turned
                sp._CELL, sp._LT = cell, lt
                f = sp.sheet_scale([], random.Random(0))
                self.assertAlmostEqual(f * lt, max(cell), places=6, msg=(cell, lt))

    def test_r28_the_limits_move_it(self):
        """a door that would be under its least size at the network's input raises the sheet, never past it"""
        sp._CELL, sp._LT = (640, 256), 1024.0
        f = sp.sheet_scale([], random.Random(0), door=15.0)  # 9.4 px at a 640 sheet, under OBJ_PX's 12
        self.assertGreater(f * sp._LT, 640)
        self.assertLessEqual(f * sp._LT, sp.NET_SIDE + 1e-6)


class TestR27Frame(unittest.TestCase):
    def test_r27_the_frame_of_the_cell(self):
        """the plan is laid out in a frame of its cell's aspect, the long side the canvas"""
        for cell in sp.SHEET_CELLS:
            cw, ch = sp.cell_frame(cell, 1024)
            self.assertEqual(max(cw, ch), 1024, cell)
            self.assertAlmostEqual(cw / ch, cell[0] / cell[1], delta=0.005, msg=cell)
            self.assertEqual(cw >= ch, cell[0] >= cell[1], cell)


if __name__ == "__main__":
    unittest.main()
