# 0011. The machine: hardware profile and memory guards

- Status: accepted by the author (2026-12-03 / 2026-12-04). Of it stand the GPU memory cap and the memory guards
  (`tools/train.py`, `tools/data.py`, `tools/scenes.py`). Withdrawn 2026-12-12 together with the scenes made during a
  training (Amendments): the scene cache, the scene workers and the hardware profile; their paragraphs below stay as
  the record of what was built. Not closed: whether batch 4 (LR x4) trains as well as batch 2 is not known; two
  trainings at once are not measured.
- Date: 2026-12-04

## Context

The batch, the memory layout and the number of loader workers were picked by hand for one machine (RTX 5070 12 GB,
20 cores, 32 GB RAM). The author: the card was paid for and should be used to the full, and the training has to fit
whatever machine it is started on, by itself.

The first trainings fed on the plain `DataLoader` queue: every worker held `--prefetch` batches of full scenes (a
float32 image and a dense mask per object, 50-100 MB a plan). Memory grew with the workers, so the only knob was the
worker count; v31s3 fell with a `MemoryError` at 8 workers. On Windows the memory that runs out is the system commit
(RAM + page file), not the RAM: 100 MB were refused with 20 GB of RAM free, the system at 73 of 74 GB committed.

## Decision

**Hardware profile.** `tools/bench_hw.py` measures the machine once and writes `hw.json` in the repository root (per
machine, git-ignored): short pieces of the real `train.py`, stage `all`, from the COCO weights. Every setting runs
`--rounds` (3) times, settings taking turns, the first epoch not counted, the median kept; every single run is kept in
the file. A batch that does not fit (or failed once) is dropped. A bigger batch -- and channels_last at it -- is taken
only if more than 5% faster (the LR is tied to the batch). It refuses to run while the GPU is busy (`nvidia-smi`).
Workers follow a rule, not a measurement: one per core, 4 cores left to the system, at most 12. `train.py` takes
`--batch`, `--workers`, `--channels-last` from `hw.json` when not given (without it: batch 2, 8 workers); the first log
line says where the profile came from. `--cudnn-benchmark` stays a flag, off.

**GPU memory cap.** `train.py --gpu-mem GB` (default: what is free at the start less 1 GB;
`torch.cuda.set_per_process_memory_fraction`). Without it Windows does not fail a step that does not fit but spills it
into shared GPU memory (system RAM): batch 8 took 1.3-1.5 s an image against 0.08. With the cap it fails in 14 s.

**Memory guards: a worker pauses, never fewer workers, no scene lost.** `scenes.short_of_memory(mem_floor, gpu_floor)`
is asked by the worker before every scene: `ram_gb()` (the smaller of free RAM and commit still to be had) against
`--mem-floor` (default 2 GB), `gpu_free_gb()` (NVML through `ctypes`, every program counted, no CUDA context) against
`--gpu-floor` (0.5 GB). Short -> no scene is made, the worker sleeps (`scenes.SKIP_SLEEP`, 1 s) and asks again. Before
a training step `gpu_watch()` gives the allocator's cache back and pauses (0.2 s, at most 25) while the process holds
over 90% of its cap. A step out of GPU memory anyway is retried with **the same batch** from its compact copy; after
`--gpu-retries` (50) failures the run stops with an error. The step log shows `LOW xN` (draws skipped), free RAM and
GPU, `GPU-MEM waits N`; `gpu_wait` goes to `epochs.jsonl`. `train.py` sets `OPENBLAS_NUM_THREADS` / `OMP_NUM_THREADS` /
`MKL_NUM_THREADS` = 1 before the imports: OpenBLAS otherwise reserves memory for a thread per core in every process.

**Scene cache and light scene workers (old path).** Compact scenes (`PlanDataset(compact=True)`: image uint8, masks
packed 8 px a byte, `data.unpack()` on the card; ~3 MB a plan instead of ~50). `train.py --cache N` (`SceneCache`):
the producers fill a cache of N fresh scenes and pause while it is full; the trainer takes fresh ones first and, with
none left, a used one again -- it never waits. The cache does not look at memory; the guard is in the worker only.
The producers are `data.ScenePool`: `tools/scene_worker.py` processes that import no torch (numpy and OpenCV only,
everything a scene is made with in `tools/scenes.py`). Without `--cache` or workers the `DataLoader` stays.

## Rejected

- **Fewer workers when memory runs short** (`hw.json` 12 -> 6, a memory term in `bench_hw.py`): trades load for
  memory; 6 workers could not feed batch 4 (41-59% repeated scenes).
- **Tuning `--workers` / `--prefetch` to fit the memory**: the same trade.
- **A cache that thinks about memory** (shrinking the used pool, refusing scenes under `--mem-free`): v31s3m trained
  an epoch and a half on the same 16 scenes (loss 0.94 -> 0.52 -> 0.92); the author: the cache does not think, an
  outside guard in the worker does. `--mem-free` is gone.
- **Skipping a batch that ran out of GPU memory**: loses scenes; replaced by the retry of the same batch.
- **Checking the card's free memory before a step**: what a step needs is not known in advance;
  `torch.cuda.mem_get_info()` does not see other processes on Windows; `nvidia-smi` costs 50-100 ms a call.
- **Torch `DataLoader` workers as producers**: a sleeping worker still held 1.15-1.4 GB of commit (torch imported to
  wrap arrays); with 12 of them the guard stood on the floor and the trainer on 15-26 scenes (74-100% repeats). Scene
  workers: 0.29-0.33 GB asleep, 6.9 GB for 12 working, start 0.2 s instead of 22 s; then 0-1% repeats, cache full.
- **Scenes through shared memory blocks**: about 10% slower an image (the first touch of the pages falls on the
  trainer's thread).
- **Tuning at every start**, **a batch chosen from a table of card sizes**, **the fastest setting whatever the
  margin**: ten minutes each start and a noisy answer that changes the LR; only the real step is an honest test.
- **`cudnn.benchmark`**: slower (91.9 / 84.4 against 70 ms an image), the tensor sizes inside a step vary.

## Measured

Profile of this machine (2026-12-03, stage `all`, ms an image, median of 3): batch 2 85.9, batch 4 82.2, batch 6 81.1
(then out of memory in 2 of 2 runs, dropped), batch 8 does not fit; channels_last at batch 6 81.1 against 81.7.
Repeats of one setting within 2%. `hw.json`: batch 2, no channels_last, 12 workers.

Batches like for like (2026-12-04, stage `all`): batch 1 105 ms an image, card 76%; batch 2 99.4, 78%; batch 4
98.4-99.7, 81%; batch 4 with `--gpu-mem 11` 93.4-98.7, 81%, nothing spilled to shared memory; `gpu_wait` 0 in all.
The batch is not what leaves the card idle. Trainings since pass `--batch 4 --gpu-mem 11`.

## Consequences

- The first reading of the scene cache, "the main Python thread is the limit" (and "the card itself is the limit", from torch's profiler:
  240 of 256 ms of a step computed) held for the data of then. On the sheets of v45+ it turned out wrong: the producers
  fell behind and the cache hid it by handing back re-used scenes, with `data wait` near zero. The story is
  [0013](0013-why-the-card-stood.md); the fix is [0012](0012-augmentation-as-a-pass.md).
- Runs of different batches are compared by images seen, not by epoch number.

## Amendments

- 2026-12-12. The scenes made during a training are removed (the author, the same day as
  [0022](0022-one-fresh-plan-a-scene.md)'s one pass: the second way of making scenes goes too). Gone: `train.py
  --data`, `--cache`, `--augment`, `--cubic-up`, its `SceneCache`; `data.ScenePool` and `tools/scene_worker.py`; the
  training branch of `data.PlanDataset` (it is the validation set now); the mask path of `tools/augment.py`
  (`Augment.augment()`, `geometry()`), which only those scenes took. A training reads a pass (`train.py --pre`,
  required; [0012](0012-augmentation-as-a-pass.md)) and nothing else makes a scene. What stands of this document:
  the GPU memory cap, `gpu_watch()`, the retry of the same batch, the guard a loader asks before it reads a scene
  (`scenes.short_of_memory()`, `--mem-floor`, `--gpu-floor`), one thread for the maths libraries.
- 2026-12-12. The hardware profile went with them (`tools/bench_hw.py`, `hw.json`, `hardware_profile()` in
  `train.py`): it measured short runs of the removed way (the cache at 96, the workers by the cache's rule), and
  the build has long given the batch and the workers itself (`build_run.py` `TRAIN_FLAGS`: batch 4, 6 loaders,
  against the profile's batch 2 and 12). This part is not the author's word: the session that carried the removal
  out drew it as a consequence and named it to the author. `train.py` now starts with `--batch 2`, `--workers 6`
  and no channels_last unless told; a card of another size is given `--batch` and `--gpu-mem` by hand.
- 2026-12-12. `tools/mix_sets.py` keeps only what the build calls: the validation set from the synthetic one. Its
  modes that made training sets for the removed way (real plans mixed in and repeated, a downscaled share, the
  export emulation, plans by tag) had no reader left; the same set comes out (`data/val_v109` compared, equal).
  `tools/aug_preview.py` is removed too: it showed scenes made the removed way; the scenes of a pass are its PNG
  files.
- 2026-12-12, later. The mix step is gone from the build (the author: the rest of the legacy goes):
  `tools/mix_sets.py` removed, `build_run.py` gives `train.py --val` the folder `data/synth_val_VER` as the
  generator wrote it -- the same 300 plans in the same order, the same masks and labels (compared on `v109`); a
  build's validation step counts as done when the set's `audit.json` is there.
- 2026-12-12, later still. The tasks of a build are no child processes any more, and each is a module of its own
  (the author: a public function a script, called from the main one; a separate task, a module of its own):
  `build_run.py` calls the public `run(argv)` of `golden_stand`, `synth_plans`, `audit_synth`, `keep_generator`,
  `draw_scenes` and `train` in its own process; the training calls `audit_sets`, `clean_runs`, `clean_passes` and
  `ship` the same way, the generator `preview_set`. The one process left is the detached build itself, with no
  window (it keeps the build alive when a window is closed). The stand may leave nothing changed in the generator
  the set is drawn with: the names a case replaced (`golden.PATCHED`) are checked back, a difference stops the
  build. Each module shows its own banner at the moment its run starts and its time when it ends
  (`tools/banner.py`), wherever it is called from.
