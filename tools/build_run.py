"""Builds a synthetic data version and its augmentation pass, and with --train starts its run.

    .venv\\Scripts\\python.exe tools\\build_run.py v58 [--train] [--run v59] [--detach]

--detach: the build goes on as a process of its own with no window, its output in data/build_VER.log (watch it with
Get-Content data\\build_VER.log -Wait -Tail 30 in a terminal tab). A build in a console or in a terminal tab of the
Claude app is slowed down by Windows (EcoQoS) whenever that window is minimised; tools/full_speed.py opts every step
out of it, and with no window there is nothing to minimise.

The steps, each skipped when its result is already there (so a stopped build goes on from where it stopped):
  1. data/synth_val_VER (300 plans, seed 2) by tools/synth_plans.py, checked by tools/audit_synth.py (a failed audit
     stops the build), and data/val_VER from it by tools/mix_sets.py;
  2. data/synth_VER and data/aug_VER in one pass (docs/adr/0022): tools/augment_set.py --draw 1 draws plan j of the
     run (PLANS, seed 1) and makes its two scenes, j as drawn and j + PLANS augmented or the other way round, in the same worker (runs/augment_v101.json, on the
     processor: a CUDA context a worker next to the generator's), the clean plans and their labels kept in data/synth_VER for the audit, which follows; the generator
     (tools/synth_plans.py with its parts, tools/synth/) is copied next to the set, data/synth_VER/generator_VER/. A
     pass stopped half way is made again: from the set's files when the set is whole (--once, the pixel-wise steps on
     the card, the set's labels split one file a plan first), else drawn again from its beginning;
  3. with --train: runs/r50v2_1024_VER, grey, from scratch, 200 epochs, the schedule of docs/adr/0015 and 0019
     (--resume: a run stopped by an outage goes on from the newest eNNN.pt). --run NAME: the run folder is runs/r50v2_1024_NAME,
     for another run on the same data (another schedule, docs/adr/0019). The viewer's server finds its checkpoints
     by itself: it looks into every run folder of runs/ (tools/serve.py, FP_CHECKPOINTS).

What the plans look like is decided by docs/adr/0006 alone; this script only says how many and where.
"""
import argparse
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import full_speed  # noqa: E402,F401  (no power throttling of a hidden window)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPOCHS, STEPS = 200, 100
PLANS, VAL_PLANS = EPOCHS * STEPS // 2, 300  # docs/adr/0022: one plan a pair of scenes, as drawn and augmented
AUGMENT = "runs/augment_v101.json"  # docs/adr/0008, 0022: v68 with no orientations (v68-v100: augment_v68)
TRAIN_FLAGS = ["--amp", "--ema", "0.999", "--batch", "4", "--gpu-mem", "11", "--val-every", "10", "--say", "10",
               "--workers", "6", "--resume"]


def run(*args):
    print(">", " ".join(args), flush=True)
    r = subprocess.run([sys.executable, *args], cwd=ROOT)
    if r.returncode:
        sys.exit(r.returncode)


def done(path):
    return os.path.exists(os.path.join(ROOT, path))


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
        flags = 0
        for name in ("DETACHED_PROCESS", "CREATE_NO_WINDOW", "CREATE_NEW_PROCESS_GROUP", "CREATE_BREAKAWAY_FROM_JOB"):
            flags |= getattr(subprocess, name, 0)
        with open(log, "a", encoding="utf-8") as fh:
            p = subprocess.Popen(argv, cwd=ROOT, env=dict(os.environ, FP_COLOR="1"), stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                 creationflags=flags, start_new_session=sys.platform != "win32")  # POSIX: no SIGHUP
        print(f"build {a.ver}: process {p.pid}, the output in {os.path.relpath(log, ROOT)}")
        return
    v = a.ver
    if not done(f"data/val_{v}/instances_synth.json"):
        if not done(f"data/synth_val_{v}/instances_synth.json"):
            shutil.rmtree(os.path.join(ROOT, "data", f"synth_val_{v}"), ignore_errors=True)
            run("tools/synth_plans.py", f"data/synth_val_{v}", "--n", str(VAL_PLANS), "--seed", "2")
        run("tools/audit_synth.py", f"data/synth_val_{v}")
        run("tools/mix_sets.py", f"data/val_{v}", "--synth", f"data/synth_val_{v}")
    if not done(f"data/aug_{v}/pass.json") and done(f"data/synth_{v}/instances_synth.json"):
        # the set drawn whole before the pass stopped: augmented from its files, plan j as scene j
        run("tools/augment_set.py", f"data/aug_{v}", "--data", f"data/synth_{v}", "--augment", AUGMENT,
            "--epochs", str(EPOCHS), "--steps", str(STEPS), "--seed", "0", "--once")
    if not done(f"data/aug_{v}/pass.json"):
        for d in (f"synth_{v}", f"aug_{v}"):  # drawn half way: again from its beginning
            shutil.rmtree(os.path.join(ROOT, "data", d), ignore_errors=True)
        run("tools/augment_set.py", f"data/aug_{v}", "--data", f"data/synth_{v}", "--augment", AUGMENT,
            "--epochs", str(EPOCHS), "--steps", str(STEPS), "--seed", "0", "--draw", "1", "--cpu")
        gen = os.path.join(ROOT, "data", f"synth_{v}", f"generator_{v}")  # the generator as it drew the set
        os.makedirs(gen, exist_ok=True)
        shutil.copy(os.path.join(ROOT, "tools", "synth_plans.py"), gen)
        shutil.copytree(os.path.join(ROOT, "tools", "synth"), os.path.join(gen, "synth"), dirs_exist_ok=True)
        run("tools/audit_synth.py", f"data/synth_{v}")
    if a.train:
        run("tools/train.py", f"runs/r50v2_1024_{a.run or v}", "--pre", f"data/aug_{v}", "--val", f"data/val_{v}",
            "--epochs", str(EPOCHS), "--steps", str(STEPS), *TRAIN_FLAGS)


if __name__ == "__main__":
    main()
