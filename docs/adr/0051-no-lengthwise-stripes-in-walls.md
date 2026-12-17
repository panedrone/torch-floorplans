# 0051. No lengthwise stripes in the walls

- Status: decided by the author, 2026-12-17, in the code the same day (below). Not closed: not in a build yet; whether
  the walls taken for windows go away, to be seen on the pool plans after the first build without the stripes.
- Date: 2026-12-17

## Context

v101.23 e190 on the pool plan `commercial-building-eletrical-plan.jpg` (an office floor, 800 x 600, plain black
walls): long stretches of the outer walls taken for windows -- most of the top wall and the right end of the bottom
one -- while the plan's inner walls come out thin and broken.

![v101.23 e190 on the office plan: the black outer walls taken for windows over long stretches](img/0051-walls-as-windows-commercial-v101.23-e190.webp)

What teaches it: R95 (spec_simulator_walls) stripes the grey and grey-framed walls in two thirds of the plans, a
third of them lengthwise -- dark and light stripes 3-7 px apart running along the wall, from barely seen to as dark
as a window's lines. A wall striped along is, at the network's input, the lines of a window over the whole wall: the
same picture labelled `wall` here and `window` in a gap.

## Decision

The author, 2026-12-17: the lengthwise stripes go, at once. `STRIPE_KIND_W` (1, 0, 1): half the plans keep their
grey walls smooth, half stripe them at 45 degrees (R95's other kind, kept); none along the wall. The stand cases of
the lengthwise stripes (`stripes_along`, `stripes_along_tilted`) out; the code of the kind kept, its micro-scene
tests kept for the function.
