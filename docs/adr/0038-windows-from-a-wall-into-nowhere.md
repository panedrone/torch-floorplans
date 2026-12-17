# 0038. Windows that run from a wall into nowhere

- Status: proposed by the author, 2026-12-17. Nothing in the generator, the spec or the stands changed yet. Not
  closed: what in the data teaches it, not looked for; the rule below to be written into the spec of the windows; a
  build to compare.
- Date: 2026-12-17

## Context

Two real plans, v101.21 at e200 and e190. On each the network finds a window that leans on a wall or a post at one end
at most and runs into nowhere at the other.

1. `2_png`, e200: under the library, the front veranda's rail -- two thin lines from the wall's corner down to a small
   post. Found as a window from the corner to the post, the post as a piece of wall.
2. A plan with a garage, e190: the carport's outline -- two thin lines with a small black post on them. Found as a
   window that starts in the air and ends on the post, nothing at the other end.

![2_png: the drawing and what e200 found](img/0038-2png-window-into-nowhere.webp)

![the plan with a garage: the drawing and what e190 found](img/0038-garage-window-into-nowhere.webp)

![the two windows close: the drawing on the left, what was found on the right](img/0038-into-nowhere-zoom.png)

## Decision (proposed)

A window is a gap in a wall: it stands between two jambs of the wall, a wall on either side of it. Two parallel thin
lines with nothing at an end, or with a lone post there, are no window, however much they look like its lines.

## Suspects, not looked into yet

- The windows through posts (spec_simulator_windows: the box across the wall withdrawn on 2026-12-15, a window either
  side of a post): a post standing in a line of windows teaches that a window may lean on a post.
- Two thin parallel lines on the paper with nothing labelled on them -- rails, outlines of a carport, terraces -- may
  be too rare in the data, so that two thin lines read as a window wherever they are.
