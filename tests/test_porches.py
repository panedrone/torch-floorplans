"""The porch before a street door (the author, 2027-01-01, docs/adr/0127): a wall parallel to the house wall, nearer than
a door, with one opening of two dashed lines, before a door that swings into the house."""
import os
import random
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402

PLANS = 60


class TestPorches(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        state = dict(vars(sp))  # a plan drawn here leaves its per-plan state; put back after it
        cls.got, last, keep = [], [], sp.render

        def render(walls, rooms, poly, rnd):
            img = keep(walls, rooms, poly, rnd)
            made = [w for w in walls if w.porch]
            last[:] = [None]
            if made:
                house = next(w for w in walls if w.porches)
                front = made[1]
                labels = [p for k, p, _ in sp.annotate([front]) if k == "opening"]
                last[:] = [dict(walls=len(made), cuts=list(front.cuts), house=list(house.cuts), span=house.porches[0], t=front.t,
                                near=sp.walls_near([house, front], 1e9), door=sp.door_px(), lines=sp.open_lines(front, *front.cuts[0][:2]),
                                labels=len(labels), inside=all(sp.clip_ok(p) for _, p, _ in sp.annotate(made)))]
            return img

        try:
            with mock.patch.object(sp, "render", render), mock.patch.object(sp, "KEEP_PLAN", False):
                for i in range(PLANS):
                    sp._one_plan(("", 235, i))
                    cls.got += last
        finally:
            vars(sp).clear()
            vars(sp).update(state)
        cls.porches = [g for g in cls.got if g]

    def test_some_plans_have_one(self):
        self.assertGreater(len(self.porches), 1)
        self.assertLess(len(self.porches), PLANS // 3)

    def test_nearer_than_a_door_and_not_glued(self):
        for g in self.porches:
            (_, _, gap), = g["near"]
            self.assertGreaterEqual(gap, g["t"] - 1e-3)
            self.assertLessEqual(gap, g["door"] * (1 + 1e-6))

    def test_one_opening_of_two_lines_labelled(self):
        for g in self.porches:
            self.assertEqual(g["walls"], 3)
            self.assertEqual([c[2] for c in g["cuts"]], ["opening"])
            self.assertEqual((g["lines"], g["labels"]), (2, 1))
            self.assertTrue(g["inside"], "a porch past the sheet's edge")

    def test_a_door_into_the_house_behind_it(self):
        for g in self.porches:
            s0, s1 = g["span"]
            behind = [c for c in g["house"] if s0 < c[1] and c[0] < s1]
            self.assertEqual(sum(c[2] in ("door", "door2") and c[3] > 0 for c in behind), 1)
            self.assertLessEqual({c[2] for c in behind}, {"door", "door2", "window"})

    def test_off_no_dice(self):
        poly = [(0, 0), (9, 0), (9, 9), (0, 9)]
        with mock.patch.object(sp, "P_PORCH", 0.0):
            self.assertIs(sp.add_porch([], poly, None, random.Random(1)), poly)


if __name__ == "__main__":
    unittest.main()
