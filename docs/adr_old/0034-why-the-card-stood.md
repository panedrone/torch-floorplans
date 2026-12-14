# 0034. Why the card stood: the theories, what closed each, and the cause

- Status: accepted by the author (2026-12-05: "it is needed: we broke our teeth on this under-load for a long time,
  built theories for a long time"), closed by measurement: the card is busy 91-93 % of a training step in `v47p`
  (0033). Not closed: the last 7-9 % (the syncs of torchvision and the GradScaler inside a step, 0011) are not worked
  on; whether the cause comes back with a bigger sheet or a heavier recipe is watched by the cost of one scene
  (below), not by the card.
- Date: 2026-12-05

## What was seen

Over three days and many runs the card was not full: 80-85 % on the steps in v31s3 (0009), about 70 % on the graph of
the Task Manager in v45-v47 (the author's reading), with the CPU at about 40 % at the same time. `v47` (the last run of the old path, stage
`4+`): 117-129 ms an image, an epoch of 316 images 37-39 s, `again` 36-58 % (scenes re-used from the cache), free
commit 1.8-2.2 GB, `LOW` x2-x29 (draws the workers skipped for memory), and the loader's `data wait` 1-2 ms -- the
trainer seemed fed.

## The theories, in order, and what closed each

| theory | where | what was done | what closed it |
|---|---|---|---|
| the loader queue eats the memory, so fewer workers | 0009 | compact scenes, the scene cache | the cache made `data wait` ~0; the card stayed at ~85 % |
| the main Python thread is the limit | 0009 (status) | batch 4 | 11 % faster an image, the load the same |
| data goes back and forth between card and CPU | 0009 | -- | torch's profiler: nothing but sizes and indices comes back (0011) |
| the card itself is the limit (90 % of a 256 ms step computed) | 0011 | `hw.json`; batch 6, channels_last measured | true for the data of then; with the sheets of v45+ the producers fell behind and the cache hid it (below) |
| too many workers for the memory | 0027 | memory guards, light workers without torch | the commit crash was gone; the card was not fuller |
| the workers are too few / too many | 0009, 0011, 0027 | 6, 12 | neither changed the load |
| keep the scenes on disk (bbolt) when memory is short | the author, 2026-12-05 | -- | memory was not the store that was short: the scenes were made too slowly (below) |
| do the masks in parts in one worker while memory is busy; masks in parallel, in Go | the author, 2026-12-05 | -- | the cost of the mask stack was removed instead (polygons, 0033); Go rejected by the author |
| a smaller batch | the author, 2026-12-05 | -- | more overhead a image, not less |
| the copy of the unpacked masks to the card (53 ms of a 228 ms step) | 0033 | sent compact, pinned | gone from the profile, the epoch time the same: that copy had been waiting for the card's own work |
| the loader started anew every epoch | 0033 | one iteration over the run | 4 s of 24 s an epoch, the card idle at each epoch's start -- real, fixed |

## The cause

The turn came with the question of the author: how can the workers fall behind the card when the CPU is at 40 %? The
answer: they were not working -- they were waiting on memory. A scene at the sheet's own size (the sheets of v45+ go
up to 2560 px on the long side, 0028 R28) took a worker over 1 GB of commit at its peak, the guard of 0027 put the
workers to sleep whenever the commit came near its floor (`LOW`), and the cache of 0009 handed the trainer the same
scenes again (`again` up to 58 %), so `data wait` stayed near zero and nothing in the step line said that the card was
being fed re-used scenes at the producers' pace.

Then the producer was measured instead of the consumer -- one worker, 60 of the biggest plans and 60 at random:

| | a scene |
|---|---|
| loaded at the sheet's size, the mask stack warped (the old path) | 3403 ms |
| loaded at 1024 | 823 ms |
| at 1024, the polygons moved instead of the masks | 50 ms |

12 workers at 3.4 s make 3.5 scenes a second; the card wants about 12. The cost was the N x H x W stack of full-size
masks (the warp, the boxes from the masks, the sums over the stack) at up to 2560 px; the memory was its symptom.

## Decision

- **The cost of one scene is the measure of the producer**, taken on one worker (time and peak commit, the biggest
  plans and random ones), whenever the sheets, the recipe or the loader change. `data wait` alone is not a measure
  while scenes can be re-used: `again` above a few percent means the producers are behind.
- The fixes that stand (0033): the scenes made before the training at 1024, the polygons moved instead of the masks,
  one label file a scene, one loader iteration over the run, compact scenes from pinned memory, 6 loaders.

## Measured after (v47p, 0033)

An epoch of 316 images 17-18 s in the `heads` stage and 21-26 s in `4+` (37-39 s for `v47` in `4+`), `data wait` 0,
no re-used scene, the card busy 91-93 % (`nvidia-smi`, 175 W; the Task Manager, `img/0033-gpu-busy-v47p.png`), the
CPU at 20-30 %.

## Alternatives rejected

The rows of the table above. Two to name again because they will be proposed again:

- **More or fewer workers** as the answer to an idle card: three times now the count changed and the load did not.
  Measure a scene first.
- **A cache of re-used scenes** as the answer to slow producers: it keeps the card busy with old scenes and hides
  the cause; with producers faster than the card it is not needed.
