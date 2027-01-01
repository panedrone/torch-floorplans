"""The garage gate stands in a thick wall alone (the author, 2026-12-31, docs/adr/0112)."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402

PLANS = 24


class TestGateWalls(unittest.TestCase):
    def test_no_gate_in_a_thin_wall(self):
        state = dict(vars(sp))  # a plan drawn here leaves its per-plan state; put back after it
        gates, keep = [], sp.annotate

        def annotate(walls, *a, **k):
            gates.extend((round(wl.t * sp._TSCALE, 2), wl.outer) for wl in walls for c in wl.cuts
                         if c[2] == "empty" and c[4] == sp.GAP_LINE)
            return keep(walls, *a, **k)

        try:
            with mock.patch.object(sp, "annotate", annotate):
                for i in range(PLANS):
                    sp._one_plan(("", 229, i))
        finally:
            vars(sp).clear()
            vars(sp).update(state)
        self.assertTrue(gates, "no gate at all")
        self.assertGreaterEqual(min(t for t, _ in gates), sp.GARAGE_MIN_T - 0.01)


if __name__ == "__main__":
    unittest.main()
