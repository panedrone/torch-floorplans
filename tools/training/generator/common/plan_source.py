"""
=== panedrone: who draws the plans of a build: the pass (augment_set.py), the plans drawn on the fly (plan_scene.py),
the build's test set and the stand's scenes (label_ink.py) all ask one_plan() here. The plan generator alone, its
walls by the layout by steps (docs/adr/0096).
"""


def one_plan(job):
    """(out, seed, i[, turn]) -> (image entry, labels, tilted); the drawing in synth_plans.LAST_PLAN"""
    import synth_plans
    return synth_plans._one_plan(job)
