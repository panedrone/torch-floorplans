"""spec_simulator_plan, "Walls the plan's door apart" (the author, 2026-12-28, 2026-12-29; docs/adr/0097): two walls
side by side stand the plan's single door apart at least, face to face, so that a person gets through. Every step
that places a wall places it so; this run fails where a plan as drawn holds a pair nearer."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402
from test_walls_gen import setUpModule, tearDownModule  # noqa: E402,F401  (the generator's state put back after)

N = 40


class TestWallsADoorApart(unittest.TestCase):
    def test_the_measure_sees_walls_too_near(self):
        a = sp.Wall((100, 100), (400, 100), 10)
        b = sp.Wall((150, 140), (350, 140), 10)  # 30 px of paper between the faces
        self.assertEqual([round(g) for _, _, g in sp.walls_near([a, b], 40)], [30])
        self.assertEqual(sp.walls_near([a, b], 30), [])
        self.assertEqual(sp.walls_near([a, sp.Wall((400, 100), (700, 100), 10)], 40), [])  # one line: a wall going on
        self.assertEqual(sp.walls_near([a, sp.Wall((150, 140), (165, 140), 10)], 40), [])  # beside it by a stub's length
        between = sp.Wall((100, 120), (400, 120), 30)  # the strip between the two is a wall
        self.assertEqual([w for w, o, _ in sp.walls_near([a, b, between], 40) if {id(w), id(o)} == {id(a), id(b)}], [])
        pillar = sp.Wall((150, 140), (350, 140), 10)
        pillar.pillar = True
        self.assertEqual(sp.walls_near([a, pillar], 40), [])

    def test_the_rule_is_on(self):
        self.assertTrue(sp.WALLS_APART)

    def test_no_plan_holds_walls_nearer_than_its_door(self):
        sp.KEEP_PLAN = False
        pairs = 0
        for i in range(N):
            sp._one_plan(("", 11, i))
            door = sp.door_px()
            self.assertGreater(door, 0)
            own = [w for w in sp._ROOM.walls if not w.porch]  # a porch stands nearer (docs/adr/0127, tests/test_porches.py)
            near = sp.walls_near(own, door * (1 - 1e-6) - 1e-6)
            self.assertEqual([(round(w.len), round(o.len), round(g / door, 3)) for w, o, g in near], [], f"plan {i}")
            pairs += len(sp.walls_near(sp._ROOM.walls, 3 * door))
        self.assertGreater(pairs, N)  # the measure had walls side by side to look at


if __name__ == "__main__":
    unittest.main()
