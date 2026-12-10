"""
=== panedrone: the look-alikes evaluator (docs/adr/0006 R65, R24; tools/synth/lookalikes.py): for every gap class,
no object drawn unlabelled off the openings (the image entry's "offgap"): the look-alikes of the classes are switched
off since 2026-12-10 (until then at least OFFGAP_MIN of its labelled ones were asked).
Its checks run in the audit (tools/audit_synth.py); alone it audits a set with them only.

    python tools/evaluate_lookalikes.py data/synth_v86
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth_plans as sp  # noqa: E402

# R65, R24 (2026-12-10): class -> the most share of its objects drawn unlabelled off the openings, against the
# labelled ones of the set: none (was the least share 0.5, the author, 2026-12-08)
OFFGAP_MAX = {"door": 0.0, "door2": 0.0, "door-s": 0.0, "window": 0.0, "opening": 0.0}
LIMITS = {f"offgap_{c}": (f"labelled {c}", most) for c, most in OFFGAP_MAX.items()}


def audit_plan(p, found, n):
    """counts the labelled gap objects of one plan and those drawn off the openings, before anything else is read
    on it (a plan with no label counts too)"""
    for a in p.anns:
        if p.cls(a) in OFFGAP_MAX:
            n[f"labelled {p.cls(a)}"] = n.get(f"labelled {p.cls(a)}", 0) + 1
    for o in p.im.get("offgap", []):
        if o["cls"] in OFFGAP_MAX and f"offgap_{o['cls']}" in found:
            found[f"offgap_{o['cls']}"].append({"plan": p.name})
    return True


if __name__ == "__main__":
    import audit_synth  # noqa: E402

    audit_synth.main_for(sys.modules[__name__])
