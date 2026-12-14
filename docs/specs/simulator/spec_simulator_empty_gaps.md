# Empty gaps: passages with nothing in them

Part of the [specification of the simulator](spec_simulator_principles.md). Split off on 2026-12-12 at the author's
word: "the gaps get a spec of their own; we do not label them, but they are an unconditional thing of nature, with
some of the properties of the doors and the sliding doors, the main one of which is: they may not be blocked." Drawn
by `tools/synth/plan.py` (`place_openings()`, `balance_empty()`, `trim_empty()`, `add_hall_passage()`); kept clear
by `passage_clearance()`; not labelled.

## The rules

**What an empty gap is.** A passage where the wall simply stops: nothing is drawn in the gap, no leaf, no line, no
dash. It is a real thing of every plan -- the way from a hall into a living room, between a kitchen and a dining
room -- and it is not labelled: the gap is background, its jambs are the ends of labelled wall.

**How it is told from its neighbours.** From an opening (labelled `opening`) by the dashed line an opening has
across its gap; from a window by the parallel lines a window has; from a door or a sliding door by the leaf, the
swing or the snake. What stands at an empty gap -- a threshold line of a floor, the mark of an entrance -- tells
nothing; what is in the gap does.

**Where and how many.** In the inner walls only, as many as the labelled gaps of the inner walls (0007: up to v29
a gap read as a window or a door wherever it stood). An outer wall has none (the author, 2026-12-12: "these are
drawings of houses, not of caves"): what leads outside is a door, a sliding door or a window; a loggia's open front
(R56, the windows' spec) and a garage front (the plan's spec) are what stays of an open outer wall. Where windows
become wall at the sheet's scale, the added empty gaps become wall too, no more of them than of the labelled.

**What may cover it.** Nothing but a stray inscription: in front of an empty gap, as of a sliding door and of an
opening, on both faces of its wall, a clearance as long as the gap and 0.6 of its length deep (1.6 thicknesses of
the wall at least) is kept free of the furniture, the look-alikes and the pieces at windows (R54) -- people walk
through it; in the chaos mode (ADR 0023) the junk may lie there, as a stray inscription may.
A passage whose clearance meets another wall or the swing of a door is not made: its wall goes on whole (the author,
2026-12-12: "the most forbidden blocking, by walls and by other labelled objects, in spite of the spec"); the same
for a sliding door and an opening.

**The details.**

- An inner empty gap may get a threshold line where two floors meet (the floors' spec); an outer one has none, as
  there are none.
- A short corridor may end in an empty passage, its walls with doors at its jambs (`add_hall_passage()`, v29, the
  plan's spec).
- A junction may stand alone between two doorless passages (R32, the plan's spec).
- The mark of an entrance stands at an outer door, never at a gap (R68, the doors' spec, since 2026-12-12).
- Two passages may face each other across a room or a corridor: a clearance in another clearance blocks nothing.
- An armchair may stand at a wall's end beside an empty gap, turned by an angle: 0.3 of the empty gaps try one (R22,
  the furniture's spec); not in the chaos mode (ADR 0023).

## Where the old rules went

| rules | paragraph |
|---|---|
| 0007 (empty gaps as many as labelled), R86's trimming | where and how many |
| R54 (passages kept clear), R22 (the armchair) | what may cover it |
| R68 (the entrance mark, in the doors' spec) | how it is told from its neighbours |

## The recipe

| what | share / value | from |
|---|---|---|
| empty gaps | in the inner walls as many unlabelled empty gaps as labelled ones; none in the outer walls (the author, 2026-12-12: houses, not caves; up to then outer and inner apart; the plan's spec, no hole to the street) (0.94 of them measured, the rest has no room; in the thick walls of the plans of window type 4 0.82-0.90, 2026-12-10; since as many sliding doors as windows, 0.79-0.91 over 60 plans of five seeds, 2026-12-12: the walls have no room for more, and the floor the tests hold is 0.75, the author's call of 2026-12-12 to keep the sliding doors and ease the empty gaps); never more: where windows become wall at the sheet's scale (R86), the added empty gaps become wall too | 0007 |
| empty passages and openings in the outer walls | none (the author, 2026-12-12); a loggia's front and a garage front as their rows | here |
| passages kept clear (R54) | in front of a sliding door, an opening, an empty passage, both faces: 0.6 of the gap deep (at least 1.6 wall thicknesses, at most 0.05 of the sheet) | R54 |

## The audit

(none yet: `tests/test_synth_invariants.py` holds the count and no hole to the street)
