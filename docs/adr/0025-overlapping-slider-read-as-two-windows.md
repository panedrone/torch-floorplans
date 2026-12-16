# 0025. A sliding door whose leaves overlap is read as two windows and a wall between them

- Status: proposed. Not closed: no way chosen (the author's), nothing in the generator, no measurement of how often
  the model makes this mistake on the real drawings.
- Date: 2026-12-15

## Context

The author's two screenshots of 2026-12-15: a sliding door of two thin leaves in a wall, the leaves overlapping in
the middle of the gap (the snake, subtype 1 of
[the sliding doors' spec](../specs/simulator/spec_simulator_sliding_doors.md)). The model reads it as two windows
with a piece of wall between them. What it sees:

- each leaf is a thin line (or two close lines) running along the middle of the wall from a jamb -- what a window
  is (R60: a lone leaf along the middle of a gap is a window);
- where the leaves overlap, their lines lie side by side and the ink doubles: a short dark block across the middle
  of the gap, as thick as the leaves together -- what the wall between two windows is (a pier, R69);
- the jambs at both ends are the wall's ends, as at a window.

So the only thing that tells the slider from a pair of windows is the overlap itself, and on these drawings it
looks like the pier. The generator draws this case (`SLIDE_OVER`: each leaf over the next by 0.06-0.15 of a leaf;
leaves 0.15-0.45 of the wall's thickness; the step between the tracks a leaf wide, the author's rule of
2026-12-15), and on the author's screenshots the leaves are thinner and the tracks closer than the generator lets them.
How often the real drawings draw a slider so is not counted.

## Options (none chosen)

- **Draw the real case more often.** Thin leaves on close tracks, the overlap a dark block in the middle, labelled
  as a sliding door: the model learns that a "pier" inside one gap with no break of the wall's faces is the overlap.
  Against: the step-is-seen rule of 2026-12-15 was made because two leaves 1 px apart read as a window's two lines.
- **Draw the windows' pier so it never looks like an overlap.** The pier between two windows (R69) always as the
  wall's full thickness and its ink, the faces running through; the overlap always thinner than the wall. The model
  then has a thickness to tell them by -- if the real drawings keep it (to be checked on the originals).
- **An audit row.** At the network's input: the overlap of a sliding door shorter than the wall's thickness and
  lighter than the wall, so that no slider of the set looks like a pier; and a crop sheet of the failing ones.

The originals of both kinds (sliders that overlap, windows with a pier between them) are to be put side by side
first, by the rule that every generator rule comes from the real drawings.
