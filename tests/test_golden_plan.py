"""The golden stand of the plan, as approved by the author (tests/golden_cases.py)."""
import unittest

from golden_cases import golden_tests

TestGolden = golden_tests("plan")

if __name__ == "__main__":
    unittest.main()
