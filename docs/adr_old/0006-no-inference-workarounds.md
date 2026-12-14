# 0006. Inference stays standard: no tiling, no padding

- Status: accepted (author's decision)
- Date: 2026-12-02

## Context

Every request goes through the standard torchvision `GeneralizedRCNNTransform`, which scales it to the 1024 input:
- big plans are shrunk;
- small ones are stretched.

Each direction costs something:
- **Big requests lose small details.** A 1936 px photo shrunk to 1024 loses short wall stubs of 2–3 px. On a crop of
  that photo run at native resolution, the same checkpoint (v23 e070) found 46 walls instead of 27. It also lost the
  dashed openings and some windows, because it was never trained at that scale (0004).
- **Small requests get blurred.** A 640 px plan stretched to 1024 is blurred. Run as is, without stretching, the poly
  AP was worse: 0.280 against 0.336 for v18 e160 (0004).

Two workarounds at inference were considered:
1. **Padding.** Put a small image into a 1024 canvas filled with the paper colour, instead of stretching it, in
   training and at inference alike (v20 idea, 2026-12-01).
2. **Tiling.** Cut big requests into overlapping 1024 tiles at native resolution, stitch the objects cut by the tile
   borders, and merge the result with a whole-image pass for the large objects (2026-12-02).

## Decision

Neither is done, in training or at inference. The published weights work with the standard torchvision pipeline as
is: one image in, the standard resize, one forward pass. There is no extra pre- or post-processing. Training images
go through the same standard resize: a 640 plan is stretched to 1024 in training exactly as it will be in use (v20).

Why:
- A user of the weights must not need our own tiling, stitching or padding code to get the quality we report. Every
  such step would have to be documented, ported and explained, and would fail silently without it.
- Each workaround creates problems of its own:
  - tiling: objects cut at the tile borders, duplicates in the overlaps, a second pass to merge;
  - padding: a fill colour that has to match the paper, and a frame edge the model must learn to ignore.
- Both hide a gap in the training data instead of closing it.

## Consequences

- Scale problems are fixed in the data and the training: the generator's pixel scale, the share of plans
  downscaled to 640 (v20), the augmentation scale range. The inference code stays as is.
- `tools/eval_coco.py --no-upscale` and `--shrink N` stay as measuring tools only.
- The question is closed. Reopen it only with a measured case that data and training cannot fix.

See also [0004](0004-real-ruler-and-label-stamps.md) and [0005](0005-dataset-evolution.md).
