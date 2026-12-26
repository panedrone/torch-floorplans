# 0016. Old checkpoints and augmentation passes are cleaned when a run starts

- Status: accepted, implemented (`clean_old_runs()`, `clean_old_passes()`, `ship()` and `run.json` in `tools/training/torch/train.py`; `tools/training/torch/slim_ckpt.py`; `paths.checkpoints_dir()`; `/dev/` of `tools/serve.py`, ~~`--newest`~~ until 2026-12-16).
- Date: 2026-12-06

## Context

Every run writes a checkpoint every 10 epochs (about 350 MB each, 7 GB a run) and a pass of the augmentation takes
13-15 GB. The run that starts is the one that is looked at; the older runs and passes only take the disk. Cleaning
them is the script's job, not a manual step after every run. A user who pulls the repository has to get the weights
of the latest finished training, and the viewers have to see the current run without a path edited by hand.

## Decision

- **The working folder of checkpoints.** Every run lives one level down in one stable folder, `FP_CHECKPOINTS`
  (default `runs/`, `paths.checkpoints_dir()`); `train.py` refuses any other run folder. The viewer's server
  (`backend/`, `tools/serve.py` until 2026-12-26) looks into every run folder there, for the web viewer and the Windows viewer alike. `FP_RUN`
  is only the default run folder of `train.py`.
- **Every run says its synthetic set** in `run.json` in its folder: `"data"`, the training set (or with `--pre` the
  set the pass was made from), and `"pre"`, the pass. Written when the run starts, kept on `--resume`.
- **Checkpoints.** When a run starts (a `--resume` too), `train.py` sends every `.pt` of the other runs of the working
  folder to the Recycle Bin (Windows, undoable) and prints one line with the runs and the gigabytes. Of a run with
  `"keep": true` (the source of the shipped weights) only its newest `eNNN.pt` is kept. Never touched: a run without
  `run.json` (named in a line, left as it is) and the files that are not checkpoints (`epochs.jsonl`, `run.json`).
  Elsewhere than Windows nothing is deleted (no Recycle Bin to take a file back from).
- **Passes.** When a run with `--pre` starts, every folder with a `pass.json` next to its pass that is neither its own
  nor the pass of a `"keep"` run is deleted for good, one line printed: a pass is made again from its training set in
  minutes (`pass.json` says how), and the Recycle Bin on the same disk would free nothing. A folder without
  `pass.json` (a pass still being made) and the synthetic sets are not touched.
- **The shipped weights come from the trainer.** When a run has trained its last epoch, `train.py` writes the
  inference copy of its last `eNNN.pt` (`tools/training/torch/slim_ckpt.py`: the EMA weights in fp16, no optimizer, about 92 MB,
  under GitHub's 100 MB per file) to `weights/r50v2_1024.pt`, marks its own run `"keep": true` and takes `"keep"` off
  every other run, so that the next start cleans the run shipped before. A run stopped before its last epoch (by hand,
  by an outage, by `--max-steps`) ships nothing; `--no-ship` keeps a finished run (an ablation, a test) from shipping.
  There is no `last.pt`: `--resume` goes on from the newest `eNNN.pt`. A commit and a push of the file stay the
  author's call; the push is `tools/training/torch/push.py`, one version of the weights in the history ([0052](0052-one-version-of-the-weights.md)).
- The viewer's server starts on the shipped weights, what a clone shows; ~~`tools/serve.py --newest` (backend/ since 2026-12-26) starts it on the
  newest checkpoint of the working folder instead, for looking at a run.~~ (2026-12-16, the author: the key removed;
  `/dev/` of the viewer starts on the newest checkpoint of the working folder and its re-infer button moves it to the
  newest again; the root holds the shipped weights.)

## Alternatives rejected

- **Keeping the runs on the same synthetic set**: the run that starts is the one looked at; what is compared is
  written down while the older run is looked at, and its checkpoints come back from the Recycle Bin if needed.
- **Cleaning during the training** (only the newest checkpoints of the run kept): on a synthetic-only training the
  early epochs are often the best on real plans ([0015](0015-no-all-stage.md)); a script would delete exactly those
  before anyone looked at them.
- **Deleting checkpoints for good**: a run cleaned by mistake (a wrong `run.json`) comes back from the bin.
- **A path set for every run** (`FP_RUN` written by `tools/training/build_run.py`): one more step to keep in step, and a run
  started without the script would not be seen; the stable folder needs no step.
- **The shipped copy made when the server starts**: the server is restarted often, mid-training too, and would put
  an unfinished checkpoint into the tracked file.
- **The newest checkpoint as the server's default**: the author would see a run, not what a clone shows.
