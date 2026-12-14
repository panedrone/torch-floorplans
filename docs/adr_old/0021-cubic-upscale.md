# 0021. Small images stretched by INTER_CUBIC, the same in training and inference

- Status: accepted by the author (2026-12-03), implemented (`plan_io.prepare`, `train.py --cubic-up`). Not closed:
  v37c1 trained with it is 0.034 poly AP / 0.05 wall AP50 below v37w1 on the ruler, together with two other changes;
  v39a1 (the v39c1 recipe without `--cubic-up`) is training to tell (0026)
- Date: 2026-12-03

## Context

0018: a drawing of ~600 px stretched to the 1024 input loses confident walls; the downscale interpolation does not
matter, the upscale does. torchvision stretched every image smaller than the input (bilinear), in training (the 640
copies of `mix_sets.py`) and in inference alike. The author: do not trust torchvision with it -- resize ourselves,
the best way, and the same way on both sides. Measured on v36w1 e200 (trained on the bilinear stretch), three
drawings at half size, 266 objects: lost with torchvision 31, with INTER_CUBIC before the model 22, LANCZOS4 23,
NEAREST 39.

## Decision

- **Inference** (`plan_io.prepare`, used by the WinForms server, `predict.py`, `eval_coco.py`, the ONNX path): an
  image smaller than the input is stretched to it by INTER_CUBIC; bigger ones as before (INTER_AREA). torchvision gets
  exactly the input size and does nothing. For every checkpoint, old ones included -- for those it is the measured
  gain above.
- **Training** (`train.py --cubic-up`, `PlanDataset(up_to=...)`, `data.load_image`): an image smaller than `--size`
  is stretched by INTER_CUBIC when loaded, before the augmentation, and its masks are drawn from the labels at the
  new size (not stretched). Validation the same. Without the flag: as up to v37.
- Checked: 640 copies of data v37 -> 1024 x 1024, mask pixels x2.39-2.53 (x2.56 expected: thin polygons rasterize
  relatively fatter at 640), the mean grey under the masks unchanged (masks on the drawing); 1024 images untouched;
  `prepare` up / down / equal.

Cubic, not LANCZOS4: the same within the noise (22 against 23), cheaper.

## The scene supplier on it (2026-12-03)

A loader worker commits ~2.3 GB instead of ~1.3 (0009): the 640 copies now carry 1024 masks. With 12 workers the
system commit ran out (2 GB free) and 34-56% of the scenes were repeats; v37c1 resumed at e010 with 10 workers:
still 22-49% repeats, the fresh stock at 0-7 and the producers not pausing -- the workers do not keep up with the
trainer (~10 images a second at batch 2), as on the dense plans of 0016 (20-45%). Not fixed; the run goes on.

## Run

v37c1: data v37 (`hollow-piers` 0.25, 0017), `p_clean` 0.4 (0019), `--epochs 120` (0020: heads 1-12, 4+ 13-48,
all 49-120, LR drop from 102), batch 2, `--cubic-up`. Three changes against v36w1 at once; the 120-epoch schedule is
new as well. The grey walls of `example4` / `example5` and the small drawings of 0018 are its measures.

Seen by the author in the viewer (2026-12-03, kept epochs up to e050): the doors better than in v36w1 / v37w1; the
annex of `example5` still bitten off. The run goes on.

See also [0018](0018-resize-sensitivity.md), [0020](0020-short-schedule.md), [0002](0002-training-schedule.md).
