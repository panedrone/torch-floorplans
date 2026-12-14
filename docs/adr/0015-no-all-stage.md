# 0015. The schedule without the 'all' stage: res2-res3 stay COCO's

- Status: accepted by the author (2026-12-06), implemented (`tools/train.py` `DEFAULT_SCHEDULE`). Replaces the
  schedule of [0002](0002-training-schedule.md) (its three stages and "a run cut before `all` says nothing about the
  end"); the rest of 0002 stands. Its first stage is 40 epochs, not 20, since
  [0019](0019-heads-to-epoch-40.md) (2026-12-06). Not closed: the first run on it (`v54`, the data and pass of `v53`) is not looked
  at; there is no ruler on real plans to tell the epochs apart (the hand-labelled set of 2024 is out by R29 of
  [0006](0006-synthetic-set.md), a new one is not labelled yet); the ImageNet start is not tried.
- Date: 2026-12-06

## Context

The training is synthetic only, and so is its validation. On `v51` the synthetic validation loss fell the whole run
without a step back (e010 0.94, e040 0.60, e080 0.51, e120 0.45, e160 0.42, e200 0.43), while on real plans the
author saw the opposite: the early epochs good, the late ones nonsense (worse on long walls, openings lost). The net
learns the generator better and better and carries less of it over to a real sheet. From epoch 81 the `all` stage
unfreezes the whole backbone, res2 and res3 included: the layers that see lines, edges and textures in general,
brought from COCO, are retrained on the lines of one generator. 0002 had already seen it once: after ~100 epochs of
`all` the model got worse on real drawings.

The author, 2026-12-06: "in Matterport (or in U-Net) there is simply no last stage." In Matterport's samples on small
sets (balloon, nucleus) only the heads, or the heads and `4+`, are trained; heads -> 4+ -> all is the sample for
COCO itself, with hundreds of thousands of images.

## Decision

- **Schedule** (default): `heads` 1-20, `4+` 21-200, LR 1e-3 (scaled by the batch), x0.1 from epoch 170; res2 and
  res3 (`backbone.body.layer1`, `layer2`) and the stem are never trained. `--epochs N` stretches it as before.
- **The checkpoint is chosen on real plans**, not the last one, once a ruler on real plans exists (`tools/eval_coco.py`
  on a new labelled set, [0005](0005-judging-checkpoints.md)).

## Rejected

- **A start from ImageNet** (the backbone only, FPN / RPN / heads random) instead of COCO: ImageNet and COCO are both
  photos, equally far from drawings; what hurts is retraining the low layers on synthetic plans, not where they came
  from, and the FPN and RPN of COCO already find objects. To be tried as a run of its own once the ruler on real
  plans can rank it.
- **Keeping `all` with a lower LR**: still the low layers drift towards the generator, only slower.

## Consequences

- The run trains fewer parameters after epoch 20; its speed and memory are at most those of `4+` in the old runs.
- Old runs (`v41d2` ... `v53`) keep the three stages; their checkpoints after epoch 80 are of the old kind.
