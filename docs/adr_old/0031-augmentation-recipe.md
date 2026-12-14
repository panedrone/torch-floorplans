# 0031. How the training images are spoiled: the steps and the recipe of the augmentation

- Status: accepted by the author (2026-12-05: "set up a living document for the augmentation, like 0028 for the
  generator") and, as 0028, a LIVING document: what `tools/augment.py` does to a training image and how often is
  decided here, `tools/augment.json` is the mirror of the recipe below, and the document is amended in place, every
  amendment entered in the log at the end. Not closed: the runs since v39d1 (`v39d1`, `v40d1`, `v40d2`, `v41d2`)
  trained with `runs/augment_v39d1.json`, not with `tools/augment.json`: weaker light, paper, watermark and badges
  and no dust (the table "The ablation config of the last runs"); which of the two the next run takes is the author's
  call; dust (0030) is in the recipe and no run has trained with it; the counts and the sizes fixed in the code
  (the noise of step 4, the watermark, the badges, the dust) are not in `augment.json`, only described here
- Date: 2026-12-05

## How this document is used

- What the augmentation does is decided here: the steps S0-S6 and the recipe below. To change it, this document is
  changed first, then `tools/augment.py` / `tools/augment.json` are brought to it, in the same change.
- `tools/augment.json` holds exactly the recipe table, every key of it (`tests/test_augment_recipe.py` checks it).
  `augment.py` `DEFAULTS` fill what an older JSON does not name: there every step added later is off (a 0 share,
  no random draw), so an older JSON gives the older augmentation.
- An ablation run may take its own JSON (`train.py --augment FILE`, kept next to the run's queue in `runs/`); its
  difference from the recipe is named in the ADR of that ablation. It is not the recipe.
- The synthetic plans themselves are drawn by 0028. What belongs to the drawing (a sheet that does not fill the
  frame, a blurred small picture blown up, negative pieces) is there; what belongs to the scan, the photo, the copy
  and the listing site (light, paper, noise, watermarks, dust) is here. Dirt is new on every image in every epoch;
  the set on disk stays clean.
- The steps never change a label: a mask moves only with the geometry; whatever else is drawn over a plan is not
  annotated and keeps away from the labelled objects where it could change what a label describes.
- A step's own decision (why it exists, what was measured, what was rejected) stays in its ADR (column "from"); this
  document says what the step does now.

## The steps

In this order (`Augment.augment`); every step but S0 and S1 is drawn independently.

- **S0. Clean** (`p_clean`, 0019): the image as drawn, grey, nothing else -- no geometry, no dirt, no noise. Most
  real drawings are clean and upright.
- **S1. Grey input** (`gray`): the colour image to grey, three equal channels.
- **S2. Geometry**: always one of the 8 orientations (rot90 x 0..3, mirror 0.5), lossless. With `p_affine` one
  affine of three, the image bilinear on white, the masks nearest:
  - any angle: scale 0.65..1.4, rotate +-180, shift +-4% -- in `rot_any_share` of the affine draws (0005, v25);
  - a slightly tilted scan / photo: scale 0.65..1.4, rotate +-5, shear +-4, shift +-4%;
  - mild stretching: scale x / y 0.8..1.25 apart, rotate +-3, shift.

  The last two share the rest equally. Leftovers of a mask under `min_area_px` pixels or `min_side_px` on a side
  are dropped, boxes are recomputed from the masks; a plan whose every object vanished four times keeps its
  geometry.
- **S3. Marks over the plan, not annotated:**
  - badges (`p_badge`, v22): 1..10 dark filled circles / boxes with a white number (room areas), away from the
    labelled objects;
  - dust (`p_dust`, 0030): specks of 1..3 px, crumbs within 3 px, hairs of 1 px x 4..24 px, open marks of 6..11 px
    (squares, circles, crosses, plus signs); 10-60 per 1024 x 1024 or (0.4 of the draws) 100-600, part in 1-5
    clusters; 2 px away from the labelled objects; the bits never touch. A filled bit stays at 3 px: a filled
    square of 5 px is a pillar, a wall (0028 R16); bigger marks are open, as pillars never are;
  - watermark (`p_watermark`, v21): a big grey site name / logo rings, once or tiled, at an angle; under the lines,
    over them semi-transparent, or white and nearly transparent over everything (seen only where it lightens black
    walls, as on listing sites).
- **S4. Rescale round trip** (`p_rescale`): down to `rescale_side` x the longest side with a random interpolation
  (area / linear / cubic / Lanczos / nearest) and back; the aliasing of thin dashes and hatching that real
  downscaled requests have.
- **S5. Scan / photo noise**, in random order:
  - grey paper (`p_paper`, 0015): paper at `paper_tone`, ink at `paper_ink` x the paper tone, no noise, no shadow;
  - camera in bad light (`p_light`): exposure `light_ev` stops with a contrast floor `light_min_contrast`, phone
    auto-brightening (`p_light_auto`), a soft cast shadow (`p_light_shadow`), a light colour (`p_light_tint`);
  - blur sigma 0..0.8 (0.2 of the images), Gaussian noise sigma 0..8 (0.2), salt and pepper of single pixels
    0..1% (0.15), JPEG 50..90 (0.2) -- fixed in the code.
- **S6. Grey again** (`gray`): the light tint is colour.

## The recipe

`tools/augment.json`, key by key; every value in backticks is the JSON value, and the two must be equal.

| key | value | from |
|---|---|---|
| `p_clean` | `0.4` | 0019 |
| `gray` | `true` | |
| `p_affine` | `0.85` | |
| `rot_any_share` | `0.06` | 0005 (v25; 1/3 before) |
| `min_area_px` | `16` | |
| `min_side_px` | `2` | |
| `p_badge` | `0.2` | v22 |
| `p_dust` | `0.35` | 0030 (a default, not measured) |
| `p_watermark` | `0.25` | v21 |
| `p_rescale` | `0.5` | |
| `rescale_side` | `[0.7, 0.95]` | |
| `p_paper` | `0.25` | 0015 |
| `paper_tone` | `[90, 200]` | 0015 |
| `paper_ink` | `[0.0, 0.5]` | 0015 |
| `p_light` | `0.4` | |
| `light_ev` | `[-5.0, 1.0]` | |
| `light_min_contrast` | `15` | |
| `p_light_auto` | `0.5` | |
| `p_light_shadow` | `0.3` | |
| `p_light_tint` | `0.6` | |

With these shares 0.4 of the images stay clean and the rest go through S2-S6 (0019: the clean share comes out 0.44
with the clean draws of the other steps).

## The ablation config of the last runs

`runs/augment_v39d1.json` (0026, "weak light / paper / marks"), taken by `v39d1`, `v40d1`, `v40d2` and `v41d2`;
everything else as the recipe.

| key | recipe | `augment_v39d1.json` |
|---|---|---|
| `p_light` | 0.4 | 0.15 |
| `p_paper` | 0.25 | 0.1 |
| `p_watermark` | 0.25 | 0.1 |
| `p_badge` | 0.2 | 0.1 |
| `p_dust` | 0.35 | none (0) |

0026 never compared the two (the queue was stopped); the weights shipped now (`v41d2` e200) are trained with the
ablation config. `runs/augment_v41dust.json` is the same plus `p_dust` 0.35, for the run of 0030 ("The first run").

## Amendments

- 2026-12-05. Set up on the author's word, from `tools/augment.py` and `tools/augment.json` as they are, with dust
  (0030) already in; the recipe is the JSON unchanged. `tests/test_augment_recipe.py` added: the JSON and the
  table above are the same.
- 2026-12-05. `runs/r50v2_1024_v41dust` started from `v41d2` e200 with `runs/augment_v41dust.json` (the ablation
  config plus dust, 0030); the recipe itself is unchanged.
- 2026-12-05. `runs/r50v2_1024_v42` (from `v41d2` e180, data v42) queued behind the build of v42 with
  `runs/augment_v41dust.json`, as `v41dust`; the recipe itself is unchanged.
- 2026-12-05. `runs/r50v2_1024_v42` stopped at epoch 198; `runs/r50v2_1024_v43` (from `v41d2` e180, data v43) takes
  `runs/augment_v41dust.json` the same way; the recipe itself is unchanged.
- 2026-12-05. `runs/r50v2_1024_v43` stopped at epoch 228 (e220 the last checkpoint); `runs/r50v2_1024_v44d2` (from scratch,
  200 epochs, data v44) takes `runs/augment_v41dust.json` the same way; the recipe itself is unchanged.
- 2026-12-05. `runs/r50v2_1024_v44d2` stopped at epoch 3; `runs/r50v2_1024_v45d2` (from scratch, 200 epochs of 636 images, data v45 of 4000 plans)
  takes `runs/augment_v41dust.json` the same way; the recipe itself is unchanged.
- 2026-12-05. Data v45 is mixed with neither `--small` nor `--export-like` of `tools/mix_sets.py` (0028 R28, R29: the
  resolution comes from the generator, the 640 x 640 export of the 2024 set is no longer emulated); the steps here
  are unchanged.
- 2026-12-05. The principle of 0028 R28 holds here too: a step that shrinks, blurs or degrades is chosen against
  what is labelled on the picture, never blind. The geometry (0.65..1.4) and the rescale round trip (0.7..0.95)
  are still relative to the image only; the generator's bound (0028 R28: median wall 3 px or more) is set so that their
  strongest shrink leaves about 1.4 px. Bounding the steps here by the wall thickness themselves is not done yet.
- 2026-12-05. Colour input (docs/adr/0032): a run whose JSON has `"gray": false` skips S1 and S6 and is a colour run
  (its validation and its checkpoints follow the same flag). `runs/r50v2_1024_v46c` takes
  `runs/augment_v46colour.json`: `runs/augment_v41dust.json` with `gray` false, the only change. The steps that add
  grey marks (watermark, badges, dust) stay grey; the light tint of S5 now reaches the net. `tools/augment.json`
  keeps `gray` true.
- 2026-12-05. `runs/r50v2_1024_v45d2` stopped at epoch 60; `runs/r50v2_1024_v46c` (from scratch, 200 epochs of 318
  images, data v46 of 4000 plans) takes `runs/augment_v46colour.json`.
- 2026-12-05. `runs/r50v2_1024_v46c` stopped at epoch 36 (colour withdrawn, 0032); `runs/r50v2_1024_v47` (grey, from
  scratch, 200 epochs of 318 images, data v47) takes `runs/augment_v41dust.json`.
- 2026-12-05. The augmentation can run as a pass of its own before the training (docs/adr/0033,
  `tools/augment_set.py`, `train.py --pre`): the steps and the recipe are the ones above, applied at the model's size
  (1024) instead of the sheet's; S2 turns the polygons of the objects and the image, the masks are drawn from the
  turned polygons (the same leftovers dropped). The old path (scenes made during the training) is unchanged.
