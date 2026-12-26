# 0012. The augmentation as a pass of its own, before the training

- Status: accepted, implemented (`tools/training/augmentation/augment_set.py` makes the pass, `tools/training/torch/train.py --pre DIR` with `data.PreScenes` trains on it, `tools/training/build_run.py` uses it).
- Date: 2026-12-05

## Context

A training scene made while the net trains costs a worker a plan read, a mask per object drawn at the sheet's size,
the image spoiled ([0008](0008-augmentation-recipe.md)) and the stack of masks turned with it. The time goes into the
N x H x W stack of masks (warped, boxed, summed, copied): a scene took about 3.4 s at the sheet's size and 0.8 s at
1024, while the net wants about 12 scenes a second. The workers that make the scenes compete with the training for
the processor and the memory ([0011](0011-machine-and-memory.md)), and the card waits for them.

## Decision

1. **The scenes of a run are made before it, by `tools/training/augmentation/augment_set.py`**, with an augmentation JSON
   ([0008](0008-augmentation-recipe.md)): `epochs x steps` scenes, scene `k` of epoch `e` with its own seed
   (`seed:e:k`), so a pass gives the same bytes on any number of processes. Every core but two works on it
   (`multiprocessing`, one plan a job). The build makes it with `--draw` (the plans drawn in the same workers, one
   fresh plan a scene, [0022](0022-one-fresh-plan-a-scene.md)), with the pixel-wise steps on the processor (`--cpu`).
2. **The pass works at the model's size**: a sheet bigger than `--size` (1024) is shrunk to it with `INTER_AREA`, as
   `plan_io.prepare` at inference; a smaller one stays as it is ([0014](0014-small-sheets-as-they-are.md)); it is
   spoiled at that size.
3. **The geometry moves the polygons, not masks**: the turns of [0008](0008-augmentation-recipe.md) S2 are applied
   to the points of every object, the image alone is turned (`Augment.augment_polys`). A mask is drawn once, from
   the polygon, in a crop of the object's box, to drop the small leftovers (S2) and to know where the dust and the
   badges must not go.
4. **A scene a file pair**: `images/eEEE_KKKK.png` (grey, one channel) and `labels/eEEE_KKKK.json` (the image entry
   and its COCO annotations: the polygons, the category by name, `style` and the other fields of every kept object).
   Next to them `augment.json` (the JSON the pass was made with), `augment.py` (the augmentation as it made the pass)
   and `pass.json` (source set, epochs, steps, size, seed).
5. **`train.py --pre DIR` reads the scenes in order**: epoch `e` takes scenes `(e - 1) x steps ...`; no augmentation,
   no scene cache, no scene workers -- a plain `DataLoader` (`data.PreScenes`, 6 loaders by default) over one
   iteration of the whole run; with more epochs than the pass holds it starts again and says so. The batches are
   pinned two ahead of the step by a thread of the trainer (`pinned_ahead()`, `PIN_DEPTH`), not by the DataLoader.
   The validation is loaded at `--size` too, as the inference does.

A change of the recipe means a new pass, as a change of the generator means a new set; two runs on one pass get the
same scenes and differ by the net alone. The dust ([0009](0009-dust-in-augmentation.md)), the badges and the noise
are drawn in pixels of the image at the model's size.

On the same plans and seeds the polygon path makes a scene in about a tenth of the time of the mask path, the images
equal byte for byte; with the pass the card is busy over 90% of an epoch and an epoch takes half the time.

## Alternatives rejected

- **Faster scenes inside the training** (masks from polygons, a thread pool a worker, fewer workers): the scenes still
  compete with the training for the processor and the memory, and the cache with its re-used scenes stays.
- **Threads per object inside a process**: a mask from a polygon in a crop is tens of microseconds; the pass is
  already parallel over plans.
- **Raster masks on disk** (packed bits): about 6 MB a scene of 50 objects, hundreds of GB a run; the polygons are a
  few kB.
- **A database of scenes**: a PNG and a small JSON a scene need nothing new; the file system is the store.
- **One COCO file for the whole pass**: about 1 GB, parsed whole by every loader before its first scene (GBs of
  memory each, minutes of start).
- **A loader started anew every epoch**: it waits seconds for its first batches, the card idle at every epoch start.
- **The DataLoader pinning every batch**: its workers pin all they have made (6 workers x prefetch 4), about 2 GB that
  stand as shared GPU memory next to the limit on the card's memory; not pinning at all leaves the card less busy.
