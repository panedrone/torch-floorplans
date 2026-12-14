# 0027. Memory: guards that pause and wait, never fewer workers and never a lost scene

- Status: accepted by the author (2026-12-04), implemented (`data.py`, `train.py`, `bench_hw.py`). With light scene workers (no torch, the last section) the recipe that stood
  on 15-26 scenes runs with a full cache and 0% repeats, in the `heads` and the `all` stage (3 epochs each).
  Not closed: no whole run on it yet (the queue of 0026 is the first); the GPU floor of the worker (0.5 GB) and
  the retry of a batch out of GPU memory were not reached in the tests. Not closed after the batch measurements (the last two sections): two trainings at once
  are not measured; whether batch 4 with its LR x4 trains as well as batch 2 is the queue of 0026; the limit
  of 11 GB leaves 0.4 GB of the card to everything else and has not met a busy desktop. Before that: not
  run under real memory pressure -- the RAM hold and the GPU guard were checked on stand-ins (a fake loader, a
  200 MB GPU limit), the retry of a batch that ran out of GPU memory inside a real training was not seen
- Date: 2026-12-04

## Context

After the commit-limit crash of v34s3 (0009: 12 workers, 73 of 74 GB committed) the answer of another session was
the worker count: `hw.json` went from 12 workers to 6 (and back to 12 -- 6 cannot feed batch 4, 0009), and the rule
of `bench_hw.py` took the workers down by the free memory (`int((free - 8) / 1.4)`, 0011). The author: the number
of workers is not the knob -- 0009 already rejected trading load for memory. The memory itself is to be watched,
and a worker short of it sleeps briefly and returns without doing the work.

Then the author's second rule (2026-12-04): **no scene is lost**. A scene that is made is used; when the memory is
short it is not put into the cache for the time being, and what the cache holds is there for the trainer always
and unconditionally -- the GPU included. And the GPU memory needs its own guard that slows down near the limit.

## Decision

**The workers: never fewer for memory.** `bench_hw.py`: one per core, 4 cores left to the system, at most 12 --
the memory term is gone from the rule (0011 is changed by this).

**RAM, in the worker** (`PlanDataset(mem_floor=...)`, `train.py --mem-floor GB`, default 2, 0 = off): before a
scene the worker reads the free memory (`data.ram_gb()`: the smaller of free RAM and commit still to be had, 0009).
Below the floor it sleeps 0.2 s and returns `None` -- no image read, no augmentation, nothing allocated; `collate()`
drops it. No scene is lost: none was made. The check is a WinAPI call, cheap next to a scene.

~~**RAM, in the cache** (`SceneCache`, `--mem-free GB`, default 4): below it nothing is added to the cache. The scene the cache thread holds waits there and goes in once the memory is back -- it is not dropped. The loader queue fills, the workers stop on it. The trainer goes on with the fresh and used scenes the cache holds; the used pool is no longer shrunk (it was given back down to 4 batches, 0009). The one exception: an empty cache (the start) takes its first scene whatever the memory. `--mem-free` (4) above `--mem-floor` (2): the cache stops filling first, the workers stop working only after that.~~
(2026-12-04, the author, the same day: the cache does not think -- see "The guard is asked in the worker only" below.)

**GPU, before the step** (`gpu_watch()`): this process holding over 90% of its limit (`cap_gpu_memory`, 0011) ->
the allocator's cache is given back; while the live memory stays that high (the checkpoint writer's snapshot on the
card, ...), pauses of 0.2 s, at most 25, then the step goes ahead. In-process numbers only
(`memory_reserved` / `memory_allocated`): free, and the limit is counted against them.

**GPU, the step itself**: out of memory anyway (a scene with many objects, another program on the card) -> the
step's tensors are dropped, the allocator's cache given back, a pause of 0.2 s, and **the same batch again** from
its CPU / compact copy. Not dropped, not made smaller. Caught only up to `backward()`: from `unscale_()` on the
GradScaler holds state of the step. After `--gpu-retries` (50) failures of one batch running the run stops with an
error: a batch that never fits is not a passing shortage, and spinning on it in silence would be worse.

Shown: `GPU-MEM waits N` in bold yellow in the step line, `gpu_wait` in `epochs.jsonl`; the RAM side as before
(`ram ... free`, `LOW xN`).

## Rejected

- **Fewer workers when memory ran short** (`hw.json` 12 -> 6, the memory term in `bench_hw.py`): trades load for
  memory, as 0009 found already; 6 workers do not feed batch 4.
- **Skipping a batch that ran out of GPU memory** (the first version of this guard, 2026-12-04, the same day):
  loses scenes. Replaced by the retry of the same batch.
- **A low-memory cache that still lets scenes in up to 4 batches** (0009, 2026-12-03): the author's rule is that
  nothing goes into the cache while the memory is short.
- **Checking the card's free memory in advance**: what a step needs is not known before it runs;
  `torch.cuda.mem_get_info()` does not see other processes on Windows (0011); `nvidia-smi` costs 50-100 ms a call
  against ~80 ms an image. So the in-process watch before the step and the retry after it.
- ~~**Checking the GPU in the workers**: they do not touch the card; CUDA in a worker would cost a context of its own.~~ (2026-12-04: done after all, through NVML without a CUDA context -- below.)

## Risk to watch

0009 saw v31s3m train for an epoch and a half on the same 16 used scenes while the producers stood (86-100%
repeats, loss down to 0.52 and back to 0.92). Here the producers stand again while the RAM is short, but the used
pool keeps its full `--cache` size (96), not 16. The share of repeats in the step line (`again N%`) is what shows
whether a long shortage hurts.

## 2026-12-04: the first run under real pressure -- the trainer stood on 15 scenes

v39d1 (`runs/queue_v39abd.ps1`, 0026): `--cubic-up`, `--cache 96`, 12 workers from `hw.json`, the viewer server
(5.4 GB committed) running beside it. Stopped by hand after 3 epochs:

| | epoch 1, first 100 images | from image 200 of epoch 1 to the stop |
|---|---|---|
| cache (fresh + used) | 0 + 15 | 0 + 15 |
| repeats | 85% | 100% |
| free (`ram_gb`) | 1.2 GB | 0.6-1.1 GB |

Loss 1.89 -> 0.92 -> 0.69 in three epochs of the `heads` stage: 15 scenes being learned by heart (the "Risk to
watch" above, with a pool of 15, not 96).

Why it does not come back: below the floors nothing gives memory back. A sleeping worker makes no scene but keeps
what its process has committed (1.3 GB, about 2.3 with `--cubic-up`, 0021); the used pool is no longer shrunk; the
scenes waiting in the loader queue stay. The shortage here is made by the training itself (12 workers + the trainer
+ the server), not by a passing neighbour, so it does not pass.

What was short is commit, not RAM: 11.8 GB of physical memory free at that moment, 0.6-1.6 GB of commit; the python
processes had 27.9 GB committed and 13.4 GB in use. The commit limit was 46.8 GB = 31.7 GB RAM + a page file of
14-15 GB (system-managed; 0009 saw the limit at 74 GB, the file grown). Guards that stop 2-4 GB short of the limit
also keep Windows from growing the file.

Not seen in this run: the GPU guards (3.2 of 10.7 GB in use, no wait).

## 2026-12-04: the guard is asked in the worker only; the cache does not think

The author: the workers' job is to make scenes and fill the cache, and they may skip with a sleep; the cache is not
to think about memory -- an outside guard does; and the check is for RAM **or** video memory, made in the worker, not
before it is started.

- `data.short_of_memory(mem_floor, gpu_floor)` is the guard. The worker asks it before a scene
  (`PlanDataset.__getitem__`); short -> sleep 0.2 s, return `None`. 0.014 ms a call.
- `data.gpu_free_gb()`: the card's free memory as the driver counts it (every program's use), by NVML through
  `ctypes` -- no CUDA context in the worker, which is what the rejection above was about. `train.py --gpu-floor GB`
  (default 0.5; the trainer's own limit leaves about 1 GB of the card free).
- `SceneCache` no longer looks at the memory: a scene that was made goes in, waiting only while the cache is full.
  `--mem-free` is gone. `LOW xN` in the step line now counts the draws the workers skipped; next to it
  `free: ram ... gpu ...`.
- Unchanged: the number of workers; the GPU guard of the training step (`gpu_watch()`, the retry of the same batch).

### The second run under real pressure: the same

The recipe of the run that stood (12 workers, `--cubic-up`, `--cache 96`, the viewer server beside it), stopped by
hand in the first epoch:

| | first 100 images | images 100-200 |
|---|---|---|
| cache (fresh + used) | 0 + 26 | 0 + 26 |
| repeats | 74% | 100% |
| draws skipped by the guard | 352 | 390 |
| free | RAM (commit) 1.2 GB, GPU 6.9 GB | 1.1 GB, 6.9 GB |

The guard does what was asked: below the floor no scene is made. But all 12 workers were asleep and each still
held 1.15-1.4 GB of commit (0.7-1.0 GB in use) -- 15 GB together; the trainer 7.9 GB (3.0 in use), the viewer server
5.4 GB (0.8 in use). Commit free 1.1 of 46.8 GB, physical memory free 11.1 GB. A process that has only imported
torch and torchvision commits 0.83 GB (0.45 in use); with numpy, OpenCV and `augment` alone 0.02 GB.

So a skip with a sleep stops the growth and gives nothing back, and on this machine the floor is reached by the
workers merely existing. Open, the author's to decide:

- workers that do not load torch (0.02 GB asleep instead of 1.2) -- then a sleeping worker really frees what its
  scene took; it means producers of our own instead of torch's `DataLoader` workers;
- a page file of a fixed 48-64 GB: commit, not RAM, is what runs out; no code;
- the viewer server not running beside a training: 5.4 GB of commit back.

## 2026-12-04: light scene workers -- a worker knows nothing about torch

The author: the worker sleeps one second, holds no memory and knows nothing about torch; a scene is made as in the
Matterport code (a plain generator: numpy, scikit-image, imgaug -- TensorFlow only trained). Ours was heavy for one
reason: it was a worker of torch's `DataLoader`, and torch came into every one of them only to wrap the finished
arrays in tensors.

- `tools/scenes.py` (new): everything a scene is made with, moved out of `data.py` unchanged -- reading the labels,
  the masks, the upscale, the augmentation call, the compact packing -- and the guard (`short_of_memory()`,
  `ram_gb()`, `gpu_free_gb()`). numpy and OpenCV only. `data.py` wraps the same functions for torch.
- `tools/scene_worker.py` (new): the worker process. Asks the guard; short -> no scene, sleep 1 s
  (`scenes.SKIP_SLEEP`), ask again. A scene that was made is always sent; asleep the worker holds none.
- `data.ScenePool`: starts the workers (as many as asked, never fewer), hands their scenes to `SceneCache` in the
  shape a `DataLoader` gave. `train.py` uses it with `--cache` and workers; without a cache or without workers the
  `DataLoader` stays.

Checked: 6 training scenes (fixed augmentation seed) and 4 validation scenes are byte-identical before and after,
through `PlanDataset` and through the worker's own path.

| 12 workers, `--cubic-up` | DataLoader workers (torch) | scene workers |
|---|---|---|
| committed by a worker, asleep or waiting | 1.15-1.4 GB | 0.29-0.33 GB (the labels of the set) |
| committed by a worker, working | about 2.3 GB (0021) | 0.31-1.11 GB |
| all 12, working | about 27 GB | 6.9 GB |
| scenes a second (the pool alone) | -- | 12.2-12.4 |
| start of the 12 | 22 s once (0009) | 0.2 s |

The recipe that stood (12 workers, `--cubic-up`, `--cache 96`, the viewer server beside it):

| | `heads`, epochs 1-2 | `all` from the start, epochs 1-3 |
|---|---|---|
| cache (fresh + used) | 96 + 96 | 96 + 96 |
| repeats | 0-1% | 0-0.3% |
| draws skipped by the guard, per 100 images | 0-2 | 0-16 |
| free RAM (commit) | 2.2-4.3 GB | 1.8-5.6 GB |
| free on the card | 2.0-3.8 GB | 1.4-5.2 GB |

Left as it is: the free commit still comes down to the floor now and then (the trainer and its cache, the viewer
server); the guard then skips a few draws and the memory comes back -- which is what it is for.

## 2026-12-04: the card at 77% -- the GPU memory blocks nothing (a profile of the running trainer)

The author's reading of the Task Manager charts (GPU 77%, dedicated memory on a plateau near 8 of 12 GB with dips):
the full memory of the card blocks the work. Measured on the running v39d1 (stage `heads`, batch 2, 12 scene workers;
py-spy from outside, 25 s, 50 samples a second, the trainer not stopped):

| where the trainer's main thread is | share of its samples |
|---|---|
| waits for the card to finish what is queued (`.item()` in `GradScaler.step` 31%, the first host-to-card copies and `torch.where` in the forward pass, the masks going to the card) | about 60% |
| the rest of the forward pass | about 25% |
| the EMA update, a Python loop over all the weights every step | 7% |
| `gpu_watch()` with its `empty_cache()` | 0.4% |

- `gpu_wait` in `epochs.jsonl`: 0 in all of the first 15 epochs -- no pause for the card's memory, no retried batch.
- A step needs 3.4-4.2 GB (the `gpu` figure of the log); the plateau is that, the allocator's cache of freed blocks
  (the trainer's own, there for its next step) and the 0.5 GB of the desktop's programs (the viewer server computes on the CPU and takes none). Shared GPU memory: 0.1 GB -- nothing spills.
- The two deep dips of the load are 28 s apart: the ends of epochs (no steps; `empty_cache()` there is why the memory
  dips at the same moments). The scene workers skipped on system memory (commit), not on the card's: free on the
  card never under 1.7 GB against the floor of 0.5.
- So the card is the slow part most of a step, as in 0011, and what is left between the kernels is the Python thread:
  in `heads` the kernels are small. A bigger batch loads the card more and buys 4.3% (batch 4, 0011); batch 6 does
  not fit.
- Not measured apart: the 12 threads that receive the scenes in the trainer unpickle about 10 MB a scene under the
  interpreter's lock (11% of the time in all). The epochs of `heads` take 26-28 s against 25-29 s of v39c1 on the
  DataLoader workers (mean 27.2 against 25.4 over epochs 2-6): 7% at most, within what epochs differ by.

## 2026-12-04: batch 1 -- the author: no batches, one image a step, to ease the card's memory

The author: the card's memory is loaded and the card is not; take the batches away. Done: the queue of 0026 runs at
`--batch 1` (the LR follows the batch: x1.0). Measured first, on the v39c1 recipe, 2 epochs of `heads` and 2 of `all`
from the COCO weights, 318 images an epoch, the viewer server beside it:

| | batch 2 | batch 1 |
|---|---|---|
| `heads`, ms per image (training part of epoch 2) | 89.3 | 93.4 |
| `all`, ms per image (epochs 3, 4) | 97.2, 95.6 | 103.1, 104.7 |
| a step's peak on the card, `heads` / `all` | 3.7-4.0 / 5.4-6.4 GB | 3.0-3.2 / 4.2-4.5 GB |
| the card's memory in use, all programs, `all` (mean over an epoch) | 8.4 GB | 7.6 and 5.2 GB |
| the card's load / power, `all` | 78% / 149 W | 68-74% / 136-143 W |
| pauses for the card's memory (`gpu_wait`) | 0 | 0 |

- Batch 1 takes 1.2-1.9 GB less for a step and is 5-8% slower an image; the card is loaded no more (a little less).
- The plateau of the memory chart stays in both: it is the allocator's cache of freed blocks, which grows to the
  limit of the run (`--gpu-mem`) whatever a step needs; free on the card fell to 1.7 GB at batch 1 too.
- Why the card is at 140-150 W of 250 and cool where a game keeps it at 99%: a step is some thousands of small
  commands sent one by one from one Python thread, with over a hundred stops where the program must have a result
  back before the next command; the card and the thread wait for each other in turns (0011: 124 waits a step).

In the same stop of the queue:

- The EMA of the weights is two calls over lists paired once (`ema_pairs()`, `ema_update()` in `train.py`), not a
  Python loop over `state_dict()` on every step. The same arithmetic: bit for bit on the CPU over 39 training steps
  of a small net; on the card 8 epochs ran. No gain seen: `heads` at batch 2 took 89.3 ms an image against
  82.7-87.4 of v39d1 before -- inside what epochs differ by.
- Scenes through a shared block of memory (the worker writes the scene into a named mapping, the trainer reads it
  in place; a scene after the trip is the same, byte for byte): written, ran in the measurement above, taken out
  again. In it the trainer waited for scenes 2-5 ms an image against 1 ms before (the first touch of the block's
  pages falls on the trainer's own thread).
- The table above was measured WITH the shared blocks, in both columns. The queue started right after, without them
  (batch 1, the EMA in one call): `heads`, epochs 2-4: 85.2, 83.0, 83.6 ms an image, waiting for scenes 0.2 s an
  epoch. So, like for like at batch 1 in `heads`: 93.4 ms with the blocks, 83-85 without -- the blocks cost about
  10%, and are rejected. And batch 1 with the EMA in one call is as fast in `heads` as batch 2 was with the loop
  (82.7-87.4): how the two changes share that is not measured apart.

## 2026-12-04: batch 4 and the limit at 11 GB -- the author; batches 1, 2 and 4 like for like

The author stopped the batch 1 queue at epoch 10: with four in a batch the cache should empty faster and the CPU at
least be loaded more; and the limit of the card's memory of a run is to go up to 11 GB. Measured on the code as it
is (no shared blocks, the EMA in one call), the v39c1 recipe, 2 epochs of `heads` and 2 of `all` from the COCO
weights, one run after another:

| | batch 1 | batch 2 | batch 4 | batch 4, limit 11 GB |
|---|---|---|---|---|
| `heads`, ms per image (training part of epoch 2) | 93.7 | 94.7 | 86.7 | 84.5 |
| `all`, ms per image (epochs 3, 4) | 105.0, 105.0 | 99.4, 99.4 | 98.4, 99.7 | 93.4, 98.7 |
| a step's peak on the card, `heads` / `all` | 3.1-3.4 / 4.4-4.5 GB | 3.4-4.1 / 5.7-6.0 GB | 4.8-5.1 GB / not read | 4.6-5.0 / 8.4-8.6 GB |
| the card in `all`: load / power | 76% / 144 W | 78% / 151 W | 81% / 153 W | 81% / 158 W |
| the card's memory in use in `all`, all programs: mean / most | 7.6 / 8.5 GB | 9.2 / 10.0 GB | 9.6 / 11.1 GB | 10.4 / 10.4 GB |
| all the CPU cores in `all` | 44% | 48% | 53% | 43% |
| pauses for the card's memory (`gpu_wait`), repeated scenes after epoch 1 | 0, 0 | 0, 0 | 0, 0 | 0, 0 |

- The author's forecast before the numbers: "they will be such that nothing changes". So it is: between batch 1 and
  batch 4 the card's load goes from 76 to 81% and an image takes 6% less in `all`; batch 4 against batch 2 is 0-6%.
  The batch is not what leaves the card idle (the section on 77% above: the commands of a step go one by one).
- Batch 4 fits with no pause and no retried batch. At the limit of 11 GB nothing went to shared memory (0.04-0.18 GB
  over the whole run, the same as with nothing running). The default limit is unchanged (what is free less 1 GB:
  10.4 here); the queue passes `--gpu-mem 11`. 12 is not possible: the card has 11.9 GB and the desktop's programs
  hold 0.5 (the viewer server computes on the CPU).
- The table of the section before was measured with the shared blocks in both columns and is superseded by this one
  for batches 1 and 2.
- The queue of 0026 runs at `--batch 4 --gpu-mem 11` (LR x4.0, 316 images an epoch). The 9 epochs at batch 1 are
  kept as `runs/r50v2_1024_v39d1_b1`.
