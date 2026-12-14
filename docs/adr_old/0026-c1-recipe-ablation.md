# 0026. The c1 recipe taken apart: cubic upscale, clean images, strength of the light / paper augmentation

- Status: proposed (2026-12-04). Not closed: the queue `runs/queue_v39abd.ps1` (started the fifth time on 2026-12-04, at
  batch 4 and LR x4 -- the author; v39c1 was batch 2) was stopped by the author on 2026-12-04 ("stop it then; generate
  the synthetic set by the rules"): v39d1 is trained in full (120 epochs), v39a1 stopped at epoch 23, v39b1, v39c2 and
  the ruler `runs/ruler_v39abd.txt` never ran. Nothing is decided about `--cubic-up`, `p_clean` 0.4 and the light /
  paper shares; the data they were to be compared on (v39) is replaced by v40 (0028) -- whether the ablation is run
  again on v40 is the author's call
- Date: 2026-12-04

## Context

v39c1 e120 by eye (the author, 13 plans of the viewer pool): the dirty, dark, big drawings are almost ideal, the
clean small ones lose walls; "what gives hope first fades later". The author's suspicions: the augmentation swings
too wide (the net is taught that the world is grey and gloomy, or blinded by the sun), or the stages are too short;
and the question what the 2024 project had that never gave such failures.

Measured 2026-12-04 (GPU, the ruler of 0004: 36 Latin real test plans of 640 px, `--merge-f`, `plan_io.prepare`).

**1. v39c1 over its epochs: no fading on the ruler, and no gain after e030-e040.**

| v39c1 | e010 | e020 | e030 | e040 | e060 | e080 | e100 | e120 |
|---|---|---|---|---|---|---|---|---|
| poly AP | 0.200 | 0.256 | 0.286 | 0.295 | 0.301 | 0.304 | 0.298 | 0.297 |
| wall AP50 | 0.62 | 0.65 | 0.66 | 0.65 | 0.66 | 0.66 | 0.65 | 0.65 |
| synthetic val loss | 1.005 | 0.716 | 0.634 | 0.591 | 0.485 | 0.461 | 0.443 | 0.443 |

The synthetic validation keeps improving to the end; the real plans stop at e030-e040. What is learned after that is
about the synthetic drawings only. Walls found (score 0.5) on four clean pool plans, e030 / e050 / e120:
2-Bed-1-Bath 36 / 37 / 37, `example5` 52 / 56 / 50, `example4` 48 / 47 / 46, the 640 px plan `540cb...` 41 / 41 / 33.

**2. The clean plans degraded the way the augmentation degrades** (grey paper 215 and 180, low contrast, washed-out
ink, blur 1 and 2, rescale round trip 0.5, JPEG 25, noise 12; same four plans, e030 / e050 / e120): on
2-Bed-1-Bath, `example5` and `example4` no variant finds more walls than the clean original (+-2); blur loses them
(blur 2: 20-23 of 37-46). On `540cb...` grey paper 180 and noise give e120 37 and 39 walls against 33 (wall area
60k and 58k px against 45k) -- but they give e030 the same kind of gain (46 against 41). So "the net expects a grey
world" is not shown on three plans of four, and where it shows it is there from e030, not grown over the epochs.

**3. The last checkpoint of every run on the ruler** (poly AP / wall / window AP50):

| runs | training data | poly AP | wall | window |
|---|---|---|---|---|
| v15-v19 | synthetic only | 0.351-0.365 | 0.73-0.74 | 0.53-0.72 |
| v20-v26 | synthetic + the real train plans of the 2024 set (25% of the draws, 0004) | 0.446-0.456 | 0.82-0.83 | 0.83-0.85 |
| v27, v27s | synthetic only | 0.365-0.368 | 0.70-0.72 | 0.54-0.55 |
| v28s3-v35w2 (runs past e050) | synthetic only | 0.325-0.344 | 0.67-0.73 | 0.43-0.52 |
| v36w1 e200 | synthetic only | 0.321 | 0.72 | 0.41 |
| v37w1 e120 (200-epoch schedule, torchvision upscale, `p_clean` from e063) | v37 | 0.330 | 0.71 | 0.38 |
| v37c1 e120 (c1: 120 epochs, `--cubic-up`, `p_clean` 0.4 from the start) | v37, the same | 0.296 | 0.66 | 0.39 |
| v38c1 e050 | v38 | 0.292 | 0.68 | 0.37 |
| v39c1 e120 | v39 | 0.297 | 0.65 | 0.38 |

- What the 2024 project had: the real drawings themselves. With them in training the ruler is 0.45 (walls 0.82,
  windows 0.84); without them it never was above 0.37.
- Synthetic only went down, not up, with the generator versions after v27: 0.368 -> 0.297, windows 0.72 (v19) ->
  0.38. The ruler is 36 clean plans of 640 px -- exactly the kind that "used to be ideal".
- The closets (0025), tiles, jambs and clutter (0022-0024) did not move it: v37c1 0.296, v39c1 0.297.
- The c1 recipe costs 0.034 poly AP and 0.05 wall AP50 on the same data at the same epoch (v37w1 0.330 / 0.71 against
  v37c1 0.296 / 0.66). Three things differ and are not told apart: the schedule (heads 12 / 4+ 36 / all 72 epochs
  against 20 / 60 / 40 by e120, the LR drop inside), `--cubic-up`, `p_clean` from the start.
- A fourth difference hides in `--cubic-up`: its workers commit about 2.3 GB each instead of 1.3 (0021), the memory
  guard pauses them, and the trainer takes scenes from the cache of 96 again. Seen in the terminal only: v39c1 17-49%
  repeats by parts of an epoch; v39a1 at epochs 3-5 (the fast `heads` stage, 1.7 GB of commit free, the viewer server
  holding 5.4 GB) 93-100%. Never logged, so the runs cannot be compared by it. From v39b1 on `epochs.jsonl` has
  `again`, the share of an epoch's scenes that were repeats.
- The ruler measures closeness to the labels of the 2024 set too (what is a window, an opening), so a part of the
  window fall may be the labelling rules moving apart (0012, 0001), not the eye.

## Proposed

Three runs on `data/train_v39`, 120 epochs, each one change away from v39c1, and the v39c1 recipe itself once more
(`runs/queue_v39abd.ps1`; `train.py --augment FILE` added for it), then the ruler on e060 and e120 of all of them
and of v39c1 into `runs/ruler_v39abd.txt`:

| run | change | asks |
|---|---|---|
| v39a1 | no `--cubic-up` | does the cubic upscale in training cost the walls (0021) |
| v39b1 | `p_clean` 0 (`runs/augment_v39b1.json`) | do the clean images cost them (0019) |
| v39d1 | `p_light` 0.4 -> 0.15, `p_paper` 0.25 -> 0.1, `p_watermark` 0.25 -> 0.1, `p_badge` 0.2 -> 0.1 (`runs/augment_v39d1.json`) | the author's suspicion: the augmentation swings too wide |
| v39c2 | none: the v39c1 recipe | the baseline on the same code as the three |

Restarted the same night (v39a1 stopped at epoch 17 and deleted): the first queue had `--workers 10`, a worker
count cut for memory, which 0027 forbids. Now no `--workers` (12 from `hw.json`), every run on the code with the
memory guards of 0027 and with `again` in `epochs.jsonl`; order d1, a1, b1, c2. v39c1 itself ran with 10 workers on
the older guards, hence v39c2: the three are compared with it, and c2 against c1 shows what the code change alone moves.

Stopped again after 3 epochs of v39d1 (deleted): cache 0 + 15, 100% repeats, 0.6-1.1 GB of commit free (0027,
"2026-12-04"). Nothing of the queue has run to the end.

Started the third time once the scene workers stopped loading torch (0027, "light scene workers"): the same
recipe then ran with a full cache and 0% repeats.

Stopped at epoch 41 of v39d1 and started the fourth time at `--batch 1` (the author: no batches, 0027). All four
runs are batch 1, so the three ablations are compared with v39c2, not with v39c1; v39c2 against v39c1 now
shows the batch (and the EMA in one call, the same arithmetic) on top of what two runs differ by. The 41
epochs at batch 2 are kept as `runs/r50v2_1024_v39d1_b2`.

Stopped by the author at epoch 10 of v39d1 (batch 1); its 9 epochs are kept as `runs/r50v2_1024_v39d1_b1`.

Started the fifth time at `--batch 4 --gpu-mem 11` (the author; measured in 0027: batches 1, 2 and 4 differ by a
few per cent in speed). All four runs are batch 4 with LR x4.0 and 316 images an epoch: the three ablations are
compared with v39c2, and v39c2 against v39c1 shows the batch.

The spread between neighbouring epochs of one run is about 0.01 poly AP (table 1), so only a difference of 0.02 or
more counts. The schedule itself (short against long) is not in this queue: if none of the three explains the 0.034,
it is what is left.

## Not covered

- Why the windows fell from 0.72 to 0.38 between v19 and v36: not looked at by plan.
- Real drawings in training again (v20-v26): the goal is to do without the 2024 set; the table only says what that
  costs today -- 0.15 poly AP.

See also [0004](0004-real-ruler-and-label-stamps.md), [0019](0019-clean-images-in-augmentation.md),
[0020](0020-short-schedule.md), [0021](0021-cubic-upscale.md), [0025](0025-closets-in-normal-plans.md).
