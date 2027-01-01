"""One stand a class (the author, 2026-12-16: "each class has its own laws of labelling"): every class the network
learns (CATS) has a stand of its own in tools/training/generator/common/stand.py, and every stand belongs to a class."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.join(ROOT, "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import stand  # noqa: E402
import synth_plans as sp  # noqa: E402


class TestStandEveryClass(unittest.TestCase):
    def test_every_class_has_its_stand(self):
        self.assertEqual(sorted(stand.STAND_OF), sorted(sp.CATS))
        for cls, name in stand.STAND_OF.items():
            self.assertIn(name, stand.CLASSES, cls)
            self.assertTrue(os.path.isfile(os.path.join(ROOT, "tests", f"test_stand_{name}.py")), name)

    def test_every_stand_has_its_class(self):
        self.assertEqual(sorted(stand.CLASSES), sorted(set(stand.STAND_OF.values())))


if __name__ == "__main__":
    unittest.main()
