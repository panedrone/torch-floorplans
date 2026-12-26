"""
=== panedrone: the plans that broke the audit of a set taken out of it, and their scenes in its pass replaced (the
author's, 2026-12-15: the run trains on what was drawn well, as v101.4 did by hand). tools/training/build_run.py runs it when
the audit of the training set fails, then audits the set again.

The plans: failed_plans of <set>/audit.json (tools/training/generator/common/audit_synth.py), out of <set>/instances_synth.json and images/, their
names added to <set>/dropped.json. The scenes: scene i of epoch e is made from plan ((e-1) * steps + i) mod plans
(<pass>/pass.json); each scene of a dropped plan is overwritten by the next good scene of the same epoch, so every
epoch keeps its number of scenes; <pass>/replaced.json says which by which. A check that counts too few (LEAST)
names no plan: nothing is dropped for it, and the audit after fails again.

    python tools/training/torch/drop_failed.py data/synth_v101.5 data/aug_v101.5
"""
import argparse
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
from banner import banner, finished  # noqa: E402


def _load(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _save(path, obj, **kw):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, **kw)


def replacements(bad, epochs, steps, plans):
    """scene -> the good scene of the same epoch put in its place, the good ones taken in order"""
    rep = {}
    for e in range(1, epochs + 1):
        of = [f"synth_1_{((e - 1) * steps + i) % plans:05d}.png" for i in range(steps)]
        good = iter([i for i in range(steps) if of[i] not in bad])
        for i in range(steps):
            if of[i] in bad:
                g = next(good, None)
                if g is None:
                    sys.exit(f"drop_failed: epoch {e} has no good scene left")
                rep[f"e{e:03d}_{i:04d}"] = f"e{e:03d}_{g:04d}"
    return rep


def run(argv=None):
    """the failed plans of a set dropped, their scenes replaced (the command line's arguments, or argv)"""
    ap = argparse.ArgumentParser()
    ap.add_argument("set", help="the audited set, data/synth_<version>")
    ap.add_argument("aug", nargs="?", help="its pass, data/aug_<version>; none for the val set, its plans dropped alone")
    a = ap.parse_args(argv)
    bad = set(_load(os.path.join(a.set, "audit.json"), {}).get("failed_plans", []))
    banner("failed plans dropped", f"{len(bad)} plans out of {a.set}"
           + (f", their scenes in {a.aug} replaced" if a.aug else ""))
    rep = {}
    if a.aug:
        p = _load(os.path.join(a.aug, "pass.json"), None)
        rep = replacements(bad, p["epochs"], p["steps"], p["plans"])
    for b, g in rep.items():
        for sub, ext in (("images", ".png"), ("labels", ".json")):
            shutil.copyfile(os.path.join(a.aug, sub, g + ext), os.path.join(a.aug, sub, b + ext))
    if a.aug:
        old = _load(os.path.join(a.aug, "replaced.json"), {}).get("replaced", {})
        _save(os.path.join(a.aug, "replaced.json"), {"why": "the scenes of the plans dropped from " + a.set
              + " (tools/training/torch/drop_failed.py), replaced by a good scene of the same epoch", "replaced": {**old, **rep}},
              indent=0)
    coco = _load(os.path.join(a.set, "instances_synth.json"), None)
    ids = {im["id"] for im in coco["images"] if im["file_name"] in bad}
    coco["images"] = [im for im in coco["images"] if im["id"] not in ids]
    coco["annotations"] = [x for x in coco["annotations"] if x["image_id"] not in ids]
    _save(os.path.join(a.set, "instances_synth.json"), coco)
    _save(os.path.join(a.set, "dropped.json"), sorted(bad | set(_load(os.path.join(a.set, "dropped.json"), []))),
          indent=0)
    for f in bad:
        if os.path.exists(os.path.join(a.set, "images", f)):
            os.remove(os.path.join(a.set, "images", f))
    print(f"{len(bad)} plans dropped, {len(rep)} scenes replaced, {len(coco['images'])} plans kept")
    finished()


if __name__ == "__main__":
    run()
