# 0005. How checkpoints are judged

- Status: accepted, in use: the viewer pool by eye and the counts taken on it; the synthetic validation only inside
  a run. Not closed: there is no labelled real test set; a change that the pool does not show is not measured on
  real drawings at all.
- Date: 2026-12-05

## Context

The synthetic validation set is drawn by the same generator as the training set: it measures how well the net has
learnt the generator's habits, good and bad alike, not how it reads a real drawing. Real plans are few, which is why
the synthetic data exists, so every real measure is small and sees only the cases it holds.

## Decision

Two measures, each for what it can tell:

1. **The viewer pool, by eye**: real sheets of all kinds (photos, scans, colour, big and small) in the viewer. The
   author looks at the predictions; what contradicts the drawing becomes a rule of the generator
   ([0006](0006-synthetic-set.md)). Where a question allows, it is counted on the pool too: objects lost between
   two sizes of one file ([0003](0003-inference-at-model-size.md)), doors that a predicted wall runs through
   (63 sheets, R24 of 0006).
2. **The synthetic validation loss** on the same 60 plans every epoch: compares the epochs of one run, nothing else.
   The synthetic errors themselves are hunted on synthetic data by [0007](0007-synthetic-debug-loop.md), and a
   built set is audited against the rules before training (0006).

A checkpoint is chosen on real images, never as "the last one" and never by the synthetic validation.

## Rejected

- **Choosing by the synthetic validation.** On a synthetic-only run the synthetic validation loss keeps falling to
  the end, while what the net does on real drawings stops changing long before: what is learnt after that is about
  the synthetic drawings.
- **A score on a small labelled real set as the judge.** It sees only the cases it holds (no site logos, no
  chamfered plans, no dimension chains taken for walls among them), and it also measures closeness to its own
  labelling conventions: when the generator's labelling rules move away from them, part of a fall is that, not the
  net. Dropped from the published record with the labelled real data it stood on.

## Consequences

- A change is reported with what it was judged on: the pool by eye, a count on the pool, or the synthetic
  validation. "Seen by eye" is not written as a measurement.
- A case is checked on the named pool sheets where it shows, and a failure found there goes to the generator, not to
  a patch around the net.
