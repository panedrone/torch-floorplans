# 0014. Two wall classes: `wall` and `h-wall`

- Status: replaced for the training by [0015](0015-one-wall-class-and-grey-paper.md) (2026-12-03): one wall class
  again. The restored `h-wall` labels of the 2024 set and the `style` of the synthetic walls stay.
  ~~Not closed: v35w2 (data v35, these two classes) training, nothing measured~~ (2026-12-03: v35w2 stopped at
  epoch 156; on scans it marked one wall partly hatched, partly plain and left holes)
- Date: 2026-12-03

## Context

0007 split `wall` by its fill into subclasses for the training -- five at first, then three (`wall-solid`,
`wall-hollow`, `wall-hatched`) -- merged into one `wall` at the output. Since v30 the thin and the hollow walls of
real plans are found worse (0008: 30-32 thin walls on a real plan by v28s3 / v29s3, 15-17 by v31s3m ... v34s3; a
plan drawn in hollow walls loses its whole left side with v34s3 e140).

The author: mixing the hollow and the solid walls looks like a mistake; the 2024 set had only `wall` and `h-wall`,
and probably for a reason. Checked in the original export of that set
(`real_internal/src/<split>/_annotations.coco.json`): `h-wall` is there, 369 / 53 / 18 labels in train / val / test
(20 of the 307 train images), and the 18 looked at are all HATCHED walls. So the 2024 scheme was hatched against
everything else: solid and hollow walls were one class, `wall`. (0007 had said no copy of the set held an `h-wall`
label; that was wrong and is corrected there.)

## Decision

The author: the synthetic data and the 2024 set are labelled `wall` and `h-wall`.
- Training classes (`train.py --wall-styles`, `data.WALL_STYLE_CLASSES`): `wall`, `h-wall`, `window`, `door`,
  `door-s`, `door2`, `opening` -- seven. `wall` is every solid, grey and hollow wall; `h-wall` every hatched one.
- Synthetic sets need no regeneration: every wall label carries its `"style"` since v27, and `data.class_name` reads
  `"hatched"` as `h-wall` (`val_v35`: wall 8 041, h-wall 1 882).
- The 2024 labels: the 440 `h-wall` labels of the original export are put back into
  `real_internal/src/annotations`, matched by image name and box (all 440 found); before:
  `annotations_before_hwall_2026-12-03`, the list: `hwall_restored_applied.json`.
- One `wall` at the output, as before (0007's rule, not changed here): `plan_io.out_class` turns `h-wall` into
  `wall`; the ruler counts an `h-wall` label as `wall`; `mix_sets.py` writes it as a wall of style `hatched`;
  `stamps_furniture.py` does not take it for furniture. The WinForms client is not touched (its list has `h-wall`;
  the server does not send it).
- The checkpoints trained with three subclasses keep working: their class names are stored in them.
  `data.WALL3_CLASSES` keeps the old list.

## Rejected

- Keeping three subclasses: nothing measured ever spoke for them (0007: five against one, the same AP; three never
  compared with one on a finished run), and hollow against solid is the split the hand labels never made.
- One `wall` again: the hatched class is what the hand labels do make, and with them back in training the labels of
  both sources have to say the same.

## Not known

- Whether this cures the lost thin and hollow walls: that loss came with v30, with the three subclasses already in
  place since v27, so the suspect of 0008 (the negative pieces taken for walls) stands, and v35s3 tests it first.
- `h-wall` is rare in the hand labels (3% of the walls) and common in the synthetic data (19%).

See also [0001](0001-classes.md), [0007](0007-wall-subclasses.md), [0008](0008-synthetic-debug-loop.md).
