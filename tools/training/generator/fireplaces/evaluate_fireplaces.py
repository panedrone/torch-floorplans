"""
=== panedrone: the fireplaces evaluator (docs/specs/simulator/spec_simulator_fireplaces.md, "The audit";
tools/training/generator/fireplaces/fireplaces.py): a fireplace stands at a wall (its label touches a wall's), never over a gap (its label
meets no door, window or opening label), and enough plans have one. Its checks run in the audit
(tools/training/generator/common/audit_synth.py); alone it audits a set with them only.

    python tools/training/generator/fireplaces/evaluate_fireplaces.py data/synth_v101.4
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import synth_plans as sp  # noqa: E402,F401  (the generator's constants, as every evaluator)

GAPS = ("window", "door", "door2", "door-s", "door-f", "opening")
# the fireplaces' spec, the audit: key -> (what it is counted against, the most share)
LIMITS = {
    "fire_off_wall": ("fireplaces", 0.0),  # a fireplace whose label touches no wall label: standing in a room
    "fire_over_gap": ("fireplaces", 0.0),  # a fireplace whose label meets a door, window or opening label
}
# key -> (the count, what it is counted against, the least share)
LEAST = {"fire_plans": ("plans with a fireplace", "plans", 0.3)}  # 35-39% on seeds 11-13, 300 plans each


def _mask(a, h, w, grow=0):
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.round(np.float32(sp.label_gap(a)).reshape(-1, 2)).astype(np.int32)], 1)  # R102: a gap's own
    return cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=grow) if grow else m


def audit_plan(p, found, n):
    """counts the plan and its fireplaces; a fireplace off every wall or over a gap is found"""
    fires = [a for a in p.anns if p.cls(a) == "fireplace"]
    n["plans with a fireplace"] = n.get("plans with a fireplace", 0) + bool(fires)
    n["fireplaces"] = n.get("fireplaces", 0) + len(fires)
    if not fires:
        return True
    walls = p.ids() > 0
    gaps = np.zeros((p.H, p.W), np.uint8)
    for a in p.anns:
        if p.cls(a) in GAPS:
            gaps |= _mask(a, p.H, p.W)
    for a in fires:
        touch = _mask(a, p.H, p.W, grow=2) > 0  # 2 px round the label: the block against a face
        if "fire_off_wall" in found and not (touch & walls).any():
            found["fire_off_wall"].append({"plan": p.name, "bbox": a["bbox"]})
        if "fire_over_gap" in found and (_mask(a, p.H, p.W) & gaps).any():
            found["fire_over_gap"].append({"plan": p.name, "bbox": a["bbox"]})
    return True


if __name__ == "__main__":
    import audit_synth  # noqa: E402

    audit_synth.main_for(sys.modules[__name__])
