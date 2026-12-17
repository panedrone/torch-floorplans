# 0044. Walls and windows crowded with furniture: the chaos of objects, lost in the restart, to come back

- Status: proposed by the author, 2026-12-17. Nothing in the generator changed. Not closed: R53 at the strength of
  the base repo and R96 to be ported from the base repo, each with its micro-scenes and
  stand; the share of the walls' length and the windows' sides taken to be measured before and after; a build to
  compare.
- Date: 2026-12-17

## Context

**Where it came from.** The collage of photographs under a bare plan (ADR 0023 of the base repo, 2026-12-12) was a
starting point: as simple as it gets, it gave an unexpectedly high result. It broke on the negative examples: with no
furniture the network never saw that lines at a wall or at a window may be neither a window nor a wall. So the
collage was replaced by the same chaos, made of objects: furniture crowding the walls and the windows (the author,
2026-12-14: "we fill everything that is left in the free stretches with furniture and fixtures, all of it: the way
of our chaos pattern, but our junk instances are object-oriented").

**What the base repo drew (2026-12-14)**, spec_simulator_furniture there:

- **R53, every window blocked**: a piece inside at every window (`AT_WIN_IN` 1.0), a piece outside at half the
  windows of the outer walls whatever stands inside (`AT_WIN_OUT` 0.5); on either side half right against the
  window, half 4-12 px x PX off it (`AT_WIN_FAR` 0.5, `AT_WIN_FAR_PX`).
- **R96, every wall lined on both sides**: after everything else at the walls -- the furniture of the rooms, the
  pieces at the windows, the look-alikes glued to the walls (R50, R51), the pseudo-doors with no opening (R24) --
  every free stretch of every wall filled with pieces one after another, on both faces: an inner wall from both
  rooms, an outer wall from the room and from the street. Any symbol but the arcs (`WALL_LINE_KINDS`: an arc reads
  as a door's swing), the kind's own size (R10); half right against the face (0-2 px), half 4-12 px x PX off it
  (`WALL_LINE_FAR`, `WALL_LINE_FAR_PX`). On free paper only: never in a gap, on a label, in a swing, in the clearance
  of a passage, over another drawing; the middle of a room as the furniture left it. Unlabelled. Not on pillars, not
  on tilted walls.

**What is here now.** This repo was started from the code of v101 (2026-12-14) and neither came with it: R96 is not
in the spec or the code at all; R53 is the older, weaker one -- a piece outside at 0.3 of the windows, and the
pieces right against a window of ADR 0037 at 0.3 a side, which land on about one side of seven (measured on 30
plans, 2026-12-17: 36 of 248 sides). The map of the free space is here (spec_simulator_plan, step 6): the walls'
faces, the swings, the clearances of the passages on both faces (R54), the windows' bands, the fireplaces.

## Decision (proposed)

1. R53 back at the base repo's strength: every window inside, half of the outer windows outside as well, half of the
   pieces right against the window and half a small distance off.
2. R96 back: once the walls, every instance in the gaps and the map of the free space are made, pieces strewn along
   every wall on both faces for as long as there is room.
3. The passages are never blocked: the clearances of R54, those of the placed-but-undrawn openings and sliding doors
   too (they themselves are not touched: the author's search for the vanishing windows).
4. Checked by a micro-scene and a stand case for every item of the spec, and by the share of the walls' length and of
   the windows' sides taken, against today's one side in seven.

Open: the tilted walls (skipped in the base repo); how full the middle of the rooms is (left as it was there). ADR
0037 keeps its open point (the cause of the 100% on `2_png` not proven): a build with the walls and windows crowded
in full answers it too.
