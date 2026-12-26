# 0071. The step window is two windows, not one label over the whole step

- Status: decided by the author, 2026-12-25; the step brush off (WIN3_STEP, t3_step out of tools/training/generator/windows/window_brushes.json),
  its code kept; the two windows drawn by the pair of ADR 0069 (P_WIN_PAIR), ~~in the plans drawn by the profiles alone~~ in
  the plans of either kind, the profiles' and the formulas' (the author, 2026-12-25). Not closed: no build has trained
  without the step yet (v201 trains with it, its pair in the profiles' plans alone).
- Date: 2026-12-25

## Context

Type 3's step (the author, 2026-12-23, his crops of a narrow window and of a toilet's) drew a window whose middle line
is no line but a step: half the gap by one face, half by the other, a small dark square where they meet, a block at
each jamb; one label over the whole gap, as every window since 2026-12-21 ("always label the whole span as one
section").

On 2026-12-25 the author showed a crop of the same construction on a real drawing (a vertical window by a door): two
windows end to end, each three lines with its middle one by a face -- by one face in the one, by the other in the
other --, the squares at their ends. As one window the construction is skew across: its middle line runs by one face,
then jumps to the other, a zigzag -- "the whole lightning" -- which is what the sliding doors look like (two leaves on
two tracks, a bar stepping between them). A network taught to call the whole zigzag one window learns that a skew
thing across the wall is a window, against the sliding doors it must tell apart.

## Decision

The step is two windows: each labelled from its end to where they meet, each symmetric along itself (the pair of
ADR 0069: three lines, the middle one by a face, black squares inside at the ends, either face by a coin). The step
brush of the formulas, one label over the whole step, is off; its code stays.

## Rejected

- The step kept with two labels at the step: the same picture as the pair, two brushes for one construction.
- One label over the whole step (the step brush as it was): the zigzag passes for a sliding door.
