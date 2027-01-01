"""spec_simulator_windows_from_pictures, "No zigzag in a window" (the author, 2026-12-28; docs/adr/0089): no line of a
window changes its face along the gap. The step (2026-12-23) and the pair end to end (2026-12-25) drew a middle line by
one face over half the gap and by the other over the other half; both are withdrawn and their code removed. This run
fails when such a picture comes back, under any name: nothing of the kind is drawn without the author's approval."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402
import plan_source  # noqa: E402
import window_brushes  # noqa: E402
from test_walls_gen import setUpModule, tearDownModule  # noqa: E402,F401  (the generator's state put back after)

GONE = ("WIN3_STEP", "WIN3_STEP_LEN", "WIN3_STEP_T_MAX", "P_WIN_PAIR", "WIN_PAIR_SPLIT", "WIN_PAIR_T_MIN",
        "WIN_PAIR_MID", "_win_pair", "step_len", "step_lens")
LEVELS = 60  # a line of one half of the gap this much darker than its place in the other half: a zigzag


def zigzag(box):
    """box: a window's picture, its gap along the rows' length -> a row across whose ink lies in one half of the gap
    alone and another whose ink lies in the other half alone -- a line that leaves one place and goes on at another; ink
    on one side alone is a thing set by the window (the ends and the place where the halves meet left out: a joint, a
    post, a square may stand there)"""
    n = box.shape[1]
    left, right = box[:, int(0.12 * n):int(0.42 * n)], box[:, int(0.58 * n):int(0.88 * n)]
    if left.shape[1] < 4 or right.shape[1] < 4:
        return False
    d = np.median(left, 1) - np.median(right, 1)
    return bool((d > LEVELS).any() and (d < -LEVELS).any())


class TestNoZigzag(unittest.TestCase):
    def test_the_measure_sees_a_zigzag(self):
        box = np.full((12, 80), 255, np.float64)
        box[0], box[11] = 0, 0  # the faces
        straight = box.copy()
        straight[6] = 0
        self.assertFalse(zigzag(straight))
        box[3, :40], box[8, 40:] = 0, 0  # the middle line by one face, then by the other
        self.assertTrue(zigzag(box))
        straight[10, 5:35] = 0  # a thing by one half of the window (2026-12-30: an oval of the furniture)
        self.assertFalse(zigzag(straight))

    def test_no_code_of_the_step_or_the_pair(self):
        for name in GONE:
            self.assertFalse(hasattr(sp, name), f"{name} is back: spec_simulator_windows_from_pictures, No zigzag")
        self.assertFalse([n for n in window_brushes.brushes(sp) if "step" in n or "pair" in n])

    def test_no_window_of_a_build_is_a_zigzag(self):
        sp.KEEP_PLAN = False
        turn, sp.P_TURN = sp.P_TURN, 0.0  # the windows looked at along the sheet (half of the plans are turned, docs/adr/0126)
        self.addCleanup(setattr, sp, "P_TURN", turn)
        seen = 0
        for i in range(32):
            entry, anns, _ = plan_source.one_plan(("", 31, i))
            img = np.float64(sp.LAST_PLAN if sp.LAST_PLAN.ndim == 2 else sp.LAST_PLAN.mean(2))
            for a in anns:
                if sp.CATS[a["category_id"]] != "window":
                    continue
                p = np.float64(a["segmentation"][0]).reshape(-1, 2)
                x0, y0, x1, y1 = (*p.min(0), *p.max(0))
                q = np.roll(p, -1, 0)
                own = abs(float((p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum())) / 2
                if own < 0.98 * (x1 - x0) * (y1 - y0):
                    continue  # on a wall that is not along the sheet: its box holds more than the window
                box = img[int(round(y0)):int(round(y1)) + 1, int(round(x0)):int(round(x1)) + 1]
                if box.shape[0] > box.shape[1]:
                    box = box.T
                if box.shape[1] < 3 * box.shape[0]:
                    continue
                seen += 1
                self.assertFalse(zigzag(box), f"plan {i}: a window at {round(x0)}, {round(y0)} changes its face")
        self.assertGreater(seen, 60)


if __name__ == "__main__":
    unittest.main()
