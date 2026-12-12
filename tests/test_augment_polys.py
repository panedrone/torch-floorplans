"""
=== panedrone: the augmentation leaves the objects where they are (tools/augment.py augment_polys; docs/adr/0008: no
geometry, docs/adr/0012: the objects are polygons, no mask stack is made). A spoiled scene gives back the polygons it
took, with the boxes and the areas of the masks they draw; an object too small for a spoiled scene is not labelled
there and is labelled in a clean one. Needs numpy and OpenCV only.

    python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import augment  # noqa: E402
import scenes  # noqa: E402

H, W = 300, 420
OBJECTS = [  # a COCO-like annotation each: a wall, a slanted wall, a door, a bbox-only object
    {"segmentation": [[40, 50, 380, 50, 380, 62, 40, 62]]},
    {"segmentation": [[60, 100, 70, 95, 250, 260, 240, 266]]},
    {"segmentation": [[300, 150, 340, 150, 340, 190, 300, 190]]},
    {"bbox": [100, 200, 30, 12]},
]
TINY = {"segmentation": [[200, 20, 203, 20, 203, 22, 200, 22]]}  # 4 x 3 px: under min_area_px of the defaults
SPOILED = {"p_clean": 0.0, "p_light": 0.0}  # no camera light: the ink stays dark, the paper light
CLEAN = {"p_clean": 1.0}


def scene(objects):
    """-> a white sheet with the objects in black ink, their masks, their polygons"""
    img = np.full((H, W, 3), 255, np.uint8)
    masks = np.stack([scenes.ann_mask(a, H, W) for a in objects]) > 0
    img[masks.any(0)] = 0
    return img, masks, [scenes.ann_polys(a) for a in objects]


class TestPolygonPath(unittest.TestCase):
    def test_a_spoiled_scene_keeps_the_objects_in_place(self):
        img, masks, polys = scene(OBJECTS)
        for seed in range(16):
            out, p2, keep, boxes, area = augment.Augment({**SPOILED, "seed": seed}).augment_polys(img, polys)
            self.assertEqual(out.shape, img.shape)
            self.assertEqual(keep.tolist(), [0, 1, 2, 3])
            for j, rings in enumerate(p2):
                self.assertEqual([r.tolist() for r in rings], [r.tolist() for r in polys[j]])
                ys, xs = np.nonzero(masks[j])
                np.testing.assert_allclose(
                    boxes[j], [ys.min() / H, xs.min() / W, (ys.max() + 1) / H, (xs.max() + 1) / W], atol=1e-6)
                self.assertEqual(area[j], masks[j].sum())
            # and so did the image: the ink is where the objects are
            ink = out[..., 0] < 128
            self.assertGreater((ink & masks.any(0)).sum() / masks.any(0).sum(), 0.97)
            self.assertLess((ink & ~masks.any(0)).sum() / ink.size, 0.01)

    def test_a_small_object_is_labelled_in_a_clean_scene_only(self):
        img, masks, polys = scene(OBJECTS + [TINY])
        self.assertLess(masks[4].sum(), augment.DEFAULTS["min_area_px"])
        for seed in range(4):
            _, p2, keep, boxes, _ = augment.Augment({**SPOILED, "seed": seed}).augment_polys(img, polys)
            self.assertEqual((keep.tolist(), len(p2), len(boxes)), ([0, 1, 2, 3], 4, 4))
            out, p2, keep, _, area = augment.Augment({**CLEAN, "seed": seed}).augment_polys(img, polys)
            self.assertEqual(keep.tolist(), [0, 1, 2, 3, 4])
            self.assertEqual(area[4], masks[4].sum())
            self.assertEqual(out.tolist(), img.tolist())

    def test_a_plan_of_small_objects_only_keeps_them(self):
        img, masks, polys = scene([TINY])
        _, p2, keep, _, area = augment.Augment({**SPOILED, "seed": 0}).augment_polys(img, polys)
        self.assertEqual((keep.tolist(), len(p2), area.tolist()), ([0], 1, [masks[0].sum()]))


if __name__ == "__main__":
    unittest.main()
