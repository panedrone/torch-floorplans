# 0009. Dust in the augmentation

- Status: accepted by the author, implemented (`augment.py` `dust`, `augment.json` `p_dust` 0.35) and trained with
  since `runs/r50v2_1024_v41dust`. Not closed: the share 0.35 is a default, not a measurement; the effect is seen by
  eye on one real sheet only, the second sheet of the Context is not looked at.
- Date: 2026-12-05
- The step as it is now and its share: [0008](0008-augmentation-recipe.md) (S3 and the recipe).

## Context

`v41d2` e200 outlines small bits on real sheets of the viewer pool as walls: the dot after "OP" in the living room of
`3-Bedroom-single-floor-plan-1110-sq.ft.png` and two tiny squares in the door row of the bedrooms next to it; a lone
dot above an apartment plan from a listing site. The training data had none of these: a synthetic plan draws walls,
doors, windows, furniture and text, and the augmentation added scan noise, salt and pepper of single pixels,
watermarks and badges, but no specks, crumbs or tiny marks standing alone in a room. The author: sprinkle star dust
and litter of all kinds over the images.

## Decision

A dust step in the augmentation (`augment.py` `dust`, step 3c, after the badges and the watermark, before the rescale
round trip), on with `p_dust` (0 by default, so a config without it is unchanged; `augment.json` 0.35):

- specks of 1..3 px, crumbs (irregular filled bits within 3 px), hairs (1 px strokes of 4..24 px, straight or bent
  once), tiny open marks of 6..11 px in 1 px lines (squares, circles, crosses, plus signs);
- grey 0..120; a light sprinkle (10-60 bits per 1024 x 1024, 0.6 of the draws) or a heavy one (100-600), a random
  share of them in 1-5 clusters; the bits never touch;
- only where no labelled object is near (2 px around the masks), never annotated.

The limit of the filled bits follows the drawing rules: a filled square of 5 px and more is a pillar, and a pillar
is a wall ([0006](0006-synthetic-set.md) R16); a filled bit stays at 3 px, anything bigger is drawn open, and
pillars are never hollow (0006). So the dust never contradicts a label.

## Measured

`runs/r50v2_1024_v41dust`: from `v41d2` e200, the same data and command line, the augmentation of `v41d2` plus
`p_dust` 0.35 and nothing else -- the run differs from a plain continuation by the dust alone. At e210 (10 epochs
with dust), on the 1110 sq.ft sheet: the dot after "OP" and the two tiny squares are no walls any more, the rest of
the prediction as with `v41d2` e200 (the author: "the litter vanished at once"). Checked:
`tests/test_augment_dust.py` (away from the labels, no filled bit of 4 x 4 px; 0 of 2 000 draws).

## Rejected

- Dust drawn by the generator (a rule of 0006). The generator draws the drawing; specks are dirt of the scan or the
  copy, independent of what is drawn. In the augmentation they are new every epoch on every image, the set on disk
  stays clean and the clean share of the augmentation stays clean.
- Larger filled blobs (ink drops of 5-10 px). They would be pillars by R16; teaching that a filled 6 px square in a
  room is not a wall would contradict the labels of the pillar rows.
- Dust over the labelled objects. A speck on a black wall is invisible; on a window's thin lines or a door's arc it
  changes the object the label describes. Not needed for the bits seen so far, all of them standing alone.

## Consequences

- The counts and sizes of the dust are fixed in the code, not in `augment.json`; only the share is in the recipe.
