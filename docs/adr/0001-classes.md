# 0001. Classes: one drawing, one class; one wall class

- Status: accepted, implemented (`tools/training/torch/scenes.py` `CLASSES`, `TRAIN_CLASSES`, `class_name()`; `tools/training/generator/doors/doors.py` `cut_class()`; `tools/common/plan_io.py` `out_class()`). Amended 2026-12-15: a seventh class `fireplace` -- decided, not implemented: no class list, no generator part, no stand yet.
- Date: 2026-12-03

## Context

A detector learns exactly what its labels show. If two different drawings share a class, or one drawing is labelled
two ways, the model keeps flipping between classes on that drawing however long it trains, and a test score measures
the labelling errors together with the model. Every class is therefore defined by **what is drawn**, and the
generator (`tools/training/generator/common/synth_plans.py`, its rules in [the specs of the simulator](../specs/simulator/spec_simulator_principles.md))
labels by these definitions only. One class for many drawings is not forbidden by that rule (one "dog" for every
breed).

## Decision

Six training classes, labels 1..6 in this order:

| # | class | what is drawn | label polygon |
|---|---|---|---|
| 1 | `wall` | a piece of wall between openings, in any fill the generator draws (solid, grey, grey-framed); pillars, stubs and piers are walls too | the wall piece |
| 2 | `window` | 2-4 parallel lines in a wall gap, jamb to jamb (rarely one): flush with the faces or a thinner band inside the wall; lines across its ends or frame blocks at times (R45, [windows spec](../specs/simulator/spec_simulator_windows_from_pictures.md)) | the band of the lines plus 1 px a side, jamb to jamb; not the sill, not the reveal |
| 3 | `door` | one swing leaf from a jamb, fully or partially open, with an arc, a short arc or none | the gap plus the swing |
| 4 | `door-s` | sliding / pocket door: thin leaves in the plane of the wall, staggered across its thickness | as its spec labels it ([sliding doors spec](../specs/simulator/spec_simulator_sliding_doors.md)) |
| 5 | `door2` | two swing leaves from both jambs to the middle (open sectors, partially open leaves, a W touching the wall in the middle), and every folding door (a W, an accordion) | the gap plus the swing or the folds |
| 6 | `opening` | **a single or double dashed line in a wall gap**, nothing else | the wall gap |

- Not labelled, drawn on purpose as noise: an empty passage (the wall just stops), dashed lines elsewhere (ceiling,
  beams, axes, cabinets), open-plan boundaries without a wall, text (also over door swings), furniture, fixtures,
  stairs, dimension lines, titles, scale bars.
- An ambiguous drawing is not guessed: it stays out of the generator until its rule is decided. A dashed open-plan
  boundary is such a drawing: it is not drawn.
- Every label is a polygon; masks are trained, boxes are only derived from the masks.
- A synthetic wall label keeps its `"style"` (the fill it was drawn with); `scenes.class_name()` folds every style
  into `wall` for the six classes. A `door-f` label of any set is read as `door2`; the generator writes `door2` for a
  bi-fold door (`cut_class()`), the drawing stays.
- The category list of the label files keeps `door-f` (`CATS` of `tools/training/generator/common/geom.py`) so that the ids do not move;
  `CLASSES` keeps seven names to name the outputs of checkpoints that have a seventh, and a six-class model never
  returns `door-f`. `eval_coco.py --merge-f` counts `door-f` as `door2`.
- `train.py --wall-styles` trains `wall` and `h-wall` (hatched) apart, and `WALL3_CLASSES` names the outputs of
  checkpoints with three wall subclasses; neither is the default, and `plan_io.out_class()` gives every wall
  subclass out as one `wall`.
- Real labelled data, if any is added, follows the same definitions, checked by eye. A new class needs a drawing of
  its own, not a meaning of its own.

Amended 2026-12-15 (the author, on `v101.3` e060: the fireplace of a den found as a double door; "fireplaces will be
a class of their own"): a seventh training class.

| # | class | what is drawn | label polygon |
|---|---|---|---|
| 7 | `fireplace` | a breast of masonry at a wall with a firebox splayed towards the room, a hearth in front at times ([fireplaces spec](../specs/simulator/spec_simulator_fireplaces.md)) | the rectangle of the breast and the hearth |

- Its category id in the label files is 7 (`door-f` keeps 6, so that no id moves), its label 8 in the training
  (`scenes.CLASSES`); it is the seventh output of the network (`TRAIN_CLASSES`).
- Given out as its rectangle ([0021](0021-polygons-for-doors-only.md): polygons for the doors only).
- No labelled real set has a fireplace: it is judged by eye on the gallery, not by the scores of the real sets.

## Alternatives rejected

- **A fireplace as an unlabelled look-alike** (drawn, never labelled, as the arcs that are no door): it would keep
  fireplaces out of the doors but leave them unfound, and a drawing with a definition of its own is a class by this
  ADR's first rule; the author chose the class (2026-12-15).

- **A separate folding-door class `door-f`** ("a W whose middle stays off the wall line"): on real plans it and a
  two-leaf door ajar are one drawing to the eye, so the model mixed them with reason. Drawing the two more
  differently would teach a line that is not there; merging only at the output would leave the two classes
  competing for one drawing in training and give such a door out twice.
- **Wall classes by purpose** (outer / inner / pier): the purpose is often not visible locally.
- **Wall subclasses by fill, merged into `wall` at the output**: no gain in accuracy on the same images, and
  0.5-1.0% duplicates after the merge, since NMS runs per class; tone is no class, the augmentation turns black into
  grey anyway.
- **Two wall classes, `wall` and `h-wall` (hatched)**: on scans thick walls came out as their faces only, and along
  one wall some pieces came as hatched and some as plain -- the same wall is hatched in one place and not in
  another, and the holes are where the network could not choose.

