# 0022. Tiled floors up to the walls

- Status: accepted by the author (2026-12-03), implemented (`synth_plans.py --p-tiles`). Not closed: v38c1 stopped at e050
  (the author: the small closets are the problem, 0025); kept in the v39 recipe, nothing measured on its own
- Date: 2026-12-03

## Context

`example5` of the viewer pool: the dining room has a tile grid (grey ~200 lines, 10 px apart, on white) right up to
the grey walls (~115). With the tiles erased every checkpoint finds 4-7 walls more on that plan, and the late ones get
back the wall between the annex and the dining room (0019, "The annex of example5"). The generator had tiles only in
`floor_fills` (v29): a faint grid in 20% of the floored rooms of 40% of the plans, about 2% of the rooms.

## Decision

`tile_floors()` in `--p-tiles` of the plans (`P_TILES`, 0 by default: no random draw then -- checked, 5 plans of the
v37 recipe byte-identical to `data/synth_v37`):
- 30-70% of the rooms (at least one) get a white or light floor (238-255) and a grid of 1-px lines, 6-16 px apart
  (x `PX`), one grid per plan, 20% of the rooms diagonal;
- the grid tone 150-220 reaches the grey of the "grey" walls (110-190): the confusion of `example5`;
- not labelled; drawn before the walls, so the walls cover it and the grid ends right at them, as on the drawing.

8 plans with `--p-tiles 1.0` (seed 11) looked at: the grids run from wall to wall, the labels are unchanged.

## Not covered

- The short outer wall of the `example5` annex is lost with and without the tiles, by every checkpoint: another
  cause.
- `example4` has no tiles; its losses are another case (0019, "example4").

See also [0019](0019-clean-images-in-augmentation.md), [0017](0017-hollow-walls-with-piers.md).
