"""The golden stand of the openings, positives and negatives as approved by the author (tests/golden_cases.py)."""
import unittest

from golden_cases import golden_tests

TestGolden = golden_tests("openings")

if __name__ == "__main__":
    unittest.main()
