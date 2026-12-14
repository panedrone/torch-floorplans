# 0018. Sensitivity to the size of the request

- Status: proposed by the author (2026-12-03), measured (below); the change is [0021](0021-cubic-upscale.md)
  (INTER_CUBIC upscale in inference and training). Not closed: see 0021
- Date: 2026-12-03

## Context

The author, in the viewer with v36w1 e200, the same plan (`2.jpeg` of the viewer pool, a photo of a printed sheet)
twice:

| file | file size | model input | objects (viewer's counter) |
|---|---|---|---|
| `2.jpeg` | 1936 x 1936 | downscaled by the server to 1024 x 1024 | 132 |
| `2_x0.5.jpg` | 968 x 968 (a half-size copy) | upscaled to 1024 by torchvision (min_size = max_size = 1024, 0002) | 130 |

To the eye the two results are the same; the author counted four objects lost on the smaller one. The model sees
the plan at the same scale both times: the inputs differ only in the resampling (one area downscale against a
halving, a JPEG and a 1.06 upscale). Which file is the original: `2.jpeg`, by the name of the copy.

## What is already there (the author asked whether it had been tried)

It was tried and kept, in every training set since:
- v20 (0004): half of the synthetic plans downscaled to 640, so that training sees the upscaling blur of small
  requests (`mix_sets.py --small 0.5 --small-side 640`). Measured then: the 640 real plans fed as they are, without
  upscaling, gave poly AP 0.280 against 0.336 upscaled.
- v27 (0007): `--export-like` -- the 640 copies go the way the 2024 set was exported: a random downscale
  interpolation, some stretched to a square, JPEG 60-95. Made to keep that set's resize dirt once its plans left the
  training. v36 and v37 are built with it.
- Augmentation (`augment.py`): a down-and-up round trip (`p_rescale` 0.5, to 0.7-0.95 of the side, random
  interpolations) -- 968 / 1024 = 0.95 is inside it; JPEG 50-90 in the scan noise; the affine scale 0.65-1.4.

So "the model never saw such input" does not explain it. What the case shows is instability: two inputs that differ
by resampling give different sets of objects.

## Not known

- Whether the lost objects were near the score threshold (0.5) and flip with any small change of the input, or
  confident objects that the resampling erases.
- How often it happens: one plan, one pair.

## Measured (2026-12-03, v36w1 e200, CPU, score 0.5)

Objects of the file as it is matched by mask (IoU 0.5, same class) to those of a smaller copy; "lost" = no match at
0.5 in the copy. 7 plans of the viewer pool, 756 objects:

| copy | lost | of them with score < 0.7 | new |
|---|---|---|---|
| x0.75, INTER_AREA | 24 (3.2%) | 17 | 15 |
| x0.5, INTER_AREA | 49 (6.5%) | 22 | 27 |
| x0.5, INTER_AREA + JPEG 85 | 48 (6.3%) | 22 | 33 |
| x0.5, INTER_LINEAR | 49 (6.5%) | 23 | 32 |

- The downscale interpolation and the JPEG change nothing.
- Two kinds of plans. The photos of 1936 px (`1.jpeg`-`4.jpeg`, `2.jpeg` the author's pair): their half is 968 px,
  still about the model input; 3-7 lost a plan, almost all near the threshold (0.51-0.68), most still there below
  0.5 -- threshold noise. The drawings of 1045-1280 px (`7.jpg`, `2.jpg`, `3.jpg`): their half is 520-640 px,
  stretched to 1024 by torchvision; 6-15 lost a plan, walls with score 0.9-1.0 going to 0 -- a real loss.

Then the author's idea -- the upscale done by us, not by torchvision -- on those three drawings (x0.5, INTER_AREA,
then stretched to the 1024 input before the model, so torchvision does nothing), 266 objects:

| upscale of the x0.5 copy | lost | new |
|---|---|---|
| torchvision (bilinear, as now) | 31 (11.7%) | 13 |
| INTER_CUBIC | 22 (8.3%) | 11 |
| INTER_LANCZOS4 | 23 (8.6%) | 12 |
| INTER_NEAREST | 39 (14.7%) | 19 |

A cubic upscale loses 29% fewer objects than torchvision's, with no training on it (the 640 copies of training are
stretched by torchvision too). Not tried: the same in training, so that both sides match.

## Proposed (not decided)

Measure before changing anything: the model on the viewer pool plans at several sizes of the same file (x1, x0.75,
x0.5, with and without JPEG), objects matched across the sizes by mask, the unmatched ones counted with their scores.
- If the flipped objects sit near the threshold: it is the threshold, not the resize -- nothing for the data to fix.
- If confident objects vanish: the augmentation lacks it -- candidates are a bigger `p_rescale` or `--small` share, a
  second resample in a row (a downscaled JPEG that is resized again, as here), or a consistency loss between two
  sizes of one scene (a change of the training, not of the data).

See also [0002](0002-training-schedule.md), [0004](0004-real-ruler-and-label-stamps.md), [0005](0005-dataset-evolution.md),
[0006](0006-no-inference-workarounds.md).
