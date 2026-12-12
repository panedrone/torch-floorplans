"""Unit tests of the look-alikes' rules of docs/specs/simulator/spec_simulator_lookalikes.md, one class a rule.

    .venv\\Scripts\\python.exe -m unittest tests.test_lookalike_rules

R24: doors with no opening, unlabelled, drawn as the plan's real doors, in the air, in a corner or outside the
outline equally; never over a labelled object; as many as the plan's labelled swing doors, at least two.
R65: every gap class but the wall and the swing doors drawn unlabelled off the openings, in the air or outside
equally, clear of every wall; per class as many as the plan's labelled ones, at least one, the lengths of the plan's
own cuts.

The calls are caught as the generator makes them (_one_plan() in this process): what the plan held before, what was
drawn, what was written into _OFFGAP."""
import os
import sys
import tempfile
import unittest

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import synth_plans as sp  # noqa: E402

PLANS = 32  # plans of seed 3 (16 left the five places to the dice: 0.07-0.30 "outside" over seeds 3-7, 2026-12-12); every render() pass of each is a call
CALLS = []  # one dict a call of doors_without_opening()


def _labels(walls):
    return [(k, np.asarray(pp, np.float32).round(2).tobytes()) for k, pp, _ in sp.annotate(walls)]


def _catch():
    doors, gaps = sp.doors_without_opening, sp.gap_objects_without_opening

    def gap_objects(*a, **k):
        CALLS[-1]["r65_from"] = len(sp._OFFGAP)
        return gaps(*a, **k)

    def door_calls(img, walls, rooms, poly, ink, lw, rnd, win_ink, win_look):
        c = {"before": img.copy(), "walls": walls, "poly": poly, "ink": ink, "labels": _labels(walls),
             "cuts": [cc for w in walls for cc in w.cuts], "from": len(sp._OFFGAP),
             "near": sp._wall_zone(walls), "px": sp.PX}  # the zone at the plan's own scale (PX)
        CALLS.append(c)
        doors(img, walls, rooms, poly, ink, lw, rnd, win_ink, win_look)
        c["after"], c["labels_after"] = img.copy(), _labels(walls)
        c["r24"] = [(k, r.copy()) for k, r in sp._OFFGAP[c["from"]:c["r65_from"]]]
        c["r65"] = [(k, r.copy()) for k, r in sp._OFFGAP[c["r65_from"]:]]

    sp.doors_without_opening, sp.gap_objects_without_opening = door_calls, gap_objects
    return lambda: (setattr(sp, "doors_without_opening", doors), setattr(sp, "gap_objects_without_opening", gaps))


def setUpModule():
    undo = _catch()
    out = tempfile.mkdtemp(prefix="lookalikes_")
    os.makedirs(os.path.join(out, "images"))
    big, sp.P_BIG = sp.P_BIG, 0.0  # the rules are checked in the drawing's pixels (R94, a big sheet, off)
    try:
        for i in range(PLANS):
            sp._one_plan((out, 3, i))
    finally:
        undo()
        sp.P_BIG = big


def _wall_px(walls):
    m = np.zeros((sp.SIZE, sp.SIZE), np.uint8)
    for wl in walls:
        cv2.fillPoly(m, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
    return m > 0


def _rect_px(r, grow=0):
    m = np.zeros((sp.SIZE, sp.SIZE), np.uint8)
    cv2.fillPoly(m, [np.round(r).astype(np.int32)], 1)
    return (cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=grow) if grow else m) > 0


def _place(r, walls, poly, px=1.0):
    """the place of a figure by its rectangle: on a real wall (the corner of R24); off a wall or off a corner (in the
    12 px zone of one wall or of two, on none: R24, 2026-12-11); inside the outline (the air); outside it"""
    c = r.mean(0)
    if any(sp._inside(w, c) for w in walls):
        return "corner"
    m = _rect_px(r)
    k = 2 * int(round(12 * px)) + 1
    near = 0
    for w in walls:
        if w.pillar:
            continue
        z = np.zeros(m.shape, np.uint8)
        cv2.fillPoly(z, [sp.ipoly(sp.seg_rect(w.p0, w.p1, w.t, w.e0, w.e1))], 1)
        near += bool((cv2.dilate(z, np.ones((k, k), np.uint8)) & m).any())
    if near:
        return "corner-off" if near > 1 else "wall-off"
    if poly is None:
        return "air"
    return "air" if cv2.pointPolygonTest(np.float32(poly), (float(c[0]), float(c[1])), False) >= 0 else "outside"


class TestCaught(unittest.TestCase):
    def test_calls_made(self):
        self.assertGreaterEqual(len(CALLS), PLANS, "R24 is drawn on every plan (P_NOGAP_DOOR 1.0)")


class TestDoorsWithNoOpening(unittest.TestCase):
    """R24"""

    def test_unlabelled(self):  # nothing drawn changes a label: the plan's labels are the same before and after
        for i, c in enumerate(CALLS):
            with self.subTest(call=i):
                self.assertEqual(c["labels"], c["labels_after"])

    def test_never_over_a_labelled_object(self):  # no drawn pixel on the label of a gap class
        for i, c in enumerate(CALLS):
            lab = np.zeros((sp.SIZE, sp.SIZE), np.uint8)
            for k, pp, _ in sp.annotate(c["walls"]):
                if k != "wall":
                    cv2.fillPoly(lab, [sp.ipoly(pp)], 1)
            drawn = c["after"] != c["before"]
            with self.subTest(call=i):
                self.assertFalse((drawn & (lab > 0)).any(), "a look-alike drawn over a labelled object")

    def test_as_many_as_the_swing_doors(self):  # max(2, labelled swing doors), up to 20 tries a door: mostly met
        # the limit by the spread of the seeds (2026-12-12): 16 plans give 0.67-0.96 by seed, 0.77-0.82 over twelve
        # seeds, the same before and after the switched-off rules were removed; 0.8 on one seed was a matter of luck
        got = want = 0
        for c in CALLS:
            n_swing = sum(k in ("door", "door2") for k, _ in c["labels"])
            want += max(2, n_swing)
            got += min(len(c["r24"]), max(2, n_swing))
        self.assertGreaterEqual(got / want, 0.6, f"{got} drawn of {want} asked")

    def test_five_places_equally(self):  # 2026-12-11: off a wall and off a corner with the three
        n = {p: 0 for p in sp.NOGAP_PLACES}
        for c in CALLS:
            for _, r in c["r24"]:
                n[_place(r, c["walls"], c["poly"], c["px"])] += 1
        total = sum(n.values())
        for place, k in n.items():
            with self.subTest(place=place):
                self.assertGreaterEqual(k / total, 0.08, n)  # a fifth each by the rule; a place fails more often

    def test_corner_at_the_end_of_a_wall(self):  # the hinge at an end of a real wall
        for i, c in enumerate(CALLS):
            t_max = max([w.t for w in c["walls"] if not w.pillar] + [0])
            for _, r in c["r24"]:
                if _place(r, c["walls"], c["poly"], c["px"]) != "corner":
                    continue
                wl = next(w for w in c["walls"] if sp._inside(w, r.mean(0)))
                u = sp.unit((wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1]))
                s = (r - np.float32(wl.p0)) @ np.float32(u)
                with self.subTest(call=i):
                    self.assertLessEqual(min(s.min(), wl.len - s.max()), t_max / 2 + 4 + 1)

    def test_air_and_outside_clear_of_every_wall(self):  # an invisible wall, never on a real one
        for i, c in enumerate(CALLS):
            walls = _wall_px(c["walls"])
            for _, r in c["r24"]:
                if _place(r, c["walls"], c["poly"], c["px"]) == "corner":
                    continue
                with self.subTest(call=i):
                    self.assertFalse((_rect_px(r) & walls).any(), "a door with no opening on a wall")

    def test_in_the_walls_ink(self):  # drawn exactly as the plan's real doors
        for i, c in enumerate(CALLS):
            drawn = (c["after"] != c["before"]) & (c["after"] < 255)
            if not c["r24"] or not drawn.any():
                continue
            with self.subTest(call=i):
                self.assertLessEqual(int(c["after"][drawn].min()), c["ink"] + 10)


class TestGapObjectsWithNoOpening(unittest.TestCase):
    """R65"""

    CLASSES = {"door-s": "door-s", "window": "window", "opening": "opening", "door2": "door-f"}

    def test_every_class_at_least_once(self):
        miss = {k: 0 for k in self.CLASSES}
        for c in CALLS:
            got = {k for k, _ in c["r65"]}
            for k in self.CLASSES:
                miss[k] += k not in got
        for k, m in miss.items():
            with self.subTest(cls=k):
                self.assertLessEqual(m / len(CALLS), 0.2, f"{k}: none on {m} of {len(CALLS)} calls")

    def test_the_lengths_of_the_plans_own_cuts(self):
        for i, c in enumerate(CALLS):
            own = {"door-s": [b - a for a, b, k, *_ in c["cuts"] if k == "door-s"],
                   "window": [b - a for a, b, k, *_ in c["cuts"] if k == "window"],
                   "opening": [b - a for a, b, k, *_ in c["cuts"] if k == "opening"]}
            for k, r in c["r65"]:
                if not own.get(k):
                    continue
                # either side: a gap shorter than its wall is thick is the short side of its rectangle
                sides = (float(np.linalg.norm(r[1] - r[0])), float(np.linalg.norm(r[2] - r[1])))
                with self.subTest(call=i, cls=k):
                    self.assertTrue(any(abs(L - x) < 0.5 for L in sides for x in own[k]), f"{k} {sides} not in {own[k]}")

    def test_air_or_outside_equally(self):
        n = {"air": 0, "outside": 0, "corner": 0}
        for c in CALLS:
            for _, r in c["r65"]:
                n[_place(r, c["walls"], c["poly"], c["px"])] += 1
        total = n["air"] + n["outside"]
        self.assertEqual(n["corner"], 0, "an R65 object on a real wall")
        for place in ("air", "outside"):
            with self.subTest(place=place):
                self.assertGreaterEqual(n[place] / total, 0.25, n)

    def test_clear_of_every_wall(self):  # 12 px x PX off every wall (_wall_zone)
        for i, c in enumerate(CALLS):
            near = c["near"]
            for k, r in c["r65"]:
                with self.subTest(call=i, cls=k):
                    self.assertFalse((_rect_px(r) & near).any(), "an R65 object near a wall")


if __name__ == "__main__":
    unittest.main()
