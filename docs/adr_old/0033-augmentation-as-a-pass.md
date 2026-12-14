# 0033. The augmentation as a pass of its own, before the training

- Status: accepted by the author (2026-12-05: "then we need to run the augmentation as a separate pipeline if it is
  that greedy"), implemented: `tools/augment_set.py` writes the training scenes of a whole run to disk,
  `tools/train.py --pre DIR` trains on them (a smoke run of 2 epochs passed); the pass `data/aug_v47` of 200 x 318
  scenes is made (519 s) and `runs/r50v2_1024_v47p` trains on it (`runs/train_v47p.cmd`). Not closed: no full run has trained with `--pre` yet; `v47` (the old path) was stopped at
  epoch 43 for it (e040 the last checkpoint); whether the net
  learns the same from scenes spoiled at 1024 as from scenes spoiled at the sheet's own size (up to 2560, the
  noise then shrunk by the model's resize) is not measured; the old path (scenes made during the training) stays
  unchanged for the runs before it.
- Date: 2026-12-05

## Context

The long search for the cause of the idle card (the theories and what closed each) is docs/adr/0034.

Up to `v47` every training scene is made while the net trains: 12 worker processes (0027) read a plan, load it at
its own size (up to 2560 px on the long side), draw a mask per object at that size, spoil the image (0031) and turn
the stack of masks with it; the model then shrinks the result to 1024. Measured on data v47 (one worker, 60 of the
biggest plans and 60 at random, a one-off measurement):

| | a scene | peak commit of a worker |
|---|---|---|
| loaded at the sheet's size (as up to `v47`) | 3403 ms | -- |
| loaded at 1024 (`INTER_AREA`, as `plan_io.prepare` at inference) | 823 ms | 1.04-1.11 GB |

The step of the RTX 5070 takes about 82 ms an image (`hw.json`), so the net wants about 12 scenes a second; 12
workers at 3.4 s give 3.5. The card waits most of the time, while the CPU is not full either: a worker's time goes
into the N x H x W stack of masks (in the profile of 30 scenes at 1024: geometry 9.1 s, of it the warp of the masks
6.6 s, the boxes from the masks 6.3 s, sums and `any` over the stack 7.6 s, contiguous copies 2.7 s -- of 26 s).

## Decision

1. **The scenes of a run are made before it, by `tools/augment_set.py`**, from a training set and an augmentation
   JSON (0031): `epochs x steps` scenes, scene `k` of epoch `e` drawn from a random plan with its own seed
   (`seed:e:k`), so a pass gives the same bytes on any number of processes. All the CPU cores work on it
   (`multiprocessing`, one plan per job); the card is not touched.
2. **The pass works at the model's size**: a sheet is loaded with its long side brought to `--size` (1024) --
   `INTER_AREA` down, as `plan_io.prepare` at inference, `INTER_CUBIC` up (0021) -- and spoiled at that size.
3. **The geometry turns the polygons, not the masks**: Rot90, the flip and the affine of 0031 S2 are applied to the
   points of every object; the image alone is warped. A mask is drawn once, from the turned polygon, in a crop of
   the object's box, to drop the tiny leftovers (S2) and to know where the dust and the badges must not go.
4. **What is written is a scene per file pair**: `images/eEEE_KKKK.png` (grey, one channel) and
   `labels/eEEE_KKKK.json` (the image entry and its COCO annotations: the turned polygons, the category by name, the
   `style` and the other fields of every kept object). Next to them `augment.json` (the recipe it was spoiled with)
   and `pass.json` (the source set, epochs, steps, size, seed). Not one `instances_synth.json`: for a run of 63600
   scenes it was 1 GB, and every loader of the training parsed it whole before its first scene (1.2-2 GB of memory
   each, minutes of start; the first launch of `v47p`, stopped).
5. **`train.py --pre DIR` reads the scenes in order**: epoch `e` takes scenes `(e - 1) x steps ...`; no augmentation,
   no scene cache, no scene workers -- a plain `DataLoader` (`data.PreScenes`) that reads a label file and a PNG and
   fills the polygons, ONE iteration over the whole run (a loader started anew every epoch waited ~4 s of 24 for its
   first batches: the card idle at every epoch's start in the first launch of `v47p`). With more epochs
   than the pass holds it starts from the beginning again and says so. The validation is loaded at `--size` too
   (`INTER_AREA`), as the inference does.

## Alternatives rejected

- **Faster scenes inside the training** (masks from polygons, a thread pool per worker, fewer workers): the scenes
  still compete with the training for the CPU and the memory (0027), and the cache with its re-used scenes
  ("again") stays; the pass gives the training a fixed, cheap input. The polygons of point 3 are kept: they also
  make the pass itself cheaper.
- **Threads per object inside a process**: a mask from a polygon in a crop is tens of microseconds; the pass is
  already parallel over plans, a thread pool would only add its overhead.
- **Raster masks on disk** (packed bits): about 6 MB a scene of 50 objects at 1024, 380 GB a run of 63600 scenes;
  the polygons are a few kB.
- **A smaller set of scenes repeated over the epochs**: fewer distinct scenes than the old path draws; the pass of a
  whole run (200 x 318 = 63600 scenes) is 14 GB and under ten minutes (see "Measured").
- **bbolt / a database of scenes**: a PNG and a small JSON per scene need nothing new and are read by any tool; the
  file system is the key-value store.
- **One COCO file for the whole pass** (as a set of `tools/synth_plans.py`): 1 GB, parsed by every loader (point 4).

## Measured (2026-12-05, data v47, `runs/augment_v41dust.json`, at 1024)

| | a scene |
|---|---|
| the mask path (`Augment.augment`, the masks drawn and warped) | 534 ms |
| the polygon path (`Augment.augment_polys`) | 50 ms |

40 plans, the same seeds: the images are equal byte for byte; of 3400 objects the mask drawn from the moved polygon
and the warped mask have IoU 1.000 at the median and 0.80 at the 5th percentile (thin slanted pieces, where the
nearest-neighbour warp of a mask loses or adds pixels; the polygon is the exact one), one object kept by one path and
not by the other. A trial pass of 636 scenes took 30 s on 18 processes (while `v47` was training) and 127 MB: the pass
`data/aug_v47` of 63600 scenes took 519 s on 18 processes and is 14 GB. `train.py --pre` on it: 2 epochs, the loader waiting 36-61 ms a
batch of 4 with the full pass running on every core at the same time.

Training `v47p` (stage `heads`): an epoch of 316 scenes 37-39 s on the old path (`v47`, half of the scenes re-used
from the cache) against 22-24 s with a loader started every epoch and 17-18 s with one iteration over the run. A
profile of 150 steps: the copy of the unpacked masks to the card was 53 ms of a 228 ms step; sent compact (packed 8 px
a byte, the image uint8, pinned memory, unpacked on the card) it is gone, the epoch time stayed -- that copy had been
waiting for the card's own work. Mid-epoch the card is busy 93 % of the time (`nvidia-smi`, 175 W); the "3D" graph
of the Task Manager shows the same (this driver counts CUDA work there): 91 % with the CPU at 20 %, 6 loaders,
epoch 73, stage `4+`:

![The Task Manager during v47p: GPU 91 %, CPU 20 %](img/0033-gpu-busy-v47p.png)

Before it (the first launch of `v47p`, a loader started every epoch) the same graph stood at about 60 % with a drop to
zero at every epoch's start.

## Consequences

- A change of the recipe (0031) means a new pass, as a change of the generator (0028) means a new set; the pass
  goes into the build script after the audit.
- The noise of S4, the dust (0030) and the badges are drawn in pixels of the 1024 image: relative to the drawing
  they are up to 2.5 times bigger on the biggest sheets than before (there they were drawn at the sheet's size and
  shrunk with it). That is what a real sheet looks like to the net after `plan_io.prepare` only when its dirt came at
  that size; not measured.
- The scenes are the same for every run that takes the same pass: two runs with one pass differ by the net alone.
