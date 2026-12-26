"""tools/common/schedule.py: the whole schedule in one place, the stages as the training runs them"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import schedule  # noqa: E402


class TestSchedule(unittest.TestCase):
    def test_the_two_rows(self):
        s = schedule.parse_schedule(schedule.SCHEDULE)
        self.assertEqual([schedule.stage_of(s, e) for e in (1, 40, 41, 170, 200)],
                         [("heads", 1e-3), ("heads", 1e-3), ("4+", 1e-3), ("4+", 1e-3), ("4+", 1e-3)])

    def test_stretched(self):
        s = schedule.parse_schedule(schedule.scaled_schedule(schedule.SCHEDULE, 120))
        self.assertEqual([last for last, _, _ in s], [24, 120])


if __name__ == "__main__":
    unittest.main()
