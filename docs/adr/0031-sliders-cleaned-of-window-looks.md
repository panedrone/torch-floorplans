# 0031. The sliding doors: a milestone of going back and forth, the cleaning of 2026-12-15 and what it cost

- Status: accepted 2026-12-15 (the author), written down 2026-12-16 with its result as a milestone of the swings
  between "more sliders" and "sliders that kill windows". Not closed: the sliding doors fell build by build after the
  cleaning; what to bring back is not decided. The labels of [0029](0029-gap-labels-take-the-wall-ends.md) (R102)
  come first.
- Date: 2026-12-15; the result 2026-12-16

## Context

A sliding door and a window are both lines in a gap. Every widening of the sliding doors cost windows, every
narrowing cost sliding doors. The swings, from the simulator's changelog (spec_simulator_changelog.md, dates as
written there):

1. **2026-12-08, the label, three times in a week:** the leaves (R58, data v75), the whole gap (R64, data v79), the
   band of the snake (R67, shipped with v84). A pale frame across the gap: on, off, on (`SLIDE_FRAME`).
2. **2026-12-10, every look taken:** six subtypes from 93 real sliding doors (the snake, the stepped line, a line with
   a mark, the symmetric, on the face, the pocket); the author: "take all".
3. **2026-12-12, as many as windows:** "give sliding doors to every drawing, as many as the windows on it", half in the
   outer walls (`balance_sliders()`). v112's set had 5.7 sliding doors a plan against 3.7 windows; v112 lost windows on
   the real plans or called them sliding doors. Back the same day: counted against the windows left, 0.1 outside, the
   pale frame withdrawn (it was a window's drawing).
4. **2026-12-13, the first cleaning (the base line):** a line with a mark, the leaves of hair lines, the symmetric, the
   face and the pocket withdrawn; a dozen originals moved to "Not sliding doors" ("killers of windows", "the very
   example that will delete walls"); a wall too thin for two tracks of 4 px gets no sliding door (`slide_fits()`).
5. **2026-12-14, back to v101:** the drawing and placement of v101 restored, `slide_fits()` removed. Why: the ported
   doors fitted only walls of 11 px and more, 0.27 a plan.
6. **2026-12-15, after v101.2:** a line with a mark withdrawn again (windows with a post taken for sliding doors); the
   hair-line leaves kept ("the author looked at them drawn alone and called every one a sliding door").
7. **2026-12-15, the second cleaning, this ADR's decision** ("examples of sliders that kill windows"): about thirty
   crops out of the spec (S06, S16, S126 ... Q6; then S36, S84, S113, S87, S63); no hair-line leaves, no frame of
   the faces; the tracks a leaf of paper apart, a leaf 3 px at least, an empty outline under 4 px filled grey, the
   stepped line a bar a leaf wide; **no sliding door in a wall under 11 px at the network's input** (`slide_fits()`
   back, the limit step 5 took away); the rule "a generated slider must not look like a window or an opening, not
   even close", with its audit `tools/training/generator/doors/evaluate_sliding.py`. Then a thin leaf slid open added from two real plans.

## Decision

Step 7, the author's of 2026-12-15, stands in the generator now.

## Alternatives rejected

- Keeping the thin looks and teaching the difference by the surroundings: the author, on the crops -- they read as
  windows.

## Result

Poly AP50 of the sliding doors on the labelled real plans (test / val, eval_coco):

- v101.2 (steps 5-6, before the cleaning): 0.23 / 0.52;
- v101.4: 0.14 on test;
- v101.13: 0.12 / 0.30;
- v101.14: 0.07 / 0.24.

The author, 2026-12-16: at one point the sliding doors appeared on the real plans in numbers; after the cleaning they
went away. The windows did not lose by it (v101.13 against v101.2: 0.76 / 0.84, was 0.63 / 0.68): the cleaning
bought the windows and paid with the sliding doors -- the same trade as every step above, the other way round.

What may explain the fall, not measured one by one:

- the walls under 11 px get no sliding door at all (step 5 measured: 0.27 a plan left), and many real plans have
  thin walls: the network never sees a sliding door there;
- the thin looks taken out are the ones thin walls draw;
- the label: only the leaves, while the walls' labels say the same lines can be pieces of wall -- two answers for one
  picture (the author's reading, [0029](0029-gap-labels-take-the-wall-ends.md)).

The lesson the swings leave: a look is never taken out or put in by its crops alone; the change is measured on the
real plans for both classes it trades between, windows and sliding doors, before the next swing.
