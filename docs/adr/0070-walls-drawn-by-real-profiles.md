# 0070. Walls drawn by profiles of real walls

- Status: proposed by the author, 2026-12-25; the profiles being collected (runs/wall_columns.json, not in git), nothing
  in the generator. Not settled: how a hatch and other patterns along a wall are carried (a patch, not a profile); the
  corners, the T-joints and the wall ends; the coin a wall or a plan; whether the brush is one drawing a plan as the windows'.
- Date: 2026-12-25

## Context

The windows drawn by profiles of real windows (ADR 0069) took, at its 50th epoch, a commercial plan's glazed facade
whole that the builds before found late, by luck, or by halves. The walls are drawn by formulas still: a fill of one
tone, outlines, hatches, grey and hollow walls. The author: "the perfect solid of a fill is a lie to the network".

Measured on the real train and val drawings labelled by hand (7055 wall labels, 5603 straight ones across the middle
half, at the network's input; the test set left out): thickness 3 px at the 10th percentile, 6 at the median, 12 at the
90th; the inside black in 0.64 of them, grey in 0.34, light or hollow in 0.02; flat inside (a range under 15 levels)
in 3339 of 5603 -- the rest carry outlines, soft or light edge rows, lines inside; patterned along (a hatch, a texture)
in 0.026.

## Decision (proposed)

The plain walls are drawn as before, no formulas needed (black, grey in a frame, grey); beside them the real
analogues, the profiles, by a coin -- every other time (the author, 2026-12-25: "simple walls we draw as before, we
also have the human analogues, which we let through every other time by a coin"; ~~black and grey framed walls as
before, the profiles for the rest alone~~, the same day). Of the 5603 straight real walls: black 0.58, grey in a frame
0.12, grey with no frame 0.07, under 3 px 0.03, the rest 0.20 -- soft or light edge rows, lines inside, hollow,
patterned.

A profile (the author, 2026-12-25: so named instead of "a column"): the tones across a wall or a window, face to face,
an intensity profile across it. The file names and the switch in the code (window_columns.json, WIN_COLUMNS) keep the
old word until the generator is next touched; v200 trains on them.

With the real train and val drawings, the author's example of 2026-12-25 (dark grey walls in a thin dark outline, soft
edges: "walls a pattern cries for"): 31 profiles of the walls found on it by v199, the paper rows at their edges cut.

Collect the walls as the windows were collected: a profile across every straight wall, face to face, the median along
its middle half, and with it a patch of the wall two thicknesses long from its middle, for the patterns a profile loses.
The brush itself, its rules and its place in the generator are decided after the profiles are looked at, unhurried
(the author: "we gather the profiles for the walls slowly").

## Rejected

Nothing yet.
