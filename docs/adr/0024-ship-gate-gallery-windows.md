# 0024. The shipped weights keep the outer windows of the gallery plan

- Status: accepted by the author (2026-12-14), implemented (`tools/ship.py`: `gate()` before the copy). Not closed:
  no weights pass it yet -- those of `v113` (shipped) lose 3 of its 8 places (below), the first run with the windows thicker than
  the gap (`v127`, `spec_simulator_windows.md`) is not trained; the two walls next to the lost windows are in the gate
  with no rule of the generator behind them (whether they come back with the windows is not measured).
- Date: 2026-12-14

## Context

On the gallery plan `preds_web_demo/commons/2_png_jpg.rf.a8e43ce407f25bfd5f336ba2346ab603.jpg` (640 x 640) the weights
of `v113` (`7dad87c`) lost outer windows and walls that those of `v101` (`ee8b4b5`) found, at a score of 0.5: the
window right of the Master Bedroom (0.86 -> taken for a wall at 0.39), the wall above it (0.66 -> 0.39), the top wall
of Bedroom 1 (0.76 -> a third of it), the window left of Bedroom 1 (0.84 -> 0.26), the two windows of the WC/sh on
the left (0.90 / 0.93 -> taken for a wall). The code was ruled out: the code of `v113` with the weights of `v101`
gives the old picture. About half of what `v113` found less on that plan were errors of `v101` it corrected; the six
places above are the real losses. Their windows are drawn thicker than the gap; the generator answered with that
subtype (`spec_simulator_windows.md`, T01-T04).

## Decision

`tools/ship.py` runs the network of the checkpoint on that plan before it copies anything (the GPU when there is
one: it runs at the end of a training, when the GPU is free). Each of the eight places, a box `(x, y, w, h)` in the
plan's pixels, must be covered by the objects of its class (score 0.5 and up, their polygons filled) over 0.7 of the
box at least:

- window `(135, 15, 70, 8)` (T01), window `(625, 78, 7, 83)` (T02), window `(78, 113, 7, 57)` (T03), window
  `(95, 188, 7, 38)` (T04), window `(95, 243, 8, 43)`;
- the walls next to them: `(78, 15, 56, 8)` and `(205, 15, 51, 8)` either side of T01, `(625, 16, 8, 63)` above T02
  (kept apart from its window: a wall that swallows the window loses both places).

A checkpoint that loses one of them is not shipped: `weights/r50v2_1024.pt` and the "keep" run stay as they were,
and the log names each place lost with what covers it. What goes to GitHub is the shipped file, so weights that
fail the gate never go there.

## Alternatives rejected

- **A unit test on the shipped weights** (`tests/test_shipped_windows.py`, proposed by a second session): it runs a
  network in the tests, and it fails on the weights shipped now; it would have to be kept out of the usual run, so
  it would check nothing when it matters. The gate stands where the weights change.
- **The share of the window types moved back towards `v101`** (type 4 0.22 -> 0.32, type 5 0.24 -> 0.14), proposed
  with it: the shares are counted on the originals; moving them to make one plan pass is tuning a knob.
- **The label of the generator face to face, as the hand labels of the plan**: the author, the same day, the label
  follows the part past the face (`spec_simulator_windows.md`).

## Measured

2026-12-14, on the CPU: the shipped weights (`v113`) lose 2 of the 6 places -- the window right of the Master
Bedroom (0% covered) and the window left of Bedroom 1 (0%, 4% taken for a wall); the WC/sh windows and the two walls
are kept at this score and share. `v126` e030 (an early epoch, still training) loses all 6.

## Amendments

- 2026-12-14: the "top wall of Bedroom 1" `(78, 15, 178, 8)` of the note was a wall, a window (T01) and a wall: the
  place asked the network to take T01 for a wall (found by the second session on the pixels: the walls about 110,
  the band about 180 with joints about 150). It is now three places. A window of a grey wall drawn nearly in the
  wall's tone was proposed with it and not taken: on this plan the band stands 50-70 levels over the wall, inside the
  rule of the merged lines (`spec_simulator_windows.md`).
  Measured again on the CPU with the eight places: `v113` loses 3 -- T01 (0%, 88% taken for a wall), T02 (0%), T03
  (0%); `v126` e030 loses 6, T01 kept at 62%, the walls either side of it kept.
