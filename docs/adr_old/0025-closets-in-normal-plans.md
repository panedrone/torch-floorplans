# 0025. Closets in normal plans

- Status: accepted by the author (2026-12-03), implemented (`synth_plans.py --p-closets`). v39c1 done (2026-12-04): on the
  ruler 0.297 poly AP / walls 0.65 against 0.296 / 0.66 of v37c1 without closets -- no gain; by eye (the author) the
  clean small plans still lose walls (0026). Not closed: the share (0.5) not compared with others; whether it helps
  under another training recipe is not known
- Date: 2026-12-03

## Context

v38c1 e050 (0022-0024) on the 2-Bed-1-Bath plan, `example5` and `example4` of the viewer pool. The author: the problem
is the small closets, not the tiles or the furniture. v38c1 was stopped at e050.

The generator: a normal plan (not dense) has at most 4 rooms (`make_plan()`: one full-height wall, one partial wall
on each side). Small rooms exist only on dense plans (`subdivide()`, 0016), and those have thin walls (outer 4-9 px)
and openings scaled down. A small room behind an inner wall of normal thickness, with its own door, as closets, baths
and storage rooms on real drawings, was never drawn.

## Decision

`add_closets()` in `--p-closets` of the normal plans (`P_CLOSETS`, 0 by default: no random draw then -- checked,
5 plans of the v37 recipe byte-identical to `data/synth_v37`):
- in 1 or 2 rooms (2 in a third of the plans), a strip along one random side, 18-45 px (x `PX`) deep, cut off by a
  full wall of the plan's inner thickness, T-joined at both ends; a room smaller than 50 px along that side or
  60 px + the depth across it is skipped;
- the strip is split by 0-2 short walls into 1-3 cells of at least 25 px; each cell becomes a room (floor fill, name,
  furniture with `--p-clutter`);
- 85% of the cells get a door in their front wall, inside the cell and clear of the junctions: single 60%,
  sliding 25%, double 15%. These are placed before `place_openings()`, which then works around them.

A wall that would end on the bounding box but not on the outline (a chamfer, a bay) moves the strip to another
room. 24 plans with `--p-closets 1.0` looked at: strips of 1-3 cells with doors along the room sides.

## Run

v39c1 (`runs/queue_v39c1.ps1`): the v38 recipe + `--p-closets 0.5`, 2000 + 300 plans, 120 epochs (0020),
`--cubic-up` (0021), `p_clean` 0.4 (0019), batch 2, 10 workers. Measures: the closet door and walls of `example4`,
the annex of `example5`, the closets of the 2-Bed-1-Bath plan.

## Not covered

- Corner closets (an L of two walls in a room corner): the room left over is not a rectangle, so the floor fill and
  the furniture placement would need more than rectangular rooms.
- An annex sticking out of the outline (`example5`): the outline comes from `outer_polygon()` and is unchanged.

See also [0016](0016-dense-plans.md), [0024](0024-clutter-against-walls.md), [0019](0019-clean-images-in-augmentation.md).
