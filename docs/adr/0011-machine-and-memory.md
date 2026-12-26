# 0011. The machine: hardware profile and memory guards

- Status: accepted, implemented (`tools/training/torch/bench_hw.py`, `hardware_profile()`, `cap_gpu_memory()`, `gpu_watch()` and `SceneCache` in `tools/training/torch/train.py`, `short_of_memory()` in `tools/training/torch/scenes.py`, `ScenePool` in `tools/training/torch/data.py`, `tools/training/torch/scene_worker.py`).
- Date: 2026-12-04

## Context

The batch, the memory layout and the number of loader workers depend on the machine (here an RTX 5070 12 GB, 20
cores, 32 GB RAM), and the training has to fit whatever machine it is started on, by itself, using the card to the
full.

A training fed by the plain `DataLoader` queue holds `--prefetch` batches of full scenes in every worker (a float32
image and a dense mask per object, 50-100 MB a plan), so memory grows with the workers. On Windows the memory that
runs out is the system commit (RAM + page file), not the RAM: an allocation can be refused with gigabytes of RAM
free. A step that does not fit the card is not failed by Windows either: it spills into shared GPU memory (system
RAM) and crawls.

## Decision

**Hardware profile.** `tools/training/torch/bench_hw.py` measures the machine once and writes `hw.json` in the repository root (per
machine, git-ignored): short pieces of the real `train.py` from the COCO weights. Every setting runs `--rounds` (3)
times, settings taking turns, the first epoch not counted, the median kept; every single run is kept in the file. A
batch that does not fit (or failed once) is dropped. A bigger batch -- and channels_last at it -- is taken only if
more than 5% faster (`--gain`; the LR is tied to the batch). It refuses to run while the GPU is busy (`nvidia-smi`).
Workers follow a rule, not a measurement: one per core, 4 cores left to the system, at most 12. `train.py` takes
`--batch`, `--workers`, `--channels-last` from `hw.json` when not given (without it: batch 2, 8 workers, no
channels_last); a run on a pass (`--pre`) takes at most `PRE_WORKERS` (6) loaders unless told. The first log line
says where the profile came from. `--cudnn-benchmark` stays a flag, off. The build (`tools/training/build_run.py`
`TRAIN_FLAGS`) gives `--batch 4 --gpu-mem 11 --workers 6` itself.

**GPU memory cap.** `train.py --gpu-mem GB` (default: what is free at the start less 1 GB;
`torch.cuda.set_per_process_memory_fraction`). A step that does not fit then fails at once instead of spilling into
shared memory.

**Memory guards: a worker pauses, never fewer workers, no scene lost.** `scenes.short_of_memory(mem_floor, gpu_floor)`
is asked by the worker before every scene: `ram_gb()` (the smaller of free RAM and commit still to be had) against
`--mem-floor` (default 2 GB), `gpu_free_gb()` (NVML through `ctypes`, every program counted, no CUDA context) against
`--gpu-floor` (0.5 GB). Short -> no scene is made, the worker sleeps (`scenes.SKIP_SLEEP`, 1 s) and asks again. Before
a training step `gpu_watch()` gives the allocator's cache back and pauses (0.2 s, at most 25) while the process holds
over 90% of its cap. A step out of GPU memory anyway is retried with the same batch from its compact copy; after
`--gpu-retries` (50) failures the run stops with an error. The step log shows `LOW xN` (draws skipped), free RAM and
GPU, `GPU-MEM waits N`; `gpu_wait` goes to `epochs.jsonl`. `train.py` sets `OPENBLAS_NUM_THREADS` / `OMP_NUM_THREADS` /
`MKL_NUM_THREADS` = 1 before the imports: OpenBLAS otherwise reserves memory for a thread per core in every process.

**Scene cache and light scene workers** (scenes made during a training, `--data`). Compact scenes
(`PlanDataset(compact=True)`: image uint8, masks packed 8 px a byte, `data.unpack()` on the card; ~3 MB a plan instead
of ~50). `train.py --cache N` (`SceneCache`): the producers fill a cache of N fresh scenes and pause while it is full;
the trainer takes fresh ones first and, with none left, a used one again -- it never waits. The cache does not look at
memory; the guard is in the worker only. The producers are `data.ScenePool`: `tools/training/torch/scene_worker.py` processes that
import no torch (numpy and OpenCV only, everything a scene is made with in `tools/training/torch/scenes.py`). Without `--cache` the
`DataLoader` stays. A cache that hands back used scenes hides producers that fall behind (`data wait` stays near zero
while the scenes repeat), so the build trains on a pass made beforehand ([0012](0012-augmentation-as-a-pass.md)), and
a `--pre` run uses no cache.

Runs of different batches are compared by images seen, not by epoch number.

## Alternatives rejected

- **Fewer workers when memory runs short**, or tuning `--workers` / `--prefetch` to fit the memory: trades load for
  memory; too few workers cannot feed batch 4 and the scenes repeat.
- **A cache that thinks about memory** (shrinking the used pool, refusing scenes under a memory floor): it trains on
  the same few scenes over and over; the guard belongs outside the cache, in the worker.
- **Skipping a batch that ran out of GPU memory**: loses scenes; the same batch is retried.
- **Checking the card's free memory before a step**: what a step needs is not known in advance;
  `torch.cuda.mem_get_info()` does not see other processes on Windows; `nvidia-smi` costs 50-100 ms a call.
- **Torch `DataLoader` workers as producers**: a sleeping worker holds over a gigabyte of commit (torch imported to
  wrap arrays); a scene worker without torch holds about a third of a gigabyte and starts a hundred times faster.
- **Scenes through shared memory blocks**: about 10% slower an image (the first touch of the pages falls on the
  trainer's thread).
- **Tuning at every start**, **a batch chosen from a table of card sizes**, **the fastest setting whatever the
  margin**: minutes at each start and a noisy answer that changes the LR; only the real step is an honest test.
- **`cudnn.benchmark`**: slower here, the tensor sizes inside a step vary.
