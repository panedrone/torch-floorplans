# 0019. The heads train to epoch 40

- Status: accepted, implemented (`DEFAULT_SCHEDULE` in `tools/training/torch/train.py`).
- Date: 2026-12-06

## Context

The schedule of [0015](0015-no-all-stage.md) trains the heads alone first and then the trunk (`4+`) with them. On a
real office plan whose small square marks the net boxes as walls, the count of such boxes is at its lowest while the
heads train alone and grows once the trunk trains; at epoch 20 the heads are not ready either (pieces of the outer
walls of the same plan missing).

## Decision

`SCHEDULE` is `40:heads:1e-3,200:4+:1e-3`: the heads alone for epochs 1-40, `4+` for 41-200. The LR (no drop since
2026-12-26) and the stretching by `--epochs` are those of 0015. The trunk stage is 160 epochs.

## Alternatives rejected

- **20 epochs of heads**: the boxes grow from the first epochs of the trunk stage; the trunk starts later, from
  better heads.
- **An early checkpoint (e020) as the model**: the walls are found in part only; the heads are not ready by then.
