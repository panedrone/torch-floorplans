"""
=== panedrone: walls, not plans (the author's ADR of 2026-12-23): tools/training/generator/walls/walls_gen.py and the loader that draws on the
fly (tools/training/torch/data.py WallScenes).
"""
import os
import sys
import unittest
from unittest import mock

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.join(ROOT, "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import data  # noqa: E402
import walls_gen as G  # noqa: E402
from scenes import TRAIN_CLASSES  # noqa: E402

_SAVED = {}


def _plain(v):
    return not (callable(v) or isinstance(v, type(sys)))


def setUpModule():
    """the plan generator's per-drawing state, which tools/training/generator/walls/walls_brush.py sets as _one_plan_try() does, kept to be put
    back after: the tests of the plans that run later see it as they would alone"""
    import synth_plans  # noqa: F401
    for name, m in list(sys.modules.items()):
        if name == "synth_plans" or name == "synth" or name.startswith("synth."):
            _SAVED[name] = {k: (v, type(v)(v) if isinstance(v, (list, dict, set)) else v) for k, v in vars(m).items()
                            if not k.startswith("__") and _plain(v)}


def tearDownModule():
    for name, saved in _SAVED.items():
        m = sys.modules[name]
        for k in [k for k, v in vars(m).items() if not k.startswith("__") and _plain(v) and k not in saved]:
            delattr(m, k)
        for k, (obj, snap) in saved.items():
            if isinstance(obj, list):
                obj[:] = snap
            elif isinstance(obj, (dict, set)):
                obj.clear()
                obj.update(snap)
            setattr(m, k, obj)


class TestWallsGen(unittest.TestCase):
    def test_same_seed_same_drawing(self):
        a, b = G.draw(5), G.draw(5)
        self.assertTrue(np.array_equal(a[0], b[0]))
        self.assertEqual([c for c, _ in a[1]], [c for c, _ in b[1]])

    def test_canvas_classes_and_joint(self):
        for s in range(30):
            with mock.patch.object(G.Drawing, "render", autospec=True, side_effect=G.Drawing.render) as render:
                img, objs = G.draw(s)
            self.assertEqual(img.shape, (G.SIZE, G.SIZE))
            self.assertTrue({c for c, _ in objs} <= set(TRAIN_CLASSES))
            self.assertGreaterEqual(sum(1 for c, _ in objs if c == "wall"), 2)  # the start is a joint
            # one instance at least (the author, 2026-12-23), drawn: an opening of one line has no label (docs/adr/0109)
            self.assertTrue(any(g[3] != "empty" for g in render.call_args[0][0].gaps))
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
        x2, t2 = data.WallScenes(1, 2, 8, os.path.join(ROOT, "runs", "augment_v101.json"))[3]
        self.assertTrue(bool((x == x2).all()))  # a loader started again gets the same first scenes (the statistics
        # of the drawings before a scene weigh its coins: walls_gen.Stats)


if __name__ == "__main__":
    unittest.main()
