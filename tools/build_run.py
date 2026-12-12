"""Builds a synthetic data version and its augmentation pass, and with --train starts its run.

    .venv\\Scripts\\python.exe tools\\build_run.py v58 [--train] [--run v59] [--detach]

--detach: the build goes on as a process of its own with no window, its output in data/build_VER.log (watch it with
Get-Content data\\build_VER.log -Wait -Tail 30 in a terminal tab). A build in a console or in a terminal tab of the
Claude app is slowed down by Windows (EcoQoS) whenever that window is minimised; tools/full_speed.py opts every step
out of it, and with no window there is nothing to minimise.

Every step is a task of its own module and runs in this process: the public run() of the module called with its
arguments (the author, 2026-12-12: no child process a step, a module a task); the module shows its own banner when
its run() starts and its time when it ends (tools/banner.py), and so do the tasks it runs itself (the audit, the
cleaning and the shipping of a training). A step that stops (sys.exit) stops the build. The pools and the loaders of
the steps start their own workers, as when a script runs alone.

Before anything is drawn: the golden stand (tools/golden_stand.py); a failure stops the build.
The steps, each skipped when its result is already there (so a stopped build goes on from where it stopped):
  1. data/synth_val_VER (300 plans, seed 2) by tools/synth_plans.py, checked by tools/audit_synth.py (a failed audit
     stops the build): the plans the run is validated on;
  2. data/synth_VER and data/aug_VER in one pass (docs/adr/0022): tools/draw_scenes.py --plans N draws
     plan j (seed 1) and in the same worker makes every scene of the run that is its own, from the sheet in memory
     (runs/augment_v101.json, on the processor: a CUDA context a worker next to the generator's); the clean plans and
     their labels are kept in data/synth_VER for the audit, which follows (a failed audit stops the build, and
     train.py does not start on such a set). The generator (tools/synth_plans.py with its parts, tools/synth/) is
     copied next to the set, data/synth_VER/generator_VER/, before the pass starts (tools/keep_generator.py). A pass stopped half way is drawn
     again from its beginning;
  3. with --train: runs/r50v2_1024_VER, grey, from scratch, 200 epochs, the schedule of docs/adr/0015 and 0019
     (--resume: a run stopped by an outage goes on from the newest eNNN.pt). --run NAME: the run folder is runs/r50v2_1024_NAME,
     for another run on the same data (another schedule, docs/adr/0019). The viewer's server finds its checkpoints
     by itself: it looks into every run folder of runs/ (tools/serve.py, FP_CHECKPOINTS).

--plans N: a set of N plans (default PLANS, 21 200: docs/adr/0022 as amended 2026-12-11), each plan EPOCHS x STEPS / N
times in the run (three), augmented anew each time; --plans 63600 (EPOCHS x STEPS): one fresh plan a scene.

What the plans look like is decided by docs/adr/0006 alone; this script only says how many and where.
"""
import argparse
import importlib
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import full_speed  # noqa: E402,F401  (no power throttling of a hidden window)
from banner import banner, finished  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPOCHS, STEPS = 200, 318
PLANS, VAL_PLANS = 21200, 300  # docs/adr/0022 (2026-12-11, the author): a third of the run's scenes, each plan three
# times in the pass (one fresh plan a scene, 63 600, from 2026-12-10; 4000 up to v100)
AUGMENT = "runs/augment_v101.json"  # docs/adr/0008, 0022: v68 with no orientations (v68-v100: augment_v68)
TRAIN_FLAGS = ["--amp", "--ema", "0.999", "--batch", "4", "--gpu-mem", "11", "--val-every", "10", "--say", "10",
               "--workers", "6", "--resume"]


def step(module, *argv):
    """a step: the run() of tools/<module>.py with argv, in this process. Imported here and not at the top: the
    workers of a pool or a loader import this file again, and only its top (no torch in a worker of the generator)"""
    importlib.import_module(module).run(list(argv))


def done(path):
    return os.path.exists(os.path.join(ROOT, path))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ver", help="the data version, e.g. v58")
    ap.add_argument("--train", action="store_true", help="start the run when the data and the pass are ready")
    ap.add_argument("--run", help="the run's name when it is not the data version: another run on the same data")
    ap.add_argument("--plans", type=int, default=PLANS,
                    help="this many plans for the run's scenes (docs/adr/0022); EPOCHS x STEPS: one fresh plan a scene")
    ap.add_argument("--detach", action="store_true",
                    help="run as a process of its own with no window, the output in data/build_VER.log")
    ap.add_argument("--chaos", action="store_true", help="the plans in the chaos mode of docs/adr/0023 (junk and "
                                                         "photographs instead of the furniture and the look-alikes)")
    a = ap.parse_args()
    if a.detach:
        log = os.path.join(ROOT, "data", f"build_{a.ver}.log")
        argv = [sys.executable, "-u", os.path.abspath(__file__)] + [x for x in sys.argv[1:] if x != "--detach"]
        # CREATE_NO_WINDOW: a console with no window, which every worker below inherits. Not DETACHED_PROCESS (no
        # console at all): the first console program started below -- the real interpreter behind the venv's
        # python.exe, then every worker -- then opened a console of its own, a visible terminal
        # window titled python.exe, and closing that window ended the step (v109, 2026-12-12, at epoch 92:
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
    banner(f"build {v}" + " (chaos)" * a.chaos, f"data/synth_val_{v}, data/synth_{v}, data/aug_{v}"
                + (f", run runs/r50v2_1024_{a.run or v}" if a.train else ""))
    if not (done(f"data/synth_val_{v}/audit.json") and done(f"data/aug_{v}/pass.json")):
        # the golden stand (tools/golden_stand.py, the author 2026-12-11) before any synthetic plan is drawn; a set
        # whose data is all there (a training resumed) skips it
        step("golden_stand")
    if not done(f"data/synth_val_{v}/audit.json"):
        if not done(f"data/synth_val_{v}/instances_synth.json"):
            shutil.rmtree(os.path.join(ROOT, "data", f"synth_val_{v}"), ignore_errors=True)
            step("synth_plans", f"data/synth_val_{v}", "--n", str(VAL_PLANS), "--seed", "2", *["--chaos"] * a.chaos)
        step("audit_synth", f"data/synth_val_{v}")
    if not done(f"data/aug_{v}/pass.json"):
        # docs/adr/0022 (2026-12-12): one pass -- a worker draws a plan and at once makes its scenes; drawn half way,
        # it starts from its beginning
        for d in (f"synth_{v}", f"aug_{v}"):
            shutil.rmtree(os.path.join(ROOT, "data", d), ignore_errors=True)
        step("keep_generator", f"data/synth_{v}")  # the generator as it draws the set, next to it
        step("draw_scenes", f"data/aug_{v}", "--data", f"data/synth_{v}", "--augment", AUGMENT,
            "--epochs", str(EPOCHS), "--steps", str(STEPS), "--seed", "0", "--plan-seed", "1",
            "--plans", str(min(a.plans, EPOCHS * STEPS)), *["--chaos"] * a.chaos)
        step("audit_synth", f"data/synth_{v}")
    if a.train:
        step("train", f"runs/r50v2_1024_{a.run or v}", "--pre", f"data/aug_{v}",
             "--val", f"data/synth_val_{v}", "--epochs", str(EPOCHS), *TRAIN_FLAGS)
    finished()


if __name__ == "__main__":
    main()
