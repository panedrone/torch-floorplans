"""
=== panedrone: the floors evaluator (the floors: the tiles, parquet and floor tones (R14, R33); tools/training/generator/common/floors.py). No check of its own yet: the unit
tests check these rules on the plans they draw; a rule of this class that the labels or the pictures of a built set
can show gets its check here, and the audit (tools/training/generator/common/audit_synth.py) runs it.

    python tools/training/generator/common/evaluate_floors.py data/synth_v86
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import synth_plans as sp  # noqa: E402

LIMITS = {}


def audit_plan(p, found, n):
    """the checks of one plan (p: tools/training/generator/common/audit_synth.py's plan): none yet"""
    return True


if __name__ == "__main__":
    import audit_synth  # noqa: E402

    audit_synth.main_for(sys.modules[__name__])
