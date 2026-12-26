"""
=== panedrone: the polygon path of the augmentation (tools/training/augmentation/augment.py augment_polys, docs/adr/0012) spoils the image
exactly as the mask path does and moves the objects with it: with the same seed the images are equal, the turns and
the flip (no affine) give the very pixels of the turned masks for objects along the axes (fillPoly's edge pixels of a
slanted side differ by a few under a turn), and under an affine the masks drawn from the moved
polygons cover the warped masks. Needs numpy and OpenCV only.

    python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import augment  # noqa: E402
import scenes  # noqa: E402

H, W = 300, 420
OBJECTS = [  # a COCO-like annotation each: a wall, a slanted wall, a door, a bbox-only object
    {"segmentation": [[40, 50, 380, 50, 380, 62, 40, 62]]},
    {"segmentation": [[60, 100, 70, 95, 250, 260, 240, 266]]},
    {"segmentation": [[300, 150, 340, 150, 340, 190, 300, 190]]},
    {"bbox": [100, 200, 30, 12]},
]


def scene():
    img = np.full((H, W, 3), 255, np.uint8)
    masks = np.stack([scenes.ann_mask(a, H, W) for a in OBJECTS])
    img[masks.any(0) > 0] = 0
    return img, masks, [scenes.ann_polys(a) for a in OBJECTS]


def drawn(rings, h, w):
    m = np.zeros((h, w), bool)
    pm = augment.poly_mask(rings, h, w)
    if pm:
        x0, y0, c = pm
        m[y0:y0 + c.shape[0], x0:x0 + c.shape[1]] = c > 0
    return m


class TestPolygonPath(unittest.TestCase):
    def both(self, cfg, seed):
        img, masks, polys = scene()
        r1 = augment.Augment({**cfg, "seed": seed}).augment(img, masks)
        r2 = augment.Augment({**cfg, "seed": seed}).augment_polys(img, polys)
        return r1, r2

    def test_turns_and_flip_are_exact(self):
        cfg = {"p_affine": 0.0}
        for seed in range(16):
            (i1, m1, k1, b1, a1), (i2, p2, k2, b2, a2) = self.both(cfg, seed)
            self.assertTrue((i1 == i2).all())
            self.assertEqual(k1.tolist(), k2.tolist())
            for j, (m, rings) in enumerate(zip(m1, p2)):
                x, y = m > 0, drawn(rings, *i2.shape[:2])
                if j == 1:  # the slanted wall
                    self.assertGreater((x & y).sum() / (x | y).sum(), 0.98)
                    continue
                self.assertTrue((x == y).all())
                np.testing.assert_allclose(b1[j], b2[j], atol=1e-6)
                self.assertEqual(a1[j], a2[j])

    def test_affine_moves_the_objects_with_the_image(self):
        cfg = {"p_affine": 1.0}
        for seed in range(16):
            (i1, m1, k1, _, _), (i2, p2, k2, _, _) = self.both(cfg, seed)
            self.assertTrue((i1 == i2).all())
            for c in set(k1.tolist()) & set(k2.tolist()):
                x = m1[k1.tolist().index(c)] > 0
                y = drawn(p2[k2.tolist().index(c)], *i2.shape[:2])
                self.assertGreater((x & y).sum() / max(1, (x | y).sum()), 0.7)


if __name__ == "__main__":
    unittest.main()
