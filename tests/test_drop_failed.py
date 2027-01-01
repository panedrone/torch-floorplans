"""tools/training/torch/drop_failed.py: each scene of a dropped plan replaced by the next good scene of the same epoch"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import drop_failed  # noqa: E402


class TestReplacements(unittest.TestCase):
    def test_same_epoch_in_order(self):
        # 2 epochs of 3 scenes over 4 plans: e1 = plans 0,1,2; e2 = plans 3,0,1
        r = drop_failed.replacements({"synth_1_00000.png"}, 2, 3, 4)
        self.assertEqual(r, {"e001_0000": "e001_0001", "e002_0001": "e002_0000"})

    def test_nothing_dropped(self):
        self.assertEqual(drop_failed.replacements(set(), 2, 3, 4), {})


if __name__ == "__main__":
    unittest.main()
