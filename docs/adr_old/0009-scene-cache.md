# 0009. Scene supplier: a cache, not a worker count

- Status: accepted by the author (2026-12-03), implemented (`train.py --cache`), measured on v31s3. Not closed: the
  GPU stays at ~85% with batch 4 as well -- the main Python thread is the limit (2026-12-05: on the sheets of v45+ the limit was the
  producers, hidden by the re-used scenes of the cache; see docs/adr/0034)
- Date: 2026-12-03

## Context

The training fed on the plain `DataLoader` queue: every worker held `--prefetch` batches of full scenes (a 1024 image
as float32 and one dense mask per object, 50-100 MB a plan). Memory grew with the number of workers, so the only knob
was the worker count; v31s3 fell with a `MemoryError` at 8 workers and was restarted with 4, then 6. The author: that
is a crutch -- his own supplier (an earlier project, written by hand) kept a cache of ready scenes, any number of
workers, and skipped producing while the cache was full; CPU and GPU both stayed loaded. The idea was lost on the way
here.

Measured before (v31s3, epoch 67, 6 workers): validation 14 s of every 45-64 s epoch, in the main process, GPU near
idle; data wait 16-27 ms of a ~215 ms step; workers 44-76% of a core each, CPU 40% of 20 cores; the main process 97%
of one core; GPU 80-84% on the steps, 0-25% during validation. In the workers the masks, uint8 all the way, were
turned into float32 at the very end (4 MB an object) and thresholded back -- the allocation that failed.

## Decision

- **Compact scenes** (`PlanDataset(compact=True)`): the image uint8, the masks packed 8 px per byte; `data.unpack()`
  restores both on the GPU. A plan of ~40 objects: ~3 MB instead of ~50.
- **Scene cache** (`train.py --cache N`, `SceneCache`): the workers produce all the time; a thread moves the scenes
  into a cache of N fresh ones and pauses only while it is full (the skip). The trainer takes fresh scenes first and,
  with none left, a random used one again -- it never waits for the producers. Memory is bounded by the cache
  (2 x N compact scenes), not by the workers.
- `--val-every N`: validation only every N epochs and on kept checkpoints; the checkpoint is not chosen by it (0004).
- The step log shows the data wait and the cache: fresh + used, share of repeats, producer pauses.

Rejected: tuning `--workers` / `--prefetch` to fit the memory (what was being done): it trades load for memory.

## Measured after (v31s3, epoch 77, 12 workers, cache 96)

| | queue, 8 workers | cache, 12 workers |
|---|---|---|
| step | 196 ms | ~148 ms |
| data wait per step | 12-27 ms | ~0 |
| epoch | 40-45 s (with validation) | ~24 s (validation every 10th) |
| GPU on the steps | 80-84% | 72-92%, ~85% |
| python processes, RAM | ~2.1-2.6 GB each, 17+ GB | 11.8 GB in all |
| repeats | -- | 0-1%: the cache stays full, the producers pause |

The producers are now faster than the trainer (CPU 36%: they pause on a full cache), so the limit is the consumer --
one Python thread driving the GPU. The next step for the GPU is batch 4 (LR is tied to the batch: a new run, not a
resume).

Batch 4 (v31s3b4, from COCO, the heads stage): 259 ms a step = 65 ms an image (batch 2 on the cache: 73, on the queue:
98), data wait 4 ms, the cache full, GPU 75-92%. 11% faster per image, the GPU load the same.

## The limit is the machine's memory (2026-12-03)

The author: track the system memory, not the cache size -- anything may be started on the machine next to the
training. `train.py --mem-free GB` (default 4, with `--cache`): while less than that is free (`GlobalMemoryStatusEx`
/ `/proc/meminfo`, no new dependency), the producers pause and the cache gives its used scenes back, down to 4
batches; the first 4 batches are let in whatever the memory, so the trainer always has something to take. The step log
shows the free RAM and `LOW` when it happened. `--cache N` stays as the upper bound of scenes kept. Not covered: the
workers' own memory (about 1 GB each) is not given back.

~~While the memory is low the producers pause.~~ (2026-12-03) Wrong, seen on v31s3m: a test run next to it took the
memory down to 0.9 GB, the producers stood still, and for about one and a half epochs (19-20) the trainer took the
same 16 used scenes again and again (86-100% repeats; the loss fell from 0.94 to 0.52 on them and was back at 0.92
at epoch 21). Now a low memory only shrinks the cache to 4 batches -- the used scenes are given back, no stock of
fresh ones is kept -- and scenes are still produced as they are taken. Checked on a stand-in loader: 200 takes, 200
different scenes, with and without memory. e020 of v31s3m was written right after those epochs.

~~Now a low memory only shrinks the cache to 4 batches.~~ (2026-12-04) Replaced by 0027: while the memory is short
nothing goes into the cache, the scene in hand waits (none is lost), the used pool keeps its full size; the workers
themselves sleep and skip a scene below `--mem-floor`.

## The memory that runs out is the commit, not the RAM (2026-12-03)

Found on v33s3 / v34s3: the log said `LOW` all the time and the trainer took the same 16-24 scenes again in 40-59% of
its takes -- with gigabytes of RAM free. On Windows a process is refused memory when the system COMMIT limit (RAM +
page file) is reached, and the system stood at 73 of 74 GB committed. That is also what the first `MemoryError` of
v31s3 was (100 MB refused with 20 GB of RAM free).
- A loader worker commits 1.9 GB while using 0.8. Measured by import: numpy + cv2 0.61 GB -- OpenBLAS reserves
  memory for a thread per core (20 here) in every process; torch another 0.74 GB (its CUDA libraries, loaded and
  unused). With `OPENBLAS_NUM_THREADS` / `OMP_NUM_THREADS` / `MKL_NUM_THREADS` = 1, set by `train.py` before the
  imports and inherited by the workers, numpy + cv2 commit 0.02 GB: a worker 1.34 GB instead of 1.9, 6.7 GB less
  for 12 workers.
- `--mem-free` now watches the smaller of the free RAM and the commit still to be had.
- Under low memory the used scenes are no longer given back (96 compact scenes are half a GB; a pool of 16 meant
  the same scenes over and over); only no stock of fresh ones is built. v34s3 after that: `LOW` still shown,
  repeats 0%, 72 ms an image.
- 6 workers are too few for batch 4 (repeats 41-59%: about 13 images a second are needed, a worker makes about
  one); 12 keep up. `bench_hw.py`'s rule for the workers (at most 8, 2 GB each) is too careful for this machine.
- Not done: workers without torch at all (another 0.74 GB each) -- `multiprocessing` on Windows imports the
  trainer's main module, and with it torch, into every worker; it takes workers started as plain subprocesses.
  About 20 GB of the commit belong to no process's private memory (the GPU's allocations and shared sections are
  charged there); not looked into.

## Threads (2026-12-03, asked by the author)

- One `Condition` guards everything the two threads share (the fresh and the used scenes, the counters). Only the
  trainer thread takes scenes, only the cache thread reads the loader.
- A scene is shared, never copied, and may be taken again: nobody changes it in place; `unpack()` builds its own
  tensors on the device.
- A hole, found and closed: an exception on the producer side (a dead worker, `MemoryError`) killed the cache thread
  quietly, and the trainer would have gone on for ever on the used scenes alone. Now it is kept and raised in the
  trainer on the next take.
- ~~The "hang" at the start: about 5 minutes of silence while 12 workers start. Not fixed.~~ (2026-12-03) Wrong: it
  was never minutes -- the waits were misjudged; by the process and file times the start takes ~25 s, 22 of them
  the 12 workers starting one after another, each waiting for its 15 MB copy of the labels. No deadlock either
  (stacks by py-spy). Fixed: a worker reads the labels itself (`PlanDataset.__getstate__`), nothing is sent, the
  workers start together -- first scene after 4.8 s instead of 22.1 s (12 workers).
- ~~Not handled: Ctrl-C can leave worker processes behind.~~ (2026-12-03) Fixed: torch's watchdog only looks while a
  worker waits for work; a worker whose finished scene nobody reads hangs in the queue's feeder thread for ever. Now
  every worker waits on the trainer process itself (`_die_with_parent`) and leaves at once. Checked: the trainer
  killed hard, 4 of 4 workers gone within 4 s.

## Why the GPU is not at 100% (2026-12-03, profile by py-spy, batch 4)

The loader is out of it: data wait 4-7 ms of a 266 ms step, the cache full. The main thread holds the GIL 9% of the
time, so Python is not the limit either. The rest of the step it waits inside the model: 55% of the wall time in the
forward, 20% in the optimizer step (the wait for the backward pass). torchvision's Mask R-CNN training step is many
small operations with a GPU -> CPU round trip each (decoding the proposals, NMS, matching labels to anchors and to
proposals, sampling) -- between them the GPU idles for a moment. That is the ~80-90% on the steps; the drops to zero
are the epoch ends (`last.pt` written every epoch, validation and `eNNN.pt` every 10th). ~~Not tried: `cudnn.benchmark`, a bigger batch~~ (2026-12-03) tried, see [0011](0011-hardware-profile.md): no gain above the noise,
`cudnn.benchmark` slower.

The epoch ends (2026-12-03, the author): the steps and the checkpoint were written by the same thread, so the GPU got
no work while the weights went to the CPU and the disk. Now the trainer only takes a snapshot on the device (the
weights go on changing) and a `Writer` thread copies and writes `last.pt` / `eNNN.pt`, through a `.tmp` and a rename;
one at a time, the next one waits for the previous; an error of the writing is raised in the trainer; not a daemon, so
no file is left half-written. Checked: the files have the same keys as before, load as a model, a run resumes from
them. The gain on the GPU graph is not measured yet.

A power loss (2026-12-03, v36w1 at epoch 155): ~~no file is left half-written~~ -- true for an exit, not for a power
loss. The rename had reached the disk and the data had not: `last.pt` gone, `last.pt.tmp` unreadable, zero bytes at
the end of `epochs.jsonl`; the run went on from `e150.pt`, 5 epochs lost, the optimizer state with them. Now every
checkpoint is `fsync`ed before the rename (`save_durable`), and every line of `epochs.jsonl` after it is written
(`append_durable`). Checked on a test file only; the power loss itself is not reproduced.

See also [0002](0002-training-schedule.md).
