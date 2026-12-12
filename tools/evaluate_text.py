"""
=== panedrone: the text evaluator (the text: the labels, names and dimension chains (R13, R21, R25); tools/synth/text.py). No check of its own yet: the unit
tests check these rules on the plans they draw; a rule of this class that the labels or the pictures of a built set
can show gets its check here, and the audit (tools/audit_synth.py) runs it.

    python tools/evaluate_text.py data/synth_v86
"""
import sys

LIMITS = {}


def audit_plan(p, found, n):
    """the checks of one plan (p: tools/audit_synth.py's plan): none yet"""
    return True


if __name__ == "__main__":
    import audit_synth  # noqa: E402

    audit_synth.main_for(sys.modules[__name__])
