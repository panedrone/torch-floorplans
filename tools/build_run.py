"""Builds a synthetic data version and its augmentation pass, and with --train starts its run.

    .venv\\Scripts\\python.exe tools\\build_run.py v58 [--train] [--run v59]

The steps, each skipped when its result is already there (so a stopped build goes on from where it stopped):
  1. data/synth_VER (4000 plans, seed 1) and data/synth_val_VER (300, seed 2) by tools/synth_plans.py, each checked
     by tools/audit_synth.py (a failed audit stops the build); the generator is copied next to the set;
  2. data/train_VER and data/val_VER by tools/mix_sets.py (docs/adr/0006: the recipe of the set);
  3. data/aug_VER, the pass of the whole run (docs/adr/0014, runs/augment_v68.json);
  4. with --train: runs/r50v2_1024_VER, grey, from scratch, 200 epochs, the schedule of docs/adr/0015 and 0019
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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANS, VAL_PLANS = 4000, 300
AUGMENT = "runs/augment_v68.json"  # docs/adr/0008: v53 with the watermark over the walls (v53 and before: augment_v53)
EPOCHS, STEPS = 200, 318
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
    a = ap.parse_args()
    v = a.ver
    if not done(f"data/train_{v}/instances_synth.json"):
        for name, n, seed in ((f"synth_{v}", PLANS, 1), (f"synth_val_{v}", VAL_PLANS, 2)):
            run("tools/synth_plans.py", f"data/{name}", "--n", str(n), "--seed", str(seed))
            if seed == 1:
                shutil.copy(os.path.join(ROOT, "tools", "synth_plans.py"),
                            os.path.join(ROOT, "data", name, f"synth_plans_{v}.py"))
            run("tools/audit_synth.py", f"data/{name}")
        run("tools/mix_sets.py", f"data/train_{v}", "--synth", f"data/synth_{v}")
        run("tools/mix_sets.py", f"data/val_{v}", "--synth", f"data/synth_val_{v}")
    if not done(f"data/aug_{v}/pass.json"):
        run("tools/augment_set.py", f"data/aug_{v}", "--data", f"data/train_{v}", "--augment", AUGMENT,
            "--epochs", str(EPOCHS), "--steps", str(STEPS), "--seed", "0")
    if a.train:
        run("tools/train.py", f"runs/r50v2_1024_{a.run or v}", "--pre", f"data/aug_{v}", "--val", f"data/val_{v}",
            "--epochs", str(EPOCHS), *TRAIN_FLAGS)


if __name__ == "__main__":
    main()
