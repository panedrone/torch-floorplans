# 0042. The darkening of the augmentation is unnatural: weaken it hard, with a preview

- Status: decided by the author, 2026-12-17, in the code the same day (below); the preview sheet approved by the
  author the same day. Not closed: not in a build yet.
- Date: 2026-12-17

## Context

The author, 2026-12-17: these degrees of darkening are unnatural; they must be weakened very strongly, with a preview.
Five training scenes of v101.21 he picked:

![e003_0133: the whole sheet grey, the plan in a grey haze](img/0042-dark-1.webp)

![a dark corner fading over the plan, the paper dark grey](img/0042-dark-2.webp)

![a dark grey crop](img/0042-dark-3.webp)

![grey paper with grain](img/0042-dark-4.webp)

![the sheet as dark as the walls' grey](img/0042-dark-5.webp)

## What darkens a scene today (tools/training/augmentation/augment.py, runs/augment_v101.json)

- The camera in bad light (`camera_light()`), 0.15 of the scenes (`p_light`): an exposure of -5 to +1 stops
  (`light_ev`; -5 is 3% of the light), a light field across the sheet of up to 2.4 stops from one edge to the other,
  0-2 lamp spots, a cast shadow in 0.3 (`p_light_shadow`), a tint in 0.6, the phone's auto-brightening with its noise
  in 0.5. Its floors: the paper at least 140 (`light_min_paper`), the ink 90 under the paper at least
  (`light_min_contrast`), both from the darkest and the faintest real drawings of the galleries (2026-12-16).
- Grey paper (`grey_paper()`), 0.1 of the scenes (`p_paper`): the paper 150-230, the ink 0.0-0.5 of the paper's tone,
  a gradient up to 8%.
- Noise, salt and pepper, blur and JPEG on top, in random order.

The floors were set by the single darkest real paper and the single faintest real drawing: every scene darkened may go
down to the worst real drawing, and with the light field and the noise the whole sheet does.

## Decision (proposed)

The darkening goes down hard. The limits are chosen on a preview sheet -- the same scenes with the darkening as it is
and as proposed, side by side -- and only what the author approves goes into the recipe.

## Done, 2026-12-17 (the author: "weaken the darkening")

`tools/training/augmentation/augment.py` (its defaults; `runs/augment_v101.json` does not set them) and `tools/training/augmentation/augment.json`, ADR 0008's
table with them:

- exposure `light_ev` -1.5 .. +0.5 stops (was -5 .. +1);
- the light across the sheet `light_field` up to 0.6 stops edge to edge (was 2.4, fixed in the code);
- a cast shadow `light_shadow` takes 10-30% of the light (was 30-75%, fixed in the code);
- the paper after a darkening at least 200 (`light_min_paper`, was 140), the lines 120 off it at least
  (`light_min_contrast`, was 90);
- grey paper `paper_tone` 200-240 (was 150-230).

The shares of the steps (`p_light`, `p_paper`) are as they were. The floors no longer follow the darkest real drawing
of the galleries.

The preview: clean scenes of v101.21, each with the same dice before (left) and after (right) -- two shots in bad light
and one grey paper a scene.

![before and after, the same dice](img/0042-before-after.png)

Approved by the author, 2026-12-17.
