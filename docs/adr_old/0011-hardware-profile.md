# 0011. The training adapts to the machine: one measurement, kept in `hw.json`

- Status: accepted by the author (2026-12-03), implemented (`tools/bench_hw.py`, `train.py` reads `hw.json`),
  measured on this machine. Not closed: measured on one machine only; channels_last compared at batch 6 only;
  whether batch 2 or 4 trains better (not faster) is not known
- Date: 2026-12-03

## Context

The batch, the memory layout and the number of loader workers were picked by hand for one machine (RTX 5070 12 GB,
20 cores, 32 GB RAM). The author: the GPU was paid for and should be used to the full; and not everybody can afford
such a card -- the training has to fit whatever machine it is started on, by itself.

A first measurement on this machine (v31s3m stopped for it, 2 epochs of 160 images per setting, from `last.pt` of
epoch 39, stage `4+`), ms per image:

| setting | epoch 1 / epoch 2 |
|---|---|
| batch 4 (as it ran) | 70.0 / 71.2 |
| batch 4 + `cudnn.benchmark` | 91.9 / 84.4 |
| batch 4 + channels_last | 69.4 / 68.8 |
| batch 4 + both | 85.0 / 133.8 |
| batch 6 | 79.2 / 80.0 |
| batch 8 | 77.8 / 78.4 |
| batch 8 + channels_last | 75.3 / 75.3 |
| batch 4, again at the end | 82.5 / 82.5 |

- `cudnn.benchmark` is slower, clearly: the tensor sizes inside a step vary (proposals, masks), and cuDNN keeps
  timing its algorithms anew.
- Everything else is inside the noise: the same setting gave 70 and 82.5 ms, 15% apart; the machine was idle after
  the measurement (41 C, CPU 8%), the cause is not known. No setting showed a gain that stands above it.
- The author: such a measurement is long, so it is made once, its result kept in a JSON file, and the training
  picks it up.

## Decision

- `tools/bench_hw.py` measures the machine once and writes `hw.json` in the repository root (per machine,
  git-ignored): short pieces of the real `train.py`, the heaviest stage (`all`), from the COCO weights.
  - Every setting is run `--rounds` (3) times, the settings taking turns, the first epoch of a run not counted; the
    number of a setting is the median. One run lies -- see the 15% above.
  - A batch that does not fit the card's memory is dropped: on a small card this is the main result.
  - The batch changes the training itself (the LR is tied to it), so a bigger batch -- and then channels_last at
    that batch -- is taken only if it is more than 5% faster.
  - The workers follow a rule, not a measurement: one per core, 4 cores left to the system, at most 12, ~~no more than
    the RAM allows at ~1.2 GB each~~ (2026-12-04, 0027: never fewer for memory -- the memory is guarded in the worker
    and the cache). With the scene cache (0009) more of them only pause on a full cache.
  - It refuses to run while the GPU is busy (`nvidia-smi`: load over 30% or over 35% of the memory taken):
    measuring next to a training spoils both. `torch.cuda.mem_get_info()` does not show other processes on Windows.
  - `hw.json` keeps every single run, so the spread is there to see.
- `train.py`: `--batch`, `--workers`, `--channels-last` not given are taken from `hw.json`; without the file the old
  defaults (batch 2, 8 workers). What is given on the command line wins. The first line of the log says where the
  profile came from.
- `--cudnn-benchmark` stays as a flag, off, with the measurement in its help.

## The measurement of this machine (2026-12-03)

RTX 5070 12 GB, 20 cores, 32 GB RAM, 12 workers; stage `all` from the COCO weights, ms per image:

| batch | round 1 | round 2 | round 3 | median |
|---|---|---|---|---|
| 2 | 85.3 | 86.6 | 85.9 | 85.9 |
| 4 | 81.9 | 82.8 | 82.2 | 82.2 |
| 6 | 81.1 | 82.1 | 80.8 | 81.1 (then failed: out of memory in 2 of 2 more runs) |
| 8 | does not fit | | | |

- Repeats of one setting differ by under 2%: the 15% of the first, short measurement was the measurement.
- Batch 4 is 4.3% faster than batch 2, batch 6 no faster than 4 and on the edge of the memory; channels_last at
  batch 6: 81.1 against 81.7, no gain. `hw.json`: batch 2, no channels_last, 12 workers.
- By torch's profiler (batch 4, stage `4+`): of a 256 ms step the GPU computes 240 ms (90%); the CPU waits for it
  199 ms in 124 waits; 25 ms are layout conversions NCHW <-> NHWC, gone with channels_last (step 248 ms). So the card
  is the limit, and "data sent back and forth" (0009, an earlier guess) was wrong: nothing but sizes and indices
  comes back. The author's reading: his 2024 machine showed 100% because the card was the slow part there too, only
  slower; here the same software leaves about 10% between the kernels.

Two faults found by this run, fixed:
- **Shared memory.** The first full run hung on batch 8: Windows does not fail a step that does not fit, it lets it
  spill into "shared GPU memory" (system RAM) -- 1.3-1.5 s an image against 0.08, two epochs took 205 and 244 s.
  The author: TensorFlow could forbid growing and stay out of shared memory, and it was not for nothing. Now
  `train.py` limits its own GPU memory (`--gpu-mem`, default: what is free at the start less 1 GB --
  `torch.cuda.set_per_process_memory_fraction`): batch 8 fails in 14 s with an out-of-memory error. The cache is
  given back to the driver once an epoch (`empty_cache`), and the `gpu` figure of the log is the peak of one epoch.
  A run of the measurement is also cut off after 240 s.
- **A batch on the edge.** Batch 6 fitted three times and then twice did not, and was still chosen. Now a setting
  that failed once is dropped and the choice is made again. `hw.json` of this machine was corrected by hand from
  the recorded runs.

## Rejected

- Tuning at every start of a training: about 10 minutes each time, and a noisy answer that would change the batch --
  and with it the training -- from run to run.
- Picking the batch from the card's memory size by a table: the memory a step needs depends on the plans (objects
  per image) and the stage; running the real step is the only honest test.
- Taking the fastest setting whatever the margin: inside the noise it would be a coin toss that changes the LR.

## What it does not do

- It does not make the GPU load 100%: the rest of the step is torchvision's Mask R-CNN itself (0009, profile).
- The runs of different batches are not the same training: compare them by images seen, not by epoch number.

See also [0009](0009-scene-cache.md), [0002](0002-training-schedule.md).
