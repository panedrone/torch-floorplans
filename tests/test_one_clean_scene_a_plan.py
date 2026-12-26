"""docs/adr/0040 (the author, 2026-12-17): one clean scene a plan. A clean scene is the plan as drawn, so a second
clean scene of the same plan was the same bytes as the first; the pass (tools/training/augmentation/augment_set.py --draw) now augments
every scene of a plan after its first clean one."""
import hashlib
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402
import augment_set  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestOneCleanScene(unittest.TestCase):
    def test_no_two_scenes_of_a_plan_alike(self):
        state, w = dict(vars(sp)), dict(augment_set._W)
        try:
            with tempfile.TemporaryDirectory() as tmp:
                aug = os.path.join(tmp, "aug.json")
                with open(os.path.join(ROOT, "runs", "augment_v101.json"), encoding="utf-8") as fh:
                    cfg = json.load(fh)
                with open(aug, "w", encoding="utf-8") as fh:
                    json.dump(dict(cfg, p_clean=0.9), fh)  # nearly every scene would be clean
                out, synth = os.path.join(tmp, "out"), os.path.join(tmp, "synth")
                for d in (os.path.join(out, "images"), os.path.join(out, "labels"), os.path.join(synth, "images")):
                    os.makedirs(d)
                augment_set._init_draw(synth, 3, aug, out, 512, 0, False, False)
                for j in range(2):
                    todo = [(e, j * 10 + e, j * 10 + e) for e in range(5)]
                    augment_set._draw((j, todo))
                    digests = []
                    for e, k, _ in todo:
                        with open(os.path.join(out, "images", f"e{e:03d}_{k:04d}.png"), "rb") as fh:
                            digests.append(hashlib.md5(fh.read()).hexdigest())
                    self.assertEqual(len(set(digests)), len(digests), f"plan {j}: two scenes alike")
        finally:
            vars(sp).clear()
            vars(sp).update(state)
            augment_set._W.clear()
            augment_set._W.update(w)


if __name__ == "__main__":
    unittest.main()
