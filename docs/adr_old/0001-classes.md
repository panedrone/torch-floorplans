# 0001. Classes: one drawing — one class

- Status: accepted; replaced in part by [0010](0010-door-f-is-door2.md) (2026-12-03): six classes, `door-f` is `door2`
- Date: 2026-12-01

## Context

A detector learns exactly what its labels show. If two different drawings share a class, or one drawing is labelled
two ways, the model keeps flipping between classes on that drawing however long it trains — and the test score
measures the labelling errors together with the model. Every class here is therefore defined by **what is drawn**,
and the generator (`tools/synth_plans.py`) labels by these definitions only.

## Decision

Seven classes, labels 1..7 in this order (~~seven~~ six since 0010, 2026-12-03):

| # | class | what is drawn | label polygon |
|---|---|---|---|
| 1 | `wall` | a piece of wall between openings: solid, grey, hollow (two lines) or hatched; pillars, stubs and piers are walls too | the wall piece |
| 2 | `window` | solid lines in a wall gap: a frame with 1–2 pane lines, two thin lines, or one line | the wall gap |
| 3 | `door` | one swing leaf from a jamb, fully or partially open, with an arc, a short arc or none | the gap plus the swing |
| 4 | `door-s` | sliding / pocket door: thin leaves in the plane of the wall, staggered across its thickness (two, four or one) | the wall gap |
| 5 | `door2` | two swing leaves from both jambs to the middle: open sectors, or partially open leaves (a wedge to the middle, short arcs, none, or the sweep back to the gap centre — a W that touches the wall in the middle) | the gap plus the swing |
| 6 | `opening` | **a single or double dashed line in a wall gap** — nothing else | the wall gap |
| 7 | `door-f` | folding door: every half has its own fold (a W whose middle stays off the wall line, an accordion); no arcs | the gap plus the folds |

~~Row 7, `door-f`~~ (2026-12-03): replaced by [0010](0010-door-f-is-door2.md) -- a folding door is `door2`.

Not labelled, on purpose drawn as noise: an empty passage (the wall just stops), dashed lines elsewhere (ceiling,
beams, axes, cabinets), open-plan boundaries without a wall, text (also over door swings), furniture, fixtures,
stairs, dimension lines, titles, scale bars.

An ambiguous drawing is not guessed: it is left out of the generator until the rule is decided
(`P_BOUNDARY = 0`: whether a dashed open-plan boundary is an `opening` is not decided).

## Consequences

- Polygons first: every label is a polygon, masks are trained, boxes are only derived from masks.
- Real labelled data, if any is added later, must follow the same definitions, checked by eye.
