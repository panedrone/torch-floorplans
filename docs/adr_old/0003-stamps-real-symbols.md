# 0003. Stamps: real door / window symbols pasted into synthetic plans

- Status: ~~prototype (internal stamps only)~~ dropped by the author (2026-12-03): from v28 no door / window stamps
  in training. The pool was found by a checkpoint, so it carried that checkpoint's mistakes (grey strips and scan
  mush as windows), see [0007](0007-wall-subclasses.md) "Windows on a thick wall". The furniture stamps of 0007
  (cut by hand labels, not by a model) are a different pool and stay. The code went too: `stamps_extract.py`,
  `stamps_from_coco.py` and `synth_plans.py --stamps / --p-stamp` are removed (the generator output without
  `--stamps` checked byte-identical); v27 and older sets can be rebuilt only from git history
- Date: 2026-12-01

## Context

A model trained on synthetic plans only knows the drawings the generator can make. Every symbol it has never seen
(a W-shaped double door that touches the wall in the middle, sidelights next to an entry door, a scanned door with
sketchy lines) is a blind spot, and drawing each one procedurally means one generator change and one training run per
symbol. Labelling real plans by hand is not an option.

## Decision

Real drawings are used as references, never as labels:

1. `tools/stamps_extract.py`: a trained checkpoint FINDS confident (score >= 0.9), axis-aligned doors, windows,
   sliding doors and openings on real plans; each is cut out in a canonical pose (doors: wall band on top, swing
   below; gap symbols: horizontal), paper whitened.
2. Every stamp is checked by eye on numbered sheets (`tools/stamps_sheet.py`); wrong ones (digits, text, stairs,
   double doors found as single ones, "windows" with dashes, hatching) get `"ok": false` in `index.json`.
3. `tools/synth_plans.py --stamps DIR`: `P_STAMP` (0.3) of the doors / windows of a plan are drawn as a stamp of the
   same class, warped into the wall gap (any wall angle, random mirror). The label is the pasted rectangle: a door
   keeps the stamp's own depth / width ratio (gap + swing), a gap symbol is squeezed into the gap. Labels stay exact,
   because the generator puts them where it pastes.

Without `--stamps` the generator output is unchanged (byte-identical).

## Status

- Prototype: 572 stamps from internal reference images (rights unknown: NOT for publication, `stamps_internal/` is
  git-ignored), 39 rejected by eye, 533 used: windows 345, doors 141, openings 23, door2 11, door-s 12, door-f 1.
- `data/train_v15` (10 000, seed 1) and `data/val_v15` (300, seed 2): v14 + stamps.
- For the public weights: the same with stamps cut from freely licensed plans (Wikimedia Commons), with an
  attribution list.


See also [0005. How the training data evolved](0005-dataset-evolution.md).
