# 0010. The folding door is `door2`

- Status: accepted by the author (2026-12-03); replaces row 7 of [0001](0001-classes.md). Implemented in the code and
  in the labels. Not closed: no model trained with six classes is measured yet (v31s3m training)
- Date: 2026-12-03

## Context

0001 gave the folding door its own class, `door-f`: "a W whose middle stays off the wall line", against `door2`,
whose partially open leaves may draw "a W that touches the wall in the middle". On real plans the two are one drawing
to the eye -- a zigzag "W" in a gap, and a closet with two leaves ajar -- and v31s3b4 e030 mixed them on a real plan
(`2.jpeg` of the viewer pool) with reason. That is the very case 0001 is about: one drawing labelled two ways.

## Decision

One class. A folding door is `door2`.
- `data.TRAIN_CLASSES`: six names, labels 1..6 (with the wall subclasses of 0007: eight outputs). A `door-f` label of
  any set is read as `door2` (`data.class_name`), so every synthetic set made so far is relabelled without being
  regenerated.
- The generator writes `door2` for a bi-fold door (`synth_plans.cut_class`); the drawing stays.
- The 2024 hand labels are rewritten: 16 `door-f` labels (train 12, val 1, test 3) are `door2` again in
  `real_internal/src/annotations`; before: `annotations_before_doorf_merge_2026-12-03`, the list:
  `doorf_merge_applied.json`. The category stays in the files, with no labels, so the ids do not move.
- `CLASSES` keeps its seven names only to name the outputs of the checkpoints trained with them. The WinForms client
  keeps `door-f` in its list (it is not touched); a new model never returns it.
- The ruler does not change: it already counted `door-f` as `door2` (`eval_coco.py --merge-f`).

## Rejected

- Keeping the class and drawing the two more differently in the generator: the real drawings do not differ, so the
  network would learn a line that is not there.
- Merging only at the output (as the wall subclasses of 0007): the two classes would still compete for one drawing in
  training, and after the merge each such door would come out twice.

See also [0001](0001-classes.md), [0005](0005-dataset-evolution.md).
