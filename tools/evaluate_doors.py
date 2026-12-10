"""
=== panedrone: the doors evaluator (docs/adr/0006 R24, "a door is a gap"; tools/synth/doors.py): no labelled wall
spans a labelled door box from side to side. Its checks run in the audit (tools/audit_synth.py); alone it audits a
set with them only.

    python tools/evaluate_doors.py data/synth_v86
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth_plans as sp  # noqa: E402

LIMITS = {
    "wall_through_door": ("doors", 0.005),
}


def through_doors(ids, doors):
    """doors whose box a labelled wall spans from side to side (the measure used on the predictions)"""
    m = (ids > 0).astype(np.uint8)
    h, w = m.shape
    out = []
    for a in doors:
        p = np.float32(a["segmentation"][0]).reshape(-1, 2)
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


def audit_plan(p, found, n):
    """the checks of one plan (p: tools/audit_synth.py's plan); counts its doors"""
    n["doors"] = n.get("doors", 0) + len(p.doors)
    for d in through_doors(p.ids(), p.doors):
        found["wall_through_door"].append({"plan": p.name, **d})
    return True


if __name__ == "__main__":
    import audit_synth  # noqa: E402

    audit_synth.main_for(sys.modules[__name__])
