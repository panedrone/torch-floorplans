# 0016. Dense plans: many small rooms, thin walls

- Status: accepted by the author (2026-12-03), implemented (`synth_plans.py --p-dense`), v36w1 trained on it to
  e200. Not closed: the share 0.4 not compared with others; the supplier's repeats on dense plans not fixed
- Date: 2026-12-03

## Context

v35w1 e090 on a whole-floor drawing (`7.jpg` of the viewer pool): most of the walls of the small rooms are not
found. The author: the synthetic data does not give such walls. Measured the same day, at the 1024-px model input:

| | synthetic v35 (65 940 wall labels) | `7.jpg` |
|---|---|---|
| wall thickness | 3-5 px: 8%, under 3 px: none, half of the walls over 9 px | 64% of the dark strokes 3-5 px (text among them: an upper estimate) |
| the plan | spans 849 px of 1024 in the median | the house takes about half of the frame |
| rooms | up to 4 | about 30 |

The cause is the layout itself, not its settings: `make_plan()` draws the outline, one inner wall across it and at
most one more on each side -- up to four rooms. The 33 walls a plan has in the median are long walls cut by
openings. Small rooms, closets and the short walls between them were never drawn.

## Decision

In `--p-dense` of the plans (`P_DENSE`, 0 by default: the output then is byte-identical to v35, checked on 10
plans):
- **Rooms.** After the usual layout `subdivide()` splits the rooms further, the biggest first, until there are
  8-30 of them or none can be split (no room side under 26-44 px): a wall across a room, T-joined at both ends.
  In a room already small 3 in 10 of these walls are stubs -- from one side only, the room stays one.
  A wall ending on the plan's bounding box has to end on the outline itself: not in a chamfer, not across a bay.
- **Walls.** Outer 4-9 px, inner from 2.5 px (0.5-0.8 of the outer), in canvas pixels.
- **Everything else shrinks with the rooms**, by one factor 0.45-0.7 per plan (`_DK`): the lengths of windows,
  doors and openings, and -- through `PX` -- furniture, pillars, text, dimension offsets. Line widths stay 1 px.

12 dense plans (seed 5): 50-138 wall labels a plan; thickness under 3 px 12%, 3-5 px 36%, 5-7 px 38%, 7-9 px 13%;
length under 20 px 29%, 20-40 px 28%. Labels checked by eye on one plan.

## Rejected

- More plans of the old layout at a smaller scale (the `x640` copies of `mix_sets.py` already do that): the walls
  get thinner, the rooms do not get more.
- Thin walls in the old layout only (`t_in` from 2.5 px): a thin wall around a hall 400 px wide is not the drawing
  that fails -- that one has a wall every 40 px.
- Drawing the plan on a bigger canvas and downscaling it: the lines would thin out to grey, while a real dense
  drawing keeps 1-px lines; and `SIZE` sizes every array of the generator.

## Found by the first run (2026-12-03)

- v36w1 (batch 4) ran out of GPU memory at epoch 96, stage `all`: a dense plan carries 3-4 times the objects, and
  the step took 8.0-8.5 GB of the 9.7 allowed before one batch went over. Continued from epoch 95 with batch 2
  (the LR follows the batch: 0.0004 -> 0.0002). `hw.json` had said batch 2; batch 4 was given by hand.
- The scene supplier does not keep up with such plans: 20-45% of the scenes of an epoch are repeats (`again`),
  0% on data v35. Not fixed.
- e060 against v35w1 e060: thin walls on the test plan 41 against 24 (v24 with the 2024 set: 37), on `7.jpg` 95
  against 58; but the thick walls of the grey scan `2_3.png` are outlined along their faces again, not filled.

## Not covered

- The rooms are rectangles from recursive halving: no corridors with doors in a row, no L-shaped rooms, no
  stairs or lift shafts.
- On `7.jpg` the black frame of the photo and the edges of the terrace hatching are marked as walls: another
  fault, not touched here.
- Text on a dense plan gets as small as 4 px: unreadable, as on real drawings of that scale; whether that makes
  new false objects is not known.

See also [0008](0008-synthetic-debug-loop.md), [0005](0005-dataset-evolution.md).
