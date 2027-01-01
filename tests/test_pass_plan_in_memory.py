"""The pass (tools/training/augmentation/augment_set.py --draw) makes a plan's scenes from the image the generator just drew, in memory:
the very pixels its file holds, so no scene changes when nothing is read back; without the audit (build_run.AUDIT,
off by default) the plan is not written at all."""
import os
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402
import scenes  # noqa: E402


class TestPlanInMemory(unittest.TestCase):
    def test_memory_is_the_file(self):
        state = dict(vars(sp))
        try:
            with tempfile.TemporaryDirectory() as out:
                os.makedirs(os.path.join(out, "images"))
                for j in range(3):
                    entry, anns, _ = sp._one_plan((out, 5, j))
                    path = os.path.join(out, "images", entry["file_name"])
                    _, a, _, _ = scenes.load_image_polys(path, entry, [], 1024)
                    _, b, _, _ = scenes.load_image_polys(path, entry, [], 1024, sp.LAST_PLAN)
                    self.assertEqual(a.shape, b.shape)
                    self.assertTrue(np.array_equal(a, b), j)
        finally:
            vars(sp).clear()
            vars(sp).update(state)

    def test_not_kept_not_written(self):
        state = dict(vars(sp))
        try:
            sp.KEEP_PLAN = False
            with tempfile.TemporaryDirectory() as out:
                os.makedirs(os.path.join(out, "images"))
                sp._one_plan((out, 5, 0))
                self.assertEqual(os.listdir(os.path.join(out, "images")), [])
                self.assertEqual(sp.LAST_PLAN.ndim, 2)
        finally:
            vars(sp).clear()
            vars(sp).update(state)

    def test_audit_off_by_default(self):
        import build_run
        self.assertFalse(build_run.AUDIT)


if __name__ == "__main__":
    unittest.main()
