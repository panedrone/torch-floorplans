"""
=== panedrone: walls, not plans (the author's ADR of 2026-12-23): tools/walls_gen.py and the loader that draws on the
fly (tools/data.py WallScenes).
"""
import os
import sys
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import data  # noqa: E402
import walls_gen as G  # noqa: E402
from scenes import TRAIN_CLASSES  # noqa: E402


class TestWallsGen(unittest.TestCase):
    def test_same_seed_same_drawing(self):
        a, b = G.draw(5), G.draw(5)
        self.assertTrue(np.array_equal(a[0], b[0]))
        self.assertEqual([c for c, _ in a[1]], [c for c, _ in b[1]])

    def test_canvas_classes_and_joint(self):
        for s in range(30):
            img, objs = G.draw(s)
            self.assertEqual(img.shape, (G.SIZE, G.SIZE))
            self.assertTrue({c for c, _ in objs} <= set(TRAIN_CLASSES))
            self.assertGreaterEqual(sum(1 for c, _ in objs if c == "wall"), 2)  # the start is a joint
            self.assertTrue(any(c != "wall" for c, _ in objs))  # one instance at least (the author, 2026-12-23)
            for _, rings in objs:
                for r in rings:
                    self.assertTrue((r >= -1).all() and (r <= G.SIZE + 1).all())

    def test_no_window_in_a_thick_wall(self):
        for s in range(60):
            d = G.Drawing(__import__("random").Random(s))
            d.layout()
            d.fill()
            self.assertTrue(all(w.t <= G.WIN_T_MAX for w, _, _, kind, *_ in d.gaps if kind == "window"))

    def test_closet_has_an_entrance(self):
        for s in range(200):
            d = G.Drawing(__import__("random").Random(s))
            d.layout()
            d.fill()
            for walls, host, x0, x1 in d.closets:
                own = [g for g in d.gaps if g[0] in walls or (g[0] is host and x0 <= g[1] and g[2] <= x1)]
                self.assertTrue(own, f"seed {s}: a closet with no entrance")


class TestWallScenes(unittest.TestCase):
    def test_a_scene(self):
        ds = data.WallScenes(1, 2, 8, os.path.join(ROOT, "runs", "augment_v101.json"))
        x, t = ds[3]
        self.assertEqual(x.dtype.name if hasattr(x.dtype, "name") else str(x.dtype), "torch.uint8")
        self.assertLessEqual(max(x.shape[1:]), 1024)
        n = len(t["labels"])
        self.assertEqual(t["boxes"].shape, (n, 4))
        self.assertEqual(t["masks"].shape[0], n)
        x2, t2 = ds[3]
        self.assertTrue(bool((x == x2).all()))  # a run started again gets the same scenes


if __name__ == "__main__":
    unittest.main()
