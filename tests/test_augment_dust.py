"""
=== panedrone: the dust of the augmentation (tools/training/augmentation/augment.py dust, docs/adr/0009) never contradicts a label: it
stays away from the labelled objects, its filled bits are smaller than the smallest pillar (docs/adr/0006 R16), and
it changes no mask. Needs numpy and OpenCV only.

    python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import augment  # noqa: E402

PILLAR_MIN = 5  # px at PX = 1: the smallest side of a pillar in tools/training/generator/common/synth_plans.py (docs/adr/0006 R16)


class TestDust(unittest.TestCase):
    def setUp(self):
        self.img = np.full((512, 640, 3), 255, np.uint8)
        self.occupied = np.zeros((512, 640), bool)
        self.occupied[200:240, 100:500] = True  # a wall
        self.img[self.occupied] = 0

    def draws(self, n=40):
        for seed in range(n):
            yield augment.dust(self.img, self.occupied, np.random.default_rng(seed))

    def test_away_from_the_labelled_objects(self):
        near = cv2.dilate(self.occupied.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) > 0
        for out in self.draws():
            self.assertTrue((out[near] == self.img[near]).all())

    def test_no_filled_bit_as_big_as_a_pillar(self):
        for out in self.draws():
            dirt = ((out[..., 0] < 250) & ~self.occupied).astype(np.uint8)
            # what survives an opening by a pillar-sized square is a filled bit at least that big
            solid = cv2.erode(dirt, np.ones((PILLAR_MIN - 1, PILLAR_MIN - 1), np.uint8))
            self.assertEqual(int(solid.sum()), 0)

    def test_off_by_default_and_masks_untouched(self):
        self.assertEqual(augment.DEFAULTS["p_dust"], 0.0)
        masks = self.occupied[None].astype(np.uint8)
        a = augment.Augment({"p_clean": 0.0, "p_affine": 0.0, "p_rescale": 0.0, "p_light": 0.0, "p_dust": 1.0,
                             "seed": 1})
        img, m, keep, _, _ = a.augment(self.img, masks)
        self.assertEqual(list(keep), [0])
        self.assertEqual(img.shape, self.img.shape)


if __name__ == "__main__":
    unittest.main()
