"""The four sets of a build's scenes (the author, 2027-01-01, docs/adr/0131): clean, augmented, turned, turned and augmented, a
quarter each by one throw; a clean scene is the drawing itself, an augmented one never is."""
import collections
import os
import sys
import unittest
from unittest import mock

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402
import build_run  # noqa: E402
import plan_scene  # noqa: E402

AUG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runs", "augment_v101.json")


class TestFourSets(unittest.TestCase):
    def test_a_quarter_each(self):
        got = [plan_scene.set_of(1, p) for p in range(40000)]
        n = collections.Counter(name for name, _ in got)
        self.assertEqual(set(n), set(plan_scene.SETS))
        for v in n.values():
            self.assertLess(abs(v / len(got) - 0.25), 0.01)
        turns = np.array([t for name, t in got if name.startswith("turned")])
        self.assertTrue(all(t == 0.0 for name, t in got if not name.startswith("turned")))
        self.assertLessEqual(np.abs(turns).max(), 15.0)
        self.assertLess(abs((turns > 0).mean() - 0.5), 0.02)
        self.assertLess(abs((np.abs(turns) < 7.5).mean() - 0.5), 0.02)

    def test_every_scene_its_own_plan(self):
        self.assertGreaterEqual(build_run.PLANS, build_run.EPOCHS * build_run.STEPS)

    @unittest.skipUnless(os.path.exists(AUG), "no augmentation recipe here")
    def test_clean_is_clean_and_augmented_is_not(self):
        keep = dict(vars(sp))
        try:
            plans = plan_scene.Plans(1, 1000, 1000, AUG)
            for name in plan_scene.SETS:
                turn = 9.0 if name.startswith("turned") else 0.0
                with mock.patch.object(plan_scene, "set_of", lambda draw, p: (name, turn)):
                    for p in range(12):
                        png = plans.drawn(p)[1]
                        self.assertEqual(sp._TURN[0], turn)
                        got = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_GRAYSCALE)
                        drawn = np.asarray(sp.LAST_PLAN)
                        drawn = cv2.cvtColor(drawn, cv2.COLOR_RGB2GRAY) if drawn.ndim == 3 and drawn.shape[2] == 3 else drawn.reshape(drawn.shape[:2])
                        f = min(1.0, plans.size / max(drawn.shape))
                        if f < 1.0:
                            drawn = cv2.resize(drawn, (round(drawn.shape[1] * f), round(drawn.shape[0] * f)), interpolation=cv2.INTER_AREA)
                        same = np.array_equal(got, drawn)
                        self.assertEqual(same, not name.endswith("augmented"), (name, p))
        finally:
            vars(sp).clear()
            vars(sp).update(keep)

    def test_no_blur_and_no_jpeg(self):
        import inspect

        import augment
        for f in (augment.scan_noise, augment.camera_light):
            code = inspect.getsource(f)
            self.assertNotIn("GaussianBlur", code)
            self.assertNotIn("jpeg", code.split('"""')[2].lower())
        steps = ("p_shear", "p_persp", "p_watermark", "p_dust", "p_badge", "p_light", "p_paper")
        here = os.path.join(os.path.dirname(augment.__file__), "augment.json")
        for path in (here, *([AUG] if os.path.exists(AUG) else [])):
            cfg = augment.load_config(path)
            self.assertEqual({cfg[k] for k in steps}, {0.5}, path)


if __name__ == "__main__":
    unittest.main()
