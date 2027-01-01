"""The bay in the outline of the house (the author, 2026-12-31, docs/adr/0117) and the training labels by a shaky hand
(docs/adr/0118)."""
import os
import random
import sys
import unittest
from unittest import mock

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402
import plan_scene  # noqa: E402

PLANS = 60


class TestBays(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        state = dict(vars(sp))  # a plan drawn here leaves its per-plan state; put back after it
        cls.got, keep = [], sp.render

        def render(walls, rooms, poly, rnd):
            img = keep(walls, rooms, poly, rnd)
            faces = [w for w in walls if w.bay]
            cls.got.append((dict(sp._BAY[0]) if sp._BAY else None, [list(w.cuts) for w in faces],
                            [sp.window_label(w, *w.cuts[0][:2]) for w in faces if w.cuts]))
            return img

        try:
            with mock.patch.object(sp, "render", render), mock.patch.object(sp, "KEEP_PLAN", False):
                for i in range(PLANS):
                    n = len(cls.got)
                    sp._one_plan(("", 230, i))
                    del cls.got[n:-1]  # the last try alone
        finally:
            vars(sp).clear()
            vars(sp).update(state)

    def test_every_face_one_window_and_no_door(self):
        bays = [g for g in self.got if g[0]]
        self.assertGreater(len(bays), PLANS * sp.P_BAY / 2)
        self.assertEqual({b["kind"] for b, _, _ in bays}, {"arc", "posts", "glass"})
        for b, cuts, _ in bays:
            self.assertEqual(len(cuts), 3 if b["kind"] == "posts" else 5)
            self.assertTrue(all(len(c) == 1 and c[0][2] == "window" for c in cuts), (b, cuts))
        self.assertFalse([1 for b, cuts, _ in self.got if not b and cuts])

    def test_labels_of_the_panes_do_not_overlap(self):
        for b, _, labels in self.got:
            for p, q in zip(labels, labels[1:]):
                over, _ = cv2.intersectConvexConvex(np.float32(p), np.float32(q))
                self.assertLess(over, 0.05 * min(cv2.contourArea(np.float32(p)), cv2.contourArea(np.float32(q))), b)


class TestShakyLabels(unittest.TestCase):
    def test_edges_move_within_the_share(self):
        r = random.Random(1)
        for t in (3, 7, 20, 60):
            box = np.float32([[50, 50], [250, 50], [250, 50 + t], [50, 50 + t]])
            most, seen = min(0.15 * t, plan_scene.SHAKE_MAX), []
            for _ in range(300):
                d = np.abs(plan_scene.shaken(box, 0.15, r) - box)
                self.assertLessEqual(float(d.max()), most + 1e-3)
                seen.append(float(d.max()))
            self.assertGreater(max(seen), 0.9 * most)

    def test_the_picture_is_the_same_and_off_is_exact(self):
        aug = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runs", "augment_v101.json")
        if not os.path.exists(aug):
            self.skipTest("no augmentation recipe here")
        state = dict(vars(sp))
        try:
            a, b, c = (plan_scene.Plans(1, 10, 5, aug, 512, shake=v).drawn(3) for v in (0.0, 0.0, 0.15))
        finally:
            vars(sp).clear()
            vars(sp).update(state)
        self.assertEqual(a[1], c[1])
        self.assertEqual(a[2], b[2])
        self.assertEqual([k for k, _ in a[2]], [k for k, _ in c[2]])
        self.assertNotEqual(a[2], c[2])


if __name__ == "__main__":
    unittest.main()
