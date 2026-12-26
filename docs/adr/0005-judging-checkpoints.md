# 0005. How checkpoints are judged

- Status: accepted, implemented (the viewer pool in `web/` and `tools/serve.py`; the validation in `tools/training/torch/train.py` `--val`, real alone since 2026-12-25 (below); the diagnostics `tools/inference/eval_coco.py`, `tools/training/generator/windows/ruler_windows.py`, `tools/training/torch/synth_errors.py`).
- Date: 2026-12-05

## Context

The synthetic validation set is drawn by the same generator as the training set: it measures how well the net has
learnt the generator's habits, good and bad alike, not how it reads a real drawing. Real plans are few, which is why
the synthetic data exists, so every real measure is small and sees only the cases it holds.

## Decision

Two measures, each for what it can tell:

1. **The viewer pool, by eye**: real sheets of all kinds (photos, scans, colour, big and small) in the viewer. The
   author looks at the predictions; what contradicts the drawing becomes a rule of the generator
   ([the specs of the simulator](../specs/simulator/spec_simulator_principles.md)). Where a question allows, it is
   counted on the pool too (objects lost between two sizes of one file, doors a predicted wall runs through).
2. **The synthetic validation loss** on the same `--val-n` 60 plans every epoch: it compares the epochs of one run,
   nothing else. The synthetic errors themselves are hunted on synthetic data by
   [0007](0007-synthetic-debug-loop.md), and a built set is audited against the rules before training
   (`tools/training/generator/common/audit_synth.py`).

A checkpoint is chosen on real images, never as "the last one" and never by the synthetic validation. A score on a
small labelled real set (`eval_coco.py`, the window ruler `ruler_windows.py`) is a diagnostic of a question, not the
judge. A change is reported with what it was judged on: the pool by eye, a count on the pool, a diagnostic, or the
synthetic validation; "seen by eye" is not written as a measurement. A failure found on the pool goes to the
generator, not to a patch around the net.

## Alternatives rejected

- **Choosing by the synthetic validation**: on a synthetic-only run the synthetic validation loss keeps falling to
  the end, while what the net does on real drawings stops changing long before; what is learnt after that is about
  the synthetic drawings.
- **A score on a small labelled real set as the judge**: it sees only the cases it holds (no site logos, no
  chamfered plans, no dimension chains taken for walls among them), and it also measures closeness to its own
  labelling conventions: when the generator's labelling rules move away from them, part of a fall is that, not the
  net.

## A real plan in the validation, 2026-12-18

The author: the showcase plan (2_png, `tools/training/torch/val_real.txt`) goes into every build's validation set (`mix_sets --real
--only`), validated every epoch besides the 60 synthetic plans and never trained on. Its loss is printed apart
(`real`, `val_real` in epochs.jsonl); `val_loss` stays the synthetic plans' alone, comparable with the runs before.

## 2026-12-25: the validation real alone

The author: "validating on our own glitches is a bad idea" -- a network that learns our drawing well scores well on our
drawing, whatever it does on a real one. The build's validation set is the real drawings labelled by hand alone: every
one on disk of the real train and val sets (181), their loss every 10 epochs (`real` on the epoch's line, `val_real` in
epochs.jsonl); and at the end of the build their poly AP (tools/inference/real_val.py, runs/real_val.json). ~~300 synthetic plans
of seed 2 (`val_loss`) and the showcase plan (`tools/training/torch/val_real.txt`)~~, the same day: `val_loss` is empty from v201 on,
`real` before v201 is one plan's and not comparable with it. Nothing was chosen by the synthetic number: a build ships
its last epoch.
