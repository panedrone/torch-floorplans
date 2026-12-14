# 0007. Debugging the synthetic data on synthetic data

- Status: accepted by the author, implemented (`tools/synth_errors.py`); every fault it found so far is a rule or a
  share of [0006](0006-synthetic-set.md) or a fixed bug of the generator. Not closed: four glitches of the first pass
  (pillars under text, wall slivers, thin 45-degree walls, doors under text) are not decided; the checker that parses
  predictions for contradictions of a drawing's syntax does not exist; the set size of 2 000 plans was a default, not
  a measurement.
- Date: 2026-12-04

## Context

Every synthetic version fixed one glitch and showed the next (dimension chains as walls, thresholds as windows, an
empty gap as a window or a door), each found by the author by eye on a real plan. Real plans are few -- the reason
the synthetic data exists -- and no small real set holds these cases ([0005](0005-judging-checkpoints.md)). Ten
thousand synthetic plans multiply the habits of the generator, good and bad alike.

## Decision

The author: debug the synthetic data on synthetic data.

- A checkpoint predicts a synthetic validation set drawn by the same generator, whose truth is known. Every label
  and every prediction are matched (`tools/synth_errors.py`): misses, made-up objects, confusions, crops to look at.
- Every glitch is looked at and decided one by one. Either the generator labels it (a label was missing or
  inconsistent), or it draws unlabelled look-alikes of it, or it was a bug of the generator and is fixed.
- A contradiction of the drawing's syntax -- the same drawing labelled one way here and left unlabelled there -- ends
  as a new or changed rule in 0006, never as a patch in the Python alone.
- The aim is labels and predictions in full agreement on a small, dense set: quality, not quantity (the author).

What the loop cannot see: anything the generator never draws (it is absent from the validation set too). That is
still found on real plans by eye; the question is then "who taught it this", answered by probing the drawing and
counting the same shape in the training set, and the answer becomes a rule of 0006 as well (R16-R25 came that way;
their findings are logged in 0006).

## Found, and what each became

The first pass (v28s3 e200 on 300 validation plans): of 7275 labelled walls 28 missed and 117 made up; the other
classes (2390 windows, 1028 doors of three kinds, 689 openings) had at most 15 confused and 16 made up each. The
later passes and probes found:

| fault | how it showed | became |
|---|---|---|
| a square outline is both a hollow pillar (labelled wall) and a furniture box (unlabelled) | 86 of the 117 made-up walls | pillars are never hollow (0006 recipe); a square outline is furniture |
| an empty gap in a wall read as a window or a door | the author, on real plans | empty gaps as many as labelled ones in the inner walls (0006 recipe; 0.75 of them at least since the sliding doors as many as the windows, 2026-12-12, the walls' spec); an inner one may get a threshold line; ~~in the outer walls too, apart~~ none in the outer walls since 2026-12-12 (the author: houses, not caves; the plan's spec) |
| every class has look-alikes the set never contrasts | counted per class: e.g. door2 155 labels against 6 look-alikes | every class topped up with unlabelled look-alikes to its number of labels; door and window phantoms drawn by the class's own function on an invisible wall (0006 recipe) |
| slanted text outlined as walls | v30s3 e010: about 14 words of slanted notes on one plan | slanted text in 0.35 of the plans, Cyrillic in 0.3 (0006 recipe; later R21 for Eastern scripts) |
| dimension chains inside the outer walls, showing in gaps as a line along the gap (a window) | second pass, made-up windows | a bug: `dimensions()` now measures from the outer face; ink inside the outer wall band in 92 of 150 plans before, 1 after |
| pasted pieces 4 px from a wall | second pass, made-up objects | a bug: kept 12 px (x PX) off every wall; nearer than 6 px: 3% before, 0% after |
| filled furniture in the walls' own tone; grey walls dropped, a small closet first | see below | the furniture rules R1-R14 of 0006 (R2 the fill rare and lighter than every wall tone by 40, R11 the line tone, R14 the floors) |

The sets made before a bug was fixed are not reproduced by the generator any more.

### Grey walls lost to filled furniture (2026-12-04)

The author, on v39d1: the further it trains, the more furniture it adds as walls on clean plans of the viewer pool
and the more real walls it drops. Both plans probed (example4, example5) have walls of one solid grey (126 on
white), so the wall ink is its own ground truth. Share of the wall ink covered by found walls / found walls off the
ink, at e060:

| the drawing | example4 | example5 |
|---|---|---|
| as is | 92.0% / 12.5% | 94.4% / 29.5% |
| walls repainted black | 98.9% / 7.7% | 97.8% / 15.0% |
| walls repainted hollow | 86.1% / 11.2% | 99.8% / 16.7% |
| plan shrunk x0.5 on the same canvas | 95.8% / 3.0% | 90.1% / 23.0% |

Black walls bring the closet back whole; shrinking does not. It is the tone. In the training set (300 plans of
v39) a plan has 44 walls and 27 unlabelled wall-thick shapes darker than the paper; in the tone of the plan's own
walls, 15.1 a plan when the walls are grey and 1.0 when they are black -- filled furniture (stoves, sofas, a
fireplace framed exactly as a grey-framed wall) and lone thick grey strokes. So a black fill is "a wall" 44 times against 1, a grey fill 44 against 15.

## Rejected

- Keeping the hunt on real plans only (the viewer pool): one glitch per look, and it mixes in the
  factors of the real plans the synthetic data is meant to replace.
- "The shape tells furniture from a wall, not the tone" (the first answer to the filled furniture, any tone from
  white to wall-dark): closed by the grey-wall probe above; replaced by R2 / R11 / R14.
- A set of 10 000 plans: the author, quality over quantity; 2 000 (+ 300 validation) taken, later 4 000.

## Consequences

- The generator changes with every fault found; old sets are not reproducible by switches (0006).
- The loop needs a validation set drawn by the current generator for every new data version.
