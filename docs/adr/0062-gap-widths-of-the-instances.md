# 0062. The gap widths of the instances

- Status: proposed by the author, 2026-12-23; measured the same day (below). Not closed: the grid of the gaps in door
  widths not in the code; the step of the grid a quarter of a door (the author, 2026-12-24). The door from the walls
  (the multiplier 6, v193-v195) withdrawn by the author, 2026-12-24, after v195 (below): the single door's width one a
  plan again, thrown in `DOOR_LEN` whatever the walls.
- Date: 2026-12-23

## Context

A gap's length is thrown on its own today: a window's by the deciles of the real windows in thicknesses of its wall
(R84, `win_len_t()`), a sliding door's and an opening's by shares of the sheet, an empty gap by R100's laws. Since
2026-12-23 the single door is one width a plan (`_DOOR_W`), a double door two of it, and type 3's step window one door
or two (`WIN3_STEP_LEN`). The other gaps still take their lengths from dice unrelated to the door, so one drawing
mixes widths no draughtsman would put side by side.

## Decision

One measure for every gap of a drawing: the width of its single door.

1. The only smooth dice of the drawing's gaps are the pair "the thickness of the main (outer) wall -- the width of a
   pier", thrown once a plan.
2. The single door's width follows from the pier; everything else follows from the door.
3. Every window's gap is a number of doors on a grid from a least to a most, each step of the grid equally likely --
   no smooth throw.
4. The same measure for every sliding door, and for the openings: the narrowest opening is one door, the widest
   measured.
5. The least and the most of each kind come from the real drawings: per drawing, each gap divided by that drawing's
   single door.

## Measured on the real drawings (2026-12-23)

The labelled real set, 409 drawings (train, val and test), mostly boxes: a gap's length the long side of its box; the
drawing's door the median of the short sides of its single doors' boxes (a leaf open to the right angle: the box is
as wide as the gap along the wall), in the 339 drawings with two single doors or more. Each gap divided by its
drawing's door; the shares at 5%, 50% and 95%.

- The doors of one drawing are not one width: the widest to the narrowest 1.33 in half of the drawings, 1.56 in a
  quarter, 2.32 at 95% (a part open leaf measures short, so some of it is the measure's).
- A window: 0.70, 1.66, 4.28 doors (2700 windows); a sliding door: 1.18, 2.07, 5.16 (253); an opening: 0.97, 1.83,
  9.17 (147) -- the narrowest opening is one door, as the author said; a double door along the wall: 0.99, 1.91,
  3.31 (164) -- two doors.
- No grid: the windows' ratios in steps of a quarter door fall smoothly from a peak at one door (406 at 1.0, 314 at
  1.25, 307 at 1.5, 243 at 1.75, 231 at 2.0 ...), nothing bunched at whole or half doors; the step of the grid is a
  choice, not a measure.
- A pier, a wall piece with a gap's box at both ends (1516): 0.62, 1.88, 6.15 doors; 2.8, 7.5, 27 thicknesses of its
  wall.
- The ties across the drawings (297 with piers, the logs of the medians, each in the picture's long side): the door
  to the pier 0.39, the door to the main wall's thickness (the thickest tenth of the walls) 0.32, the pier to the main
  wall 0.36 -- weak: the pier does not set the door.
- The door to the main wall: 1.14, 3.2, 5.42 thicknesses; to the picture's long side 0.028, 0.052, 0.098 (the
  generator throws it in `DOOR_LEN` 0.025-0.08 of the sheet).

## Open questions

- ~~The step of the grid: a whole door, half a door, or what the real ratios bunch at.~~ Closed 2026-12-24 by the
  author: a quarter of a door.
- The pier: which piece of wall is measured (between two gaps, from a corner to a gap) and how the door follows from
  it -- a ratio measured, or a range.
  2026-12-24, the author: the door follows from the pier, not thrown on its own (against the weak tie measured, 0.39;
  the objection raised once). ~~Which piece is the pier and the ratio still open.~~ Closed the same day by the
  author: "pier" is not a settled word; the measure of the door is the secondary (inner) walls. On the real drawings
  every single door's edge along its wall is divided by the thickness of that wall, outer or inner alike, and all of
  it averaged into one constant, global multiplier; on our plans the single door's gap is the plan's inner wall
  thickness times that multiplier. Measured the same day: 1879 doors whose wall is found (a wall's box ending at the
  door's box, within 3 px), 348 drawings; edge / thickness p5 2.67, p25 4.22, median 5.71, p75 7.83, p95 11.67,
  mean 6.36, geometric mean 5.71; the drawings' own medians p5 3.06, median 5.78, p95 10.57. ~~The multiplier: 5.7.~~
  The author, the same day: not the box's edge but the gap under the door -- between the ends of its wall on either
  side (two boxes of one wall line, ending within a third of the door's span of its box's sides). 1062 doors with both
  ends found, 317 drawings: gap / thickness p5 2.74, p25 4.47, median 6.00, p75 8.00, p95 11.6, mean 6.54, geometric
  mean 5.92; the drawings' own medians p5 2.99, median 6.06, p95 11.05; the gap to the box's edge 0.89, 1.00, 1.08.
  The multiplier: 6. ~~In the code 2026-12-24 (`DOOR_T`, v193-v195).~~ Withdrawn by the author, 2026-12-24, after
  v195 in the viewer: "tying the door's size to the wall's thickness failed -- big doors in thin walls all over, and
  the other way round". The spread measured above says the same: the gap under a door is 2.7 to 11.6 thicknesses
  (p5-p95), one multiplier draws a door the network sees in a thin wall at a sixth of its real width at worst. v193
  e200 on the real test: single doors missed 29 of 240, v195 e200 (the same doors, the leaves as v101.35) 42.
- A real drawing with doors of more than one width (an entrance wider than the rooms' doors): which is the drawing's
  door when the ratios are measured.
- What stays smooth after this: the wall's thickness alone, or the inner walls too.

## Alternatives

- Smooth throws per gap (as today): the widths of one drawing unrelated to each other -- the reason for this ADR.
- Widths in thicknesses of the wall (R84): a thick wall makes every window long; the real windows follow the doors and
  the modules of the drawing, not the wall.
