"""Builds the synthetic data version named in tools/training/version.py, its augmentation pass, and trains its run.
No arguments. Started by `python build.py` (the repository's root), which runs this file with no window and prints
its output; `python tools/training/build_run.py` does the same in the console it is started from. Windows slows down the
processes of a minimised window (EcoQoS): tools/common/full_speed.py opts every step out of it.

Every step is the public run() of its module, called with its arguments in this process; no step starts a child
process of its own. A module shows its banner when its run() starts and its time when it ends
(tools/common/banner.py), and so do the tasks it runs itself. A step that stops (sys.exit) stops the build. The pools
and the loaders of the steps start their own workers, as when a script runs alone.

First the stand of every class (tools/training/generator/common/stand_check.py: tests/test_stand_<class>.py,
tools/training/generator/common/stand.py): a case that no longer draws its approved picture stops the build before
anything is drawn; so does a class drawn paler than it is now (600 scenes as the build draws them,
tools/training/generator/common/label_ink.py). Then the steps, each skipped when its result is already there, so a
stopped build goes on from where it stopped:

  1. the build's own test set: data/test_VER, 1000 scenes of seed 2 drawn and labelled by the build's own code
     (tools/training/torch/test_set.py), and the shipped weights, the previous winner, measured on it;
  2. the training: runs/r50v2_1024_VER, grey, from scratch, EPOCHS epochs of STEPS scenes. By default the plans are
     drawn and augmented in the loaders, no file written (train.py --draw, data.PlanScenes). With FILES or AUDIT on,
     data/synth_VER and data/aug_VER are made first in one pass (tools/training/augmentation/augment_set.py): plan j
     of the set (PLANS, seed 1) gives the scenes s of the run with s mod PLANS = j, in the same worker, on the
     processor; the generator is copied next to the set (tools/training/generator/common/keep_generator.py). With
     AUDIT on, the clean plans are kept and audited; the plans that fail are taken out and their scenes replaced by
     good scenes of the same epoch (tools/training/torch/drop_failed.py), and the set is audited again: failed again,
     the build stops. A run stopped by an outage goes on from its newest eNNN.pt. The viewer's server finds the
     checkpoints by itself in every run folder of runs/ (backend/, FP_CHECKPOINTS);
  3. the measure of the build: the run's newest checkpoint on the same test set (tools/inference/test_build.py), the
     pair in runs/test_builds.json, the balls between the two of them.

What the plans look like is decided by the generator alone; this script only says how many and where.
"""
import importlib
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import full_speed  # noqa: E402,F401  (no power throttling of a hidden window)
from banner import banner, finished  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EPOCHS, STEPS = 200, 1000  # epochs of a run, scenes an epoch; the schedule: tools/common/schedule.py
PLANS = 200000  # a plan a scene: no plan is shown twice in a run
WALLS = False  # on: the walls of tools/training/generator/walls/walls_gen.py drawn on the fly in the loader instead of
# whole plans, no set on disk; the validation drawings by tools/training/generator/walls/walls_val.py
DRAW_WORKERS = os.cpu_count() or 8  # the scene workers drawing the plans, one a core: no torch in
# them (tools/training/torch/scene_worker.py), so they fit the memory -- a torch loader committed ~1 GB asleep and 12 of them did not;
# below the trainer's priority, their scenes cached as far as the memory goes (train.py --draw)
FILES = False  # on: the pass of step 2 writes the scenes to data/aug_VER and the training reads them; off: the plans
# drawn on the fly, each scene a PNG in memory until its batch (train.py --draw), no file
AUDIT = False  # on: the sets are audited, and the clean training plans kept for it
AUGMENT = "runs/augment_v101.json"  # the augmentation recipe
NEG = True  # the network sees the negative of the drawing
SHAKE = 0.15  # the training labels by a shaky hand, every edge moved by up to this
# share of its object's thickness; the test set keeps the exact ones. 0: exact
TRAIN_FLAGS = ["--amp", "--ema", "0.999", "--batch", "4", "--gpu-mem", "11", "--val-every", "10", "--say", "5",
               "--workers", "6", "--resume", *(["--neg"] if NEG else []),
               *(["--shake", str(SHAKE)] if SHAKE else [])]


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
    from version import VERSION  # tools/training/version.py: the version a build makes, read where everyone sees it
    os.chdir(ROOT)  # the steps' paths are relative to the project
    v = VERSION
    banner(f"build {v}", f"run runs/r50v2_1024_{v}")
    print(f"\x1b]0;build {v}\x07", end="", flush=True)  # the terminal's title; build.py hands the bytes on
    step("stand_check")  # every class as approved, or no build
    if not done(f"data/test_{v}/instances_test.json"):  # the build's own test set, drawn whole or again
        shutil.rmtree(os.path.join(ROOT, "data", f"test_{v}"), ignore_errors=True)
        step("test_set", f"data/test_{v}")
    step("test_build", "winner", v)  # the previous winner on it, before the training ships the new run over it
    if WALLS:
        step("train", f"runs/r50v2_1024_{v}", "--walls", "1", "--augment", AUGMENT,
             "--epochs", str(EPOCHS), "--steps", str(STEPS), *TRAIN_FLAGS, "--val-unaudited",
             "--workers", "8")  # every scene drawn on the fly: 336 ms, 6 loaders ~18 a second against 17 trained
        finished()
        return
    if not AUDIT and not FILES:  # the plans drawn and augmented in the loader, the same scenes as the pass below
        # writes (data.PlanScenes); the set and the pass on disk only for the audit
        step("train", f"runs/r50v2_1024_{v}", "--draw", "1", "--plans", str(PLANS), "--augment", AUGMENT,
             "--epochs", str(EPOCHS), "--steps", str(STEPS), *TRAIN_FLAGS,
             "--val-unaudited", "--workers", str(DRAW_WORKERS))
        step("test_build", v)  # the measure of the build against the previous winner
        finished()
        return
    if not done(f"data/aug_{v}/pass.json") and done(f"data/synth_{v}/instances_synth.json"):
        # the set drawn whole before the pass stopped: augmented from its files, plan j as scene j
        step("augment_set", f"data/aug_{v}", "--data", f"data/synth_{v}", "--augment", AUGMENT,
             "--epochs", str(EPOCHS), "--steps", str(STEPS), "--seed", "0", "--once", "--plans", str(PLANS))
    if not done(f"data/aug_{v}/pass.json"):
        # drawn half way: it goes on where it stopped, the plans whose scenes are all on disk kept -- each plan is
        # drawn from its own seed, so a plan drawn again is the same plan; with AUDIT the kept set needs every plan:
        # again from its beginning
        resume = not AUDIT and done(f"data/aug_{v}/labels")
        for d in [f"synth_{v}"] + ([] if resume else [f"aug_{v}"]):
            shutil.rmtree(os.path.join(ROOT, "data", d), ignore_errors=True)
        step("keep_generator", f"data/synth_{v}")  # the generator as it draws the set, next to it
        step("augment_set", f"data/aug_{v}", "--data", f"data/synth_{v}", "--augment", AUGMENT,
             "--epochs", str(EPOCHS), "--steps", str(STEPS), "--seed", "0", "--draw", "1", "--plans", str(PLANS),
             "--cpu", *(["--keep"] if AUDIT else []), *(["--resume"] if resume else []))
    if AUDIT and not audited(f"data/synth_{v}"):  # audited until it passes: a build started again audits again
        try:
            step("audit_synth", f"data/synth_{v}")
        except SystemExit:  # the plans that broke it out of the set, their scenes replaced, the set audited again
            step("drop_failed", f"data/synth_{v}", f"data/aug_{v}")
            step("audit_synth", f"data/synth_{v}")
    step("train", f"runs/r50v2_1024_{v}", "--pre", f"data/aug_{v}",
         "--epochs", str(EPOCHS), "--steps", str(STEPS), *TRAIN_FLAGS,
         *([] if AUDIT else ["--val-unaudited"]))  # every scene of an epoch of the pass; AUDIT off: the trainer's own
    # audit of the validation set off with it
    step("test_build", v)  # the measure of the build against the previous winner
    finished()

if __name__ == "__main__":
    main()
