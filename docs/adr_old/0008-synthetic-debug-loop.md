# 0008. Debugging the synthetic data on synthetic data

- Status: accepted by the author (2026-12-03). Not closed: the tool exists (`tools/synth_errors.py`), the first pass
  (v28s3 e200 on `val_v28`) is looked at; glitch 1 decided (`--pillars-filled`), 2-5 not; set size: 2 000 plans for v30 (a default, not measured);
  the filled furniture in the walls' own tone (the last section, 2026-12-04) -- found; the rules of drawing furniture are accepted in 0028 and the generator draws by them (data v40); `runs/r50v2_1024_v40d1` is training on it, the grey-wall probe is not repeated
- Date: 2026-12-03

## Context

Without the real (2024) plans in training every synthetic version fixed one glitch and showed the next (0007: the
stamp pool, dimension chains as walls, toned thresholds as windows, an empty gap as a window or a door), each found
by the author by eye on a real plan. The real plans are few -- the reason the synthetic data exists -- and the ruler
of 36 of them does not see these cases. Ten thousand synthetic plans multiply the habits of the generator, good and
bad alike.

## Decision

The author: debug the synthetic data on synthetic data, with no real plans in the loop.
- A checkpoint predicts a synthetic validation set made by the same generator; every label and every prediction are
  matched (`tools/synth_errors.py`): misses, fantasies, confusions, crops to look at.
- Every glitch is looked at and decided one by one: either the generator labels it (a label was missing or
  inconsistent) or it draws negative examples of it (as with the empty passages).
- The aim is labels and predictions in full agreement on a small, dense set; the set is limited in size.

Rejected: keeping the hunt on real plans only (the ruler and the viewer pool) -- it finds glitches one per look, and
mixes in the factors of the real set the synthetic data is meant to replace.

What this loop cannot see: anything the generator never draws (it is absent from the validation set as well). Those
are still found on real plans by eye; each then becomes a case of the generator and enters the loop.

## First pass: v28s3 e200 on `val_v28` (300 plans, 2026-12-03)

| class | labels | missed | found as another class | predictions | made up |
|---|---|---|---|---|---|
| wall | 7275 | 28 | 28 | 7398 | 117 |
| window | 2390 | 0 | 15 | 2408 | 4 |
| door | 411 | 1 | 0 | 418 | 2 |
| door-s | 315 | 0 | 1 | 319 | 3 |
| door2 (+ door-f) | 302 | 1 | 0 | 303 | 0 |
| opening | 689 | 1 | 1 | 702 | 16 |

Glitches seen on the crops, to decide:
1. 86 of the 117 made-up walls are small square outlines: unlabelled furniture boxes (`decorate`) drawn exactly as a
   hollow pillar (a labelled wall). The same drawing has two labels. The author (2026-12-03): a square outline is
   furniture, pillars are filled -- `synth_plans.py --pillars-filled` (a hollow pillar is drawn and labelled
   solid); from v30. The author then: filled furniture is common too (plan9_: white chair backs and sofas on a
   grey floor; photo_2022-07-14...: brown desks and tables) -- v29s3 e010 calls both walls. `--p-furn-opaque`:
   in that share of the plans the furniture silhouettes are filled in one tone. ~~White, light or mid 95-200,
   always lighter than the walls~~ (2026-12-03, the author: the shape has to decide, not a tone rule): any tone
   from white to wall-dark; on a dark fill the symbol's lines turn light. The plain boxes of `decorate` stay
   outlines, and a piece without inner lines (a plain box, a bin) is never filled: a filled square without
   details is still only a pillar.
2. Labelled walls nothing shows: pillars under room names, titles and furniture.
3. Slivers: wall pieces a few pixels long between a gap and a junction, labelled, hardly visible.
4. Long thin 45-degree walls missed: a real miss of the network.
5. Doors under text with no visible swing: labelled, not seen.

## Negatives: from the pool, and generated (2026-12-03)

- `tools/neg_review.py`: v28s3 e200 over the viewer pool (82 plans, 4 730 detections); 347 false ones marked by eye,
  37 dropped as parts of real objects (door leaves, sliders, partitions, glazing, jambs, porch outlines) -> 310.
  Cut with their surroundings, every other detection whited out (a wardrobe edge cut alone is two thin lines, a
  hollow wall); `synth_plans.py --negatives DIR --p-neg` pastes them unlabelled, never touching a wall.
- The author: errors that live in a context (a threshold, an empty gap) are not cut but generated, unlabelled, and
  as many negatives as positives. `--gap-balance`: empty gaps as many as labelled gaps, outer and inner walls apart
  (up to v29: 1 per ~20, none outer); the walls' free length allows ~80% (500 plans: outer 4 177 empty / 5 146
  labelled, inner 1 205 / 1 714). An inner empty gap may get a threshold line (`--p-floor`), an outer one never: a
  line in an outer gap is a window. Seen by eye: walls get visibly chopped -- to be judged on the ruler.
- The author: every class, not only the gaps, gets as many look-alikes as labels. The generator counts each
  unlabelled drawing that resembles a class where it draws it (dimension chains, leaders, furniture, boxes, title
  underlines and scale bars: wall; dashed ceiling / axis / porch lines: opening; thresholds and outer empty gaps:
  window; inner empty gaps: door; pasted pieces: the class the network saw). 200 plans of the v30 recipe, labels /
  look-alikes: wall 6699 / 2823, window 1577 / 1639, door 289 / 541, door2 155 / 6, door-s 202 / 34, opening 411 /
  653. `--look-balance` tops each class up: walls from the pieces seen as walls (at most 40 a plan), the gap classes
  half from their pieces, half as phantoms -- the class's own symbol drawn by its own function on an invisible wall
  in a room (a door or a window is a gap in a wall; without the gap it is not one). After: wall 6761 / 6143, window
  1638 / 1897, door 295 / 568, door2 172 / 175, door-s 197 / 220, opening 412 / 783.
- Pieces: the surroundings capped at 40 px (a long dimension line had brought half its plan along, with walls the
  network had not found); pasted turned, never mirrored.
- Seen on the v30 previews: the pieces piled up in one corner, and dark scan / page-edge strips inside a plan read
  as thick walls. Now no piece touches another piece or furniture, and page / scan / ruler / frame / shadow /
  binding / watermark / banner pieces are not cut (249 left). 200 plans, labels / look-alikes: wall 6788 / 6496,
  window 1655 / 1930, door 307 / 570, door2 159 / 162, door-s 196 / 211, opening 417 / 842.
- Set size: the author -- quality, not quantity; v30 is 2 000 plans (+ 300 validation), not 10 000. 2 000 is
  a default, not a measurement.
- Not closed: neither trained; data v30 generating.

## Slanted and Cyrillic text (2026-12-03)

v30s3 e010 on `___41`: about 14 words of the slanted Cyrillic notes outlined as walls (v28s3 / v29s3 e010: 4-5,
v28s3 e200: none); on the other hand the dimension chains and the leader line are no walls any more. The strokes of a
slanted line of text run like hatching, and the generator wrote upright Latin only. `synth_plans.py --p-slant` (a
share of the plans with every text sheared 0.18-0.35, drawn upright on a patch and sheared about its baseline) and
`--p-cyr` (a share of the plans with every text in Cyrillic letters -- a letter-for-letter stand-in, not a
translation -- in a TrueType face that has them; Hershey has none). Both 0 == output unchanged (checked
byte-identical). The author: the text there is horizontal; turning the whole drawing belongs in the generator rather
than the augmentation, with the text written after the turn -- later. Not closed: data v31 (`--p-slant 0.35 --p-cyr 0.3`, 2 000 plans) generating; v30s3 stopped at e020 by the author, v31s3 next.

## Second pass: v31s3m e050 on `val_v31` -- two faults of the generator (2026-12-03)

| class | labels | missed | made up |
|---|---|---|---|
| wall | 9878 | 69 | 359 |
| window | 2314 | 25 | 86 |
| door | 437 | 5 | 40 |
| door2 | 243 | 2 | 35 |
| opening | 672 | 1 | 27 |

On the crops of the made-up objects two things were the generator's own doing, both fixed (no flag: they are faults):
1. **Dimension annotation inside the outer walls.** `dimensions()` measured its offsets from the outline, which runs
   along the wall AXES: a chain 8 px out lay inside a thick wall -- hidden by the wall, but showing in its gaps as a
   line along the gap, which is what a window is. Its numbers stood between the plan and the chain with no room,
   and the notes of the leaders were measured in Hershey but drawn in the plan's wider TrueType face and ran over
   the walls. Now everything is measured from the outer face, the first chain leaves room for its numbers, the text
   is measured in the face it is drawn with. 150 plans with dimensions: ink inside the outer wall band in 92 before
   and 1 after; showing in a gap in 55 before and 1 after.
2. **Pasted pieces next to walls.** A piece could stand 4 px from a wall. Now 12 px (x PX). Measured, this was
   rarer than the crops suggested: 3% of the pieces nearer than 6 px before, 0% after.

Sets v29 ... v32 were made with these faults and are not reproduced byte for byte by the generator any more. Not
closed: data v33 (the v32 recipe, fixed) made, v33s3 training, not measured; the walls made up on dashed ceiling / axis lines are not looked into.

## Thin partitions lost since v30 (2026-12-03)

The author, on v34s3 e110: the garages and the patio are cured, but the thin partitions are gone -- "without the
2024 set". Measured on one real plan of the viewer pool (`trehetajnyj...09_05_21.png`), walls found / of them thin
(< 9 px on the model input): v24 e130 (real plans in training) 69 / 37; v28s3 e200 65 / 32; v29s3 e060 63 / 30;
v31s3m e050 51 / 15; v33s3 e060 51 / 15; v34s3 e110 51 / 17. So the loss is not the 2024 set (v28 and v29 have none
and keep them) but something v30 brought in.
- Not the thickness: the synthetic walls are as thin as the hand-labelled ones (px at 640: 2024 labels p10 / median
  3.0 / 6.0, 12% under 4 px; v34 3.3 / 6.6, 17% under 4 px).
- The suspect: the negative pieces a checkpoint took for walls (176 of 249), topped up by `--look-balance` to as
  many as there are walls, up to 40 a plan. About 98 of them are thin lines of furniture and fittings by their notes
  (wardrobe fronts, shelves, counter edges, dashed boundaries) -- pairs of thin parallel lines, which is also how a
  thin partition is drawn. Unlabelled, 30 a plan, they teach that two thin lines are no wall.
- The test: `synth_plans.py --neg-skip wall` (v35: the v34 recipe without those pieces; `runs/queue_v35s3.ps1`).
  Not closed: v35s3 was stopped at e014 for v35w2, which also has two wall classes instead of three (0014) -- the count of
  thin walls on the same plan at e060 will not tell the two changes apart.

See also [0005](0005-dataset-evolution.md), [0007](0007-wall-subclasses.md).

## Grey walls lost, a closet first: unlabelled fills in the walls' own tone (2026-12-04)

The author, on v39d1 (viewer, e010 -> e060): "the further, the worse" -- on example4 and example5 of the pool the net
keeps adding furniture as walls and drops real walls, a small closet first; "someone teaches it this, and since the
2024 set is off, it is ourselves"; "the furniture may have the shapes of these small closets". Measured:

- Not the thickness and not the scale: walls at the model input, median px -- train_v39 5.5 (13% over 12 px),
  example4 11.0, example5 9.0, and 2.jpeg, the photographed plan that works, 12.0.
- The probe (e060, CPU): both plans have walls of one solid grey (126 on white), so the wall ink is its own ground
  truth. The share of the wall ink covered by found walls / found walls off the ink, as a share of the ink:

  | | example4 | example5 |
  |---|---|---|
  | e010, as is | 98.3% / 17.7% | 98.3% / 28.8% |
  | e060, as is | 92.0% / 12.5% | 94.4% / 29.5% |
  | e060, the walls repainted black | 98.9% / 7.7% | 97.8% / 15.0% |
  | e060, the walls repainted hollow | 86.1% / 11.2% | 99.8% / 16.7% |
  | e060, the plan shrunk x0.75 on the same canvas | 93.5% / 5.9% | 91.7% / 15.3% |
  | e060, shrunk x0.5 | 95.8% / 3.0% | 90.1% / 23.0% |

  Black walls bring the closet of example4 back whole and take the false wall off the fridge. Shrinking does not
  (example5 gets worse). It is the tone: a mid-grey fill.
- What the training set says about a grey fill (300 plans of train_v39 as drawn; unlabelled ink darker than the
  paper, as thick as 0.6 of the plan's median wall, at least two wall thicknesses long): 27 such shapes a plan
  against 44 walls. In the tone of the plan's own walls (within 25 levels), by the walls' style: grey 15.1 a plan,
  grey-framed 7.4, hatched 6.5, hollow 2.2, hollow-piers 1.7, solid (black) 1.0. Half of them are of furniture size
  (20-200 px), 2% of room size. By eye (`runs/versions_sheets/unlabelled_walltone.jpg`): filled furniture (stoves,
  sofas, an L-sofa, a fireplace framed exactly as a grey-framed wall), fragments of real drawings with thick grey
  strokes, lone grey bars 7-8 px thick and 130 px long.
- So a plan with black walls says "a black fill is a wall" 44 times against 1, and a plan with grey walls 44 against
  15: that is `--p-furn-opaque` of this ADR ("the shape tells furniture from a wall, not the tone") meeting a wall
  whose shape is a small box. 30% of the plans with grey walls (10% of all) have them at 111-141, as the two plans.
- The same contradiction from the other side: 49% of the training walls are hollow (a white box with an outline),
  and a fridge is a white box with an outline.

Not closed: which of the three sources weighs most (generated fills / real pieces / lone bars) is seen by eye only;
no fix is chosen (keep the fills out of the walls' tone; or no fills in plans with grey walls; or something else).
