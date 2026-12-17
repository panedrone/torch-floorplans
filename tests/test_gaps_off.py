"""Sliding doors and openings switched off (SLIDE_DRAWN, OPEN_DRAWN; the author 2026-12-16, by elimination): their
gaps are placed and cut as before, nothing is drawn in them, nothing labelled, no frames at the sliding doors' ends
(docs/adr/0030)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402


class TestGapsOff(unittest.TestCase):
    def test_placed_but_neither_drawn_nor_labelled(self):
        self.assertFalse(sp.SLIDE_DRAWN)
        self.assertFalse(sp.OPEN_DRAWN)
        state = dict(vars(sp))  # a plan drawn here leaves its per-plan state; put back after it
        seen = []
        keep = sp.annotate

        def annotate(walls, *a, **k):
            seen.extend(c[2] for wl in walls for c in wl.cuts if c[2] in ("door-s", "opening"))
            return keep(walls, *a, **k)

        def drawn(*a, **k):
            raise AssertionError("a sliding door or an opening drawn")

        sp.annotate, sp.draw_sliding, sp.draw_opening = annotate, drawn, drawn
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
        self.assertEqual(labels, [])

    def test_no_frames_at_their_ends(self):
        import random
        import numpy as np
        wl = sp.Wall((0.0, 80.0), (400.0, 80.0), 10.0)
        wl.cuts = [(150.0, 250.0, "door-s", 0, 0)]
        img = np.zeros((160, 400), np.uint8)
        sp.hollow_jambs(img, [wl], 0, random.Random(0))
        self.assertEqual(int(img.max()), 0)


if __name__ == "__main__":
    unittest.main()
