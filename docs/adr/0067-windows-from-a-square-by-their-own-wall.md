# 0067. Windows from a square, by their own wall

- Status: decided by the author, 2026-12-24; trained in v198 and v199 (v199 with ADR 0068), v199 shipped and pushed
  2026-12-25 (the real test, poly AP50: overall 0.544 against v198 0.517, windows 0.75 against 0.66; v101.35 0.565,
  windows 0.72). Not closed: whether the even throw up to the most gives the real windows' mix (the real median is
  far below the middle of the range, below).
- Date: 2026-12-24

## Context

The author, 2026-12-24, on a real drawing of thick walls whose windows are nearly square: the generator never drew such
a window. A window's gap was at least two thicknesses of its wall (R79, `WIN_MIN_T` 2.0) and its length was thrown
from the deciles of the real windows, 2.0 to 20 thicknesses (R84, `WIN_LEN_T`).

Measured the same day on the 3216 windows of the internal real set (`real_internal/src`, all 409 drawings, the boxes
of their labels, px at the network's input; the thickness is the box's short side, the window's own wall):

- 13% of the windows are under 2 thicknesses of their wall, 7% under 1.5; in walls of 10 px and more the least is 1.0;
- the most, the 95th percentile of length over thickness, falls with the thickness: 23.4 at 4-6 px, 18.4 at 6-8 px,
  13.1 at 8-10 px, 12.1 at 10-13 px, 8.7 at 13-17 px, 6.9 at 17-22 px, 5.1 at 22-40 px (about 120-150 px long
  whatever the wall);
- the median: 9.2 thicknesses at 4-6 px, 4.3 at 10-13 px, 1.9 at 22-40 px.

## Decision

1. **The least window is a square**: its gap as long as its wall is thick (`WIN_MIN_T` 1.0; `GAP_MIN` of the window
   1.0 thickness and 12 px).
2. **Up to the most for that thickness, even between, no table of shares**: the length thrown even from one thickness
   to the most `WIN_MAX_T` gives a wall of that thickness at the network's input (the 95th percentiles above, straight
   between them, the ends kept past them).
3. **The thickness is the window's own wall**, the one it is cut in, never the thinner of two walls.

The rules and their numbers: spec_simulator_windows_from_pictures.md, "window lengths (R84)"; spec_simulator_plan.md,
`GAP_MIN`.

## Rejected

- **The least two thicknesses** (R79, `WIN_MIN_T` 2.0): no near-square window drawn at all, while 13% of the real
  ones are under two.
- **The real deciles** (`WIN_LEN_T`): a table of shares; the author asked for an even throw between the least and the
  most.
- **The thickness of the thinner, secondary wall** (as the doors once took theirs from the inner walls, `DOOR_T`,
  withdrawn in ADR 0062): a window in a thick wall would come out narrower than its wall -- a slit (the author: "else
  we will draw slits in the thick walls").
