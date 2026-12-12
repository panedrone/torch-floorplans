"""Unit tests of the furniture's rules of docs/specs/simulator/spec_simulator_furniture.md, one class a rule.

    .venv\\Scripts\\python.exe -m unittest tests.test_furniture_rules

R5 (done 2026-12-11): a fixture flush at a wall is drawn open there, its side lines running into the wall.
R93 (2026-12-11): a box with one diagonal is a piece of its own, in a corner mostly."""
import os
import random
import sys
import unittest

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import synth_plans as sp  # noqa: E402

INK = 90


def corner_walls():
    """a room's top-left corner: walls 10 px thick along the top and the left, grown by a px as furnish() grows them
    -> wz, and the first free pixel off both faces"""
    wz = np.zeros((120, 160), np.uint8)
    wz[:10, :] = 1
    wz[:, :10] = 1
    return cv2.dilate(wz, np.ones((3, 3), np.uint8)), 11


def piece(kind, w=40, h=30):
    return sp._symbol(kind, w, h, INK, random.Random(3))


class TestFixtureOpenAtTheWall(unittest.TestCase):
    """R5"""

    def test_back_open_side_lines_reach_the_wall(self):
        wz, f = corner_walls()
        P = piece("sink")
        o = sp._open_at_walls(P, 40, f, 0, 0, wz)
        self.assertIsNotNone(o)
        Q, X, Y, opened = o
        self.assertEqual((X, Y), (40, f - 1))  # onto the ring of the face
        self.assertTrue((Q[0, 1:-1] == 255).all())  # no back line
        self.assertLess(Q[0, 0], 200)  # the side lines run into the wall
        self.assertLess(Q[0, -1], 200)
        self.assertTrue((Q[1:] == P[1:]).all())  # the rest as drawn: the front line, the basin

    def test_corner_opens_both_walls(self):
        wz, f = corner_walls()
        Q, X, Y, opened = sp._open_at_walls(piece("bath"), f, f, 0, -1, wz)
        self.assertEqual((X, Y), (f - 1, f - 1))
        self.assertTrue((Q[0, :-1] == 255).all() and (Q[:-1, 0] == 255).all())
        self.assertLess(Q[-1, 1], 200)  # the front line from wall to wall
        self.assertLess(Q[1, -1], 200)

    def test_no_wall_along_the_edge_stays_closed(self):
        wz, f = corner_walls()
        self.assertIsNone(sp._open_at_walls(piece("counter"), 40, 50, 0, 0, wz))  # in the room, off the wall

    def test_movable_pieces_never_open(self):
        for k in ("bed", "sofa", "armchair", "table", "stairs-turn", "box-diag"):
            self.assertNotIn(k, sp.OPEN_KINDS)


class TestBoxWithOneDiagonal(unittest.TestCase):
    """R93"""

    def test_one_diagonal(self):
        for seed in range(6):
            P = sp._symbol("box-diag", 30, 30, INK, random.Random(seed))
            a = P[np.arange(5, 25), np.arange(5, 25)] < 200
            b = P[np.arange(5, 25), 29 - np.arange(5, 25)] < 200
            self.assertNotEqual(a.all(), b.all(), seed)  # one diagonal, never two, never none

    def test_in_a_corner_mostly(self):
        self.assertIn("box-diag", sp.FURN)
        self.assertGreater(sp._CORNER["box-diag"], 0.5)
        self.assertLess(sp._OFF_WALL["box-diag"], 0.5)


if __name__ == "__main__":
    unittest.main()
