"""The stand of the openings (tools/training/generator/common/stand.py openings): every case draws the picture the author approved."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stand_cases import stand_tests  # noqa: E402

TestStand = stand_tests("openings")

if __name__ == "__main__":
    unittest.main()
