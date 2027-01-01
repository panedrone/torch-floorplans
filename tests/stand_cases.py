"""The stand of a class (tools/training/generator/common/stand.py): a TestCase with a test a case, each drawing its approved reference pixel
for pixel and label for label; skipped on a machine other than the one the class was approved on."""
import json
import os
import random
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.join(ROOT, "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import label_void  # noqa: E402
import stand  # noqa: E402

# the golden run "a label does not take emptiness" (the author, 2026-12-27, the doors first, then every class): every
# case of every stand but these
VOID_KNOWN = {
    # the arc stops short of the wall, bare paper under the middle of the label
    "doors": {"partial_45", "partial_70"},  # not drawn since the brushes (DOOR_BRUSHES, 2026-12-24)
    "double_doors": {"partial_short", "partial_no_arc"},  # the same
}
# the stands whose objects are thrown at random besides: the class, its length in px
THROWN = {"doors": ("door", 18, 55), "double_doors": ("door2", 36, 110), "openings": ("opening", 20, 150),
          "sliding": ("door-s", 25, 180), "windows": ("window", 20, 150)}
# px of bare paper a label may hold between its long edge and its nearest line, the wall ends left out
# (label_void.margin()): the classes whose label lies in the gap alone. An opening: the line's antialiased edge and a
# pixel of rounding (sp.OPEN_LABEL_EDGE); a double one ends on its two lines
EDGE = {"openings": 2}
REACH = {"sliding": 10}  # px off the label where a line still counts: half the thickest wall thrown (label_void.void())


def stand_tests(cls):
    """-> a TestCase class with test_every_case_approved and a test_<case> for every case of the class"""
    def approved(self):
        with open(os.path.join(stand.ref_dir(cls), "approvals.json"), encoding="utf-8") as fh:
            self.assertEqual(sorted(json.load(fh)["cases"]), sorted(stand.module(cls).CASES))

    def test(case):
        def run(self):
            if stand.foreign(cls):
                self.skipTest(stand.foreign(cls))
            why = stand.check(cls, case)
            self.assertIsNone(why, f"{cls}/{case}: {why}")
        return run

    def seen(self):  # tools/training/generator/common/label_ink.py: the class drawn no paler than it is now
        import label_ink
        for name in [c for c, st in stand.STAND_OF.items() if st == cls and {"door-f": "door2"}.get(c, c) in label_ink.LEAST]:
            n, low = label_ink.under({"door-f": "door2"}.get(name, name))
            self.assertGreater(n, 0, f"{cls}: no {name} in {label_ink.SCENES} scenes")
            for what, k in low.items():
                self.assertLessEqual(k / n, label_ink.SHARE, f"{name}: {k} of {n} under the least {what}")

    def no_void(self):
        for name in stand.module(cls).CASES:
            img, labels = stand.drawn(cls, name)[:2]
            most = max([max(label_void.void(img, pp, REACH.get(cls, 0))) for pp in labels] + [0])
            with self.subTest(case=name):
                if name in VOID_KNOWN.get(cls, ()):
                    self.assertGreater(most, label_void.VOID_MAX, "takes no emptiness any more: off VOID_KNOWN with it")
                else:
                    self.assertLessEqual(most, label_void.VOID_MAX, "the label takes bare paper")
                if cls in EDGE:
                    self.assertLessEqual(max([label_void.margin(img, pp) for pp in labels] + [0]), EDGE[cls],
                                         "an edge of the label hangs in bare paper")

    def no_void_thrown(self):  # 300 objects as the generator throws them, whatever the wall, the length, the lines
        import micro
        sp, rnd, (kind, lo, hi), drawn = micro.sp, random.Random(cls), THROWN[cls], 0
        self.addCleanup(stand.fresh)
        for i in range(300):
            stand.fresh()
            sp._DOOR_HOLLOW[:] = [True] if rnd.random() < 0.5 else []
            sp._ARC_DASH[:] = [True] if rnd.random() < 0.5 else []
            sp._OPEN_DASH.clear()
            a, L, t = 100.0, rnd.uniform(lo, hi), rnd.uniform(4, 20)
            hinge = sp.door_brush(rnd, kind == "door2") if kind in ("door", "door2") else 0
            wl = micro.wall(t, [(a, a + L, kind, rnd.choice([-1, 1]), hinge)])
            if kind == "door-s" and not sp.slide_ways(wl, "snake"):
                continue  # a wall that holds no slider: the plan cuts none there
            img = micro.draw(wl, seed=i)
            if kind == "window" and not getattr(wl, "win", {}):
                continue  # a wall that does not hold the look thrown: the plan cuts no window there
            for k, pp in micro.labels(wl):
                if k != "wall":
                    drawn += 1
                    with self.subTest(i=i, cut=wl.cuts[0], t=round(t, 1)):
                        self.assertLessEqual(max(label_void.void(img, pp, REACH.get(cls, 0))), label_void.VOID_MAX,
                                             "the label takes bare paper")
                        if cls in EDGE:
                            self.assertLessEqual(label_void.margin(img, pp), EDGE[cls],
                                                 "an edge of the label hangs in bare paper")
        self.assertGreater(drawn, 100, "hardly any drawn")

    body = {"test_every_case_approved": approved, "test_labels_seen": seen, "test_labels_take_no_emptiness": no_void}
    if cls in THROWN:
        body["test_labels_take_no_emptiness_thrown"] = no_void_thrown
    body.update({f"test_{case}": test(case) for case in stand.module(cls).CASES})
    return type(f"TestStand_{cls}", (unittest.TestCase,), body)
