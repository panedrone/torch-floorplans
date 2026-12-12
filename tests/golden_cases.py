"""The golden stand's tests (tools/golden.py, the author 2026-12-11): a TestCase for one class of objects, one test a
case; each test draws the case again and requires its approved picture and labels (tests/golden/<class>/) pixel for
pixel. A case not approved fails too. A failure leaves the difference in tests/golden/<class>/candidates/CASE_diff.png;
the reference is replaced only on the author's word (tools/golden.py render CLASS, look, approve)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import golden  # noqa: E402


def golden_tests(cls):
    """-> a TestCase class with a test_<case> for every case of the class"""
    def test(case):
        def run(self):
            if golden.foreign():
                self.skipTest(golden.foreign())
            why = golden.check_case(cls, case)
            self.assertIsNone(why, f"{cls}/{case}: {why}")
        return run
    return type(f"TestGolden_{cls}", (unittest.TestCase,),
                {f"test_{case}": test(case) for case in golden.CLASSES[cls]})
