# 0012. A garage front is not a window

- Status: accepted by the author (2026-12-03), implemented (`synth_plans.py --p-garage`); the rule that told a bay
  from a window by its width was wrong and is replaced (below, same day). Not closed: the corrected rule is in data
  v34 (`--p-garage 0.35`), v34s3 training, not measured; v33s3 e050, trained with the first rule, still finds windows there
- Date: 2026-12-03

## Context

v31s3m e050 on a real plan (`2.jpeg` of the viewer pool, a "3 car garage"): windows found on the garage front. What
is drawn there: wide gaps in the outer wall between short piers, and in each gap one thin line along a face of the
wall -- the overhead door. The generator had nothing like it; its nearest drawing is the "one line" window (0001,
row 2: one line along the axis of a gap), and since `--gap-balance` an empty outer gap, never wider than a window and
never with a line.

## Decision

A garage front is drawn and **not labelled** (the author: such false windows go into the synthetic data as negative
examples). `add_garage_front()`, in `--p-garage` of the plans (v32: 0.15), before the other openings are placed so
that they go around it:
- 1..3 bays in a straight outer wall, each 0.18-0.30 of the image side wide, piers of 1-2.5 wall thicknesses
  between them (the piers are ordinary labelled wall pieces);
- one look per front: a thin line along the outer or the inner face of every bay, or (1 in 5) nothing.

What tells it from a window is the shape, as 0001 demands: ~~a bay is wider than any window the generator draws
(>= 0.18 against <= 0.17 of the side), and~~ its line runs along a face, a window's single line along the axis
(the width rule: see the correction below).

## Corrected the same day: the width does not tell (2026-12-03)

v33s3 e050 -- trained on data with these fronts in 15% of the plans -- still marks the real garages: on `2.jpeg` a
window (0.75) on the left bay, on `3.jpeg` a `door-s` (0.59) over the whole front and a window (0.41) on its right
half. Measured on the model input, the real bays are 0.09-0.12 of the side wide: window size. ~~A bay is wider than
any window the generator draws (>= 0.18 against <= 0.17 of the side)~~ -- the generator's bays were twice as wide as
the real ones, so the network never saw the real case. And they were few: about 0.3 bays a plan against 9 windows.

Now:
- bays 0.08-0.30 of the side: the width tells nothing any more;
- what tells is the line alone: along a FACE of the wall for a garage door, along the AXIS for a "one line" window
  (0001) -- and only walls thick enough to show the difference get a front (`GARAGE_T`, 7 px x PX; on a thinner
  wall a face and the axis are the same pixels, and the same drawing would carry two labels);
- with the fronts on, 3 in 10 of the empty outer gaps of `--gap-balance` on thick walls carry the face line too:
  about 2 such gaps a plan (801 in 400 plans against 3 500 windows).

Not covered, more than before: a real window drawn as one line along a face of a thick wall is now taught as "not a
window". Whether one line on a face against one line on the axis is a difference the network can hold is not known.

## Rejected

- Cutting the real garage out as a negative piece (0008): it is a part of the outer wall; pasted into a room it
  loses exactly what makes it a garage front -- the wall it sits in.
- A class of its own ("garage door"): the client has no use for it, and a seventh class is what 0010 just removed.
- Labelling it `door-s` / `opening`: nothing is known to slide or to be open there; 0001 does not guess.

## Not covered

- The line between "wide" and "window" is one number (0.18 of the side). A real window wall wider than that, drawn
  with one line along a face, would now be taught as "not a window". None seen so far.
- Garage doors drawn dashed: a dashed line in a gap is an `opening` by 0001; not drawn here.

See also [0001](0001-classes.md), [0008](0008-synthetic-debug-loop.md).
