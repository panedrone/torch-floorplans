# 0004. A ruler on real plans; stamps cut by hand labels

Date: 2026-12-01. Status: accepted.

## Context

Checkpoints were chosen by eye on a few real plans. A synthetic-only model at epoch 120 still missed most thin windows
on thick black walls of a simple plan. Stamps cut by a checkpoint's own detections (0003) are few (572) and biased to
what the model already finds.

A private hand-labelled set of real plans (640×640, mostly boxes, some polygons) is available. It is used only as a
crib and a ruler and never ships: its images, stamps and file lists stay in git-ignored `real_internal/` and
`stamps_gt_internal/`.

## Decision

1. **Script filter.** Plans with Cyrillic, CJK or any other non-Latin text are dropped everywhere: the published
   model will never see such text. The check was done by eye on numbered contact sheets: 26 of 222 plans were
   dropped, including plans whose only non-Latin text is the square-metre sign written in Cyrillic. File lists: `real_internal/latin_{train,val,test}.txt`.
2. **Ruler.** `tools/eval_coco.py`: bbox AP and poly AP (the 4-corner polygon of the mask) on the 36 Latin-only test
   plans, plus poly AP50 per class; `door-f` is merged into `door2` (`--merge-f`). The checkpoint is chosen by this
   ruler, not by synthetic validation.
3. **Stamps by labels.** `tools/stamps_from_coco.py` cuts every axis-aligned labelled door, window or opening of the
   train and val plans. It uses the same canonical pose and `index.json` as `stamps_extract.py`. This gives 2 217
   stamps, of which 17 junk ones were rejected on the sheets. `synth_plans.py --stamps` takes several directories;
   `--p-stamp` sets the share.

## First numbers (36 test plans, poly AP / AP50; per class AP50: window, door-s)

| checkpoint | poly AP | AP50 | window | door-s |
|---|---|---|---|---|
| synthetic v14 e040 | 0.287 | 0.544 | 0.41 | 0.20 |
| synthetic v15 e132 (pool stamps) | 0.330 | 0.605 | 0.52 | 0.31 |
| trained on the real set itself (reference) | 0.409 | 0.761 | 0.84 | 0.65 |

## v16

The generator is unchanged apart from the stamps: label stamps plus pool stamps, `--p-stamp 0.5`
(`data/train_v16`, `data/val_v16`). The run is a fine-tune on top of v15, by the author's decision, so that the
effect of the stamps shows at once. `runs/r50v2_1024_v16_ft` starts from v15 e132 and runs epochs 133–185 with the
same stage `all` and the LR ×0.1 from epoch 170. It is compared with v15 e132 by the ruler at e140…e180.

## v17: things right next to the gaps

On real plans furniture, counters, tiles and text stand flush against walls and windows. The generator always kept
furniture 9 px away from the walls and kept a clear margin around every labelled gap. So the model learned the rule
"clean surroundings mean a window".

- `P_FLUSH` 0.6: in that share of the plans, furniture runs right up to the walls and across the room side of window
  gaps, and up to the door jambs. Only the gap itself and the door swings stay clean. Furniture never stands in a
  door gap or swing.
- `stamps_from_coco.py --context 1.5`: windows, sliding doors and openings are cut together with 1.5× the gap
  thickness of their surroundings on both sides: chairs, sinks, counters, tile grids and text. A stamp is skipped if
  its surroundings touch another labelled object or more than 1 % wall, because the pasted surroundings stay
  unlabelled. This gives 1 847 stamps (`stamps_ctx_internal/`); the rejections from the plain sheets carry over by
  file name.
- Data: `data/train_v17` and `data/val_v17` use `--stamps stamps_ctx_internal,stamps_internal --p-stamp 0.5`.

v16 e140 on the ruler: poly AP 0.332 / AP50 0.619. Window AP50 rose from 0.52 to 0.66; door-s fell from 0.31 to 0.25.

## v18: sliding doors

v16 e160 called 15 of the 37 test sliding doors windows and missed 9. The generator had about 26 windows per door-s;
the hand labels have 9. The leaves were thin and staggered only ±0.22 of the wall thickness (1–2 px on a thin wall),
so the drawn door-s looked like a window.

Changes:
- door-s about 3× more often: outer walls 0.2, inner walls 0.45, now about 11 windows per door-s;
- leaves 0.25–0.45 of the wall thickness, staggered up to the wall faces, filled grey in 60% of the cases;
- long wardrobe sliders (2–4 leaves) with ROBE / LINEN / W.I.R. written next to them;
- `P_STAMP_CLASS` door-s 0.6.

Fine-tune from v15 e132 (stopped at e161), measured by the ruler:

| checkpoint | poly AP | AP50 | window | door-s |
|---|---|---|---|---|
| v16 e160 | 0.347 | 0.643 | 0.70 | 0.29 |
| v18 e150 | 0.332 | 0.636 | 0.67 | 0.35 |
| v18 e160 | 0.336 | 0.655 | 0.68 | 0.40 |

## v19: plans over the whole frame; from COCO

Long walls came out cut short on real plans: a 716 px outer wall was found only down to y = 585. Old torch models
trained on the hand-labelled set find it whole, with the same anchors and the same augmentation. The difference is
the data:

| | plan extent / frame side, median | share of plans over 90% of the frame |
|---|---|---|
| hand labels | 0.87 | 41% |
| synthetic v18 | 0.70 | 1% |

Every request is scaled to the 1024 input, so a tightly cropped real plan has walls longer than any synthetic wall.
Long walls were lost at v13, when the hand-labelled plans left the training set.

`P_TIGHT` 0.55: in that share of the plans the long side of the plan spans 0.92–1.0 of the frame (margin 1–5%). The
new numbers are a median extent of 0.86 and 35% of the plans over 90%. Data: `data/train_v19` and `data/val_v19`.

The author's decision: long walls must appear within the first epochs, so v19 is trained from COCO on the full
schedule (`runs/r50v2_1024_v19`).

v19 e030 (from COCO): the long outer wall of `2-Bed-1-Bath` is found whole for the first time since v13, as the
author confirmed by eye. This is the fixed baseline.

## Resizing a request (2026-12-01)

torchvision scales every request to the 1024 input, so a small plan gets stretched and loses its sharpness. On the
ruler, v18 e160:

- 640 as is (no stretching) gives poly AP 0.280 against 0.336 stretched, because the model never saw plans at that
  pixel scale;
- requests shrunk to 480 / 400 / 320 give poly AP 0.317 / 0.282 / 0.245, while bbox AP only goes from 0.408 to 0.377.

The alternative is padding small requests to 1024 with the paper colour, in training and at inference alike (v20).
The author's doubt: padding "with an unknown fill, in two places" would have to be explained to every user of the
weights. Decision (author): keep the standard torchvision resize and let v19 finish; padding is not done (closed in 0006). `tools/eval_coco.py --no-upscale` and `--shrink N` remain for
measuring it.

## v19 result: synthetic data has hit a ceiling

| checkpoint | poly AP | AP50 | window | door-s |
|---|---|---|---|---|
| v19 e100 (from COCO) | 0.331 | 0.640 | 0.70 | 0.36 |
| v19 e170 | 0.341 | 0.660 | 0.74 | 0.38 |
| v19 e200 | 0.339 | 0.658 | 0.73 | 0.38 |

Since v16 every generator version lands near 0.34 against 0.41 for a model trained on the real set. By eye on real
plans, furniture, plants and round chairs come out as walls, windows and sliding doors: the generator draws only its
own furniture, and no real clutter was ever seen as background.

## v20: real plans in training, synthetic plans at the real size (2026-12-01)

Decision (author): the real plans go into training as they are, at 640, and torchvision scales them to the input like
any request. Half of the synthetic plans are downscaled to 640 as well, so that training sees the same upscaling blur
as use. The stamps cut by the real labels are dropped (they were a crib for what is now trained on directly); only the
pool stamps stay. This revises "used only as a crib and a ruler" above for the train and val plans; the 36 test plans
stay out of training and remain the ruler.

- `tools/mix_sets.py`: one set from a synthetic set (`--small 0.5 --small-side 640`, INTER_AREA, labels scaled) and
  the real plans (`--repeat K`; furniture categories of the real labels are dropped, so real clutter is background).
- `data/train_v20`: 10 000 synthetic (4 980 at 640) + 142 Latin real train plans × 23 = 25% of the draws.
  `data/val_v20`: 300 synthetic (145 at 640) + 18 Latin real val plans.
- From COCO, full schedule (`runs/r50v2_1024_v20`).

### Watermarks (2026-12-02)

v20 put a window and a door on a wall under a site logo (a light-grey name with rings over the plan). `augment.py`
now draws such marks: a random Latin name (sometimes `.com` / `www.`), solid or outline, sometimes with logo rings,
big once or small tiled, at an angle, light grey; under the lines in 70% of the cases (only the paper turns grey),
semi-transparent over them otherwise. Not annotated. `tools/augment.json`: `p_watermark` 0.25.

By the author's decision v20 was stopped at e172 and resumed from that checkpoint with the watermarks on (epochs
173–200, LR 2e-5). `runs/r50v2_1024_v20/e172_before_watermark.pt` keeps the state before the change.

### v20 on the ruler

| checkpoint | poly AP | AP50 | window | door-s |
|---|---|---|---|---|
| v20 e100 | 0.414 | 0.745 | 0.83 | 0.54 |
| v20 e160 | 0.425 | 0.749 | 0.82 | 0.59 |
| v20 e172 (before watermarks) | 0.428 | 0.768 | 0.82 | 0.63 |
| v20 e200 (watermarks from e173) | 0.432 | 0.771 | 0.82 | 0.62 |

v20 is above the model trained on the real set alone (0.409). The late watermarks did not hurt the ruler, but at
LR 2e-5 they did not teach the model to ignore the logo either: e200 still puts a door2 under it.

### v21: watermarks from e100

By the author's decision: `runs/r50v2_1024_v21` starts from v20 e100 (`--init`) on the same data with
`p_watermark` 0.25 and runs epochs 101–200 (LR 2e-4, ×0.1 from e170), so that the watermarks are learnt at the
higher LR.

### v22: hard watermarks and badges

Real plans also carry dark marks: dark-grey site names and dark filled badges with a white number (room or apartment
areas). `augment.py`: 30% of the watermarks are dark grey (90–170), always under the lines; `p_badge` 0.2 puts 1–10
dark circles / boxes with a white number where no labelled object is near, so nothing labelled gets hidden.

By the author's decision v21 was stopped at e142 (its e110–e140 are kept) and `runs/r50v2_1024_v22` starts again
from v20 e100 with these settings, epochs 101–200.

### v23: white watermarks; from COCO

v22 e110 still cut the thick wall under the Avito logo into window pieces. The pixels tell why: that logo is white
and nearly transparent, so the paper stays at 254–255 and only the black wall lightens from 0 to about 24. The model
saw edges inside a wall. None of the marks above did that: they grey the paper and leave the walls black.

`augment.py`: 35% of the watermarks are now white (235–255) at 4–25% opacity, laid over everything, so that they
show only where they lighten dark walls; 20% are dark grey, the rest light grey as before.

By the author's decision v22 was stopped at e113 (its e110 is kept) and `runs/r50v2_1024_v23` is trained from COCO on
the full schedule, data v20, with all the watermarks and badges from the first epoch.


See also [0005. How the training data evolved](0005-dataset-evolution.md).

### v24: thick outer walls; from COCO

The thick black outer wall of a real plan was still cut into window pieces. The labels tell why: the wall thickness
over the frame side is 0.035 at p99 on the real plans and 0.020 in the synthetic ones, and thick (> 0.025) AND long
(> 0.3) walls are 0.55% of the real walls and 0 of the synthetic ones -- the same story as the long walls of v19.

`synth_plans.py`: `P_THICK` 0.2 -- in that share of the plans the outer walls are 14–26 px × PX thick (up to 0.04 of
the side) and the inner ones 0.25–0.6 of that. Smoke test: p99 0.034, thick and long 0.71%.
Data: `data/synth_v24` → `data/train_v24`, `data/val_v24` (same `mix_sets.py` recipe as v20). v23 was stopped at
e94 by the author's decision; `runs/r50v2_1024_v24` is trained from COCO on the full schedule.

Small wall pieces (measured on the ruler, v20 e200): walls under 20 px are found in 73% of the cases, merged into a
longer wall in 15% (mostly the junction squares the hand labels cut out) and missed in 5%. The synthetic data has
more short pieces next to gaps than the real one (30% against 15% of the walls). On a 1936 px photo the missing stubs
are a resolution loss: run at native resolution on a crop, the same model finds 46 walls instead of 27, but loses
dashed openings and some windows, a scale it never saw. Tiled native-resolution inference was considered and
rejected (0006): the fix belongs in the data and the training scale.

A power cut stopped v24 during epoch 118 and left `last.pt` broken (it was being written). The run was continued
in the same directory with `--init e110.pt`, epochs 111–200; the optimizer and EMA state restart from those weights.

### v24 on the ruler (2026-12-02)

e141–e150 were rewritten by a check run (`--init e140.pt`, EMA restarted); e151–e200 resumed from that `last.pt` on
Windows (RTX 5070).

| checkpoint | poly AP | AP50 | window | door-s |
|---|---|---|---|---|
| v24 e130 (shipped) | 0.433 | 0.783 | 0.85 | 0.58 |
| v24 e170 | 0.430 | 0.775 | 0.85 | 0.59 |
| v24 e200 | 0.424 | 0.777 | 0.86 | 0.60 |

The rest of the schedule gave nothing on the ruler: e130 stays the shipped checkpoint.

### v25: fewer tilted walls (2026-12-02)

By eye (author) the model knew the right-angle corner poorly. Tilted walls were everywhere in training: every outline
had at least one chamfer (each corner 0.45), 19% of the synthetic walls and windows were tilted, and a third of the
affine draws (~28% of all images, the real plans too) turned the whole plan by an arbitrary angle. Real plans are
drawn along the axes.

By the author's decision (variant B of two): `P_CHAMFER` 0.15 and no forced chamfer (10% tilted), arbitrary-angle
rotation in 0.06 of the affine draws (~5% of the images, `rot_any_share`). Bays and 45-degree inner walls are
unchanged. Data `data/train_v25`, `data/val_v25` (same `mix_sets.py` recipe). Fine-tune
`runs/r50v2_1024_v25_ft` from v24 e130, epochs 131–180, stage `all`, LR ×0.1 from 164; compared with v24 e130 by the
ruler.

v25_ft on the ruler (2026-12-02), poly AP / AP50 and the strict numbers (IoU 0.5:0.95 and 0.75) for the shape:

| checkpoint | poly AP | AP50 | wall AP | wall AP75 | window AP75 | all AP75 |
|---|---|---|---|---|---|---|
| v24 e130 (shipped) | 0.433 | 0.783 | 0.368 | 0.270 | 0.365 | 0.411 |
| v25_ft e150 | 0.428 | 0.782 | 0.368 | 0.273 | 0.332 | 0.407 |
| v25_ft e180 | 0.416 | 0.779 | 0.363 | 0.263 | 0.319 | 0.393 |

No gain on the ruler: the wall shape is the same, windows at strict IoU are worse, and the LR drop (e164+) made
everything a little worse. The improvement seen by eye was on a chamfered plan (`classic4_diagW`); the 36 test plans
are drawn along the axes and almost have no chamfers, so the ruler cannot measure that case. v24 e130 stays shipped
until the author decides otherwise.

On the plan `2-Bed-1-Bath` the right outer wall (drawn y 10..725) ends 14 px past the bottom corner with v24 e130 and
35 px past it with v25_ft e150 / e180.

~~Rolled back by the author's decision (2026-12-02)~~ -- restored the same evening: the author's point was another
disease that v25 cures. Under the Avito logo v24 puts 2-3 extra wall pieces over the thick outer wall (left wall:
avito4 3 pieces with e130 / 4 with e200, classic4_diagW 5 / 6), v25_ft gives one clean wall (avito4 1,
classic4_diagW 2). The ruler has no such plans. The author rates it worse than the walls running past corners, so
v25 is the base; the wall ends are the next problem (mask resolution, not decided).

### Wall ends on the ruler (2026-12-02)

The author saw walls running past corners (v24, v25) after the long-standing short walls. Measured, not guessed:
- labels agree: a T-junction stem runs through the bar to its far face in 92% of the real labels and 90% of the
  synthetic ones; the synthetic label ends "on empty paper" (1.6% of the ends against 0.1%) are hollow walls drawn as
  two lines, the same rule;
- no bias to lengthen: the median end error is 0 for every version; ends more than one wall thickness over stay at
  ~5% of the long walls (> 0.15 of the side) from v14 to v25 and for the 2024 reference model, while the ends short of
  it fell from 12.7% (v14) to ~6.5% (v24): the over-long ends became visible once the short ones went down;
- not the 1024 input: v24 e130 run at the native 640 (`--no-upscale`) is over in 5.3% against 5.1%;
- the error grows with the wall length (median 0.13% of the side for short walls, 0.31% for walls over 0.35 of it):
  the precision of the box and of the 28x28 mask over a long thin object.

`eval_coco.py` prints the wall ends since then (last columns: share of ends more than one thickness over / under, all
walls and long walls). v24 e130: 2.3% / 3.1%, long 4.8% / 6.7%; v25_ft e150: 2.2% / 3.0%, long 4.9% / 6.3%.
The lever left is the mask resolution (56x56); not done (author's decision pending).
