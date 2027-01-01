"""
=== panedrone: the sheet evaluator (docs/adr/0006 R19, R27, R28; tools/training/generator/common/sheet.py): every label on the sheet and
whole, every plan labelled, the median wall and door inside the object limits of R28. Its checks run in the audit
(tools/training/generator/common/audit_synth.py); alone it audits a set with them only.

    python tools/training/generator/common/evaluate_sheet.py data/synth_v86
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import synth_plans as sp  # noqa: E402

# check -> (what is counted, the limit as a share of it); docs/adr/0006 "The audit of a built set"
LIMITS = {
    "object_px": ("plans", 0.005),
    "bad_polygon": ("plans", 0.0),
    "no_labels": ("plans", 0.0),
}


def audit_plan(p, found, n):
    """the checks of one plan (p: tools/training/generator/common/audit_synth.py's plan) -> False when the plan has no label: nothing else is
    read on it"""
    if not p.anns:
        found["no_labels"].append({"plan": p.name})
        return False
    bad = []
    for a in p.anns:
        q = np.float32(a["segmentation"][0]).reshape(-1, 2)
        if (q < -0.5).any() or (q[:, 0] > p.W + 0.5).any() or (q[:, 1] > p.H + 0.5).any() or cv2.contourArea(q) < 4:
            bad.append(a["id"])
    if bad:
        found["bad_polygon"].append({"plan": p.name, "objects": bad[:10]})
    net = min(1.0, sp.NET_SIDE / max(p.W, p.H))  # R28 (2026-12-16): the limits at the network's input
    if p.walls:
        import evaluate_walls  # noqa: E402

        mw = net * float(np.median([evaluate_walls.rect(a["segmentation"][0])[3] for a in p.walls]))
        md = net * float(np.median([evaluate_walls.rect(a["segmentation"][0])[2] for a in p.doors])) if p.doors else None
        (w0, w1), (d0, d1) = sp.OBJ_PX["wall"], sp.OBJ_PX["door"]
        out = []
        if mw > w1 + 0.5 or mw < w0 - 0.5 and max(p.W, p.H) < sp.NET_SIDE - 1:  # a thin wall at the most the input takes: let be
            out.append(f"median wall {mw:.1f} px")
        if md is not None and (md > d1 + 0.5 or md < d0 - 0.5 and max(p.W, p.H) < sp.NET_SIDE - 1):
            out.append(f"median door {md:.1f} px")
        if out:
            found["object_px"].append({"plan": p.name, "what": out, "size": [p.W, p.H]})
    return True


if __name__ == "__main__":
    import audit_synth  # noqa: E402

    audit_synth.main_for(sys.modules[__name__])
