"""The golden stand of the windows, positives and negatives as approved by the author (tests/golden_cases.py)."""
import unittest

from golden_cases import golden_tests

TestGolden = golden_tests("windows")

if __name__ == "__main__":
    unittest.main()
