"""data.PlanScenes (train.py --draw, the author 2026-12-23: the plans drawn on the fly, no file written) makes the
same scenes as the pass of tools/training/augmentation/augment_set.py --draw read back by data.PreScenes, byte for byte"""
import os
import shutil
import sys
import tempfile
import unittest

import torch

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)

import augment_set  # noqa: E402
import plan_scene  # noqa: E402
from data import TRAIN_CLASSES, PlanScenes, PreScenes  # noqa: E402

from test_walls_gen import setUpModule, tearDownModule  # noqa: E402,F401  (the plan generator's state put back after)

RECIPE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "runs", "augment_v101.json")


class TestPlanScenes(unittest.TestCase):
    def test_same_as_the_pass(self):
        keep, plan_scene.FOUR_SETS = plan_scene.FOUR_SETS, False  # the pass knows no sets (docs/adr/0131)
        self.addCleanup(setattr, plan_scene, "FOUR_SETS", keep)
        dark, plan_scene.DARK_SHEET = plan_scene.DARK_SHEET, 0  # ... nor the dark sheets thrown again (docs/adr/0127)
        self.addCleanup(setattr, plan_scene, "DARK_SHEET", dark)
        recipe = RECIPE if os.path.isfile(RECIPE) else None
        tmp = tempfile.mkdtemp()
        try:
            out = os.path.join(tmp, "aug")
            augment_set.run([out, "--data", os.path.join(tmp, "synth"), "--draw", "1", "--plans", "3", "--epochs",
                             "2", "--steps", "4", "--seed", "0", "--cpu", "--workers", "2",
                             *(["--augment", recipe] if recipe else [])])
            pre = PreScenes(out, classes=TRAIN_CLASSES)
            fly = PlanScenes(1, 3, 2, 4, recipe or augment_set.scenes.AUG_JSON, classes=TRAIN_CLASSES)
            for i in range(8):
                x, a = fly[i]
                y, b = pre[i]
                self.assertEqual(x.shape, y.shape, i)
                self.assertTrue(torch.equal(x, y), i)
                self.assertTrue(torch.equal(a["labels"], b["labels"]), i)
                self.assertTrue(torch.equal(a["masks"], b["masks"]), i)
                self.assertTrue(torch.allclose(a["boxes"], b["boxes"]), i)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
