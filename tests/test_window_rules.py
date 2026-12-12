"""Unit tests of the windows' rules of docs/specs/simulator/spec_simulator_windows.md, one class a rule.

    .venv\\Scripts\\python.exe -m unittest tests.test_window_rules

Merged lines (2026-12-11): a mush of a window's lines merged at the network's input has no dark frame and is
lighter than its wall's fill by WIN_FILL_OVER; a cluster and a bar are no mush."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import synth_plans as sp  # noqa: E402

WALL = 126  # a grey wall
P0, P1, T = (0.0, 50.0), (200.0, 50.0), 20.0  # a wall along x, its axis at y 50, 20 px thick: faces at 40 and 60
A, B = 50, 150  # the gap


DENSE = range(40, 61, 2)  # a line, a px of paper, a line ... face to face
MERGED = 190  # the paper between dense lines after the resample: no clean paper left (v106's grey windows)


def sheet(lines, ink, between=255):
    """a grey wall with a gap cleared to the paper (between: what the resample left of it) and window lines across it
    at the rows given"""
    img = np.full((100, 200), 255, np.uint8)
    img[40:61, :] = WALL
    img[40:61, A:B] = between
    for y in lines:
        img[y, A:B] = ink
    return img


def runs(img):
    return sp.fill_runs(img, 1.0, 1.0, P0, P1, A, B, T)


class TestMergedLinesMeasure(unittest.TestCase):
    """the mush: a run under WIN_FILL_PAPER wider than WIN_FILL_RUN across the gap at the network's input"""

    def test_merged_lines_are_a_mush(self):
        r = runs(sheet(DENSE, 100, MERGED))
        self.assertTrue(any(sp.is_mush(w, n) for w, _, _, n in r), r)

    def test_dense_lines_on_clean_paper_are_no_mush(self):  # the dense real windows (D01-D10)
        r = runs(sheet(DENSE, 100))
        self.assertFalse(any(sp.is_mush(w, n) for w, _, _, n in r), r)

    def test_separate_lines_are_no_mush(self):
        r = runs(sheet((40, 50, 60), 0))
        self.assertTrue(r)
        self.assertFalse(any(sp.is_mush(w, n) for w, _, _, n in r), r)

    def test_one_dark_line_is_no_mush(self):  # its smoothed edges stay under the paper level for about 4 px
        img = sheet((49, 50), 0, 255)
        img[48, A:B] = img[51, A:B] = 150
        r = runs(img)
        self.assertFalse(any(sp.is_mush(w, n) for w, _, _, n in r), r)

    def test_darkest_point_is_the_lines(self):
        r = runs(sheet(DENSE, 100, MERGED))
        self.assertLessEqual(min(lo for _, _, lo, _ in r), 101)


class TestMergedLinesRule(unittest.TestCase):
    """no dark frame (the lines never darker than the wall's fill), the mush lighter than it by WIN_FILL_OVER"""

    def test_grey_mush_in_a_dark_frame_breaks_it(self):
        ink = 100  # darker than the wall: the frame of v106's grey windows
        self.assertIsNotNone(sp.mush_breaks(runs(sheet(DENSE, ink, MERGED)), WALL))

    def test_dark_frame_breaks_it_even_with_a_light_mush(self):
        self.assertIsNotNone(sp.mush_breaks([(6.0, WALL + sp.WIN_FILL_OVER + 30, WALL - 20, 3)], WALL))

    def test_mush_not_light_enough_breaks_it(self):
        self.assertIsNotNone(sp.mush_breaks([(6.0, WALL + sp.WIN_FILL_OVER - 1, WALL, 3)], WALL))

    def test_pale_mush_keeps_it(self):
        ink = int(sp.WIN_PAPER_TONE - sp.WIN_PALE_UNDER[0])
        r = runs(sheet(DENSE, ink, 228))  # merged: no point of it reaches the paper level
        self.assertTrue(any(sp.is_mush(w, n) for w, _, _, n in r), r)
        self.assertIsNone(sp.mush_breaks(r, WALL), r)

    def test_a_line_is_no_mush(self):
        self.assertIsNone(sp.mush_breaks([(sp.WIN_FILL_RUN, 0.0, 0.0, 2)], WALL))


class TestMergedLinesMended(unittest.TestCase):
    """a mush that breaks it is drawn pale: one ink, no darker than the wall, at most WIN_PALE_UNDER[0] under the
    paper; its lines, type and label kept (mush_windows() changes the ink alone)"""

    class Wall:
        def __init__(self, m, ink):
            self.greyfail = {(A, B): (m, ink, WALL, ink)}
            self.win = {(A, B): (-T / 2, T / 2, 6)}
            self.cuts = [(A, B, "window", 0, 0)]

    def test_ink_lightened_not_past_the_palest(self):
        wl = self.Wall(150.0, 100)
        self.assertEqual(sp.mush_windows([wl]), 1)
        ink = wl.gmush[(A, B)]
        self.assertGreaterEqual(ink, WALL)
        self.assertLessEqual(ink, sp.WIN_PAPER_TONE - sp.WIN_PALE_UNDER[0])
        self.assertEqual(wl.win, {(A, B): (-T / 2, T / 2, 6)})
        self.assertEqual(wl.cuts, [(A, B, "window", 0, 0)])

    def test_lightened_again_until_the_palest(self):
        wl = self.Wall(150.0, 100)
        top = sp.WIN_PAPER_TONE - sp.WIN_PALE_UNDER[0]
        last = 0
        for _ in range(300):
            if not sp.mush_windows([wl]):
                break
            self.assertGreater(wl.gmush[(A, B)], last)
            last = wl.gmush[(A, B)]
        self.assertEqual(wl.gmush[(A, B)], top)


class TestMergedLinesOnASet(unittest.TestCase):
    """a built set: no mush in a dark frame or not lighter than its wall (the audit's window_grey), and no window
    lost for it -- the rule keeps every window"""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = os.path.join(cls.tmp.name, "set")
        py = sys.executable
        subprocess.run([py, os.path.join(ROOT, "tools", "synth_plans.py"), cls.out, "--n", "40", "--seed", "5"],
                       check=True, capture_output=True)
        subprocess.run([py, os.path.join(ROOT, "tools", "audit_synth.py"), cls.out], capture_output=True)
        with open(os.path.join(cls.out, "audit.json"), encoding="utf-8") as fh:
            cls.audit = json.load(fh)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def find(self, key, o=None):
        o = self.audit if o is None else o
        if isinstance(o, dict):
            if key in o:
                return o[key]
            for v in o.values():
                r = self.find(key, v)
                if r is not None:
                    return r
        return None

    def test_no_grey_mush(self):
        g = self.find("window_grey")
        self.assertIsNotNone(g, "the audit has no window_grey row")
        self.assertEqual(g["count"], 0, g)

    def test_no_window_turned_wall(self):
        with open(os.path.join(self.out, "instances_synth.json"), encoding="utf-8") as fh:
            ims = json.load(fh)["images"]
        self.assertFalse(any("win_grey" in i for i in ims))


class TestOneResample(unittest.TestCase):
    """the sheet's R28, R91 (the author, 2026-12-11): one resample from the drawing to the network's input"""

    def test_sheet_never_over_the_input(self):  # the model only shrinks: a sheet at most SIZE is never resampled again
        self.assertLessEqual(sp.LONG_MAX, sp.SIZE)
        self.assertLessEqual(sp.SHEET_SHORT[1], sp.SIZE)

    def test_turn_and_scale_one_affine(self):  # a turned drawing goes to the sheet by one warp, the points with it
        img = np.full((sp.CH, sp.CW), 255, np.uint8)
        img[100:110, 200:600] = 0
        out, A = sp.to_sheet(img, 0.5, 30.0, 0.0)
        self.assertLessEqual(max(out.shape), sp.LONG_MAX)
        x, y = np.float64([400, 105]) @ A[:, :2].T + A[:, 2]
        self.assertLess(out[int(round(y)), int(round(x))], 64)


if __name__ == "__main__":
    unittest.main()
