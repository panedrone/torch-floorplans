# 0012. The augmentation as a pass of its own, before the training

- Status: accepted by the author (2026-12-05: "then we need to run the augmentation as a separate pipeline if it is
  that greedy"), implemented: the training scenes of a whole run are written to disk
  (`tools/draw_scenes.py`, [0022](0022-one-fresh-plan-a-scene.md)) and `tools/train.py --pre DIR` trains on them;
  since 2026-12-12 it is the only way a training gets its scenes (Amendments). Not closed: whether the net learns
  the same from scenes spoiled at 1024 as from scenes spoiled at the sheet's own size is not measured.
- Date: 2026-12-05

## Context

The search for the cause of the idle card (the theories and what closed each) is [0013](0013-why-the-card-stood.md).

Up to `v47` every training scene is made while the net trains: 12 worker processes ([0011](0011-machine-and-memory.md))
read a plan, load it at its own size (up to 2560 px on the long side), draw a mask per object at that size, spoil the
image ([0008](0008-augmentation-recipe.md)) and turn the stack of masks with it; the model then shrinks the result to
1024. Measured on data v47 (one worker, 60 of the biggest plans and 60 at random):

| | a scene | peak commit of a worker |
|---|---|---|
| loaded at the sheet's size (as up to `v47`) | 3403 ms | -- |
| loaded at 1024 (`INTER_AREA`, as `plan_io.prepare` at inference) | 823 ms | 1.04-1.11 GB |

A step takes about 82 ms an image (`hw.json`), so the net wants about 12 scenes a second; 12 workers at 3.4 s give
3.5. A worker's time goes into the N x H x W stack of masks (profile of 30 scenes at 1024: geometry 9.1 s, of it the
warp of the masks 6.6 s, the boxes from the masks 6.3 s, sums and `any` over the stack 7.6 s, contiguous copies 2.7 s
-- of 26 s).

## Decision

1. **The scenes of a run are made before it, by `tools/augment_set.py`**, from a training set and an augmentation
   JSON ([0008](0008-augmentation-recipe.md)): `epochs x steps` scenes, scene `k` of epoch `e` drawn from a random
   plan with its own seed (`seed:e:k`), so a pass gives the same bytes on any number of processes. All the CPU cores
   work on it (`multiprocessing`, one plan per job); the card is not touched.
2. **The pass works at the model's size**: a sheet is loaded with its long side brought to `--size` (1024) --
   `INTER_AREA` down, as `plan_io.prepare` at inference, `INTER_CUBIC` up ([0003](0003-inference-at-model-size.md))
   -- and spoiled at that size.
3. **The geometry turns the polygons, not the masks**: Rot90, the flip and the affine of
   [0008](0008-augmentation-recipe.md) S2 are applied to the points of every object; the image alone is warped. A mask
   is drawn once, from the turned polygon, in a crop of the object's box, to drop the tiny leftovers (S2) and to know
   where the dust and the badges must not go.
4. **A scene per file pair**: `images/eEEE_KKKK.png` (grey, one channel) and `labels/eEEE_KKKK.json` (the image entry
   and its COCO annotations: the turned polygons, the category by name, `style` and the other fields of every kept
   object). Next to them `augment.json` (the recipe) and `pass.json` (source set, epochs, steps, size, seed).
5. **`train.py --pre DIR` reads the scenes in order**: epoch `e` takes scenes `(e - 1) x steps ...`; no augmentation,
   no scene cache, no scene workers -- a plain `DataLoader` (`data.PreScenes`, 6 loaders by default) over ONE iteration
   of the whole run. With more epochs than the pass holds it starts again and says so. The validation is loaded at
   `--size` too (`INTER_AREA`), as the inference does.

## Rejected

- **Faster scenes inside the training** (masks from polygons, a thread pool per worker, fewer workers): the scenes
  still compete with the training for the CPU and the memory ([0011](0011-machine-and-memory.md)), and the cache with
  its re-used scenes stays. The polygons of point 3 are kept: they make the pass cheaper too.
- **Threads per object inside a process**: a mask from a polygon in a crop is tens of microseconds; the pass is
  already parallel over plans.
- **Raster masks on disk** (packed bits): about 6 MB a scene of 50 objects, 380 GB a run; the polygons are a few kB.
- **A smaller set of scenes repeated over the epochs**: fewer distinct scenes than the old path draws; the whole run
  (63600 scenes) is 14 GB and under ten minutes.
- **bbolt / a database of scenes**: a PNG and a small JSON per scene need nothing new; the file system is the store.
- **One COCO file for the whole pass**: 1 GB for 63600 scenes, parsed whole by every loader before its first scene
  (1.2-2 GB of memory each, minutes of start; the first launch of `v47p`, stopped).
- **A loader started anew every epoch**: waited ~4 s of 24 for its first batches, the card idle at every epoch start.

## Measured (2026-12-05, data v47, at 1024)

| | a scene |
|---|---|
| the mask path (`Augment.augment`, masks drawn and warped) | 534 ms |
| the polygon path (`Augment.augment_polys`) | 50 ms |

40 plans, the same seeds: the images equal byte for byte; of 3400 objects the mask from the moved polygon and the
warped mask have IoU 1.000 at the median and 0.80 at the 5th percentile (thin slanted pieces, where the
nearest-neighbour warp loses or adds pixels; the polygon is exact). The pass `data/aug_v47` of 63600 scenes took 519 s
on 18 processes and is 14 GB.

Training `v47p` (stage `heads`): an epoch of 316 scenes 37-39 s on the old path (`v47`, half of the scenes re-used
from the cache), 17-18 s with one loader iteration over the run. Sending the masks compact (packed, pinned, unpacked on
the card) removed a 53 ms copy from a 228 ms step and left the epoch time unchanged: it had been waiting for the card.
Mid-epoch the card is busy 93% (`nvidia-smi`, 175 W); the Task Manager shows 91% with the CPU at 20% (6 loaders,
epoch 73, stage `4+`), against about 60% with a drop to zero at every epoch start before:

![The Task Manager during v47p: GPU 91 %, CPU 20 %](img/0012-gpu-busy-v47p.png)

## Consequences

- A change of the recipe ([0008](0008-augmentation-recipe.md)) means a new pass, as a change of the generator
  ([0006](0006-synthetic-set.md)) means a new set; the pass goes into the build script after the audit.
- The noise of S4, the dust ([0009](0009-dust-in-augmentation.md)) and the badges are drawn in pixels of the 1024
  image: relative to the drawing up to 2.5 times bigger on the biggest sheets than before (they were drawn at the
  sheet's size and shrunk with it); not measured.
- Two runs on one pass get the same scenes and differ by the net alone.

## Amendments

- 2026-12-07. The compact scenes are no longer sent from pinned memory (`pin_memory=False` in `tools/train.py`; the
  author: the 1.9 GB of pinned buffers of the loader stood in the Task Manager as shared GPU memory, next to the hard
  limit on the card's memory of docs/adr/0011). The pinned copy had left the epoch time unchanged (Measured above:
  the step waited for the card); the copy is now synchronous. Measured on `v69`, stage `heads`, epochs 1-11 pinned
  against epoch 26 not: 61 against 65 ms an image (an epoch 19-20 s against 21 s), the shared GPU memory of the
  trainer 1.9 GB against 82 MB.
- 2026-12-07, the same day. Not pinned, the card was less busy (the author: "the video card became underloaded":
  the Task Manager 83% against 91%). Pinned again, but only `PIN_DEPTH` 2 batches ahead of the step, by a thread of
  the trainer (`pinned_ahead()` in `tools/train.py`), not by the DataLoader, which pinned every batch its workers had
  made (6 workers x prefetch 4). Measured on `v69`, stage `4+`, epoch 45: 67-68 ms an image, as `v68` in the same
  stage with the DataLoader pinning (67-68, epochs 43-45); the card 97% busy (the 3D engine, Windows counters);
  the shared GPU memory of the trainer 530 MB against 1.9 GB.
- 2026-12-12. `tools/augment_set.py` is removed: the scenes of a run are drawn and spoiled in one pass by
  `tools/draw_scenes.py` ([0022](0022-one-fresh-plan-a-scene.md)); a pass is still a folder of ready scenes that
  `train.py --pre` reads in order, which is what this ADR decided.
- 2026-12-12. The old path is removed (the author): no scene is made during a training any more, `train.py` takes
  `--pre` and nothing in its place. What went with it is listed in [0011](0011-machine-and-memory.md), Amendments.
