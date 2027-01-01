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
        self.assertEqual([last for last, _, _ in s], [40, 200])
        self.assertEqual([schedule.stage_of(s, e) for e in (1, 40, 41, 200)],
                         [("heads", 1e-3), ("heads", 1e-3), ("4+", 1e-3), ("4+", 1e-3)])

    def test_the_build_ends_where_the_schedule_does(self):
        import build_run
        self.assertEqual(build_run.EPOCHS, schedule.parse_schedule(schedule.SCHEDULE)[-1][0])
        self.assertEqual(build_run.PLANS, build_run.EPOCHS * build_run.STEPS)  # no plan twice in a run (docs/adr/0131)

    def test_stretched(self):
        s = schedule.parse_schedule(schedule.scaled_schedule(schedule.SCHEDULE, 60))
        self.assertEqual([last for last, _, _ in s], [12, 60])


if __name__ == "__main__":
    unittest.main()
