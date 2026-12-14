# 0020. A short schedule with all three stages

- Status: accepted by the author (2026-12-03), implemented (`train.py --epochs N` stretches the default schedule).
  Not closed: v37c1 / v39c1 ran on it; on the ruler nothing is gained after e030-e040, and the c1 recipe (this schedule +
  0021 + `p_clean` from the start) is 0.034 poly AP below v37w1 at e120 -- the schedule's own share is not told apart
  (0026); whether 120 epochs rank two changes the same way as 200 is not known
- Date: 2026-12-03

## Context

The author: every change of the data or the augmentation is judged on a full run of 200 epochs (28-40 s an epoch
on v37 at batch 2: 1.5-2 hours, plus building the data), so the ADRs pile up with "not measured yet" (0016-0019).
A shorter mode is wanted that still goes through all three stages -- the late `all` stage is where the backbone
changes, and a run cut before it says nothing about the end.

Up to now `--epochs 120` kept the stage ends of 200 (20 / 80 / 200) and the LR drop at 170: the run stopped 40
epochs into `all`, without the drop.

## Decision

`--epochs N` without `--schedule` / `--lr-drop-epoch` stretches both: every stage keeps its share of the run.

| | heads | 4+ | all | LR x0.1 from |
|---|---|---|---|---|
| 200 (default, unchanged) | 1-20 | 21-80 | 81-200 | 170 |
| 120 | 1-12 | 13-48 | 49-120 | 102 |
| 60 | 1-6 | 7-24 | 25-60 | 51 |

The LRs stay; a stage just gets fewer epochs. `--schedule` and `--lr-drop-epoch` given by hand win as before. With
200 the schedule string is the old one, character for character (checked).

## Not known

- Whether the order of two runs on 120 epochs is the order on 200 (the late changes of 0019 -- grey walls lost
  between e040 and e060 -- would fall at about e024-e036 there). One pair of runs at both lengths tells.

See also [0002](0002-training-schedule.md), [0019](0019-clean-images-in-augmentation.md).
