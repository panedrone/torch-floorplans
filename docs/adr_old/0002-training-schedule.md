# 0002. Training: COCO start, synthetic only, a short schedule

- Status: accepted
- Date: 2026-12-01

## Decision

- **Start** from the torchvision COCO weights of `maskrcnn_resnet50_fpn_v2` (BSD-3); nothing else in the weight
  history.
- **Data**: synthetic plans only (`tools/synth_plans.py`), 10 000 plans; validation on 300 plans of another seed,
  the same 60 every epoch (comparable numbers).
- **Input side 1024**, fixed (min_size = max_size). Big detailed drawings lose dashes and hatching when shrunk to 640;
  requests are downscaled with INTER_AREA, other interpolations eat thin dashes.
- **Schedule** (`tools/train.py` default): `heads` 1–20, `4+` 21–80, `all` 81–200, LR 1e-3 / 1e-3 / 1e-4 (x batch),
  x0.1 from epoch 170; batch 2, AMP, EMA 0.999 of the weights. 200 epochs x 318 images = about 6 passes over the
  10 000 plans: nothing to memorise.

## Why so short

A long schedule (460 epochs, the classic Matterport stages 40 / 180 / 460) was tried. Fine-tuned on synthetic plans
for 280 epochs, the model plateaued after ~100 epochs of `all`, and on real drawings it got worse after that: classes
of doors started to flip. Long training does not fix data problems; the data has to.

## Fine-tuning rule

Fine-tuning from trained weights is short: 40–60 epochs, a low LR from the start, a drop in the last third; the
checkpoint is chosen on real images, not "the last one". The full schedule is only for a start from COCO.


See also [0005. How the training data evolved](0005-dataset-evolution.md).
