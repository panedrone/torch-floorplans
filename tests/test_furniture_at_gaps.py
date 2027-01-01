"""=== panedrone: docs/adr/0121 (the author, 2026-12-31): furniture may stand before every gap, not at the windows alone; the
gap, its lines and a door's swing stay free of it."""
import collections
import os
import sys
import unittest

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "common"))
import tools_path  # noqa: E402,F401
import synth_plans as sp  # noqa: E402

PLANS = 40


class TestFurnitureAtGaps(unittest.TestCase):
    def test_pieces_before_every_kind_and_in_no_label(self):
        near, inside = collections.Counter(), collections.Counter()
        state = dict(vars(sp))  # a plan drawn here leaves its per-plan state; put back after it
        self.addCleanup(lambda: (vars(sp).clear(), vars(sp).update(state)))
        furnish, at_gaps = sp.furnish, sp.pieces_at_gaps

        def wrap(f):
            def run(img, walls, *a):
                before = img.copy()
                out = f(img, walls, *a)
                ink = before.astype(int) - img > 40
                for kind, pp, _ in sp.annotate(walls, objects=True):
                    if kind in ("door", "door2", "door-s", "opening"):
                        m = np.zeros(img.shape, np.uint8)
                        cv2.fillPoly(m, [sp.ipoly(pp)], 1)
                        inside[kind] += int((ink & (m > 0)).sum() > 3)
                for wl in walls:
                    for a_, b, kind, *_ in wl.cuts:
                        d = wl.t / 2 + 0.35 * (b - a_)
                        m = np.zeros(img.shape, np.uint8)
                        cv2.fillPoly(m, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=a_ + 2, b=b - 2, n0=-d, n1=d))], 1)
                        near[kind] += int((ink & (m > 0)).any())
                return out
            return run

        sp.furnish, sp.pieces_at_gaps = wrap(furnish), wrap(at_gaps)
        for i in range(PLANS):
            sp._one_plan(("", 231, i))
        for kind in ("door", "door2", "door-s", "opening", "empty"):
            self.assertGreater(near[kind], 2, f"no piece before a {kind}")
        self.assertEqual(sum(inside.values()), 0, f"furniture inside a label: {dict(inside)}")


if __name__ == "__main__":
    unittest.main()
