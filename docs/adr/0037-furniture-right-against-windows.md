# 0037. Furniture right against the windows, inside and outside

- Status: accepted by the author, 2026-12-17, in the generator since v101.21. Not closed: the cause is a
  supposition, not measured. v101.21 changed three other things beside it (below), and the windows' audit swings by
  seed; nothing yet tells which change found the windows.
- Date: 2026-12-17

## Context

On the real plan `2_png` some windows went missing from build to build. One measured with v101.18: the window of the
master bedroom has the same profile as the window of the living room, which was found. What differs is round it:
the bedside tables and the head of the bed stand right against its inner face, along the whole window. The generator
had put pieces at windows before (R53): a toilet inside small windows, and a piece outside with a strip of paper
between. It never put one flush against a face.

## Decision

The author, 2026-12-17: press the windows with furniture harder, "right against them, from the street side too, not
only furniture but any piece, on top of what there is".

Since v101.21 (spec_simulator_furniture, R53; `AT_WIN_FLUSH`, `AT_WIN_FLUSH_ALONG`, `AT_WIN_FLUSH_TRIES`): on each side
of a window of an outer wall, inside and outside apart, 0.3 of them get a piece of any furniture the plan draws, right
against the face, no paper between, 0.9-1.4 of the window long. Where there is no free paper, another piece, length
and place are tried, up to 8 times. The old pieces of R53 stay.

## Result

The checkpoint e200 of v101.21 on `2_png`: the author, 2026-12-17, "here for the first time in history a hundred
percent" (18 windows, 11 doors found). The windows alone had all been found once before, by v101.19 at e140 (the
author's word of the same day). The author supposes it is the furniture pressed against the windows.

![2_png: the drawing and what v101.21 e200 found](img/0037-2png-every-window.webp)

What else v101.21 differs by from the builds before it, so the supposition is not proven:

- 20 000 plans (10 000 in v101.20, 5 000 in v101.18-19), docs/adr/0022;
- the label of a window with a sill box is a rectangle by the gap (spec_simulator_windows, 2026-12-17);
- windows' labels not grown into the walls since v101.20 (docs/adr/0029).

To make it a fact: the same build without `AT_WIN_FLUSH` (set to 0), or with another seed, on `2_png`.
