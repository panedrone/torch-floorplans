"""
=== panedrone: the audit of the sets a training reads (docs/adr/0006 R37): every synthetic set behind the given data
folders has passed its audit (tools/training/generator/common/audit_synth.py, run again when its audit.json is missing or stale); a failed one
ends the process before the training touches anything. tools/training/torch/train.py runs it first.

    python tools/training/generator/common/audit_sets.py data/synth_v110 data/synth_val_v110
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
from banner import banner, finished  # noqa: E402


def sets_behind(data_dirs):
    """-> the synthetic sets (folders whose name starts with "synth") the images of the folders' labels lie in"""
    sets = set()
    for d in data_dirs:
        if not os.path.isdir(d):  # a pass with its plans not kept (build_run.AUDIT off): no set behind it to audit
            continue
        for f in os.listdir(d):
            if f.startswith("instances") and f.endswith(".json"):
                with open(os.path.join(d, f), encoding="utf-8") as fh:
                    for im in json.load(fh)["images"]:
                        src = os.path.normpath(os.path.join(d, "images", im["file_name"]))
                        src = os.path.dirname(os.path.dirname(src))  # <set>/images/<file>
                        if os.path.basename(src).startswith("synth"):
                            sets.add(src)
    return sorted(sets)


def run(argv=None):
    """the audit of the sets behind the data folders (the command line's arguments, or argv)"""
    ap = argparse.ArgumentParser()
    ap.add_argument("data", nargs="+", help="a set of tools/training/generator/common/synth_plans.py, or a folder of labels of such sets")
    a = ap.parse_args(argv)
    import audit_synth
    banner("audit of the sets", "every synthetic set behind " + ", ".join(a.data))
    sets = sets_behind(a.data)
    bad = {s: f for s in sets for f in [audit_synth.ensure(s)] if f}
    if bad:
        sys.exit("audit failed -- " + "; ".join(f"{s}: {', '.join(f)}" for s, f in bad.items()))
    print(f"audit passed: {', '.join(os.path.basename(s) for s in sets)}", flush=True)
    finished()


if __name__ == "__main__":
    run()
