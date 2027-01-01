"""The stand of the walls (tools/training/generator/common/stand.py walls): every case draws the picture the author approved."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stand_cases import stand_tests  # noqa: E402

TestStand = stand_tests("walls")

if __name__ == "__main__":
    unittest.main()
