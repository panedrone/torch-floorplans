"""Sliding doors and openings: switched off 2026-12-16 (SLIDE_DRAWN, OPEN_DRAWN; the author, by elimination), on
again 2026-12-17 (v101.23, the author: the cause was not in them) -- placed, drawn and labelled (docs/adr/0030)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402


class TestGapsOff(unittest.TestCase):
    def test_placed_drawn_and_labelled(self):
        self.assertTrue(sp.SLIDE_DRAWN)
        self.assertTrue(sp.OPEN_DRAWN)
        state = dict(vars(sp))  # a plan drawn here leaves its per-plan state; put back after it
        seen = []
        keep = sp.annotate

        def annotate(walls, *a, **k):
            seen.extend(c[2] for wl in walls for c in wl.cuts if c[2] in ("door-s", "opening"))
            return keep(walls, *a, **k)

        sp.annotate = annotate
        try:
            with tempfile.TemporaryDirectory() as out:
                os.makedirs(os.path.join(out, "images"), exist_ok=True)
                labels = []
                for i in range(12):
                    _, anns, _ = sp._one_plan((out, 7, i))
                    labels += [a for a in anns if sp.CATS[a["category_id"]] in ("door-s", "opening")]
        finally:
            vars(sp).clear()
            vars(sp).update(state)
        self.assertIn("door-s", seen)  # the gaps are still placed
        self.assertIn("opening", seen)
        kinds = {sp.CATS[a["category_id"]] for a in labels}
        self.assertIn("door-s", kinds)  # drawn and labelled again
        self.assertIn("opening", kinds)


if __name__ == "__main__":
    unittest.main()
