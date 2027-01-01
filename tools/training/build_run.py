"""Builds the synthetic data version named in tools/training/version.py (VER below), its augmentation pass, and trains its run.
No arguments. Started by `python build.py` (the repository's root), which runs this file with no window and prints
its output; `python tools/training/build_run.py` does the same in the console it is started from. Windows slows down the
processes of a minimised window (EcoQoS): tools/common/full_speed.py opts every step out of it.

Every step is a task of its own module and runs in this process: the public run() of the module called with its
arguments (the main line's way since 2026-12-12, taken 2026-12-15: no child process a step, a module a task); the
module shows its own banner when its run() starts and its time when it ends (tools/common/banner.py), and so do the tasks it
runs itself (the audit, the cleaning and the shipping of a training). A step that stops (sys.exit) stops the build.
The pools and the loaders of the steps start their own workers, as when a script runs alone.

First the stand of every class (tools/training/generator/common/stand_check.py: tests/test_stand_<class>.py, tools/training/generator/common/stand.py): a case that no
longer draws its approved picture stops the build before anything is drawn; so does a class drawn paler than it is now
(docs/adr/0076: 600 scenes as the build draws them, tools/training/generator/common/label_ink.py). Then the steps, each skipped when its result is already there (so a
stopped build goes on from where it stopped):
  AUDIT (off by default, the author 2026-12-16): the audits below, and the training plans kept for them; off, nothing
  is audited and step 2 is not made: the training draws the plans and their scenes in its loaders, no file written
  (the author, 2026-12-23; train.py --draw, data.PlanScenes: the same scenes as the pass, byte for byte).
  ~~1. data/val_VER by tools/training/torch/mix_sets.py: the real drawings labelled by hand of the train and val sets
     (181), their loss every --val-every epochs~~: no validation set since 2026-12-26 (the downloaded set deleted,
     docs/adr/0077);
  2. data/synth_VER and data/aug_VER in one pass (docs/adr/0022): tools/training/augmentation/augment_set.py --draw 1 --plans PLANS draws
     plan j of the set (PLANS, seed 1) and makes the scenes s of the run (EPOCHS x STEPS) with s mod PLANS = j from it
     in the same worker (runs/augment_v101.json, on the
     processor: a CUDA context a worker next to the generator's), the clean plans and their labels kept in
     data/synth_VER for the audit, which follows (an audit counts as done only when it passed; a failed one takes
     the plans that broke it out of the set and replaces their scenes by good scenes of the same epoch,
     tools/training/torch/drop_failed.py, the author's of 2026-12-15, and audits the set again: failed again, the build stops). A
     pass stopped half way is made again: from the set's files when the set is whole (--once, the pixel-wise steps on
     the card, the set's labels split one file a plan first), else drawn again from its beginning; the generator is
     copied next to the set before the pass starts (tools/training/generator/common/keep_generator.py);
  3. runs/r50v2_1024_VER, grey, from scratch, 200 epochs, the schedule of docs/adr/0015 and 0019 (a run stopped by
     an outage goes on from the newest eNNN.pt: the same command started again). The viewer's server finds its checkpoints
     by itself: it looks into every run folder of runs/ (backend/, FP_CHECKPOINTS);
  ~~4. the real check (tools/inference/real_val.py) and 5. what got worse (tools/inference/real_diff.py), on the
     downloaded set of real drawings (FP_REAL)~~: the set dropped and deleted, no validation set any more (the author,
     2026-12-26, docs/adr/0077);
  4. the measure of the build (the author, 2026-12-26/27, docs/adr/0079): before the training the build draws its own
     test set by its own code (data/test_VER, 1000 scenes of seed 2, tools/training/torch/test_set.py) and measures the
     shipped weights -- the previous winner -- on it; after it, the run's newest checkpoint on the same set
     (tools/inference/test_build.py): the pair in runs/test_builds.json, the balls between the two of them
     (~~a frozen set for every build~~: every build draws and labels by its own rules).

What the plans look like is decided by docs/adr/0006 alone; this script only says how many and where.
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
EPOCHS, STEPS = 200, 1000  # the author, 2026-12-30: v223 taken on from e180 to 200, the LR as it was; 180 before: the author, 2026-12-29: the training ends at epoch 180, the end of the schedule (tools/common/schedule.py, docs/adr/0015: two stages, no slow end, the same day after v221); 200, 1000 before: the author, 2026-12-27, v214: "we restart at 200 epochs of 1000 an epoch" (v214 stopped at e013 of 120 by 2000); ~~120, 2000~~ 2026-12-27, v210: 240K scenes, the checkpoints every 20K; 200, 1000 before: 2026-12-25, v206: 120K plans, 1000 scenes (1908, six times v205's 318, "too many", stopped at e001); 2026-12-18, v101.35: 10K plans, the slider table pair by pair, door frames, the halves' tips (795 v101.34, 25K; 318 v101.29-v101.33, 10K: v101.31 stopped half-drawn: the garage gate; v101.30 stopped: scenes before one manner a drawing; v101.29 stopped at e157: R49 left on; 636 v101.28, stopped at e033; 159 v101.27, 5K; 318 v101.24-v101.26, 10K, v101.20; 636 v101.21-v101.23, 159 v101.18-19, 318 v101.16-17, 636 v101.5-v101.15)
PLANS = 200000  # a plan a scene again, no plan shown twice in a run, docs/adr/0131 (the author, 2027-01-01, v238: a mistake to cut it); 4350 v237 and 5000 v236, each drawn 46 and 40 times, docs/adr/0129, 0130; 200K since 2026-12-30 (200 epochs, v223 from e180: the 20K more are plans not seen before). docs/adr/0022: the author, 2026-12-27, v212: "every scene its own plan": as many as the run takes scenes, 180K since 2026-12-29 (180 epochs of 1000), 200K since v214 (200 epochs of 1000), ~~240K~~ (at 120K every plan came back once more, 60 epochs later, its look with it); 2026-12-25, v206: ~~120K~~; 2026-12-25, v203: 20K; 2026-12-23, v178: 30K (60K of v177 gave nothing; v178: the window tables by the size of the picture, on 960 px and more the paper between window lines 9 px at most, no window in a wall over 19 px); v177: 60K (the augmentation richer; v159 60K gave no gain); 2026-12-22, v169-v176: 10K, 200 epochs (v177: openings drawn as v101, no sunk band, no slider at the sheet's edge, the drawing turned whole, the picture the box round it, augmented then shrunk as at inference, a slight rhombus and perspective, no turn in the augmentation; v176: the grid 640-1024 in steps of 64, no mush, pale window lines 90-120 under the paper; v175: the sheet square with the plan in the middle, every gap cut out of the floors, the big rooms' windows first, a door from the street, windows on the big sheets, no closed room, leaves at 90 by a coin, the sunk band back; v174: the sheet grid 640-1280 in steps of 128, big sheets drawn big again; v173: sills a drawing, paper gaps, leaves to 120, thick inner walls; v169 stopped half-drawn: the squares; v170 too: bad light on 256; v171: dark sheets, windowless rooms; 20K v168, 10K v165-v167, 20K v160-v164, 60K v159, every scene augmented, no gain; 20K v154-v158, 10K v101.35-v153, 25K v101.34, every in-wall kind alike; 10K v101.29-v101.33; 20K v101.28, stopped at e033; 5K v101.27: undertrained, its loss still falling at e200; 10K v101.24-v101.26, 20K v101.21-v101.23, 10K v101.20, 5K v101.18-19, 10K v101.16-17, 21 200 v101.15, 42 400 v101.5-v101.14)
WALLS = False  # the switch (the author, 2026-12-23: "we keep all this work in git, but switch to 178 by a switch: without the switch the default is 178, with the switches the experiments of drawing with no files"): off, the plans as v178 (v186 e120 1.29 at best against v178 e110 1.28, unsteady: 1.29-1.52); on, v186: no gap on another gap's zone or sweep; v185: a house's branches straight, their points drawn at random until they run out; v184: the three passes (the outline's snake, walls to a wall, the statistics), 8 loaders; v183: houses only, a closed outline and branches to a wall (walls_gen.house()); v182: the windows' look thrown among the brushes the window walls hold, the types alike (walls_brush._held_look()); v181: the plan generator's render() whole (tools/training/generator/walls/walls_brush.py); v180: the real brushes (tools/training/generator/walls/walls_brush.py); v179: the walls of tools/training/generator/walls/walls_gen.py drawn on the fly in the loader, no set on
# disk (ADR "walls, not plans"); the validation drawings by tools/training/generator/walls/walls_val.py
DRAW_WORKERS = os.cpu_count() or 8  # the scene workers drawing the plans, one a core (the author, 2026-12-23): no torch in
# them (tools/training/torch/scene_worker.py), so they fit the memory -- a torch loader committed ~1 GB asleep and 12 of them did not;
# below the trainer's priority, their scenes cached as far as the memory goes (train.py --draw)
FILES = False  # the author, 2026-12-27 (v212, the plan of FloorML drawn a quarter faster): "we start again with the cache
# without files, through PNG in memory" -- the plans drawn on the fly, each scene a PNG in the store until its batch
# (train.py --draw, docs/adr/0075), no file; ~~True~~ (v210-v211, the author: "time to look with our eyes at what we
# draw"): on, the pass of step 2 writes the scenes to data/aug_VER and the training reads them, the audit as AUDIT says
AUDIT = False  # the author, 2026-12-16: the audits of the sets, and the clean training plans kept for it, only when on
AUGMENT = "runs/augment_v101.json"  # docs/adr/0008, 0022: v68 with no orientations (v68-v100: augment_v68)
NEG = True  # docs/adr/0092 (the author, 2026-12-28: "launch v219 on the negative"): the network sees the negative, since v219; ~~False~~ (docs/adr/0065: on in v194 alone, withdrawn by the author 2026-12-24, "it does not work better -- the negatives are cancelled"; v195-v218 on the positive)
SHAKE = 0.15  # docs/adr/0118 (the author, 2026-12-31): the training labels by a shaky hand, every edge moved by up to this
# share of its object's thickness; the test set keeps the exact ones. 0: exact
TRAIN_FLAGS = ["--amp", "--ema", "0.999", "--batch", "4", "--gpu-mem", "11", "--val-every", "10", "--say", "10",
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
    if not done(f"data/test_{v}/instances_test.json"):  # the build's own test set (docs/adr/0079), drawn whole or again
        shutil.rmtree(os.path.join(ROOT, "data", f"test_{v}"), ignore_errors=True)
        step("test_set", f"data/test_{v}")
    step("test_build", "winner", v)  # the previous winner on it, before the training ships the new run over it
    if WALLS:
        step("train", f"runs/r50v2_1024_{v}", "--walls", "1", "--augment", AUGMENT,
             "--epochs", str(EPOCHS), "--steps", str(STEPS), *TRAIN_FLAGS, "--val-unaudited",
             "--workers", "8")  # every scene drawn on the fly: 336 ms, 6 loaders ~18 a second against 17 trained
        finished()
        return
    if not AUDIT and not FILES:  # the author, 2026-12-23: "what we have just run (v178), made with no files, on the fly" -- the
        # plans drawn and augmented in the loader, the same scenes as the pass below wrote (data.PlanScenes); the set
        # and the pass on disk only for the audit
        step("train", f"runs/r50v2_1024_{v}", "--draw", "1", "--plans", str(PLANS), "--augment", AUGMENT,
             "--epochs", str(EPOCHS), "--steps", str(STEPS), *TRAIN_FLAGS,
             "--val-unaudited", "--workers", str(DRAW_WORKERS))
        step("test_build", v)  # the measure of the build against the previous winner (docs/adr/0079)
        finished()
        return
    if not done(f"data/aug_{v}/pass.json") and done(f"data/synth_{v}/instances_synth.json"):
        # the set drawn whole before the pass stopped: augmented from its files, plan j as scene j
        step("augment_set", f"data/aug_{v}", "--data", f"data/synth_{v}", "--augment", AUGMENT,
             "--epochs", str(EPOCHS), "--steps", str(STEPS), "--seed", "0", "--once", "--plans", str(PLANS))
    if not done(f"data/aug_{v}/pass.json"):
        # drawn half way (the author, 2026-12-17, v101.23 stopped at 86%): it goes on where it stopped, the plans whose
        # scenes are all on disk kept -- each plan is drawn from its own seed, so a plan drawn again is the same plan;
        # with AUDIT the kept set needs every plan: again from its beginning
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
    # audit of the validation set off with it (the author, 2026-12-16: the audit only when on)
    step("test_build", v)  # the measure of the build against the previous winner (docs/adr/0079)
    finished()

if __name__ == "__main__":
    main()
