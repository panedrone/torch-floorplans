# 0043. Wall brushes and window brushes: what fits is reckoned at design time, not while drawing

- Status: proposed by the author, 2026-12-17. In code: sliding doors and openings by their brushes (the leaves on
  a face withdrawn 2026-12-18, ADR 0046); windows,
  2026-12-18, by the cleaned table of window looks, one look a plan kept, no throw again; the walls' thicknesses by the
  sheet's dictionary (whole px at the input, the outer ones a row that holds the windows); the lines' tone thrown once
  among the offsets the walls' tones allow. 2026-12-18: the sliders' "halves" brush (two 1-2 px leaves about the
  wall's axis, walls from 5 px) gives thin walls of 3-9 px their sliders; a one-line "thread" brush withdrawn the same
  day (one line in a gap is the garage gate's). Built and shipped in v101.34 (real test poly AP50 of sliders 0.30, was
  0.20 in v101.32; 38 sliders in the test). Not closed: light grey walls no offset holds stay without windows (0.5-2%
  of the plans); walls under 5 px take no slider; one look a wall brush, decided below, withdrawn from the code with
  the other line's window commits. **2026-12-22: the table of window looks was reckoned by limits, not measured on
  real drawings; none of these limits is the author's -- they were set in the code by the assistant's sessions** -- two lines only in walls under 6 px, the paper between lines at most three line widths (ADR 0026,
  lines drawn heavy in thick walls), type 2 left out of a wall three lines fit (ADR 0041), the table's top at 28 px;
  the scenes checked on 2026-12-20 were drawn inside the same limits, so thick walls without types 2 and 3 never
  showed. Measured on the real windows that day (spec_simulator_windows_from_pictures, The looks by the wall's
  thickness): the paper between two lines 15 px at most, between three 17 px, windows up to 46 px; the table reckoned
  again by these, its top at 46 px.
- Date: 2026-12-17

## Context

Every window today is fitted to its wall while the plan is drawn: the plan's look is thrown, then reckoned against
every wall over every way the wall may land on the pixels (`window_in()`, `_lays()`, `_reckon()`), and thrown again
when too few walls hold it (ADR 0041). The same day showed what that costs: windows drawn as dark bars (ADR 0040,
lines 2 px apart off the grid), walls of 6-9 px at the input that no look held, eight approved stand cases that
stopped fitting when one step changed, and plans with no window at all.

## The proposal (the author, 2026-12-17)

For each wall thickness the window looks that fit it without losing what tells them apart can be chosen at once --
at design time, not while generating -- and a coin thrown only over that small set.

- **Wall brushes**: a small set made from the specs -- a wall's thickness at the network's input, its style and
  tone.
- **Window brushes**: the window looks, with their constructive parts -- the frames at the ends and between the
  panes. A post of wall between two windows is no frame but a wall of its own, as is a partition across the whole
  width of the window's label.
- A table: each wall brush a key, its value the window brushes that fit it. Reckoned in advance, covered by a test,
  grown or cut when a spec changes.
- A drawing may hold more than one wall brush -- two, say -- each with its own windows.
- The keys do not clamp the walls to fixed thicknesses: a brush the coin chose is scaled by a random multiplier
  within bounds reckoned in advance, and the window brush drawn is scaled with it.

Why (the author, 2026-12-17, on v101.22 finding every window of `2_png` at e060, the dark windows of ADR 0040 his
main suspect): the brushes settle such problems for good, because only a unit test guards them -- every pair of a wall brush and a window brush checked before a plan is drawn, not found broken in a build.

## Review of the proposal (asked for by the author, 2026-12-17)

For: it moves the question "does this window fit this wall" from a run, where it fails silently (a plan without
windows, a dark bar), to a table a test checks once for every pair. The runtime machinery that fits a look to a wall
over every way it may land on the pixels goes, and with it the rethrows.

What the table has to hold so that it does not lie:

- **The key is the wall at the network's input, in its pixels**, not as drawn: the same wall comes to the input
  thinner or thicker by the sheet's scale, its hair 1 or 2 px wide, its lines on the input's grid or off it (a big
  sheet, a turned one). Either the brush is defined at the input and the drawing keeps it (lines laid in the input's
  pixels), or the key carries the grid and the hair too.
- **The multiplier's bounds are per pair**, not per wall brush: the window brush must stay distinct at both ends of
  the range (the paper between its lines white, ADR 0040).
- **The wall's tone is part of the key**: whether a window reads against its wall depends on the wall's grey as much
  as on its thickness (the mush windows of grey walls, the pale windows).
- **Two wall brushes on one drawing mean two window looks on it.** That reverses "One look of windows a plan"
  (v101.21) unless the outer walls share one brush.

## Decided, 2026-12-17

The author: two window looks on one drawing are allowed where it holds two wall brushes -- one look a wall brush.
"One look of windows a plan" (v101.21) becomes one look of windows a wall brush once the brushes are in the code.

## The opening on the axis in any wall, 2026-12-18

The opening brushes had a single dashed line on the axis in thin walls only: read off the 90 kept real openings, not
the author's word, against his "both positions" of 2026-12-13. On 2.jpeg (v101.27 e200) a single dashed line on the
axis of a thick wall between two piers went unfound. The author: the limit off; the axis line in any wall.
