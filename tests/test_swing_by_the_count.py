"""spec_simulator_plan, "The swing by the plan's count" (the author, 2026-12-28): the one entry of a small room and a door
from the street are tried first on the side, in or out, that the plan holds fewer of."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402


class TestSwingByTheCount(unittest.TestCase):
    def test_swing_by_the_count(self):
        self.assertTrue(sp.SWING_EVEN)
        self.assertIsNone(sp.swing_first({"in": 1, "out": 1}, 1))
        self.assertEqual(sp.swing_first({"in": 0, "out": 1}, 1), 1)
        self.assertEqual(sp.swing_first({"in": 0, "out": 1}, -1), -1)
        self.assertEqual(sp.swing_first({"in": 2, "out": 1}, 1), -1)


if __name__ == "__main__":
    unittest.main()
