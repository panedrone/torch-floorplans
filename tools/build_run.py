"""Builds a synthetic data version and its augmentation pass, and with --train starts its run.

    .venv\\Scripts\\python.exe tools\\build_run.py v58 [--train] [--run v59] [--detach]

--detach: the build goes on as a process of its own with no window, its output in data/build_VER.log (watch it with
Get-Content data\\build_VER.log -Wait -Tail 30 in a terminal tab). A build in a console or in a terminal tab of the
Claude app is slowed down by Windows (EcoQoS) whenever that window is minimised; tools/full_speed.py opts every step
out of it, and with no window there is nothing to minimise.

Every step is a task of its own module and runs in this process: the public run() of the module called with its
arguments (the main line's way since 2026-12-12, taken 2026-12-15: no child process a step, a module a task); the
module shows its own banner when its run() starts and its time when it ends (tools/banner.py), and so do the tasks it
runs itself (the audit, the cleaning and the shipping of a training). A step that stops (sys.exit) stops the build.
The pools and the loaders of the steps start their own workers, as when a script runs alone.

First the stand of every class (tools/stand_check.py: tests/test_stand_<class>.py, tools/stand.py): a case that no
longer draws its approved picture stops the build before anything is drawn. Then the steps, each skipped when its result is already there (so a
stopped build goes on from where it stopped):
  1. data/synth_val_VER (300 plans, seed 2) by tools/synth_plans.py, checked by tools/audit_synth.py (failed: its
     failed plans dropped by tools/drop_failed.py and the set audited again, the author's of 2026-12-16; a failed audit
     stops the build), and data/val_VER from it by tools/mix_sets.py;
  2. data/synth_VER and data/aug_VER in one pass (docs/adr/0022): tools/augment_set.py --draw 1 --plans PLANS draws
     plan j of the set (42 400, seed 1) and makes the scenes s of the run (EPOCHS x STEPS) with s mod PLANS = j from it
     in the same worker (runs/augment_v101.json, on the
     processor: a CUDA context a worker next to the generator's), the clean plans and their labels kept in
     data/synth_VER for the audit, which follows (an audit counts as done only when it passed; a failed one takes
     the plans that broke it out of the set and replaces their scenes by good scenes of the same epoch,
     tools/drop_failed.py, the author's of 2026-12-15, and audits the set again: failed again, the build stops). A
     pass stopped half way is made again: from the set's files when the set is whole (--once, the pixel-wise steps on
     the card, the set's labels split one file a plan first), else drawn again from its beginning; the generator is
     copied next to the set before the pass starts (tools/keep_generator.py);
  3. with --train: runs/r50v2_1024_VER, grey, from scratch, 200 epochs, the schedule of docs/adr/0015 and 0019
     (--resume: a run stopped by an outage goes on from the newest eNNN.pt). --run NAME: the run folder is runs/r50v2_1024_NAME,
     for another run on the same data (another schedule, docs/adr/0019). The viewer's server finds its checkpoints
     by itself: it looks into every run folder of runs/ (tools/serve.py, FP_CHECKPOINTS).

What the plans look like is decided by docs/adr/0006 alone; this script only says how many and where.
"""
import argparse
import importlib
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import full_speed  # noqa: E402,F401  (no power throttling of a hidden window)
from banner import banner, finished  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPOCHS, STEPS = 200, 636  # v101.5 (the author, 2026-12-15): twice the scenes of v101.4
PLANS, VAL_PLANS = 42400, 300  # docs/adr/0022 (amended 2026-12-15): three scenes a plan (one a plan v101-v101.3)
AUGMENT = "runs/augment_v101.json"  # docs/adr/0008, 0022: v68 with no orientations (v68-v100: augment_v68)
TRAIN_FLAGS = ["--amp", "--ema", "0.999", "--batch", "4", "--gpu-mem", "11", "--val-every", "10", "--say", "10",
               "--workers", "6", "--resume"]


def step(module, *argv):
    """a step: the run() of tools/<module>.py with argv, in this process. Imported here and not at the top: the
    workers of a pool or a loader import this file again, and only its top (no torch in a worker of the generator)"""
    importlib.import_module(module).run(list(argv))


def done(path):
    return os.path.exists(os.path.join(ROOT, path))


def audited(set_dir):
    """the set's audit passed: its audit.json is there and no check is over its limit (a failed audit writes the file
    too)"""
    f = os.path.join(ROOT, set_dir, "audit.json")
    if not os.path.exists(f):
        return False
    with open(f, encoding="utf-8") as fh:
        return not any(c["over"] for c in json.load(fh).get("checks", {}).values())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ver", help="the data version, e.g. v58")
    ap.add_argument("--train", action="store_true", help="start the run when the data and the pass are ready")
    ap.add_argument("--run", help="the run's name when it is not the data version: another run on the same data")
    ap.add_argument("--detach", action="store_true",
                    help="run as a process of its own with no window, the output in data/build_VER.log")
    a = ap.parse_args()
    if a.detach:
        log = os.path.join(ROOT, "data", f"build_{a.ver}.log")
        argv = [sys.executable, "-u", os.path.abspath(__file__)] + [x for x in sys.argv[1:] if x != "--detach"]
        # CREATE_NO_WINDOW: a console with no window, which every worker below inherits. Not DETACHED_PROCESS (no
        # console at all): the first console program started below -- the real interpreter behind the venv's
        # python.exe, then every worker -- then opened a console of its own, a visible terminal window titled
        # python.exe, and closing that window ended the step (the main line's v109, 2026-12-12, at epoch 92:
        # "program aborting due to window-CLOSE event")
        flags = 0
        for name in ("CREATE_NO_WINDOW", "CREATE_NEW_PROCESS_GROUP", "CREATE_BREAKAWAY_FROM_JOB"):
            flags |= getattr(subprocess, name, 0)
        with open(log, "a", encoding="utf-8") as fh:
            p = subprocess.Popen(argv, cwd=ROOT, env=dict(os.environ, FP_COLOR="1"), stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                 creationflags=flags, start_new_session=sys.platform != "win32")  # POSIX: no SIGHUP
        print(f"build {a.ver}: process {p.pid}, the output in {os.path.relpath(log, ROOT)}")
        return
    os.chdir(ROOT)  # the steps' paths are relative to the project
    v = a.ver
    banner(f"build {v}", f"data/synth_val_{v}, data/synth_{v}, data/aug_{v}"
           + (f", run runs/r50v2_1024_{a.run or v}" if a.train else ""))
    step("stand_check")  # every class as approved, or no build
    if not done(f"data/val_{v}/instances_synth.json"):
        if not done(f"data/synth_val_{v}/instances_synth.json"):
            shutil.rmtree(os.path.join(ROOT, "data", f"synth_val_{v}"), ignore_errors=True)
            step("synth_plans", f"data/synth_val_{v}", "--n", str(VAL_PLANS), "--seed", "2")
        try:
            step("audit_synth", f"data/synth_val_{v}")
        except SystemExit:  # the author, 2026-12-16: the plans that broke it dropped, the set audited again
            step("drop_failed", f"data/synth_val_{v}")
            step("audit_synth", f"data/synth_val_{v}")
        step("mix_sets", f"data/val_{v}", "--synth", f"data/synth_val_{v}")
    if not done(f"data/aug_{v}/pass.json") and done(f"data/synth_{v}/instances_synth.json"):
        # the set drawn whole before the pass stopped: augmented from its files, plan j as scene j
        step("augment_set", f"data/aug_{v}", "--data", f"data/synth_{v}", "--augment", AUGMENT,
             "--epochs", str(EPOCHS), "--steps", str(STEPS), "--seed", "0", "--once", "--plans", str(PLANS))
    if not done(f"data/aug_{v}/pass.json"):
        for d in (f"synth_{v}", f"aug_{v}"):  # drawn half way: again from its beginning
            shutil.rmtree(os.path.join(ROOT, "data", d), ignore_errors=True)
        step("keep_generator", f"data/synth_{v}")  # the generator as it draws the set, next to it
        step("augment_set", f"data/aug_{v}", "--data", f"data/synth_{v}", "--augment", AUGMENT,
             "--epochs", str(EPOCHS), "--steps", str(STEPS), "--seed", "0", "--draw", "1", "--plans", str(PLANS),
             "--cpu")
    if not audited(f"data/synth_{v}"):  # audited until it passes: a build started again audits again
        try:
            step("audit_synth", f"data/synth_{v}")
        except SystemExit:  # the plans that broke it out of the set, their scenes replaced, the set audited again
            step("drop_failed", f"data/synth_{v}", f"data/aug_{v}")
            step("audit_synth", f"data/synth_{v}")
    if a.train:
        step("train", f"runs/r50v2_1024_{a.run or v}", "--pre", f"data/aug_{v}", "--val", f"data/val_{v}",
             "--epochs", str(EPOCHS), "--steps", str(STEPS), *TRAIN_FLAGS)  # every scene of an epoch of the pass
    finished()

if __name__ == "__main__":
    main()
