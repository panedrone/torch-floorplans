# 0027. A subtype is developed with the author: its description first, then its examples one at a time

- Status: proposed (the author, 2026-12-15: "we record my proposal as an ADR for now"). Amended 2026-12-17 (the author): the examples are
  shown worst first, the vicious borderline cases before the plain ones (step 2). Not closed: not yet applied to
  any subtype; the subtypes and rules written before it (below) not yet gone through this way.
- Date: 2026-12-15

## Context

Until now the author's instruction about what the generator draws went straight into the spec and from there into
the code, in one pass. Every place the instruction did not settle was filled by a guess, and the guess went into
the spec as if it had come from real drawings. Such a guess surfaced only later, as a wrong picture or a wrong label,
and finding where the spec had been guessed took the author far longer than the question would have.

The case that made it plain (2026-12-15): window type 4. The author's correction ("three of these labels are wrong")
was carried into a new definition of type 4 written from the generator's code, and a sentence that the generator
"draws no type 4" taken from a stale code comment, while the base specs already described type 4 as the window sunk
into the gap. The author: "type 4 is a fall into the opening; with a sill at the wall's level there is no talk of a
fall, that is type 3". The descriptions of the subtypes, what each is and what tells it from the others, were
missing above their tables altogether.

## Decision

The author's (2026-12-15). A subtype of anything the generator draws is developed in this order, each step approved by
the author before the next:

1. **Its description in words**: what the subtype is and what tells it from the others. This is the text above its
   table of originals in the spec. Nothing else of the subtype is written until the author approves it.
2. **Its examples**: the originals for its table are found by me (real drawings first) and shown to the author one
   at a time, a crop bare and labelled, for a yes or a no. The author: "better I click through 100 examples with my
   eyes and point out the mistakes at once".
   The examples are shown worst first (the author, 2026-12-17): the especially vicious borderline cases -- the ones
   nearest another class or another subtype, the thinnest wall, the palest lines, the look that is half one thing
   and half another -- come before the plain ones. The border is where the subtype is decided; the plain examples
   add little once it is settled.
3. **The spec's rows** from the approved description and examples, then **the code**.

Each approved change goes through at once, while it is fresh (the author, 2026-12-15): the spec edited, the generator
edited, and the generator run straight away on a few plans, its pictures (bare and labelled) handed to the author for
review. Nothing waits to be gathered into a batch. While a build draws its set from the generator's files, the
generator is edited in a copy and brought into the tree once the set is drawn: a file changed under a running build
would draw part of its set by the new rule.

The pictures for that review are not searched for in plans (the author, 2026-12-16). A subtype, once its code is
written, gets small scenes of its own: one object of the subtype in a piece of wall, drawn by the generator's own
functions, its label beside it, everything else the plan would deal (the wall's thickness and tone, the look) drawn
at random, a new set each run. `tools/training/generator/common/subtype_sheet.py <subtype>` draws a sheet of them, each scene bare and
labelled. Unlike the stand (`tools/training/generator/common/stand.py`), whose cases are fixed and frozen as references, the sheet is for the
eye only and is never approved. The case that called for it: the mush windows, whose first code was looked at in
whole plans and drew sharp lines in the walls' fill where the author asked for mush.

Along with it:

- A spec is never restored from the code. The code may be wrong; the base specs and the author's word come first.
- A rule I come up with on my own (to pass an audit, to keep two drawn things apart) is shown to the author in plain
  words, with the crop that called for it, before it goes into the spec.
- A question is asked where the instruction leaves a choice open, rather than the choice being made and written down.

## Alternatives rejected

- **The instruction turned into a whole spec and code at once** (the way until now): fast per turn, but it writes
  half a spec made of guesses, which then breeds half the code; the author spends weeks finding the guesses.
- **The author writes the descriptions himself**: the finding of examples and the wording stay mine; what the author
  gives is the approval of each, quick to give by eye.

## What it applies to first

- The window types, the subtypes of the sliding doors and every other subtype table: a description above each, to be
  approved by the author, and the examples in each table gone through one at a time.
- Three rules written into the spec on my own on 2026-12-15 to pass the audit of the `v101.5` check plans: the room
  names kept off the strip of a thin leaf slid open; no line along the outer face (R69) on a wall whose window has its
  sill box on the outer face; a sill box drawn on clean paper or an even floor alone. They are in the `v101.5` build
  and wait for the author's yes or no, one at a time.
