"""
=== panedrone: the passages evaluator (docs/specs/simulator/spec_simulator_plan.md, R54): no passage -- a sliding
door, an opening, an empty passage -- has furniture, another door's swing, a balcony, a look-alike or a piece at a
window drawn in its clearance. The generator counts those pixels as it draws (the image entry's "passages"); text
and watermarks may lie there (the author, 2026-12-15). Its check runs in the audit (tools/training/generator/common/audit_synth.py); alone it
audits a set with it only.

    python tools/training/generator/common/evaluate_passages.py data/synth_v101.4
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)

# key -> (what it is counted against, the most share)
LIMITS = {"passage_blocked": ("passages", 0.0)}  # foreign ink in a passage's clearance, more than FEW px
LEAST = {}
FEW = 2  # the anti-aliasing of a line drawn right beside the clearance


def audit_plan(p, found, n):
    """counts the passages of the plan; one with foreign ink in its clearance is found"""
    for g in p.im.get("passages", []):
        n["passages"] = n.get("passages", 0) + 1
        if g["blocked"] > FEW:
            found["passage_blocked"].append({"plan": p.name, "kind": g["kind"], "px": g["blocked"],
                                             "bbox": [min(g["poly"][0::2]), min(g["poly"][1::2]),
                                                      max(g["poly"][0::2]) - min(g["poly"][0::2]),
                                                      max(g["poly"][1::2]) - min(g["poly"][1::2])]})
    return True


if __name__ == "__main__":
    import audit_synth
    audit_synth.main_for(sys.modules[__name__])
