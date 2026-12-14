# 0002. Training: COCO start, synthetic only, the schedule

- Status: the schedule (three stages, `all` from epoch 81) replaced by [0015](0015-no-all-stage.md) on 2026-12-06;
  the rest stands. Accepted, implemented (`tools/train.py` defaults, `--epochs N` stretches the schedule). Not closed:
  whether two runs of 120 epochs rank two changes the same way as 200 epochs do is not measured.
- Date: 2026-12-03

## Context

The weights have to be publishable and the training reproducible from public parts only. And every change of the
data or the augmentation has to be judged on a run that goes through all three stages: the late `all` stage is
where the backbone changes, and a run cut before it says nothing about the end.

## Decision

- **Start** from the torchvision COCO weights of `maskrcnn_resnet50_fpn_v2` (BSD-3); nothing else in the weight
  history.
- **Data**: synthetic plans only (`tools/synth_plans.py`); the size of the set and its validation set are part of the
  recipe of [0006](0006-synthetic-set.md). Validation loss on the same 60 plans every epoch (`--val-n`), so the
  numbers are comparable.
- **Input side 1024**, fixed (min_size = max_size). Big detailed drawings lose dashes and hatching when shrunk to
  640. How a request reaches that size: [0003](0003-inference-at-model-size.md).
- **Schedule** (default): `heads` 1-20, `4+` 21-80, `all` 81-200, LR 1e-3 / 1e-3 / 1e-4 (scaled by the batch),
  x0.1 from epoch 170; AMP, EMA 0.999 of the weights.
- **A shorter run keeps all three stages** (the author, 2026-12-03): `--epochs N` without `--schedule` /
  `--lr-drop-epoch` stretches both, every stage keeps its share; the LRs stay. With 200 the schedule string is the
  old one, character for character. `--schedule` and `--lr-drop-epoch` given by hand win.

| `--epochs` | heads | 4+ | all | LR x0.1 from |
|---|---|---|---|---|
| 200 (default) | 1-20 | 21-80 | 81-200 | 170 |
| 120 | 1-12 | 13-48 | 49-120 | 102 |
| 60 | 1-6 | 7-24 | 25-60 | 51 |

- **Fine-tuning** from trained weights is short: 40-60 epochs, a low LR from the start, a drop in the last third;
  the checkpoint is chosen on real images, not "the last one" ([0005](0005-judging-checkpoints.md)). The full
  schedule is only for a start from COCO.

## Rejected

- **A long schedule** (460 epochs in three stages, 40 / 180 / 460). Fine-tuned on synthetic plans for
  280 epochs, the model plateaued after ~100 epochs of `all`, and on real drawings it got worse after that: the
  classes of doors started to flip. Long training does not fix data problems; the data has to.
- **`--epochs 120` with the stage ends of 200** (as before 2026-12-03): the run stopped 40 epochs into `all`,
  without the LR drop.

## Consequences

- A full run of 200 epochs took 1.5-2 hours (v37, batch 2) plus building the data. A change can be tried on 120
  epochs, but its ranking against another change is only
  as good as the unmeasured equivalence of the two lengths.
- On real plans a synthetic-only run stops gaining long before its synthetic validation does
  ([0005](0005-judging-checkpoints.md)); the epoch count is not where quality comes from.
