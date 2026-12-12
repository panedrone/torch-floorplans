"""
=== panedrone: the look-alikes evaluator (docs/adr/0006 R65, R24; tools/synth/lookalikes.py): for every gap class,
at least OFFGAP_MIN of its labelled objects drawn unlabelled off the openings too (the image entry's "offgap"; back
2026-12-11, the author: the switch-off of 2026-12-10 undone).
Its checks run in the audit (tools/audit_synth.py); alone it audits a set with them only.

    python tools/evaluate_lookalikes.py data/synth_v86
"""
import os
import sys


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth_plans as sp  # noqa: E402

# R65, R24: the least share of a class's objects drawn unlabelled off the openings, against the labelled ones of
# the set (the author, 2026-12-08)
OFFGAP_MIN = 0.5
OFFGAP_CLASSES = ("door", "door2", "door-s", "window", "opening")
LIMITS = {}
LEAST = {f"offgap_{c}": (f"offgap {c}", f"labelled {c}", OFFGAP_MIN) for c in OFFGAP_CLASSES}


def audit_plan(p, found, n):
    """counts the labelled gap objects of one plan and those drawn off the openings, before anything else is read
    on it (a plan with no label counts too)"""
    for a in p.anns:
        if p.cls(a) in OFFGAP_CLASSES:
            n[f"labelled {p.cls(a)}"] = n.get(f"labelled {p.cls(a)}", 0) + 1
    for o in p.im.get("offgap", []):
        if o["cls"] in OFFGAP_CLASSES:
            n[f"offgap {o['cls']}"] = n.get(f"offgap {o['cls']}", 0) + 1
    return True


if __name__ == "__main__":
    import audit_synth  # noqa: E402

    audit_synth.main_for(sys.modules[__name__])
