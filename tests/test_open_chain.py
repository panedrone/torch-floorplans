"""spec_simulator_openings, "A chain of openings" (the author, 2026-12-29; docs/adr/0102): openings from post to post
-- a stretch of an inner wall left as posts, a dashed line from each to the next. This run draws plans with the chain
tried in every one and fails where a chain is not what the spec says: its openings by the openings' own rules, a post
or a cross wall between two of them and nothing else, one chain a plan, a label an opening of two lines, one face along the chain."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402
from test_walls_gen import setUpModule, tearDownModule  # noqa: E402,F401  (the generator's state put back after)

N = 40


class TestOpenChain(unittest.TestCase):
    def setUp(self):
        keep = sp.P_OPEN_CHAIN, sp.KEEP_PLAN
        self.addCleanup(lambda: (setattr(sp, "P_OPEN_CHAIN", keep[0]), setattr(sp, "KEEP_PLAN", keep[1])))
        sp.P_OPEN_CHAIN, sp.KEEP_PLAN = 1.0, False

    def test_the_rule_is_on(self):
        self.assertTrue(sp.OPEN_DRAWN)
        self.assertGreaterEqual(sp.OPEN_CHAIN_N[0], 2)  # one opening is no chain

    def test_a_chain_is_openings_from_post_to_post(self):
        chains, posts, through = 0, 0, 0
        for i in range(N):
            sp._one_plan(("", 13, i))
            S = sp.SIZE * sp._DK
            walls = sp._ROOM.walls
            held = [wl for wl in walls if getattr(wl, "chain", None)]
            self.assertLessEqual(len(held), 1, f"plan {i}: more than one chain")
            n_cuts = sum(c[2] == "opening" and sp.open_lines(wl, c[0], c[1]) == 2 for wl in walls for c in wl.cuts)
            n_labels = sum(k == "opening" for k, _, _ in sp.annotate(walls))
            self.assertEqual(n_labels, n_cuts, f"plan {i}: every opening of two lines its label, one line none")
            for wl in held:
                chains += 1
                cuts = sorted(wl.chain["cuts"])
                where = f"plan {i}, the wall {wl.len:.0f} long"
                self.assertFalse(wl.outer or wl.pillar, where)
                self.assertTrue(sp.OPEN_CHAIN_N[0] <= len(cuts) <= sp.OPEN_CHAIN_N[1], where)
                joints = sorted(wl.blocked + sp.end_joints(wl, walls))
                self.assertTrue(any(abs(cuts[0][0] - max(j1 - 1.5, 0.0)) < 1e-6 for _, j1 in joints),
                                f"{where}: the chain starts at no joint's face")
                for c in cuts:
                    self.assertIn(c, wl.cuts, where)
                    self.assertEqual(c[2], "opening", where)
                    L = c[1] - c[0]
                    self.assertTrue(sp.OPEN_LEN[0] * S - 1e-6 <= L <= sp.OPEN_LEN[1] * S + 1e-6, f"{where}: {L:.1f} px")
                    self.assertTrue(sp.open_fits(L, wl.t), f"{where}: no room for the dashes in {L:.1f} px")
                for c, d in zip(cuts, cuts[1:]):
                    gap = d[0] - c[1]
                    self.assertEqual([x for x in wl.cuts if c[1] <= x[0] < d[0] and x is not c], [],
                                     f"{where}: a gap between two openings of the chain")
                    cross = [j for j in wl.blocked if j[0] < d[0] and j[1] > c[1]]
                    if cross:  # a cross wall stands as the post
                        through += 1
                        self.assertLessEqual(gap, sp.OPEN_CHAIN_JOINT * wl.t + 3, where)
                    else:
                        posts += 1
                        self.assertTrue(sp.OPEN_CHAIN_POST[0] * wl.t - 1e-6 <= gap <= sp.OPEN_CHAIN_POST[1] * wl.t + 1e-6,
                                        f"{where}: a post {gap / wl.t:.2f} thicknesses long")
                bands = {tuple(round(v, 3) for v in wl.oband[(c[0], c[1])]) for c in cuts if (c[0], c[1]) in wl.oband}
                self.assertLessEqual(len(bands), 1, f"{where}: the chain's line steps from face to face")
        self.assertGreater(chains, N // 4)  # the run had chains to look at ...
        self.assertGreater(posts, 0)  # ... through a post of the wall ...
        self.assertGreater(through, 0)  # ... and through a cross wall

    def test_off_by_its_share(self):
        sp.P_OPEN_CHAIN = 0.0
        for i in range(8):
            sp._one_plan(("", 13, i))
            self.assertEqual([wl for wl in sp._ROOM.walls if getattr(wl, "chain", None)], [], f"plan {i}")


if __name__ == "__main__":
    unittest.main()
