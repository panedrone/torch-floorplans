"""
=== panedrone: the furniture evaluator (the furniture: the pieces and marks (R1-R13, R22, R23, R34); tools/synth/furniture.py). No check of its own yet: the unit
tests check these rules on the plans they draw; a rule of this class that the labels or the pictures of a built set
can show gets its check here, and the audit (tools/audit_synth.py) runs it.

    python tools/evaluate_furniture.py data/synth_v86
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth_plans as sp  # noqa: E402

LIMITS = {}


def audit_plan(p, found, n):
    """the checks of one plan (p: tools/audit_synth.py's plan): none yet"""
    return True


if __name__ == "__main__":
    import audit_synth  # noqa: E402

    audit_synth.main_for(sys.modules[__name__])
