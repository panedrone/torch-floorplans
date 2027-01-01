"""
=== panedrone: the audit of a built synthetic set by docs/adr/0006 ("The audit of a built set").

Every plan of the set is read (labels and image) and handed to the evaluator of every class of drawn objects,
tools/evaluate_<class>.py, which holds that class's checks and their limits (LIMITS: the share of what is counted
that may break it; LEAST: the share that must be there): the sheet (polygons off the sheet or degenerate, plans with
no label, the object limits of R28), the walls (glued walls R25, a hollow or a hatched wall R42-R44, as many marks as
pillars R37), the doors (a wall through a door R24), the windows (R28, R45, R63, R75, R77), the look-alikes (R65,
OFFGAP_MAX: none since 2026-12-10), and the plan, the furniture, the floors and the text (no check yet). The report goes to
<set>/audit.json, with every plan that broke a check over its limit (failed_plans, tools/training/torch/drop_failed.py); the exit
code is 1 when a check is over its limit, so that a build stops before the mixes;
tools/training/torch/train.py calls ensure() on every synthetic set behind its data and does not start on a failed one. An evaluator
alone audits a set with its own checks (python tools/training/generator/walls/evaluate_walls.py <set>).

    python tools/training/generator/common/audit_synth.py data/synth_v46
"""
import argparse
import json
import multiprocessing
import os
import sys
import time
import types

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import evaluate_doors  # noqa: E402
import evaluate_fireplaces  # noqa: E402
import evaluate_floors  # noqa: E402
import evaluate_furniture  # noqa: E402
import evaluate_plan  # noqa: E402
import evaluate_sheet  # noqa: E402
import evaluate_sliding  # noqa: E402
import evaluate_passages  # noqa: E402
import evaluate_window_runs  # noqa: E402
import evaluate_text  # noqa: E402
import evaluate_walls  # noqa: E402
import evaluate_windows  # noqa: E402
import synth_plans as sp  # noqa: E402
from banner import banner, finished  # noqa: E402
from progress import progress  # noqa: E402
import full_speed  # noqa: E402,F401  (no power throttling of a hidden window)

# in this order every plan is read; the sheet stops at one
MODULES = [evaluate_sheet, evaluate_walls, evaluate_doors, evaluate_windows, evaluate_plan,
           evaluate_furniture, evaluate_floors, evaluate_fireplaces, evaluate_sliding, evaluate_passages, evaluate_window_runs,
           evaluate_text]
CHECKS = [k for m in MODULES for k in (*m.LIMITS, *getattr(m, "LEAST", {}))]
EXAMPLES = 20  # kept per check in the report
CHUNK = 64  # plans a worker takes at a time (v101.5: the plans read by every core, not by one)


def plan_of(set_dir, im, anns, cats):
    """-> what the evaluators read of one plan: name, im (its image entry), W, H, f (sheet px per drawing px), anns,
    cls(a), walls, doors (the swing and folding ones), ids() (the wall index at every pixel), image() (grey)"""
    p = types.SimpleNamespace(name=im["file_name"], im=im, W=im["width"], H=im["height"], anns=anns)
    p.f = max(p.W, p.H) / sp.SIZE  # R27: the drawing's long side is SIZE
    p.cls = lambda a: cats[a["category_id"]]
    p.walls = [a for a in anns if p.cls(a) == "wall"]
    p.doors = [a for a in anns if p.cls(a).startswith("door") and p.cls(a) != "door-s"]
    cache = {}

    def ids():
        if "ids" not in cache:
            cache["ids"] = evaluate_walls.wall_ids(p.walls, p.H, p.W)
        return cache["ids"]

    def image():
        if "img" not in cache:
            cache["img"] = cv2.imread(os.path.join(set_dir, "images", p.name), cv2.IMREAD_GRAYSCALE)
        return cache["img"]

    p.ids, p.image = ids, image
    return p


def _audit_chunk(job):
    """the plans of one chunk read by the evaluators named -> (what they found, their counts, how many plans)"""
    set_dir, images, by, cats, names = job
    modules = [m for m in MODULES if m.__name__ in names]
    found, n = {k: [] for m in modules for k in m.LIMITS}, {}
    for im in images:
        p = plan_of(set_dir, im, by[im["id"]], cats)
        for m in MODULES:  # the order of MODULES; the sheet's False ends the plan
            if m in modules or m is evaluate_sheet:
                go = m.audit_plan(p, found if m in modules else {kk: [] for kk in m.LIMITS}, n)
                if go is False:
                    break
    return found, n, len(images)


def audit(set_dir, modules=None):
    """-> (report, the failed checks) of the set by the checks of modules (default all)"""
    modules = MODULES if modules is None else modules
    with open(os.path.join(set_dir, "instances_synth.json"), encoding="utf-8") as fh:
        coco = json.load(fh)
    cats = {c["id"]: c["name"] for c in coco["categories"]}
    by = {}
    for a in coco["annotations"]:
        by.setdefault(a["image_id"], []).append(a)
    limits = {k: v for m in modules for k, v in m.LIMITS.items()}
    least = {k: v for m in modules for k, v in getattr(m, "LEAST", {}).items()}
    found = {k: [] for k in limits}
    n = {}
    t0 = time.time()
    names = [m.__name__ for m in modules]
    jobs = [(set_dir, coco["images"][i:i + CHUNK], {im["id"]: by.get(im["id"], []) for im in coco["images"][i:i + CHUNK]},
             cats, names) for i in range(0, len(coco["images"]), CHUNK)]
    done = 0
    with multiprocessing.get_context("spawn").Pool(max(1, (os.cpu_count() or 2) - 1)) as pool:
        for f_, n_, k in pool.imap(_audit_chunk, jobs):  # in the plans' order: the examples as one process gave them
            for key, hits in f_.items():
                found[key] += hits
            for key, v in n_.items():
                n[key] = n.get(key, 0) + v
            done += k
            progress(done - 1, len(coco["images"]), t0, "plans")
    n_plans = len(coco["images"])
    report, failed = {"set": set_dir, "plans": n_plans, "doors": n.get("doors", 0), "checks": {}}, []
    for key, (unit, limit) in limits.items():
        hits = found[key]
        cnt = len({h["plan"] for h in hits}) if unit == "plans" else len(hits)
        share = cnt / max(1, n_plans if unit == "plans" else n.get(unit, 0))
        over = share > limit
        report["checks"][key] = {"count": cnt, "of": unit, "share": round(share, 5), "limit": limit,
                                 "over": over, "examples": hits[:EXAMPLES]}
        if over:
            failed.append(key)
            report.setdefault("failed_plans", set()).update(h["plan"] for h in hits)  # all of them, not the examples
    report["failed_plans"] = sorted(report.get("failed_plans", ()))  # tools/training/torch/drop_failed.py
    n["plans"] = n_plans  # what a share of the plans is counted against (LEAST)
    for key, (got, of, at_least) in least.items():
        share = n.get(got, 0) / max(1, n.get(of, 0))
        over = n.get(of, 0) > 0 and share < at_least
        report["checks"][key] = {"count": n.get(got, 0), "of": f"{n.get(of, 0)} labelled", "share": round(share, 5),
                                 "least": at_least, "over": over, "examples": []}
        if over:
            failed.append(key)
    return report, failed


def check(set_dir):
    """audits the set with every check, writes audit.json, prints the checks under its banner -> the failed checks"""
    banner("audit", f"{set_dir}: every check of every class")
    report, failed = audit(set_dir)
    with open(os.path.join(set_dir, "audit.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    show(report, failed, set_dir)
    finished()
    return failed


def show(report, failed, set_dir):
    """prints the checks of a report"""
    for key, c in report["checks"].items():
        bound = f"limit {100 * c['limit']:.1f}%" if "limit" in c else f"at least {100 * c['least']:.0f}%"
        print(f"{key:18s} {c['count']:5d} {c['of']:7s} {100 * c['share']:6.2f}%  ({bound})"
              f"{'  OVER' if c['over'] else ''}")
    if failed:
        print(f"audit failed: {', '.join(failed)} -- see {set_dir}/audit.json")
    else:
        print(f"audit passed: {set_dir}, {report['plans']} plans")


def ensure(set_dir):
    """the audit before a training (docs/adr/0006 R37): audit.json is taken as it is when it is newer than the set's
    labels, this file and the evaluators and has every check of CHECKS; else the set is audited again -> the failed checks"""
    f = os.path.join(set_dir, "audit.json")
    code = [os.path.abspath(__file__), *(m.__file__ for m in MODULES)]
    if os.path.exists(f) and os.path.getmtime(f) > max(os.path.getmtime(os.path.join(set_dir, "instances_synth.json")),
                                                      *map(os.path.getmtime, code)):
        with open(f, encoding="utf-8") as fh:
            checks = json.load(fh).get("checks", {})
        if set(CHECKS) <= set(checks):
            return [k for k in CHECKS if checks[k]["over"]]
    return check(set_dir)


def main_for(module):
    """the command line of one evaluator: the set audited with its checks alone (audit.json is not written)"""
    ap = argparse.ArgumentParser(description=module.__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("set", help="a set of tools/training/generator/common/synth_plans.py (instances_synth.json, images/)")
    a = ap.parse_args()
    # run as a script the evaluator is __main__, not the module of MODULES that audit() runs: that one is taken
    module = sys.modules[os.path.splitext(os.path.basename(module.__file__))[0]]
    report, failed = audit(a.set, [module])
    show(report, failed, a.set)
    if failed:
        sys.exit(1)


def run(argv=None):
    """the audit of a set (the command line's arguments, or argv); a failed one ends the process (exit code 1)"""
    ap = argparse.ArgumentParser()
    ap.add_argument("set", help="a set of tools/training/generator/common/synth_plans.py (instances_synth.json, images/)")
    a = ap.parse_args(argv)
    if check(a.set):
        sys.exit(1)


if __name__ == "__main__":
    run()
