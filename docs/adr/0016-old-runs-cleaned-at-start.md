# 0016. Old checkpoints and augmentation passes are cleaned when a run starts

- Status: accepted by the author (2026-12-06), implemented (`tools/train.py`: `run.json`; it runs `tools/clean_runs.py`,
  `tools/clean_passes.py` at its start and `tools/ship.py` at the end of a finished run, modules of their own since
  2026-12-12). Changed the same day: the checkpoints of every other run go, those on the same synthetic
  set too (below); first applied by the next start or `--resume` of a run (`v64` was started before the change, the
  checkpoints of `v63` are still there).
  The checkpoints were first cleaned by the start of `v56` (`v55`, 1.9 GB). Not closed: the passes are cleaned
  first by the next run started (`v56` was started before it); on Linux no checkpoint is deleted (there is no
  Recycle Bin to take a file back from).
- Date: 2026-12-06; amended 2026-12-08 (the shipped copy from the last `eNNN.pt`; `train.py` writes no `last.pt`)

## Context

Every run writes a checkpoint every 10 epochs (about 350 MB each, 7 GB a run) and the old ones were cleaned by hand,
on request, run after run. A run on a newer synthetic set makes the runs on the older ones history: they are not
compared with it any more (the data differs) and only take the disk.

## Decision

- Every run says its synthetic set in `run.json` in its folder: `"data"`, the training set, or with `--pre` the set
  the pass was made from (`data/train_v51` for `v51`, `v53` and `v54` alike). Written when the run starts, kept on
  `--resume`.
- When a run starts, `train.py` sends every `.pt` of the other runs in the same folder (`runs/`) to the Recycle Bin
  (Windows, undoable), and prints one line with the runs and the gigabytes. A `--resume` is a start too.
  (Changed 2026-12-06. Until then the runs on the same synthetic set as the starting one kept their checkpoints.
  The author, when `v64` was started on the data of `v63` with another schedule
  ([0019](0019-heads-to-epoch-40.md)) and the checkpoints of `v63` stayed: "The old checkpoints are not cleaned when
  the training is restarted. It is not you who must clean, it is the Python script." So the set no longer matters:
  the run that starts is the one that is looked at, and the working folder holds its checkpoints and the `"keep"`
  ones only.)
- **Passes** (extended 2026-12-06, the author: "and this must be done by Python, not by the chat"): `run.json` also
  names the pass a run trains on (`"pre"`). When a run with `--pre` starts, every folder with a `pass.json` next to
  its pass that is neither its own nor the pass of a `"keep"` run is deleted for good, one line printed. A pass is
  13-15 GB, it is made again from its training set in 6-9 minutes (`pass.json` says how), and the Recycle Bin is on
  the same disk, so a pass sent there frees nothing. A folder without `pass.json` (a pass still being made) and the
  synthetic sets (about 1 GB each, with the generator they were built with) are not touched.
- Of a run with `"keep": true` (the source of the shipped weights `weights/r50v2_1024.pt`: `v41d2` until
  2026-12-06, `v65` since -- e200, made by `tools/slim_ckpt.py`) only its newest `eNNN.pt` is kept, the one the
  shipped weights were made from; its other checkpoints and a `last.pt` left from before 2026-12-08 go to the bin as any other run's (amended
  2026-12-06, the author on the 21 checkpoints of `v65` left after `v66` started: "the cleaning of old checkpoints
  at the start of a training is either missing or does not work"; it was never touched whole before). Never
  touched: a run
  without `run.json` (its set is unknown: it is named in a line, left as it is), the files that are not checkpoints
  (`epochs.jsonl`, `run.json`).
- **The shipped weights come from the trainer** (added 2026-12-06, the author: "what is needed for sure: a user
  pulls and has the latest version from the training"; "we make the copy at the end of the training, in the
  trainer"): when a run has trained its last epoch, `train.py` writes the inference copy of that checkpoint
  (`tools/slim_ckpt.py`: the EMA weights in fp16, no optimizer, about 92 MB, under GitHub's 100 MB per file; made
  from the last `eNNN.pt` -- ~~from `last.pt`~~, which held the raw weights under `"model"`, so until 2026-12-08 the
  shipped copy was the raw weights, not the EMA the viewer showed: `v81` e200 in `weights/` is 61 from the raw and
  908 from the EMA, summed absolute difference) to
  `weights/r50v2_1024.pt`, marks its own run `"keep": true` and takes `"keep"` off every other run of the working
  folder, so that the next start cleans the run shipped before. A run stopped before its last epoch (by hand, by an
  outage, by `--max-steps`) ships nothing; `--no-ship` keeps a run that does finish (an ablation, a test) from
  shipping. A commit and a push of the file stay the author's call.
  Rejected: the copy when the server starts -- the server is restarted often, mid-training too, and would put an
  unfinished checkpoint into the tracked file, to go out with the next push.
  The viewer's server starts on these weights (the author, 2026-12-06: "without a flag and without any tricks it
  must reach the weights from GitHub, or the ones we are about to push"); `tools/serve.py --newest` starts it on
  the newest checkpoint of the working folder instead, for looking at a run. Rejected: the newest checkpoint as the
  default with a flag for the shipped weights -- the author would see a run, not what a clone shows.

- **The working folder of checkpoints** (added 2026-12-06, the author: "either write down as a rule to set the
  paths, or keep the path stable and bring in a working folder of checkpoints"): the viewer's server
  (`tools/serve.py`) no longer reads a list of runs (`FP_RUN` of `paths.json`, edited by hand for every new run, and
  forgotten: the checkpoints of `v60` were not offered); it looks into every run folder of one stable folder,
  `FP_CHECKPOINTS` (default `runs/`). The cleaning above keeps there the runs of the current set and the `"keep"`
  ones, so what the server offers is what is worth looking at -- to the web viewer and to the Windows viewer alike,
  one server, one folder (the author: "for the Windows viewer too we always give one and the same folder, the working
  one, and the Python trainer keeps it clean"). `train.py` starts a run only in that folder, one level down (it
  refuses any other run folder), and its cleaning works on that folder (`paths.checkpoints_dir()`). `FP_RUN` stays
  only as the default run folder of `train.py`.

## Rejected

- **Keeping the runs on the same synthetic set** (the rule until the change of 2026-12-06, meant for comparing two
  schedules on one data): withdrawn on the author's word. What is compared is written down while the older run is
  looked at (the counts of `v63` are in [0017](0017-office-pseudo-pillars.md)); its checkpoints come back from the
  Recycle Bin if they are needed after all.
- **Cleaning during the training** (only the newest checkpoints of the run kept): on a synthetic-only training the
  early epochs are often the best on real plans ([0015](0015-no-all-stage.md)); a script would delete exactly those,
  before anyone looked at them.
- **Deleting for good**: a run cleaned by mistake (a wrong `run.json`) comes back from the bin.
- **A rule to set the paths for every run** (`FP_RUN` written by `tools/build_run.py` at the start of a run): one
  more step to keep in step, and a run started without the script would again not be seen; the stable folder needs
  no step at all.
