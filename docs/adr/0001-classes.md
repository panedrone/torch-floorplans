# 0001. Classes: one drawing, one class; one wall class

- Status: accepted, implemented: six training classes (`scenes.TRAIN_CLASSES`), one `wall`; the code of the wall
  subclasses is removed (2026-12-12, below). Not closed: whether a dashed open-plan boundary is an `opening` (not drawn; the code of the dashed boundary, `P_BOUNDARY` and `draw_boundary()`, removed 2026-12-12
  with the other switched-off rules: it comes back by the spec once decided); the run that
  went back to one wall class changed the augmentation at the same time (grey paper, see
  [0008](0008-augmentation-recipe.md)), so which of the two filled the walls again is not told apart.
- Date: 2026-12-03

## Context

A detector learns exactly what its labels show. If two different drawings share a class, or one drawing is labelled
two ways, the model keeps flipping between classes on that drawing however long it trains, and the test score
measures the labelling errors together with the model. Every class is therefore defined by **what is drawn**, and
the generator (`tools/synth_plans.py`) labels by these definitions only.

The opposite case, one class for many drawings, is not forbidden by that rule (one "dog" for every breed). Whether
splitting `wall` by its look helps was a hypothesis, and it was tested (Rejected, below).

## Decision

Six training classes, labels 1..6 in this order:

| # | class | what is drawn | label polygon |
|---|---|---|---|
| 1 | `wall` | a piece of wall between openings: solid, grey, hollow (two lines) or hatched; pillars, stubs and piers are walls too | the wall piece |
| 2 | `window` | 2-4 parallel lines in a wall gap, jamb to jamb (rarely one): flush with the faces or a thinner band inside the wall; lines across its ends or frame blocks at times ([0006](0006-synthetic-set.md) R45) | the band of the lines plus 1 px a side, jamb to jamb; not the sill, not the reveal |
| 3 | `door` | one swing leaf from a jamb, fully or partially open, with an arc, a short arc or none | the gap plus the swing |
| 4 | `door-s` | sliding / pocket door: thin leaves in the plane of the wall, staggered across its thickness (two, four or one) | the wall gap |
| 5 | `door2` | two swing leaves from both jambs to the middle (open sectors, partially open leaves, a W touching the wall in the middle), and every folding door (a W, an accordion) | the gap plus the swing or the folds |
| 6 | `opening` | **a single or double dashed line in a wall gap**, nothing else | the wall gap |

- Not labelled, drawn on purpose as noise: an empty passage (the wall just stops), dashed lines elsewhere (ceiling,
  beams, axes, cabinets), open-plan boundaries without a wall, text (also over door swings), furniture, fixtures,
  stairs, dimension lines, titles, scale bars.
- An ambiguous drawing is not guessed: it stays out of the generator until its rule is decided.
- Every label is a polygon; masks are trained, boxes are only derived from the masks.
- A synthetic wall label keeps its `"style"` (the fill it was drawn with); `data.class_name` folds every style into
  `wall`. A `door-f` label of any set is read as `door2`; the generator writes `door2` for a bi-fold door
  (`synth_plans.cut_class`), the drawing stays. The category list of the label files keeps `door-f` (`CATS`), so
  the ids do not move; `plan_io.CLASSES` keeps seven names to name the outputs of old checkpoints, and a new model
  never returns `door-f`. `eval_coco.py --merge-f` counts `door-f` as `door2`.

## Rejected

- **A separate folding-door class `door-f`** ("a W whose middle stays off the wall line"). On real plans it and a
  two-leaf door ajar are one drawing to the eye, and a checkpoint mixed them on a real plan of the viewer pool with
  reason: one drawing labelled two ways. Closed by the author (2026-12-03): one class.
  - Drawing the two more differently in the generator: the real drawings do not differ, so the network would learn
    a line that is not there.
  - Merging only at the output: the two classes would still compete for one drawing in training, and each such
    door would come out twice after the merge.
- **Wall subclasses by fill, merged into `wall` at the output** (the author, 2026-12-02). Purpose (outer / inner /
  pier) was ruled out first: it is often not visible locally. Five subclasses by fill (`wall-solid`, `wall-grey`,
  `wall-grey-framed`, `wall-hollow`, `wall-hatched`) against one `wall`, the same images: no gain in
  accuracy, and 0.5-1.0% duplicates after the
  merge, since NMS runs per class. The author: grey and grey-framed are bad classes, the augmentation turns black
  into grey anyway, so tone is not a class. Three subclasses (`wall-solid`, `wall-hollow`, `wall-hatched`) followed;
  they were never compared with one wall on a finished run, and false walls on drawings came the same with one
  `wall` on the same data, so the subclasses were not their cause.
- **Two wall classes, `wall` and `h-wall` (hatched)** (2026-12-03). The author: mixing the hollow and the solid
  walls looks like a mistake; hatched against everything else was the split to try. The run on it (v35w2) was
  stopped at epoch 156: on scans of printed plans thick walls were not filled, only their faces marked as thin walls,
  pieces of a wall were missing, and along one wall some pieces came as hatched and some as plain. On one grey scan
  it got worse during the training: wall pixels at e060 / e130 12 761 / 9 798, against 20 166 of an earlier run
  (v29s3, three subclasses) at e060. The count of boxes split between the two classes was small (3 and 6 on two scans), but the
  author did not trust it for this case: the same wall is hatched in one place and not in another, the holes are
  where the network could not choose, and the count sees only boxes that exist. Closed by the author (2026-12-03):
  one `wall` again. ~~`--wall-styles` and `WALL3_CLASSES` stay only to load the checkpoints trained with them.~~
  Removed 2026-12-12 (the author: the rest of the legacy goes): `train.py --wall-styles`, `WALL_STYLE_CLASSES`,
  `WALL3_CLASSES`, `WALL_SUBCLASS`, the wall branches of `scenes.class_name()` and `plan_io.out_class()`, which
  gave such a checkpoint's walls out as one `wall`. No checkpoint trained with them is kept (the ones on disk and
  every shipped one name six classes). A hand label `h-wall` of the real plans is still counted as `wall` by
  `tools/eval_coco.py`.

## Consequences

- Real labelled data, if any is added, must follow the same definitions, checked by eye.
- A new class needs a drawing of its own, not a meaning of its own.
