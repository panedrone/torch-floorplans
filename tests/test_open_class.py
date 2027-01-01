"""An opening of two dashed lines is labelled, one of a single line is drawn with no label (docs/adr/0109)."""
import os
import random
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "common"))
import tools_path  # noqa: E402,F401
import open_brushes as OB  # noqa: E402
import plan_io  # noqa: E402
import scenes  # noqa: E402
import synth_plans as sp  # noqa: E402

NAMES = ["wall", "opening", "open-line"]


def band(y0, y1, score, cls="opening"):
    return {"class": cls, "score": score, "poly": [0, y0, 100, y0, 100, y1, 0, y1]}


class TestOpenClass(unittest.TestCase):
    def test_label_by_the_lines_drawn(self):
        for t in (3.0, 12.0, 24.0):
            for brush in OB.BRUSHES:
                wl = sp.Wall((20.0, 60.0), (220.0, 60.0), t)
                wl.cuts = [(50.0, 150.0, "opening", 0, 0)]
                img = np.full((120, 240), 255, np.uint8)
                sp.draw_opening(img, wl, 50.0, 150.0, 0, random.Random(1), sub=brush)
                two = brush == "double" and OB.section("double", t * sp._TSCALE) is not None
                got = [k for k, _, _ in sp.annotate([wl]) if k != "wall"]
                self.assertEqual(got, ["opening"] if two else [], (t, brush))
                things = [k for k, _, _ in sp.annotate([wl], objects=True) if k != "wall"]
                self.assertEqual(things, ["opening"], (t, brush))  # one kind of thing to the placement

    def test_one_line_or_two_even_in_the_throw(self):
        w = {n: b["weight"] for n, b in OB.BRUSHES.items()}
        self.assertEqual(w["double"], w["face"] + w["axis"])

    def test_no_class_of_one_line(self):  # dashed or solid
        self.assertNotIn("gap-line", scenes.TRAIN_CLASSES)
        self.assertNotIn("open-line", scenes.TRAIN_CLASSES)

    def test_a_checkpoint_with_the_class_gives_an_opening_once(self):
        """v225-v227 name their own classes, and what both found is given out once"""
        two, line, far, wall = band(0, 20, .9), band(0, 4, .6, "open-line"), band(60, 64, .7, "open-line"), band(0, 20, .5, "wall")
        self.assertEqual(plan_io.one_opening([line, two, far, wall], NAMES), [two, far, wall])
        self.assertEqual(plan_io.one_opening([line, two], ["wall", "opening"]), [line, two])  # an old checkpoint


if __name__ == "__main__":
    unittest.main()
