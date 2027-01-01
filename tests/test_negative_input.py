"""docs/adr/0065: the network sees the negative -- the picture turned over (255 less every level) before it becomes a
tensor: the training's scenes (plan_scene.Plans), the validation (data.PlanDataset), the inference
(plan_io.prepare for a checkpoint with the key "neg"); the model takes the picture as it comes"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import model as mdl  # noqa: E402
import plan_io  # noqa: E402
from test_walls_gen import setUpModule, tearDownModule  # noqa: E402,F401  (the plan generator's state put back after)


class TestNegativeInput(unittest.TestCase):
    def test_inference_picture_turned_over(self):
        for shape in ((40, 60, 3), (2000, 1500, 3), (300, 200)):
            bgr = np.random.randint(0, 256, shape, np.uint8)
            for colour in (False, True):
                g, s = plan_io.prepare(bgr, 1024, colour, up=False)
                n, s2 = plan_io.prepare(bgr, 1024, colour, up=False, neg=True)
                self.assertEqual(s, s2)
                self.assertTrue(np.array_equal(n, 255 - g))

    def test_model_does_not_turn_it_over(self):
        for pad in (False, True):
            net = mdl.build(coco=False, size=64, pad=pad, neg=True)
            self.assertTrue(net.neg)
            self.assertEqual(type(net.transform).__name__, "PadTransform" if pad else "GeneralizedRCNNTransform")

    def test_scene_picture_turned_over(self):
        import plan_scene
        aug = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runs", "augment_v101.json")
        if not os.path.exists(aug):
            self.skipTest("no recipe")
        pos = plan_scene.Plans(1, 10, 5, aug, 512).scene(3)
        neg = plan_scene.Plans(1, 10, 5, aug, 512, neg=True).scene(3)
        self.assertTrue(np.array_equal(neg[0], 255 - pos[0]))
        for k in pos[1]:
            if isinstance(pos[1][k], np.ndarray):
                self.assertTrue(np.array_equal(pos[1][k], neg[1][k]), k)


if __name__ == "__main__":
    unittest.main()
