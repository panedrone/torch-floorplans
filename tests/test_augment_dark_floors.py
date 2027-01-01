"""docs/adr/0008, "The darkest and the faintest scene" (2026-12-16), on micro-scenes (docs/adr/0030): the camera in bad
light and the grey paper never leave a scene darker or fainter than the real drawings -- its paper (p90) at
light_min_paper at least, its lines (p90 - p2) light_min_contrast off it; where a step cannot keep both, the scene is
left as it was."""
import os
import sys
import unittest

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import micro  # noqa: E402
import augment  # noqa: E402  (tools/ is on the path through micro)

CFG = augment.DEFAULTS
SEEDS = range(60)


def scene(line_tone=micro.INK):
    """a wall with a window on white paper, its ink at line_tone -> RGB"""
    wl = micro.wall(12.0, [(160.0, 240.0, "window", 0, 0)])
    g = micro.draw(wl, 3)
    if line_tone != micro.INK:
        g = np.where(g < 255, np.maximum(g, line_tone), g).astype(np.uint8)
    return cv2.cvtColor(g, cv2.COLOR_GRAY2RGB)


def paper_and_lines(img):
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY) if img.ndim == 3 else img
    p90, p2 = np.percentile(g, (90, 2))
    return p90, p90 - p2


class TestDarkFloors(unittest.TestCase):
    def check(self, step, img):
        """every result of the step: the image as it was, or both floors kept -> how many were spoiled"""
        spoiled = 0
        for seed in SEEDS:
            out = step(img, np.random.default_rng(seed), CFG)
            if out is img:
                continue
            spoiled += 1
            paper, lines = paper_and_lines(out)
            self.assertGreaterEqual(paper, CFG["light_min_paper"] - 0.5, f"seed {seed}: the paper")
            self.assertGreaterEqual(lines, CFG["light_min_contrast"] - 0.5, f"seed {seed}: the lines")
        return spoiled

    def test_floors_are_the_real_drawings(self):
        # docs/adr/0127 (the author, 2027-01-01): dark paper back (200 by docs/adr/0042), the lines as far off it as before
        self.assertEqual(CFG["light_min_paper"], 140)
        self.assertEqual(augment.PAPER_MEDIAN_MIN, 140)
        self.assertEqual(CFG["light_min_contrast"], 120)
        self.assertEqual(CFG["paper_tone"], [150, 240])
        self.assertEqual((CFG["light_ev"], CFG["light_field"], CFG["light_shadow"]), ([-1.5, 0.5], 0.3, [0.1, 0.3]))

    def test_camera_in_bad_light(self):
        self.assertGreater(self.check(augment.camera_light, scene()), 0, "the step must still darken some scenes")

    def test_grey_paper(self):
        self.assertGreater(self.check(augment.grey_paper, scene()), 0, "the step must still grey some scenes")

    def test_grey_paper_on_grey_lines_leaves_the_scene(self):
        """lines of 160 on white: an even paper of the range cannot keep them 90 off it, only the sheet's slow
        gradient may now and then -- the floors hold, and the scene stays as it was nearly always"""
        spoiled = self.check(augment.grey_paper, scene(160))
        self.assertLessEqual(spoiled, len(SEEDS) // 10)

    def test_camera_on_grey_lines_keeps_the_floors(self):
        self.check(augment.camera_light, scene(160))


if __name__ == "__main__":
    unittest.main()
