"""spec_simulator_windows, "windows by the thickness of their wall" (the author, 2026-12-17: "not one picture of the
spec has such black windows"): the lines of a window on no grid of pixels stand WIN_STEP_NET_FREE (3) px apart at
the network's input at least (WIN_STEP_NET 2 on its pixels), two px of paper between hair lines, and that paper stays
light -- no window drawn as a dark bar (docs/adr/0040,
e003_0115 of v101.21: 64, 145, 56, 145, 56, 145, 49 across it at 2 px)"""
import random
import unittest

import numpy as np

from micro import sp, wall, draw, H  # noqa: E402

A, B = 120.0, 280.0
PAPER_LIGHT = 200  # the lightest point between two neighbouring lines at least (G63 of the spec: 252-255)


class TestPaperBetweenLines(unittest.TestCase):
    def test_step(self):
        self.assertEqual((sp.WIN_STEP_NET, sp.WIN_STEP_NET_FREE), (2.0, 3.0))

    def test_paper_stays_light(self):
        rnd = random.Random(17)
        seen = 0
        for i in range(400):
            look = dict(sp.window_look(rnd), mull=0, sill=False, ends=False, boss=False, brush=False, pair=False)  # the formulas
            t = rnd.uniform(3.0, 16.0)
            wl = wall(t, [(A, B, "window", 0, 0)])
            img = draw(wl, i, window_look=look)
            if not getattr(wl, "win", {}):
                continue
            seen += 1
            prof = np.median(img[:, int(A) + 20:int(B) - 20].astype(np.float64), axis=1)  # across, along the middle
            dark = np.flatnonzero(prof < 128)
            if len(dark) < 2:
                continue
            ys = prof[dark[0]:dark[-1] + 1]
            # every run of light between two dark points must come back to the paper
            runs, cur = [], []
            for v in ys:
                if v >= 128:
                    cur.append(v)
                elif cur:
                    runs.append(max(cur))
                    cur = []
            with self.subTest(i=i, t=round(t, 1), type=look["type"], k=look.get("k")):
                for m in runs:
                    self.assertGreaterEqual(m, PAPER_LIGHT, f"grey paper between lines: {prof[dark[0]:dark[-1] + 1].astype(int).tolist()}")
        self.assertGreater(seen, 50)


if __name__ == "__main__":
    unittest.main()
