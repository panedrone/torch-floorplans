# 0030. Dust in the augmentation

- Status: accepted by the author (2026-12-05), implemented (`augment.py` `dust`, `augment.json` `p_dust` 0.35).
  Not closed: `runs/r50v2_1024_v41dust` is training with it (from `v41d2` e200, the section "The first run"; at e210 the specks of the 1110 sq.ft sheet are gone, by eye);
  the share 0.35 is a default, not a measurement; whether the specks on real plans go away is to be seen on the
  two sheets of the Context after the first run with it. Checked: `tests/test_augment_dust.py` (away from the labels, no filled
  bit of 4 x 4 px; 0 of 2 000 draws), a look at four synthetic plans
- Date: 2026-12-05
- The step as it is now and its share: 0031 (the living document of the augmentation, S3 and "The recipe")

## Context

`v41d2` e200 on two real sheets of the viewer pool outlines small bits as walls: the dot after "OP" in the
living room of `3-Bedroom-single-floor-plan-1110-sq.ft.png` and two tiny squares in the door row of the bedrooms
next to it; a lone dot above the plan of an apartment from a listing site. The training data has none of these: a
synthetic plan draws walls, doors, windows, furniture and text, and the augmentation adds scan noise, salt and pepper
of single pixels, watermarks and badges, but no specks, crumbs or tiny marks standing alone in a room.

The author: the augmentation of the 2024 project (a TensorFlow Mask R-CNN) sprinkled star dust and litter of all
kinds over the images; it should come back.

## Decision

A dust step in the augmentation (`augment.py` `dust`, step 3c, after the badges and the watermark, before the
rescale round trip), on with `p_dust` (0 by default: no random draw, the earlier runs unchanged; `augment.json` 0.35):

- specks of 1..3 px, crumbs (irregular filled bits within 3 px), hairs (1 px strokes of 4..24 px, straight or bent
  once), tiny open marks of 6..12 px with 1 px lines (squares, circles, crosses, plus signs);
- grey 0..120, a light sprinkle (10-60 bits per 1024 x 1024, 0.6 of the draws) or a heavy one (100-600), a random
  share of them in 1-5 clusters;
- only where no labelled object is near (2 px around the masks), never annotated.

The limit of the filled bits follows the drawing rules: a filled square of 5 px and more is a pillar, and a pillar
is a wall (0028 R16, the pillars' smallest side is 5 px x PX); a filled bit stays at 3 px, anything bigger is drawn
open, and pillars are never hollow (0008). So the dust never contradicts a label.

## The first run (2026-12-05)

The author: "start the training from the last epoch 200, on top". `runs/r50v2_1024_v41dust`: `--init
runs/r50v2_1024_v41d2/e200.pt`, epochs 201-240, the data and the command line of `v41d2`, the augmentation
`runs/augment_v39d1.json` (the config of `v41d2`) plus `p_dust` 0.35 and nothing else (`runs/augment_v41dust.json`),
so the run differs from a plain continuation by the dust alone. LR: the `all` stage at 1e-4 x batch 4 for 201-229
(the level of `v41d2` before its drop, as v21 was continued at the higher LR to learn the watermarks, 0004), x0.1
from 230. The 40 epochs are the editor's default. To look at: the two sheets of the Context, e240 against `v41d2`
e200 -- the difference holds 40 more epochs as well as the dust.

Seen by the author at e210 (10 epochs with dust) in the .NET viewer on `3-Bedroom-single-floor-plan-1110-sq.ft.png`:
"the litter vanished at once" -- the dot after "OP" and the two tiny squares in the door row are no walls any more;
the rest of the prediction as with `v41d2` e200, the long false wall along the bottom edge of the sheet included (not
dust: the edge of the sheet, R19's subject). The apartment sheet of the listing site not looked at yet.

## Rejected

- Dust drawn by the generator (a rule of 0028). The generator draws the drawing; specks are dirt of the scan or the
  copy, independent of what is drawn. In the augmentation they are new every epoch on every image (a set of 2 000
  plans gets 200 different sprinkles each), the set on disk stays clean and the clean share of 0019 stays clean.
- Larger filled blobs (ink drops of 5-10 px). They would be pillars by R16; teaching that a filled 6 px square in a
  room is not a wall would contradict the labels of the pillar rows.
- Dust over the labelled objects. A speck on a black wall is invisible; on a window's thin lines or a door's arc it
  changes the object the label describes. Not needed for the bits seen so far, all of them standing alone.
