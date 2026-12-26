# 0014. Inference at the model's size: a big sheet shrunk, a small sheet shown as it is in a black square

- Status: accepted, implemented (`tools/common/plan_io.py` `prepare()`; `tools/common/model.py` `PadTransform`, the `pad` key of a checkpoint; `tools/training/torch/scenes.py` `load_image_polys()`; `tools/training/augmentation/augment_set.py` and `tools/training/torch/train.py --pre` through `pass.json`).
- Date: 2026-12-06

## Context

The model takes a 1024 input; requests come at every size. A big sheet has to be shrunk. A small one stretched to
1024 reaches the net blurred, and stretching and shrinking in the augmentation blur it again: thin inner walls and
dashed openings are what the blur loses first. The generator draws sheets with a short side from 320 up, so a third
of the training sheets would reach the net stretched 1.6-3 times. Any step outside the network that a user of the
weights has to reproduce is a step that fails silently when it is left out.

## Decision

1. **One image in, one resize, one forward pass.** No tiling, no other pre- or post-processing around the network,
   in training or at inference; the output of the net is not touched.
2. **A big sheet is shrunk, in proportion**, to a long side of 1024 by our code, `INTER_AREA` (other interpolations
   eat thin dashes and hatching): `plan_io.prepare()` at inference, `scenes.load_image_polys()` in the pass.
3. **A small sheet is not stretched.** It goes in at its own pixels, in the top left corner of a 1024 x 1024 square;
   the rest of the square is black (0 in the 0..1 input). The coordinates of the sheet stay as they are; the boxes
   are clipped to the sheet.
4. **The square is made by the model** (`PadTransform`, a torchvision `GeneralizedRCNNTransform` whose resize only
   shrinks and whose batch is that square), so training, validation and inference cannot differ. `build(pad=True)`
   fixes the scales of the ROI poolers (strides 4..32 of the square): torchvision would infer them once from the
   first image it sees, and a first sheet of 724 px or less in height would shift every level for the rest of the
   process. A checkpoint trained so carries `"pad": true`; `model.load()` builds its model with the square and
   `prepare(up=False)` then does not stretch. A checkpoint without the key is stretched to the model's size by
   `prepare()` (`INTER_CUBIC` up), as it was trained (`train.py --cubic-up`).
5. **The training pass** ([0012](0012-augmentation-as-a-pass.md)) keeps a sheet at its own size when it is not
   bigger than 1024 and writes `"pad": true` into `pass.json`; `train.py --pre` trains with the square on such a
   pass and refuses to resume a checkpoint of the other kind.
6. **The augmentation barely scales** ([0008](0008-augmentation-recipe.md)): no scale, no shear, no stretching of x
   and y apart (S2); the rescale round trip (S4) is off. The variety of scale comes from the generator (the sheet at
   any resolution, R28 of the [sheet spec](../specs/simulator/spec_simulator_sheet.md)), which now means a small
   sharp drawing, not a blown-up one.

A user of the weights without our code (plain torchvision) would stretch a small sheet: the square is part of the
model in `tools/common/model.py`, and the checkpoint says so. The ONNX path (`tools/inference/export_onnx.py`,
`tools/inference/predict_onnx.py`) stretches to the model's size.

## Alternatives rejected

- **torchvision's own resize**: its bilinear stretch of a small sheet lost objects with high scores between two sizes
  of one file; the resize is ours, and torchvision gets exactly the size it does nothing to.
- **Tiling a big sheet**: a step around the network that every user would have to port; a crop at native resolution
  finds short wall stubs but loses openings and windows at a scale the net never saw.
- **A white (paper) fill**: a fill of the paper's colour changes with every sheet, and the generator already draws
  plans hanging on a white field. Black is one value, the same for every sheet, and the frame is always where the
  sheet ends.
- **The sheet centred in the square**: it moves every coordinate by an offset that has to be taken back; top left
  needs nothing.
- **Keeping the stretch and cutting the generator's sheets at a short side of 640**: big plans with thin walls
  cannot be shrunk that far inside the object limits of the audit, and it would keep the blur of every sheet from
  640 to 1024.
