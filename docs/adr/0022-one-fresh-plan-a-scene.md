# 0022. One fresh plan a scene: as many synthetic plans as the run takes scenes, each augmented once

- Status: accepted, implemented (`tools/build_run.py` `PLANS`, `tools/augment_set.py --draw`: drawn and augmented in one pass; no orientations in the recipe, [0008](0008-augmentation-recipe.md) S2).
- Date: 2026-12-10

## Context

A run takes 318 scenes an epoch for 200 epochs, 63 600 scenes. Drawn from a smaller set, every plan comes back many
times, each time only turned and spoiled anew by the augmentation: the variety of what is drawn (the layouts, the
walls, the gaps and what stands in them) is that of the set, not of the run. The generator can draw a fresh plan for
every scene; the cost is the time of drawing, before the training.

## Decision

- The training set has as many plans as the run takes scenes (`EPOCHS` x `STEPS`, 63 600), seed 1; scene `j` of the
  pass is plan `j`, augmented once. The validation set is 300 plans, seed 2.
- Drawn and augmented in one pass: `tools/augment_set.py --draw 1` draws plan `j` in a worker (`synth_plans._one_plan`)
  and augments it there as scene `j`, on the processor (`--cpu`); no worker reads the set's labels. The clean plans and
  their labels are written to `data/synth_VER` for the audit, which follows the pass; the generator is copied next to
  the set (`data/synth_VER/generator_VER/`), the augmentation next to the pass (`data/aug_VER/augment.py`).
- A pass stopped half way is made again: from the set's files when the set is whole (`--once`: a process of its own
  splits the set's labels into one file a plan and ends before the workers start, each worker reads its plan's file),
  else drawn again from its beginning.
- The augmentation draws no orientation (no turn by 90, 180, 270, no mirror): every plan is fresh, and the generator
  already draws its gaps, doors and pieces in every orientation; a mirror would write mirrored text, which no drawing
  has, and a turn by 90 lays the whole sheet with its titles on its side. The orientations the network sees are the
  generator's own: anything the generator always draws one way round is seen one way round.

Drawing costs about 0.07 s a plan on 18 cores, so 63 600 plans take over an hour, before the training and never next
to it.

## Alternatives rejected

- **A smaller set, each plan seen many times**: the variety of its layouts only, the rest is the augmentation's.
- **Drawing the plans in the loaders during the training**: the generator takes the cores the loaders need, and a
  training that waits on its data is worse than an hour before it.
- **The set drawn first, then a pass that reads it**: each worker of the pass parses the set's labels (1.5 GB of JSON
  at 63 600 plans) and the machine runs out of memory; drawn and augmented in one worker, nothing is read back.
