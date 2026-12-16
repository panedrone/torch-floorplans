# 0015. The schedule without the 'all' stage: res2-res3 stay COCO's

- Status: accepted, implemented (`DEFAULT_SCHEDULE`, `scaled_schedule()` in `tools/train.py`, `STAGES` / `set_stage()` in `tools/model.py`).
  Not closed (2026-12-15, the author): the rejection of a start from ImageNet below was argued, never measured -- no
  two runs on the same data, one from ImageNet and one from COCO, compared on real plans.
- Date: 2026-12-06

## Context

The training is synthetic only, and so is its validation. The synthetic validation loss falls the whole run, while on
real plans the late epochs of a run that unfreezes the whole backbone get worse (long walls broken, openings lost):
the net learns the generator better and better and carries less of it over to a real sheet. Unfreezing res2 and res3
(`backbone.body.layer1`, `layer2`) and the stem retrains the layers that see lines, edges and textures in general,
brought from COCO, on the lines of one generator. Matterport's Mask R-CNN samples on small sets train only the heads,
or the heads and `4+`; heads -> `4+` -> `all` is the recipe for COCO itself, with hundreds of thousands of images.

## Decision

- **Schedule** (default `40:heads:1e-3,200:4+:1e-3`): the heads (FPN, RPN, ROI heads) alone for epochs 1-40
  ([0019](0019-heads-to-epoch-40.md)), `4+` (res4, res5 and the heads) for 41-200; LR 1e-3 scaled by the batch
  (`--lr-scale`, default = batch), x0.1 from epoch 170 (`--lr-drop-epoch`). res2, res3 and the stem are never trained;
  BatchNorm stays frozen. `--epochs N` stretches the stages and the LR drop in proportion; `--schedule` gives them
  explicitly.
- **The checkpoint is chosen on real plans**, not the last one ([0005](0005-judging-checkpoints.md)).

## Alternatives rejected

- **A start from ImageNet** (the backbone only, FPN / RPN / heads random) instead of COCO: ImageNet and COCO are both
  photos, equally far from drawings; what hurts is retraining the low layers on synthetic plans, not where they came
  from, and the FPN and RPN of COCO already find objects.
  ~~Rejected~~ open (2026-12-15, the author): an argument with no measurement behind it, made while the schedule was
  being changed by guess after guess; to be decided by two runs compared on real plans.
- **Keeping `all` with a lower LR**: the low layers still drift towards the generator, only slower.
