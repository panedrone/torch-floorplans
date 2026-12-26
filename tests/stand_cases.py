"""The stand of a class (tools/training/generator/common/stand.py): a TestCase with a test a case, each drawing its approved reference pixel
for pixel and label for label; skipped on a machine other than the one the class was approved on."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.join(ROOT, "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import stand  # noqa: E402


def stand_tests(cls):
    """-> a TestCase class with test_every_case_approved and a test_<case> for every case of the class"""
    def approved(self):
        with open(os.path.join(stand.ref_dir(cls), "approvals.json"), encoding="utf-8") as fh:
            self.assertEqual(sorted(json.load(fh)["cases"]), sorted(stand.module(cls).CASES))

    def test(case):
        def run(self):
            if stand.foreign(cls):
                self.skipTest(stand.foreign(cls))
            why = stand.check(cls, case)
            self.assertIsNone(why, f"{cls}/{case}: {why}")
        return run

    body = {"test_every_case_approved": approved}
    body.update({f"test_{case}": test(case) for case in stand.module(cls).CASES})
    return type(f"TestStand_{cls}", (unittest.TestCase,), body)
