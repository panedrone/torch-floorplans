# 0023. Hollow door jambs

- Status: accepted by the author (2026-12-03), implemented (`synth_plans.py --p-jambs`). Not closed: v38c1 stopped at e050
  (the author: the small closets are the problem, 0025); kept in the v39 recipe, nothing measured on its own
- Date: 2026-12-03

## Context

`example4` of the viewer pool draws its door frames as small outlined white blocks standing across the wall line at
both ends of a door gap. Filled grey, v36w1 e200 finds the closet door it otherwise calls a wall (0019, "example4").
The generator drew no such frames; `hollow-piers` (0017) has the opposite -- filled jamb blocks.

## Decision

`hollow_jambs()` in `--p-jambs` of the plans (`P_JAMBS`, 0 by default: no random draw then -- checked, 5 plans of the
v37 recipe byte-identical to `data/synth_v37`): at both ends of every door / door2 / door-s gap a block 0.8-1.5 wall
thicknesses along the wall and 1.0-2.6 across it, centred on the axis (so it may stick out of the wall on both
sides), white with a 1-px outline in the wall ink, drawn over the wall after its fill. One size per plan. The labels
are unchanged: the wall rectangle stays the wall; the parts of the frame outside it are not labelled.

6 plans with `--p-jambs 1.0` looked at (door crops): the frames stand at the gap ends as on `example4`.

## Run

v38c1 (`runs/queue_v38c1.ps1`): the v37 recipe + `--p-tiles 0.3` (0022) + `--p-jambs 0.3`, 2000 + 300 plans,
120 epochs (0020), `--cubic-up` (0021), `p_clean` 0.4 (0019), batch 2, 10 workers. Measures: the closet door and
walls of `example4`, the annex of `example5`.

## Not covered

- Door leaves drawn as thin outlined rectangles (also on `example4`): the generator draws leaves as lines.
- The bath / closet wall of `example4`, lost by every checkpoint whatever is changed on the plan (0019).

See also [0019](0019-clean-images-in-augmentation.md), [0022](0022-tiled-floors.md), [0017](0017-hollow-walls-with-piers.md).
