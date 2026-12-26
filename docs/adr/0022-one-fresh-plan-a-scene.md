# 0022. One fresh plan a scene: as many synthetic plans as the run takes scenes, each augmented once

- Status: accepted, implemented (`tools/training/build_run.py` `PLANS`, `tools/training/augmentation/augment_set.py --draw`: drawn and augmented in one pass; no orientations in the recipe, [0008](0008-augmentation-recipe.md) S2). Amended 2026-12-15: 21 200 plans, three scenes a plan (the author: "run the build at 21K"); ~~not closed: 21 200 against 63 600 on the real test set not compared (`v101.4` is the first build of it).~~ ~~Closed 2026-12-21 by the author's word: going up to 60K plans does not raise the accuracy (see the last amendment).~~ Reopened 2026-12-23 (the author): v177 at 60K plans on the new making of the scene (0061); not closed: v177 against v175 / v176 on the real test set not compared.
- Date: 2026-12-10

## Context

A run takes 318 scenes an epoch for 200 epochs, 63 600 scenes. Drawn from a smaller set, every plan comes back many
times, each time only turned and spoiled anew by the augmentation: the variety of what is drawn (the layouts, the
walls, the gaps and what stands in them) is that of the set, not of the run. The generator can draw a fresh plan for
every scene; the cost is the time of drawing, before the training.

## Decision

- The training set has as many plans as the run takes scenes (`EPOCHS` x `STEPS`, 63 600), seed 1; scene `j` of the
  pass is plan `j`, augmented once. The validation set is 300 plans, seed 2.
- Drawn and augmented in one pass: `tools/training/augmentation/augment_set.py --draw 1` draws plan `j` in a worker (`synth_plans._one_plan`)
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

## Amendments

- 2026-12-15. The set cut to 21 200 plans (`PLANS`), the run still 63 600 scenes (the author: "run the build at
  21K", the size of the main line's sets since its decision of 2026-12-11): `tools/training/augmentation/augment_set.py --draw 1 --plans N`,
  a worker draws plan `j` once and makes at once every scene `s` of the run with `s mod N = j` (three a plan, about 67
  epochs apart, never two in one epoch), each with its own dice. A pass stopped half way
  and made again from the set's files reads plan `s mod N` for scene `s`. The drawing takes a third of the time.
- 2026-12-15, later. `v101.5` takes twice the scenes and twice the plans of `v101.4` (the author: "in version
  101.5 we give twice as many scenes"): 42 400 plans, 127 200 scenes (`STEPS` 636 an epoch, 200 epochs), still three
  scenes a plan.

## Alternatives rejected

- **A smaller set, each plan seen many times**: the variety of its layouts only, the rest is the augmentation's.
- **Drawing the plans in the loaders during the training**: the generator takes the cores the loaders need, and a
  training that waits on its data is worse than an hour before it.
- **The set drawn first, then a pass that reads it**: each worker of the pass parses the set's labels (1.5 GB of JSON
  at 63 600 plans) and the machine runs out of memory; drawn and augmented in one worker, nothing is read back.

**Amendment, 2026-12-15, the author's.** A failed audit of the training set no longer stops the build: the plans that
broke it are taken out of the set and each of their scenes is replaced by the next good scene of the same epoch, so
every epoch keeps its number of scenes; then the set is audited again, and a second failure stops the build
(`tools/training/torch/drop_failed.py`, run by `tools/training/build_run.py`; `v101.4` was done so by hand). The check set still stops the
build when it fails.
- 2026-12-16. `v101.16` takes 10 000 plans (`PLANS`), the run still 127 200 scenes (200 epochs of 636): about 13
  scenes a plan, each with its own dice (21 200 in `v101.15`). The author: more training scenes are no road to
  quality -- a set fed more of a signal spoiled by the drawing, the labels or the augmentation is not forgiven, the
  late epochs degrade.
- 2026-12-16, later. Half the scenes too (the author: 10 000 plans with 636 scenes an epoch was not what he meant):
  `STEPS` 318, 200 epochs -- 63 600 scenes, about six a plan, as in `v101.15`. `v101.16` itself was trained 10
  epochs of 636 and resumed from `e010` at 318: its pass was made for 636 an epoch, and the trainer takes the first
  318 of each epoch's scenes (`RunSlices`).
- 2026-12-16, `v101.18`. 5 000 plans (the author: "5K will be enough for us instead of 10K"), `STEPS` 159 with them
  (the scenes follow the plans, as for `v101.16`): 31 800 scenes, about six a plan.
- 2026-12-16, after `v101.18`. A plan's scenes are made from its image in memory, as the generator just drew it,
  never read back from its file (the author: "I consider it needless that the augmentation takes it from a file";
  the same pixels, `tests/test_pass_plan_in_memory.py`; measured: a read 3 ms of a scene's 51 ms, a plan drawn in
  370 ms). The clean training plans kept for the audit and the audits themselves are switched by `AUDIT` in
  `tools/training/build_run.py`, off by default (the author: "saving for the audit and the audit itself switchable, off by
  default"): off, the pass writes no plan and no `instances_synth.json` (`augment_set.py --keep` writes them), the
  validation set is drawn and mixed as before but not audited, nothing is dropped; a pass stopped half way is then
  drawn again from its beginning.

**Amended 2026-12-17 (the author), v101.20:** 10 000 plans again, 318 scenes an epoch, 200 epochs (5K and 159 in
v101.18-v101.19).

**Amended 2026-12-17 (the author), v101.21:** 20 000 plans, 636 scenes an epoch, 200 epochs (10K and 318 in
v101.20).

**Amended 2026-12-21 (the author), v159:** 60 000 plans, 318 scenes an epoch, 200 epochs: every scene of the run its
own plan, augmented once, no plan seen twice (20K in v154-v158). The author: going up to 60K scenes gives no rise in
accuracy -- the number of fresh plans is not where the quality is; more plans only lengthen the drawing before the
training (about three times that of 20K).

**Amended 2026-12-21, later (the author), v160:** back to 20 000 plans, 318 scenes an epoch, 200 epochs (60K in v159).

**Amended 2026-12-23 (the author), v177:** 60 000 plans, 318 scenes an epoch, 200 epochs (20K and 10K in v160-v176).
The conclusion of v159 does not carry over: then the augmentation was a plain one, and now the scene is made as the
picture inference receives -- turned whole, warped by a rhombus and a perspective, spoiled at its own size and only
then shrunk ([0061](0061-the-input-picture-as-inference-sees-it.md)) -- so a plan gives far more kinds of scene. And a
fault in the generator is not outvoted by more scenes: drawn 60K times it is taught six times as often. The number of
scenes is worth raising only on a generator taken to be right; v159's "no rise" said nothing about the plans' faults,
it measured a set whose faults were the same at 20K and at 60K.

**Amended 2026-12-23, later (the author), v178:** 30 000 plans, 318 scenes an epoch, 200 epochs. The author: 60K
"gives nothing after all" -- v177 at 60K, on the richer augmentation, gave no gain the author saw over the builds of
10K-20K either.

**Amended 2026-12-25 (the author), v206:** 120 000 plans, 1000 scenes an epoch, 200 epochs (20K and 318 in v203-v205).
The number of plans alone does not lengthen the training: 200 epochs of 318 scenes are 63 600 scenes, so above that
the plans past it are never seen. The scenes an epoch raised with the plans: 200 000 scenes, each plan seen once or
twice, about 4 hours of training against 1:20. ~~1908 scenes an epoch, six times v205's, each plan about three scenes
as at 20K, about 8 hours~~ (the author, the same day: "1900 is too many", stopped at e001).

Since 2026-12-26 the training is not cut to save time: [0073](0073-the-training-is-not-cut-to-save-time.md).
