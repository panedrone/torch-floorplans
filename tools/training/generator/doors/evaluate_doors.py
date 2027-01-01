"""
=== panedrone: the doors evaluator (the doors' and the double doors' specs, "The audit"; docs/adr/0006 R24, "a door is
a gap"; tools/training/generator/doors/doors.py): no labelled wall spans a labelled door box from side to side; the doors with no gap
(grown into a blank wall, R51, the image entry's "glued"; in a corner or in the air, R24, its "nogap") lie on no label of a gap;
enough plans have them, and enough have two single doors side by side (at a joining wall, through a pier). Its
checks run in the audit (tools/training/generator/common/audit_synth.py); alone it audits a set with them only.

    python tools/training/generator/doors/evaluate_doors.py data/synth_v86
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import synth_plans as sp  # noqa: E402

LIMITS = {
    "wall_through_door": ("doors", 0.005),
    "nogap_on_label": ("doors with no gap", 0.0),  # R24, R51: a door with no gap drawn over a labelled gap
}
# key -> (the count, what it is counted against, the least share); measured on seeds 4, 5, 11-13, 300 plans each
LEAST = {
    "glued_plans": ("plans with a door grown into a wall", "plans", 0.3),  # R51: one or two false doors a plan, the place thrown (2026-12-27): 42% of 300
    "corner_plans": ("plans with a door in a corner", "plans", 0.3),  # R24: 41%
    "air_plans": ("plans with a door in the air", "plans", 0.3),  # R24: 41%
    "pair_plans": ("plans with two single doors side by side", "plans", 0.55),  # the double doors' spec: 63-70%
}
GAPS = ("window", "door", "door2", "door-s", "door-f", "opening")
PAIR_GAP = 3.5  # two single doors side by side: their labels this many wall thicknesses apart at most


def through_doors(ids, doors):
    """doors whose box a labelled wall spans from side to side (the measure used on the predictions)"""
    m = (ids > 0).astype(np.uint8)
    h, w = m.shape
    out = []
    for a in doors:
        p = np.float32(sp.label_gap(a)).reshape(-1, 2)  # R102: the gap, not the wall its label takes
        lo, hi = p.min(0), p.max(0)
        k = np.maximum(2.0, 0.1 * (hi - lo))  # in from the edges: a wall face may run along the box's side
        x0, y0 = np.clip(np.ceil(lo + k).astype(int), 0, [w - 1, h - 1])
        x1, y1 = np.clip(np.floor(hi - k).astype(int), 0, [w - 1, h - 1])
        if x1 - x0 < 4 or y1 - y0 < 4:
            continue
        box = m[y0:y1 + 1, x0:x1 + 1]
        if (box.mean(1) >= 0.9).any() or (box.mean(0) >= 0.9).any():
            out.append({"door": a["id"], "at": [int((x0 + x1) / 2), int((y0 + y1) / 2)]})
    return out


def _fill(poly, h, w):
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.round(np.float32(poly).reshape(-1, 2)).astype(np.int32)], 1)
    return m


def _pairs(p):
    """-> the pairs of single door labels side by side: PAIR_GAP median wall thicknesses apart at most"""
    singles = [a for a in p.anns if p.cls(a) == "door"]
    if len(singles) < 2 or not p.walls:
        return 0
    t = float(np.median([min(a["bbox"][2], a["bbox"][3]) for a in p.walls]))
    grow = max(1, int(round(PAIR_GAP * t)))
    masks = [_fill(a["segmentation"][0], p.H, p.W) for a in singles]
    near = [cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=grow) for m in masks]
    return sum(bool((near[i] & masks[j]).any()) for i in range(len(masks)) for j in range(i + 1, len(masks)))


def audit_plan(p, found, n):
    """the checks of one plan (p: tools/training/generator/common/audit_synth.py's plan); counts its doors, its doors with no gap and its pairs"""
    n["doors"] = n.get("doors", 0) + len(p.doors)
    if "wall_through_door" in found:
        for d in through_doors(p.ids(), p.doors):
            found["wall_through_door"].append({"plan": p.name, **d})
    glued = [g for g in p.im.get("glued", []) if g["cls"] in ("door", "door2")]
    nogap = p.im.get("nogap", [])
    corner = [g for g in nogap if g.get("place", "corner") == "corner"]
    air = [g for g in nogap if g.get("place") == "air"]
    n["plans with a door grown into a wall"] = n.get("plans with a door grown into a wall", 0) + bool(glued)
    n["plans with a door in a corner"] = n.get("plans with a door in a corner", 0) + bool(corner)
    n["plans with a door in the air"] = n.get("plans with a door in the air", 0) + bool(air)
    n["doors with no gap"] = n.get("doors with no gap", 0) + len(glued) + len(nogap)
    if (glued or nogap) and "nogap_on_label" in found:
        gaps = np.zeros((p.H, p.W), np.uint8)
        for a in p.anns:
            if p.cls(a) in GAPS:
                gaps |= _fill(sp.label_gap(a), p.H, p.W)  # R102
        for g in glued + nogap:
            if (_fill(g["poly"], p.H, p.W) & gaps).any():
                found["nogap_on_label"].append({"plan": p.name, "cls": g["cls"], "poly": g["poly"][:4]})
    n["plans with two single doors side by side"] = n.get("plans with two single doors side by side", 0) + bool(_pairs(p))
    return True


if __name__ == "__main__":
    import audit_synth  # noqa: E402

    audit_synth.main_for(sys.modules[__name__])
