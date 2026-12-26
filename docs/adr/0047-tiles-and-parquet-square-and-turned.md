# 0047. Tiles and parquet, square and turned by 45 degrees: floors and terraces the network has never seen

- Status: proposed by the author, 2026-12-17. Nothing in the generator changed. Not closed: what the tiles and the
  parquet look like and where they lie (rooms, terraces), to be described and approved
  ([0027](0027-subtypes-approved-one-example-at-a-time.md)); the port from the base repo; micro-scenes and stand; a
  build to compare.
- Date: 2026-12-17

## Context

v101.23 e090 on the pool plan `7.jpg` (a photographed sheet of a flat on a high floor, 1121 x 1280): the flat stands
in the middle of terraces paved with tiles turned by 45 degrees -- a dense diagonal mesh round the walls, from the
outer walls to the parapet. The network finds the flat's walls and windows, but puts walls along the edges of the
photograph and the parapet, windows along the right edge, boxes of wall and of fireplace on the tiled terraces.

![v101.23 e090 on 7.jpg: the terraces of diagonal tiles round the flat; walls, windows and boxes put on them and on the sheet's edges](img/0047-terrace-tiles-v101.23-e090.webp)

The author: a separate decision for tiles and parquet, remembering that they come turned by 45 degrees as well.

What the generator draws today: no floor pattern at all. `tools/training/generator/common/floors.py` draws the floors' tones (R98) and
nothing else; the tiles of the wet rooms (R92), the parquet (R33) and the lines of a terrace outside (R99) did not
come with the restart from the code of v101 (2026-12-14), the same way as the walls lined with furniture
([0044](0044-walls-and-windows-crowded-with-furniture.md)).

What the base repo drew (2026-12-14):

- **Tiles (R92)**: in 0.3 of the plans, the smallest rooms with a swing door (1-3), a grid of 1 px grey lines 6-16 px
  apart, coarse (25-50 px) in half of those plans; the grid's tone 150-220 reaches the grey walls'. Square only: the
  diagonal grid withdrawn on 2026-12-10 with all hatching (the author: no hatching anywhere).
- **Parquet (R33)**: back on 2026-12-14 in 0.3 of the plans: small square cells of parallel hatch lines, the cell
  borders drawn or not, turned by 45 degrees in 0.6 of the plans. Withdrawn first because a hatched cell turned by
  45 degrees is, to the network, a free-standing pillar in the hatched style, which the generator labels as a wall.
- **Terrace (R99)**: in 0.3 of the plans 2-5 thin lines along a stretch of the outer walls with no gap, outside --
  steps or a terrace's edge, no paving.

## Decision (proposed)

Tiles and parquet come back, square and turned by 45 degrees, unlabelled, inside the rooms and outside the house as
well -- nothing keeps them indoors (the author, 2026-12-17): terraces, balconies, paths, a yard, a paved terrace round
the plan as on `7.jpg`, its mesh up to the outer walls and to the parapet. Before the code: what each looks like (the cell, the lines, the tone against the walls) and where it lies,
described and approved one example at a time (0027), real drawings first.

What the base repo learnt is kept in view: a hatched cell turned by 45 degrees reads as a pillar of the hatched
walls; the mesh's tone may reach the grey walls'. The rule has to keep a tile or a cell from being any drawing the
generator labels.
