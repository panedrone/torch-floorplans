# 0008. The augmentation: steps and recipe

- Status: accepted, implemented (`tools/training/augmentation/augment.py`, the recipe `tools/training/augmentation/augment.json` checked by `tests/test_augment_recipe.py`; the darkening floors by `tests/test_augment_dark_floors.py`; the runs take `runs/augment_v101.json`, `tools/training/build_run.py`).
- Date: 2026-12-05

## Context

The synthetic plans are drawn clean, by the rules of [docs/specs/simulator/](../specs/simulator/spec_simulator_principles.md);
real requests come as scans, phone photos, copies and listing-site images. What belongs to the drawing (a sheet that
does not fill the frame, a small picture, the resolution of the sheet) is decided by the specs of the generator;
what belongs to the scan, the photo, the copy and the site (light, paper, noise, watermarks, dust) is decided here.
The dirt is laid on every scene anew; the set of plans on disk stays clean.

## Decision

### How this document is used

- What the augmentation does is decided here: the steps S0-S6 and the recipe below. To change it, this document is
  changed first, then `tools/training/augmentation/augment.py` / `tools/training/augmentation/augment.json` are brought to it, in the same change.
- `tools/training/augmentation/augment.json` holds exactly the recipe table, every key of it (`tests/test_augment_recipe.py`). `augment.py`
  `DEFAULTS` fill a key a JSON does not name.
- A run may take its own JSON (`augment_set.py --augment FILE`, kept in `runs/`); it is not the recipe, and its
  difference from the recipe is named below.
- No step changes a label: whatever a step draws over a plan is not annotated and keeps away from the labelled
  objects where it could change what a label describes.
- A step with a decision of its own keeps it in its own ADR: dust in [0009](0009-dust-in-augmentation.md); the
  augmentation as a pass before the training in [0012](0012-augmentation-as-a-pass.md).

### The steps

In this order (`Augment.augment_polys`); every step but S0 and S1 is drawn independently.

- **S0. Clean** (`p_clean`): the image as drawn, grey, nothing else -- no geometry, no dirt, no noise. Most real
  drawings are clean and upright (see "Clean images" below).
- **S1. Grey input** (`gray`): the image to grey, three equal channels.
- **S2. Geometry**: with `orient`, one of the 8 orientations (a turn by 0, 90, 180, 270 degrees, mirrored in half),
  lossless; with `p_affine`, a turn by +-5 degrees, or by any angle in `rot_any_share` of those draws, and a shift of
  up to 4% in whole pixels, no scale, no shear. Both are off in the recipe: every scene is a fresh plan
  ([0022](0022-one-fresh-plan-a-scene.md)), the generator draws its gaps, doors and pieces in every orientation, a
  mirror writes mirrored text and a turn by 90 lays the titles on their side; the real labelled plans stand along the
  axes (all of 282 within 0.1 degree), and a turn by an angle resamples a sheet whose dense windows are 2-3 px apart.
  A turned sheet is drawn by the generator (R91, `spec_simulator_sheet`).
- **S2b. Rhombus** (`p_shear`, `shear_deg`; the author, 2026-12-23): the picture sheared along x or y (a coin) by an
  angle uniform in +-`shear_deg`, the canvas grown to the box round the sheared picture so that no corner is cut, the
  new corners the paper's colour, every label moved with it. Since 2026-12-23 the pass augments the picture the
  generator gives at its own size and only then shrinks it to the network's side by INTER_AREA, as inference does
  (`tools/training/augmentation/augment_set.py`; it was shrunk first).
- **S2c. Perspective** (`p_persp`, `persp`; the author, 2026-12-23: photos from a phone are taken): each corner of the
  picture moved by up to `persp` of its width and height either way, as a phone held at a slight angle; the canvas
  grown to the box round it, no corner cut, the new corners the paper's colour, every label warped with it.
  What S2 keeps: in a spoiled scene an
  object of under `min_area_px` pixels or under `min_side_px` on a side is not labelled; a plan whose every object is
  that small keeps them all. The boxes are those of the masks the polygons draw.
- **S3. Marks over the plan, not annotated:**
  - badges (`p_badge`): 1..10 dark filled circles / boxes with a white number (room areas), away from the labelled
    objects;
  - dust (`p_dust`, [0009](0009-dust-in-augmentation.md)): specks of 1..3 px, crumbs within 3 px, hairs of 1 px x
    4..24 px, open marks of 6..11 px (squares, circles, crosses, plus signs); 10-60 per 1024 x 1024 or (0.4 of the
    draws) 100-600, part in 1-5 clusters; 2 px away from the labelled objects; the bits never touch. A filled bit
    stays at 3 px: a filled square of 5 px is a pillar, a wall (R16, `spec_simulator_walls`); bigger marks are open,
    as pillars never are;
  - watermark (`p_watermark`): a big grey site name / logo rings, once or tiled, at an angle. Laid over the lines in
    `wm_over` of the draws -- white and nearly transparent in 0.7 of those (a black wall 0 -> 10..60), else grey and
    semi-transparent -- and printed under them in the rest (only the paper gets grey, the walls stay as they are).
    Laid over, it lightens a dark wall where a pale site name crosses it, as on listing sites.
- **S4. Rescale round trip** (`p_rescale`, `rescale_side`): down to 0.7..0.95 of the longest side with a random
  interpolation (area / linear / cubic / Lanczos / nearest) and back. Off in the recipe: a smudged picture is not
  taught ([0014](0014-small-sheets-as-they-are.md)).
- **S5. Scan / photo noise**, in random order:
  - grey paper (`p_paper`): paper at `paper_tone`, ink at `paper_ink` x the paper tone, everything between in
    proportion, a slow gradient of up to 8% across the sheet, the ink at least `light_min_contrast` grey levels
    below the paper; no noise, no shadow (see "Grey paper" below);
  - camera in bad light (`p_light`): exposure `light_ev` stops, the scene kept only with its paper (p90) at
    `light_min_paper` at least and its lines (p90 - p2) `light_min_contrast` off the paper, else the exposure
    halved, three times, then no effect; phone
    auto-brightening (`p_light_auto`), a soft cast shadow (`p_light_shadow`), a light colour (`p_light_tint`);
    never on a sheet whose long side is 256 px, the smallest (`LIGHT_SIDE_MIN`; the author, 2026-12-22);
    the sheet's median grey after it (and after the grey paper) 205 at least, or no darker than it was
    (`PAPER_MEDIAN_MIN`: the darkest of 222 real sheets; the author, 2026-12-22: a bright corner let the lightest
    tenth pass a sheet dark all over -- "we label emptiness");
  - blur sigma 0..0.8 (0.2 of the images), Gaussian noise sigma 0..8 (0.2), salt and pepper of single pixels
    0..1% (0.15), JPEG 50..90 (0.2) -- fixed in the code.
- **S6. Grey again**: the light tint is colour.

The counts and sizes fixed in the code (the noise of S5, the watermark, the badges, the dust) are described here,
they are not keys of the recipe.

## The recipe

`tools/training/augmentation/augment.json`, key by key; every value in backticks is the JSON value, and the two must be equal.

| key | value | step |
|---|---|---|
| `p_clean` | `0.4` | S0, "Clean images"; one clean scene a plan at most since 2026-12-17 (ADR 0040) |
| `gray` | `true` | S1, S6: every scene is grey |
| `orient` | `false` | S2: no orientations, one fresh plan a scene (0022) |
| `p_affine` | `0.0` | S2: no turn by an angle, no shift |
| `p_shear` | `0.5` | S2b: half of the spoiled scenes a slight rhombus (2026-12-23) |
| `shear_deg` | `4.0` | S2b: up to 4 degrees either way |
| `p_persp` | `0.33` | S2c: a third of the spoiled scenes a slight perspective (2026-12-23) |
| `persp` | `0.04` | S2c: each corner by up to 4% of the side |
| `rot_any_share` | `0.06` | S2: the share of the affine draws turned by any angle |
| `min_area_px` | `16` | S2, the small objects of a spoiled scene |
| `min_side_px` | `2` | S2, the small objects of a spoiled scene |
| `p_badge` | `0.2` | S3 |
| `p_dust` | `0.35` | S3, 0009 |
| `p_watermark` | `0.35` | S3 |
| `wm_over` | `0.8` | S3, laid over the lines |
| `p_rescale` | `0.0` | S4: off |
| `rescale_side` | `[0.7, 0.95]` | S4 |
| `p_paper` | `0.25` | S5, "Grey paper" |
| `paper_tone` | `[200, 240]` | S5, "Grey paper" (ADR 0042, 2026-12-17: weakened hard by the author; was `[150, 230]`) |
| `paper_ink` | `[0.0, 0.5]` | S5, "Grey paper" |
| `p_light` | `0.4` | S5 |
| `light_ev` | `[-1.5, 0.5]` | S5 (ADR 0042, 2026-12-17: weakened hard by the author; was `[-5.0, 1.0]`) |
| `light_field` | `0.3` | S5: the light across the sheet, up to 2 x this many stops edge to edge (ADR 0042, 2026-12-17: weakened hard by the author; was 1.2, in the code) |
| `light_shadow` | `[0.1, 0.3]` | S5: the share of the light a cast shadow takes (ADR 0042, 2026-12-17: weakened hard by the author; was 0.3-0.75, in the code) |
| `light_min_contrast` | `120` | S5 (ADR 0042, 2026-12-17: weakened hard by the author; was `90`) |
| `light_min_paper` | `200` | S5 (ADR 0042, 2026-12-17: weakened hard by the author; was `140`) |
| `p_light_auto` | `0.5` | S5 |
| `p_light_shadow` | `0.3` | S5 |
| `p_light_tint` | `0.6` | S5 |

## The config of the runs

`tools/training/build_run.py` makes the pass with `runs/augment_v101.json`: the recipe with weaker light, paper and badges.

| key | recipe | `runs/augment_v101.json` |
|---|---|---|
| `p_light` | 0.4 | 0.15 |
| `p_paper` | 0.25 | 0.1 |
| `p_badge` | 0.2 | 0.1 |

Everything else as the recipe. Which of the two trains better is not measured.

## Clean images (S0)

A share of the scenes is left exactly as drawn. Without it a scene comes out clean and upright only by the chance of
every step at once, while most real drawings are clean and upright; a checkpoint trained so loses walls and doors of
a clean plan with grey walls the longer it trains. One switch returns a known share of the scenes as drawn.

## Grey paper (S5)

Scans of printed plans on grey paper lose their thick walls (only the faces marked): the same scan with only its
paper made white gives more than twice the wall pixels. Bad light also darkens the paper, but with noise, light spots
and tint and in only half of its draws; a flat grey scan needs a step of its own.

## The darkest and the faintest scene (S5)

No scene darker or fainter than the real drawings we have. Measured 2026-12-16 on the 119 real drawings of the
viewers' galleries, shrunk to the network's input: the paper (p90) never below 143, the lines (p90 - p2) never less
than 89 off the paper (one plan of light-grey walls on white paper, 69). The pass of v101.15 had 7% of its scenes
fainter than that and 2% with the paper below 100: the floors then were a contrast of 15 and no paper at all, the
camera's exposure going down to 3% of the light.

So both darkening steps keep to the same two floors, measured on the scene they make: the paper at `light_min_paper`
(140) at least, the lines `light_min_contrast` (90) off it. The camera in bad light retries with the exposure
halved, three times, then leaves the scene as it was; the grey paper takes its tone from `paper_tone` (150..230) and
its ink at least `light_min_contrast` below it, and a result still under the floors (a plan of grey walls has no
black ink to keep the gap) is not taken: the scene stays as it was. Both steps change the whole scene at once; the
two floors are only how the result is checked.

- 2026-12-16, the author: the floors set as above (15 and none before, `paper_tone` 90..200 before); the shares
  `p_light` and `p_paper` left as they were.

## Alternatives rejected

- Lowering each step's own probability instead of `p_clean`: the steps are independent, so the clean share grows
  slowly and the mixes stay; one switch gives a known share of drawings as they are.
- Whitening the paper at inference: no processing around the network ([0014](0014-small-sheets-as-they-are.md));
  the network reads the scan as it is.
- Only raising `p_light` for grey scans: it brings noise and shadows along, and half of its draws brighten the paper
  back.
- Centring the watermark on a wall to lighten more walls: the stamps are big, where they stand is not the limit;
  laying them over the lines more often is.
- The orientations and the turn by an angle in the augmentation: see S2.
