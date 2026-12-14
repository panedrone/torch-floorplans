# 0017. Hollow walls with filled piers

- Status: accepted by the author (2026-12-03), implemented (`synth_plans.py --p-piers`). Data v37 built (`--p-piers
  0.25`); v37w1 stopped by the author at epoch 121 (0019). Not closed: the share not compared with others; the error check of the 2024 set not
  repeated; why v36w1 lost grey walls between e030 and e200 (below)
- Date: 2026-12-03

## Context

The author asked what in the hand-labelled 2024 set keeps it in the training data. `synth_errors.py` with v36w1 e200
(trained on synthetic data only) on that set, score 0.5, mask IoU 0.5:

| part | images | wall labels | missed | false walls | window labels | missed | window found as wall |
|---|---|---|---|---|---|---|---|
| train | 282 | 10 626 | 921 | 1 593 | 2 225 | 236 | 131 |
| test | 41 | 1 602 | 153 | 236 | -- | -- | -- |

Output in `negatives_internal/errors_2024_v36w1/`. The largest group of the misses on the sheets: walls drawn as two
outlines with a white or grey inside, while the corners, the junctions and the jambs of the openings are filled black.
The black blocks are found; the hollow runs between them are not. The generator had "hollow" walls (outlines only)
and filled walls, never both on one wall. The same look as the regression of v36w1 on the grey scan `2_3.png` (0016).

Other gaps seen on the same sheets, not touched here: short partitions at baths and closets; walls on tiled or wooden
floors; a grey fill shifted against its outline; curved walls; dimension lines and porch outlines taken for walls,
windows or openings; a hollow rectangle in a black wall labelled as a window, and a thin two-line wall found as one.

## Decision

A wall style `hollow-piers` (`P_PIERS`, `--p-piers SHARE`, 0 by default: no random draw then, the output is the
generator of v36 -- checked, 5 plans byte-identical to `data/synth_v36`): the outline of the walls as in `hollow`, and filled with the wall ink
- every junction -- the pixels covered by two wall rectangles or more;
- in 85% of such plans the jambs: a block of 0.6-1.6 wall thicknesses (one factor a plan) on both sides of every
  cut -- window, door, opening;
- the pillars.

It replaces the plan's style (outer walls and, unless the inner ones get their own, all walls). The labels are the
same wall rectangles; `style` is `hollow-piers`, folded into `hollow` for the subclasses of 0007 (`data.py`).

10 plans of the v36 recipe with `--p-piers 1.0` (seed 7) looked at: the junctions and jambs are black, the runs
between them outlined. On thin walls (the dense plans, 2.5-5 px) the look is hardly different from `solid`.

## Seen on the first run (2026-12-03, the author, v37w1 e030 in the viewer)

Two plans of the viewer pool that failed before are right now:
- `example4.png` (784 x 709, grey walls with a darker outline): the doors used to vanish; now found.
- `example5_2024-12-04_14_50_30.png` (909 x 790, the same drawing style): the wall of the annex at the bottom
  left used to be bitten off; now whole.

Neither plan has walls of the new look. Only an early epoch: may change by the end of the run. Not checked against
the same epoch of v36w1 (e030), so the epoch itself is not ruled out as the cause.

~~Possible explanations, none checked~~ (2026-12-03, checked: wrong question -- see below):
- Both plans draw the jambs of an opening as a short dark block at the end of a grey wall. `hollow-piers` gives
  exactly that -- a filled block on each side of a cut -- in a quarter of the plans: the model learns that a cut
  between two such blocks is an opening, not the end of the wall, and so does not lose the doors there.
- The new style teaches that the outline, not the fill, makes a wall (inside one wall the fill changes from white
  to black). A grey wall whose fill fades next to a tiled or hatched floor (the annex of `example5`) is then kept
  whole by its outline.
- Chance of an early epoch: the next kept epochs (e040, e050) on the same two plans tell.

Checked (2026-12-03, CPU, score 0.5, objects by class):

| | example4: wall / window / door | example5: wall / window / door |
|---|---|---|
| v36w1 e030 | 58 / 4 / 6 | 63 / 1 / 12 |
| v37w1 e030 | 61 / 4 / 6 | 62 / 2 / 11 |
| v37w1 e040 | 61 / 4 / 6 | 56 / 3 / 12 |
| v36w1 e200 | 52 / 5 / 5 | 58 / 1 / 12 (+1 door-s) |

By eye v36w1 e030 and v37w1 e030 are the same on both plans: every door of `example4` found, the closet walls
whole. What the author remembered as the failure is v36w1 **e200**: on `example4` it loses the grey wall of the
closet at the entry (and the door in it) and a piece of the wall at the master bedroom. So it is not v37 that fixed
them -- v36w1 lost them between e030 and e200. Nothing here for or against `hollow-piers`. The open question is
another one: why the late epochs of v36w1 lose grey walls that the early ones had (the all-layers stage from e081,
the LR drop at e170?). Compare v37w1 e200 with its own e030 on the same plans.

## Rejected

- Adding the 2024 set back for these walls: the goal is to drop it (0005).
- A new wall class for such walls: 0015 went back to one wall class after two did not help.

See also [0015](0015-one-wall-class-and-grey-paper.md), [0016](0016-dense-plans.md), [0007](0007-wall-subclasses.md).
