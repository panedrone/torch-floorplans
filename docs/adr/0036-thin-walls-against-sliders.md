# 0036. Thin walls against sliding doors: a hair line is neither

- Status: proposed by the author, 2026-12-17. Nothing in the generator, the spec or the stands changed yet. Not
  closed: what teaches the network a wall of a hair line to be found and taken out; the thin leaf slid open (subtype
  7 of the sliding doors) to be weighed against the rule below; a build to compare.
- Date: 2026-12-17

## Context

The checkpoint e190 of v101.21 on a real commercial plan, `commercial-building-eletrical-plan.jpg`. At the bottom, in
the kitchen, the network finds two thin stubs of wall (blue). They are the side lines of the kitchen cabinets: hair
lines, the one on the left from the outer wall up, the one on the right from the outer wall up to the middle of the
room and no further.

![the plan and what e190 found on it](img/0036-thin-walls-and-sliders.webp)

![the two stubs: the drawing on the left, the walls found on the right](img/0036-thin-walls-and-sliders-zoom.png)

The author, 2026-12-17: here walls and sliding doors compete. Something in the data teaches the network three wrong
things at once:

1. That walls come this thin, while the network finds the walls of normal thickness only so-so.
2. That such a thickness is real. It is unreal even for a sliding door.
3. That a thing of that thickness may hang in the air by one end. A sliding door by its very meaning cannot. Here one
   end leans on the wall, which is fine; the other runs almost into nowhere.

## What in the generator today draws such things

These are suspects found in the code and the specs; none is measured yet.

- The thin leaf slid open (spec_simulator_sliding_doors, subtype 7, 0.15 of the plans with sliding doors): one leaf,
  a thin grey line 1.5-2.5 px at the network's input, along one face of the wall, starting beside one jamb and running
  over 0.5-0.85 of the gap. The rest of the gap, a third at least, is left open. One end leans on the wall's end; the
  other ends in the middle of the gap, in the air. This is the one look in the data that is a hair line, labelled,
  with a free end.
- The dense plans (`plan.py`, `dense`): inner walls down to 2.5 px in canvas pixels, labelled as walls. With a dark
  enough ink they are close to a hair line.

## Decision (proposed)

A line as thin as a hair line is neither a wall nor a sliding door's leaf in the data. A labelled thing has a
thickness a real drawing gives it; and a sliding door's leaf leans on the wall at both ends of its track, never
ending in the air.

## Not decided yet

- Whether subtype 7 is taken out, or redrawn so that its leaf is thicker and its free end meets something.
- The least thickness of a labelled wall at the network's input.
- How to measure it: the stubs on this plan before and after.
