# 0008. The augmentation: steps and recipe

- Status: accepted by the author and a LIVING document: what `tools/augment.py` does to a training image, and how
  often, is decided here; `tools/augment.json` mirrors the recipe table. Not closed: the runs train with
  `runs/augment_v53.json` (weaker light, paper, watermark and badges than the recipe; `v68` on: `augment_v68.json`,
  the same with the recipe's watermark), and which of the two is
  better was never measured (`v101` on: `runs/augment_v101.json`; `v125` on: `runs/augment_v125.json`, the same with the
  orientations of S2, whose gain against one plan a scene unturned is not measured); the shares of `p_clean`, the grey paper and dust
  are not compared with others; the counts and sizes fixed in the code (the noise of S5, the watermark, the badges,
  the dust) are not in `augment.json`, only described here; the small-object limit (`min_area_px`, `min_side_px`),
  once the leftovers of S2, holds in the spoiled scenes only -- whether the clean ones should drop such objects
  too, or none should, is not decided.
- Date: 2026-12-05

## Context

The synthetic plans are drawn clean ([0006](0006-synthetic-set.md)); real requests come as scans, phone photos,
copies and listing-site images. What belongs to the drawing (a sheet that does not fill the frame, a small picture
blown up, negative pieces) is decided in 0006; what belongs to the scan, the photo, the copy and the site (light,
paper, noise, watermarks, dust) is decided here. Dirt is new on every image in every epoch; the set on disk stays
clean.

## How this document is used

- What the augmentation does is decided here: the steps S0-S6 and the recipe below. To change it, this document is
  changed first, then `tools/augment.py` / `tools/augment.json` are brought to it, in the same change.
- `tools/augment.json` holds exactly the recipe table, every key of it (`tests/test_augment_recipe.py` checks it).
  `augment.py` `DEFAULTS` fill what an older JSON does not name: there every step added later is off (a 0 share,
  no random draw), so an older JSON gives the older augmentation.
- An ablation run may take its own JSON (`draw_scenes.py --augment FILE`, kept next to the run in `runs/`); it is not the
  recipe, and its difference from the recipe is named.
- The steps never change a label: no step moves an object; whatever else is drawn over a plan is not
  annotated and keeps away from the labelled objects where it could change what a label describes.
- A step with a decision of its own keeps it in its own ADR: dust in [0009](0009-dust-in-augmentation.md); running
  the augmentation as a pass before the training in [0012](0012-augmentation-as-a-pass.md). This document says what
  the step does now.

## The steps

In this order (`Augment.augment_polys`); every step but S0 and S1 is drawn independently.

- **S0. Clean** (`p_clean`): the image as drawn, grey, nothing else -- no dirt, no noise. Most real
  drawings are clean and upright (see "Clean images" below).
- **S1. Grey input**: the image to grey, three equal channels (always: the colour run is withdrawn,
  [0010](0010-colour-input.md); the `gray` switch removed 2026-12-12).
- **S2. Orientations** (`orient`; back 2026-12-14, the author): before everything else, S0 included, the scene is
  turned by 0, 90, 180 or 270 degrees and mirrored in half of the scenes, one of the 8 orientations equally likely,
  the points of every object moved with it. Lossless: a whole-pixel turn, no resampling. Back because a plan now
  makes eight scenes ([0022](0022-one-fresh-plan-a-scene.md), 2026-12-14; twelve in `v125`): turned by the generator, all of them would stand
  the same way; turned here, each its own (the author: "if the generator does it, we will be memorised"). The text
  of a drawing comes out mirrored or on its side in part of the scenes; accepted. The rest of the old geometry stays
  withdrawn (2026-12-12): no tilt, no shift, no affine (`p_affine`, `rot_any_share`): a turn by any angle resamples a
  sheet whose dense windows are 2-3 px apart, and the real labelled plans stand along the axes (282 of 282 within 0.1
  degree). It comes back from the git history, by this document first.
  What stays of it: in a spoiled scene an object of under `min_area_px` pixels or under `min_side_px` on a side is
  not labelled (these were the leftovers of the geometry); a plan whose every object is that small keeps them all.
  The boxes are those of the masks the polygons draw.
- **S3. Marks over the plan, not annotated:**
  - badges (`p_badge`): 1..10 dark filled circles / boxes with a white number (room areas), away from the
    labelled objects;
  - dust (`p_dust`, 0009): specks of 1..3 px, crumbs within 3 px, hairs of 1 px x 4..24 px, open marks of 6..11 px
    (squares, circles, crosses, plus signs); 10-60 per 1024 x 1024 or (0.4 of the draws) 100-600, part in 1-5
    clusters; 2 px away from the labelled objects; the bits never touch. A filled bit stays at 3 px: a filled
    square of 5 px is a pillar, a wall (0006 R16); bigger marks are open, as pillars never are;
  - watermark (`p_watermark`): a big grey site name / logo rings, once or tiled, at an angle; under the lines,
    over them semi-transparent, or white and nearly transparent over everything (seen only where it lightens black
    walls, as on listing sites). Laid over the lines in `wm_over` of the draws -- white and nearly transparent in 0.7
    of those (a black wall 0 -> 10..60), else grey and semi-transparent -- and printed under them in the rest (only
    the paper gets grey, the walls stay as they are). Amended 2026-12-07, the author, on three pool plans whose dark
    walls break where a pale site name crosses them (a thick black outer wall under logo rings that lighten it by
    about 24 levels; a dark wall under hollow light letters): "and add the case with watermarks for walls too".
    Measured on 200 draws of the generator's plans: a watermark lightened a dark wall (50 px or more by 10 levels or
    more) in 0.41 of the draws, 0.6 x 0.25 x 0.41 = 6% of the scenes; centring the stamp on a wall instead moved it
    to 0.41 (rejected: the stamps are big, where they stand was not the limit); laid over in 0.485 of the draws
    before (0.35 white, 0.65 x 0.3 grey), that was. With `wm_over` 0.8 the same 200 draws lighten a dark wall in
    0.465 (0.39 at 0.485: a white stamp of k 0.04 lightens by less than 10 levels), and with `p_watermark` 0.35 that
    is 0.6 x 0.35 x 0.465 = about 10% of the scenes instead of 6%.
- **S4. Rescale round trip: withdrawn** (2026-12-12; off in the recipe since 2026-12-06, 0014: smudge is not
  taught). Its code is removed with its keys `p_rescale`, `rescale_side`: down to 0.7..0.95 of the longest side
  with a random interpolation (area / linear / cubic / Lanczos / nearest) and back.
- **S5. Scan / photo noise**, in random order:
  - grey paper (`p_paper`): paper at `paper_tone`, ink at `paper_ink` x the paper tone, everything between in
    proportion, a slow gradient of up to 8% across the sheet, the lines at least 30 grey levels apart from the
    paper; no noise, no shadow (see "Grey paper" below);
  - camera in bad light (`p_light`): exposure `light_ev` stops with a contrast floor `light_min_contrast`, phone
    auto-brightening (`p_light_auto`), a soft cast shadow (`p_light_shadow`), a light colour (`p_light_tint`);
  - blur sigma 0..0.8 (0.2 of the images), Gaussian noise sigma 0..8 (0.2), salt and pepper of single pixels
    0..1% (0.15), JPEG 50..90 (0.2) -- fixed in the code.
- **S6. Grey again**: the light tint is colour.

## The recipe

`tools/augment.json`, key by key; every value in backticks is the JSON value, and the two must be equal.

| key | value | from |
|---|---|---|
| `p_clean` | `0.4` | S0, "Clean images" |
| `orient` | `true` | S2: one of the 8 orientations, every scene, the clean ones too (2026-12-14); the affine (`p_affine`, `rot_any_share`) withdrawn 2026-12-12 |
| colour (S1 and S6 off) | none: withdrawn 2026-12-12 | the key `gray` gone: every scene is grey (0010) |
| `min_area_px` | `16` | S2, what stays of it |
| `min_side_px` | `2` | S2, what stays of it |
| `p_badge` | `0.2` | v22 |
| `p_dust` | `0.35` | 0009 (a default, not measured) |
| `p_watermark` | `0.35` | v21; 0.25 before 2026-12-07 |
| `wm_over` | `0.8` | S3, laid over the lines, the walls lightened (2026-12-07; 0.485 in the code before) |
| S4 rescale | none: withdrawn 2026-12-12 | the keys `p_rescale`, `rescale_side` gone |
| `p_paper` | `0.25` | S5, "Grey paper" |
| `paper_tone` | `[90, 200]` | S5, "Grey paper" |
| `paper_ink` | `[0.0, 0.5]` | S5, "Grey paper" |
| `p_light` | `0.4` | |
| `light_ev` | `[-5.0, 1.0]` | |
| `light_min_contrast` | `15` | |
| `p_light_auto` | `0.5` | |
| `p_light_shadow` | `0.3` | |
| `p_light_tint` | `0.6` | |

With these shares 0.4 of the images stay clean and the rest go through S3-S6; with the clean draws of the other
steps the clean share comes out 0.44 (checked on 500 draws).

## The config of the current runs

`runs/augment_v41dust.json`, taken by `v47`...`v51`; everything else as the recipe. `runs/augment_v53.json`, taken by
`v53`, is the same with `p_rescale` 0, as the recipe now.

| key | recipe | `augment_v41dust.json` |
|---|---|---|
| `p_light` | 0.4 | 0.15 |
| `p_paper` | 0.25 | 0.1 |
| `p_watermark` | 0.35 | 0.1 |
| `p_badge` | 0.2 | 0.1 |

`runs/augment_v101.json`, taken by `v101` on (`tools/build_run.py`), is `augment_v68.json` with `orient` off (0022);
since 2026-12-12 without the keys of the withdrawn steps (the same augmentation). `runs/augment_v125.json`, taken by
`v125` on, is `augment_v101.json` with `orient` (S2, 2026-12-14).
`runs/augment_v68.json`, taken by `v68`-`v100`, is `augment_v53.json` with the watermark of the
recipe: `p_watermark` 0.35 (0.1 in v53) and `wm_over` 0.8 (0.485, the code's, in v53) -- the walls under a
watermark (2026-12-07); in v53 a watermark lightened a dark wall in about 0.6 x 0.1 x 0.39 = 2% of the scenes, in
v68 about 10%.

It comes from an ablation on the author's suspicion that the augmentation swings too wide: the weak light / paper /
marks variant was trained in full, the variants without `p_clean` and the baseline never ran, so neither the weak
config nor `p_clean` was ever compared with the recipe. Dust 0.35 was added to it for 0009.

## Clean images (S0)

A checkpoint lost walls and doors of a clean plan with grey walls (`example4.png` of the viewer pool) gradually over
the epochs, from e040 on, at every wall tone tried. The author's explanation: the longer the training, the more the
network is told that the world is darkened, lit up, turned and mirrored, while most real drawings are clean and
upright. Counted from the recipe before `p_clean`: an image in its own orientation 1/8, free of the photometric steps
~20%, also free of rescale, watermark and badges ~6%, grey walls on white, clean and upright ~1%; bad light went
darker in three draws out of four, down to -5 stops. Hence one switch that returns a known share of the images as
drawn.

## Grey paper (S5)

On scans of printed plans on grey paper (`2_3.png` of the viewer pool) thick walls were not filled, only their faces
marked; the same scan with only its paper made white (grey 127 -> 255, the walls untouched) gave 23 333 wall pixels
against 9 798. The bad-light step also darkens the paper, but only in its half without auto-exposure and together
with noise, light spots and tint: a flat grey scan was a rare draw. Grey paper went in together with the return to
one wall class ([0001](0001-classes.md)); the run that filled the walls again changed both, so which of the two did
it is not known.

## Rejected

- Lowering each step's own probability instead of `p_clean`: the steps are independent, so the clean share grows
  slowly and the mixes stay; one switch gives a known share of drawings as they are.
- Waiting for a run of its own before turning `p_clean` on: one more full run on the one GPU; the author turned it
  on in the run that was going.
- Whitening the paper at inference: processing around the network is ruled out by
  [0003](0003-inference-at-model-size.md); the network has to read the scan as it is.
- Only raising `p_light` for grey scans: it brings noise and shadows along, and half of its draws brighten the paper
  back.

## Consequences

- A step that shrinks, blurs or degrades is chosen against what is labelled on the picture, never blind (0006 R28).
  The geometry (0.9..1.1 since 0014; 0.65..1.4 before) and the rescale round trip (0.7..0.95, off since 0014) are
  relative to the image only; the
  generator's bound (0006 R28: median wall 3 px or more) is set so that their strongest shrink leaves about 1.4 px.
  Bounding the steps here by the wall thickness themselves is not done yet. (2026-12-12: both steps are withdrawn,
  nothing here shrinks the image any more.)
- `p_clean` alone was never shown to bring the lost walls back: the run it was turned in mid-way did not show it,
  and the ablation that was to tell never ran.

## Amendments

- 2026-12-03. S0 `p_clean` 0.4 added (clean images).
- 2026-12-03. S5 grey paper added, `p_paper` 0.25, `paper_tone` 90-200, `paper_ink` 0-0.5.
- 2026-12-05. The document set up on the author's word from `tools/augment.py` and `tools/augment.json` as they
  were; `tests/test_augment_recipe.py` added.
- 2026-12-05. S3 dust added, `p_dust` 0.35 (0009).
- 2026-12-05. A JSON with `"gray": false` skips S1 and S6 and makes a colour run (0010, withdrawn);
  `tools/augment.json` keeps `gray` true.
- 2026-12-05. The steps can run as a pass before the training (0012, `tools/augment_set.py`, `train.py --pre`): the
  same steps and recipe, at the model's size (1024) instead of the sheet's; S2 turns the polygons and the image, the
  masks are drawn from the turned polygons (the same leftovers dropped).
- 2026-12-06. S2: scale 0.65..1.4 -> 0.9..1.1, the shear and the x / y stretching removed; S4 `p_rescale` 0.5 -> 0
  (0014). The run's config `runs/augment_v53.json` is `runs/augment_v41dust.json` with `p_rescale` 0.
- 2026-12-06. Camera light: implementation only, the step and its shares unchanged. The light field and the lamp
  spots are outer products of 1-D vectors, the gamma by table lookups: 312 -> 160 ms a call on a 329 px sheet; with
  the noise off the output differs from the old by 0.01 levels on average (at most 7); the noise is drawn by
  `standard_normal`, so its random stream is not the old one.
- 2026-12-06. The author: the pass on the card too. `tools/augment_set.py` runs camera light, grey paper, Gaussian
  noise and salt and pepper on the card (`augment.use_gpu()`, one CUDA context a process; `--cpu` keeps all on the
  processor); the steps, their shares and the random draws from `rng` are the same, the noise is drawn from a seed
  taken from `rng`, so a scene is the same bytes on any number of processes (18 and 4 checked). Camera light
  86 -> 9 ms, grey paper 45 -> 1 ms on a 1024 sheet; with the noise off the card differs from the processor by at
  most 0.1 level on average. train.py without `--pre` and the tests stay on numpy.
- 2026-12-07. S3 watermark over the walls: `wm_over` 0.8 (laid over the lines; 0.485 fixed in the code before),
  `p_watermark` 0.25 -> 0.35; centring the stamp on a wall measured and rejected. For data v68.
- 2026-12-06. Nothing changed here: the author first took the sheets with hatched or hollow pillars out of the
  augmentation ([0018](0018-fragile-pillars-not-augmented.md)) and the same day replaced that by not drawing
  them ([0006](0006-synthetic-set.md) R42); the pass rule was removed before any run.
- 2026-12-10. S2: no scale (0.9..1.1 before), the shift rounded to whole pixels (the author: the scale blurs the
  miniatures, where every pixel counts). The turn (+-5 and any angle) stays, the only resampling of the step.
- 2026-12-10. S2: the orientations a key of the recipe, `orient`, off (no turn by 90, 180, 270, no mirror; the author:
  "no flips and no turns by 90, 180, 270"): one fresh plan a scene (0022). `runs/augment_v101.json` is
  `augment_v68.json` with `orient` off; the pass keeps a copy of `tools/augment.py` (`data/aug_VER/augment.py`).
- 2026-12-10. S2 off: `p_affine` 0.85 -> 0 (the author: "better to turn the sheet itself"; measured: the 282 real
  labelled plans all stand along the axes within 0.1 degree, so 85% of the scenes turned by up to 5 degrees and 6%
  by any angle were no plan the network meets, and the turn blurred the dense windows). `runs/augment_v101.json` the
  same. A turned sheet, if any, is the generator's (spec_simulator_sheet).
- 2026-12-12. Implementation only, the steps and the recipe unchanged: the augmentation is run by the pass alone
  (`tools/draw_scenes.py`; the scenes made during a training are removed, [0011](0011-machine-and-memory.md)
  Amendments). Removed from `tools/augment.py` as code no caller reaches: the mask path (`Augment.augment()`,
  `geometry()`: the objects are polygons, `augment_polys()`), the pixel steps on the card (`use_gpu()`: the pass
  runs on the processor since [0022](0022-one-fresh-plan-a-scene.md)), the fixed light levels (`light_level()`) and
  the forced choices of `camera_light()` / `rescale_roundtrip()` a preview once gave. The noise is drawn from the
  scene's own generator, not from a seed taken from it (that was for the card), so its random stream is a new one.
- 2026-12-12. The steps switched off in the recipe are withdrawn, code and keys (the author: the rest of the legacy
  goes; the rule of the same day, a step that does not draw is removed): S2 geometry (`orient`, `p_affine`,
  `rot_any_share`), S4 rescale (`p_rescale`, `rescale_side`), and the colour switch `gray` (0010). The scenes do not
  change in kind -- these steps drew nothing -- but the two dice thrown for the affine and the rescale are gone, so a
  pass made from now on is not the bytes of one made before (checked on a pass of 24 scenes: the labels the same in all
  24; with the two dice thrown again, every image the same too). The small-object limit of S2 stays as it worked
  (status). `runs/augment_v101.json` lost the same keys.
- 2026-12-14. S2 back as the orientations alone (`orient`: a turn by 0, 90, 180, 270 and a mirror in half, every
  scene, before S0), the code from the history (`_turn_points()` as it was); the affine stays withdrawn. Why: a plan
  makes ten scenes (0022, 2026-12-14), and the author: "if the generator does it, we will be memorised", "I removed it
  because we made one augmentation a generation". `runs/augment_v125.json` (`v125` on) is `augment_v101.json` with
  `orient`.
- 2026-12-14, after `v127`. S0 is no longer a draw of the dice in the runs: every plan makes two scenes, one clean
  (S0, nothing else) and one spoiled (0022, the author: "every synthetic picture a version as it is and a version with
  augmentation"). The pass (`tools/draw_scenes.py`) says which scene is clean, alternating from plan to plan; the
  spoiled one is spoiled always. `runs/augment_v128.json` (`v128` on) is `augment_v101.json` with `p_clean` 0 -- no
  turns (S2 off: two scenes a plan, not ten). The clean scene is made by S0 itself (`p_clean` 1 for that scene), the
  same code.
