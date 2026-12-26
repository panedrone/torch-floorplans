# 0009. Dust in the augmentation

- Status: accepted, implemented (`tools/training/augmentation/augment.py` `dust()`, the recipe's `p_dust` 0.35, [0008](0008-augmentation-recipe.md) S3; `tests/test_augment_dust.py`).
- Date: 2026-12-05

## Context

Real sheets carry small bits standing alone in a room: a dot after an abbreviation, a speck of the scan, a tiny
square of a copy. A model that never saw such bits outlines them as walls. A synthetic plan draws walls, doors,
windows, furniture and text, and the other steps of the augmentation add scan noise, salt and pepper of single
pixels, watermarks and badges, but no specks, crumbs or tiny marks standing alone.

## Decision

A dust step in the augmentation (`augment.py` `dust()`, after the badges, before the watermark), on with `p_dust`:

- specks of 1..3 px, crumbs (irregular filled bits within 3 px), hairs (1 px strokes of 4..24 px, straight or bent
  once), tiny open marks of 6..11 px in 1 px lines (squares, circles, crosses, plus signs);
- grey 0..120; a light sprinkle (10-60 bits per 1024 x 1024, 0.6 of the draws) or a heavy one (100-600), a random
  share of them in 1-5 clusters; the bits never touch;
- only where no labelled object is near (2 px around them), never annotated.

The limit of the filled bits follows the drawing rules: a filled square of 5 px and more is a pillar, and a pillar is
a wall (R16, [spec_simulator_walls](../specs/simulator/spec_simulator_walls.md)); a filled bit stays at 3 px
(`DUST_FILLED_MAX`), anything bigger is drawn open, and pillars are never hollow. So the dust never contradicts a
label. The counts and sizes are fixed in the code; only the share is in the recipe.

Trained on with the dust alone added, the model stops outlining such bits as walls within ten epochs, the rest of its
prediction unchanged.

## Alternatives rejected

- Dust drawn by the generator: the generator draws the drawing; specks are dirt of the scan or the copy, independent
  of what is drawn. In the augmentation they are new on every scene, the set on disk stays clean and the clean share
  of the augmentation stays clean.
- Larger filled blobs (ink drops of 5-10 px): they would be pillars by R16; teaching that a filled 6 px square in a
  room is not a wall would contradict the labels of the pillars.
- Dust over the labelled objects: a speck on a black wall is invisible; on a window's thin lines or a door's arc it
  changes the object the label describes.
