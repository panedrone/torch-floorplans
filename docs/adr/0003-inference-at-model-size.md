# 0003. Inference stays standard; the request is brought to the model's size by us

- Status: points 2-3 and the rejection of padding replaced by [0014](0014-small-sheets-as-they-are.md) (2026-12-06)
  for the checkpoints trained with the black square (`"pad": true`); the rest stands, and all of it for the older
  checkpoints. Accepted (the author's decisions of 2026-12-02 and 2026-12-03), implemented (`tools/plan_io.prepare`).
  Point 3 no longer has code of its own: `train.py --cubic-up` went on 2026-12-12 with the scenes made during a
  training ([0011](0011-machine-and-memory.md), Amendments), and a pass keeps a small sheet as it is (0014). Left
  unmeasured: whether the cubic upscale in training cost or gained anything (the ablation that was to tell was
  stopped, see [0008](0008-augmentation-recipe.md)).
- Date: 2026-12-03

## Context

The model takes a 1024 input ([0002](0002-training-schedule.md)). Big requests have to be shrunk, small ones
stretched, and each direction costs something:
- **Big requests lose small details.** A 1936 px photo shrunk to 1024 loses short wall stubs of 2-3 px: on a crop of
  it at native resolution the same checkpoint found 46 walls instead of 27, but lost the dashed openings and some
  windows, a scale it never saw in training.
- **Small requests get blurred.** A small plan stretched by torchvision's bilinear resize comes to the net soft;
  fed as it is, it is at a scale the net never trained on.
- **The stretch itself was unstable.** The same plan at two sizes gave different objects (the author, in the viewer:
  132 against 130). Measured on 7 plans of the viewer pool, 756 objects, matched by mask (IoU 0.5) between a file and
  its smaller copy: x0.75 lost 3.2%, x0.5 6.5%; the downscale interpolation and JPEG changed nothing. Photos of 1936
  px, whose half is still about the input: 3-7 lost a plan, almost all near the score threshold (0.51-0.68), threshold
  noise. Drawings of 1045-1280 px, whose half (520-640 px) was stretched to 1024 by torchvision (bilinear): 6-15 lost
  a plan, walls with score 0.9-1.0 going to 0, a real loss.

## Decision

1. **One image in, one resize, one forward pass.** No tiling, no padding, no other pre- or post-processing, in
   training or at inference. A user of the weights must not need code of ours to get the quality reported; every
   extra step would have to be documented and ported, and would fail silently without it.
2. **The resize is ours, not torchvision's.** `tools/plan_io.prepare` (used by `predict.py`, the servers,
   `eval_coco.py`, the ONNX path) brings the longest side of a sheet to the model's size, aspect kept: `INTER_AREA`
   down (other interpolations eat thin dashes and hatching), `INTER_CUBIC` up. torchvision then gets exactly the
   input size and does nothing. It applies to every checkpoint, old ones included.
3. **Training sees the same resize.** `train.py --cubic-up` stretches an image smaller than `--size` by
   `INTER_CUBIC` when it is loaded, before the augmentation, and draws its masks from the labels at the new size
   (validation the same); the pass of `tools/augment_set.py` ([0012](0012-augmentation-as-a-pass.md)) brings every
   sheet to the model's size the way `prepare` does. The generator draws sheets at any resolution, a short side of
   320-2048 px (R28 of [0006](0006-synthetic-set.md)), so training sees both directions of the resize.
4. Scale problems are fixed in the data and the training (the generator's pixel scale and resolutions, the
   augmentation's rescale and scale ranges), never by a workaround around the network.

## Rejected

- **Padding** a small image into a 1024 canvas of the paper colour, in training and at inference: a fill colour that
  has to match the paper and a frame edge the model must learn to ignore, "an unknown fill, in two places" that every
  user of the weights would have to be told about.
- **Tiling** big requests into overlapping 1024 tiles at native resolution, stitched and merged with a whole-image
  pass: objects cut at the tile borders, duplicates in the overlaps, a second pass to merge.
  Both hide a gap in the training data instead of closing it. Reopen only with a measured case that data and
  training cannot fix.
- **torchvision's bilinear stretch.** Three drawings at half size (`INTER_AREA`), stretched to the input before the
  model, with a checkpoint trained on the bilinear stretch, 266 objects lost: torchvision 31 (11.7%), `INTER_CUBIC`
  22 (8.3%), `INTER_LANCZOS4` 23 (8.6%), `INTER_NEAREST` 39 (14.7%). Cubic loses 29% fewer than torchvision with no
  training on it.
- **Lanczos** instead of cubic: the same within the noise (23 against 22), and dearer.

## Consequences

- `tools/eval_coco.py --no-upscale` and `--shrink N` stay as measuring tools only.
- With `--cubic-up` a 640 image carries 1024 masks, so a loader worker commits about 2.3 GB instead of 1.3: the
  memory of the training machine is [0011](0011-machine-and-memory.md)'s business.
