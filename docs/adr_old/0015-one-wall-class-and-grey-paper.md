# 0015. One wall class again; grey paper in the augmentation

- Status: accepted by the author (2026-12-03); replaces [0014](0014-wall-and-h-wall.md) for the training.
  Implemented (`train.py` without `--wall-styles`, `augment.py grey_paper`, `augment.json p_paper 0.25`).
  v35w1 (data v35) stopped by the author at epoch 140 for v36w1 (data v36, [0016](0016-dense-plans.md)); at e060
  the thick walls of the grey scan `2_3.png` are filled again, but for one L-shaped piece; thin walls on the test
  plan 24 (v35w2 27, v29s3 30). Not closed: v36w1 training; which of the two changes filled the walls is not known
- Date: 2026-12-03

## Context

v35w2 (data v35, the two wall classes of 0014) on scans of printed plans (`2_3.png`, `2.jpeg` of the viewer pool):
thick walls not filled, only their faces marked as thin walls, pieces of a wall missing, and along one wall some
pieces drawn as hatched and some as plain. On `2_3.png` it got worse during the training: wall pixels found at
e060 / e130 -- 12 761 / 9 798 (v29s3 e060: 20 166).

Two measurements of that day, and what the author makes of them:
- On its own labels (40 plans of `val_v35`) v35w2 covers the walls of every fill alike, 0.91-0.99 of a label's
  area, the same at e060 and e130. Boxes of the two wall classes on one place, each under the 0.5 threshold: 3 on
  `2_3.png` (none passing with the scores added), 6 on `2.jpeg` (+2 886 px to 88 045). With the three subclasses
  (v34s3) there were more: 17 pairs, +22 897 px under the threshold on `2.jpeg`.
- The same scan with only its paper made white (grey level 127 -> 255, the walls untouched): 23 333 px at e130,
  25 780 at e060.
- The author does not trust these numbers for this case: on the drawing the same wall is hatched in one place and
  not in another, and the holes are where the network could not choose. One class is to be restored.

## Decision

- **One class `wall` in the training**, as before 0007: `train.py` without `--wall-styles`, 6 training classes.
  The labels keep their `style` (synthetic) and the `h-wall` category (the 2024 labels, restored by 0014): nothing
  is thrown away, `data.class_name` folds them into `wall`. `--wall-styles` and `WALL3_CLASSES` stay for the old
  checkpoints.
- **Grey paper** (`augment.py grey_paper`, in `p_paper` 0.25 of the images): the white of the paper becomes an even
  grey of 90-200, black ink 0-0.5 of that tone, everything between in proportion, a slow gradient of up to 8%
  across the sheet. No noise and no shadows: that is the camera in bad light (`p_light`), which also darkens the
  paper, but only in its half without auto-exposure and together with noise, light spots and tint -- a flat grey
  scan was a rare draw. The lines keep at least 30 grey levels of contrast.

## Rejected

- Keeping the two classes because the count of split boxes is small (the measurement above): the author's reading
  of the drawing stands against it, and the count sees only boxes that exist -- a wall no proposal survived for is
  not in it.
- Whitening the paper at inference: post- and pre-processing around the network is ruled out by
  [0006](0006-no-inference-workarounds.md); the network has to read the scan as it is.
- Only raising `p_light`: it brings noise and shadows along, and half of its draws brighten the paper back.

## Not covered

- v35w1 changes two things at once against v35w2 (one class, grey paper): which of them helps will not be told
  apart by this run.
- The thin partitions lost since v30 (0008): v35w2 e060 found 26 on the test plan against 19 of v34s3 and 30 of
  v29s3; v35w2 was stopped at epoch 156, its later checkpoints were not counted.

See also [0007](0007-wall-subclasses.md), [0014](0014-wall-and-h-wall.md), [0008](0008-synthetic-debug-loop.md).
