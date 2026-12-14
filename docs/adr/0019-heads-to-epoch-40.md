# 0019. The heads train to epoch 40

- Status: accepted by the author (2026-12-06), implemented (`tools/train.py` `DEFAULT_SCHEDULE`, `tools/build_run.py
  --run`). Amends the first stage of [0015](0015-no-all-stage.md) (20 epochs -> 40); the rest of 0015 stands. Run
  `v64` on the data and the pass of `v63` trained to e190: 2 of the 12 office boxes at e110, none at e190
  ([0017](0017-office-pseudo-pillars.md)). Not closed: the comparison planned below (e060 against `v63` e040) was
  not recorded, and whether the longer first stage or the training to the end did it is not separated.
- Date: 2026-12-06

## Context

The office plan of [0017](0017-office-pseudo-pillars.md): the marks boxed as walls, of the 12. By the schedule of
0015 the heads train alone to e020, and the trunk (`4+`) with them from e021.

| run | e010 | e020 | e030 | e040 | e050 |
|---|---|---|---|---|---|
| `v62` | 5 | 3 | 5 | 11 | 9 |
| `v63` | 0 | 0 | 1 | 3 | |

In both runs the count is at its lowest while the heads train alone, and grows once the trunk trains.

The author asked how long the heads trained in his project of 2024 (Matterport's Mask R-CNN): 40 epochs in both of
its set-ups, then `4+`, then `all`. Its epochs were smaller -- 250 images, or twice the training set -- against
1264 here (316 steps of 4), so counted in images its heads stage (10-20 thousand) was not longer than ours at 20
epochs (25 thousand).

## Decision

The author: "Let us take the heads to 40 epochs."

- `DEFAULT_SCHEDULE` is `40:heads:1e-3,200:4+:1e-3`: the heads alone for epochs 1-40, `4+` for 41-200. The LR, its
  drop from epoch 170 and the stretching by `--epochs` are those of 0015.
- The test is a run on the same data and the same pass as `v63`, so that only the schedule differs:
  `tools/build_run.py v63 --train --run v64` -> `runs/r50v2_1024_v64`. ~~The checkpoints of `v63` stay next to it (the
  same synthetic set, [0016](0016-old-runs-cleaned-at-start.md)).~~ (2026-12-06, the same day: 0016 was changed on
  the author's word, a run that starts cleans every other run; the counts of `v63` are in 0017.) A run's name is its data version unless `--run`
  says otherwise.
- What to look at: `v64` at e030 and e040 (what twenty more epochs of the heads alone do), and then the same
  distance into the trunk stage -- `v64` e060 against `v63` e040 (3 of 12), e070 against e050.

## Rejected

- **Leaving 20.** The count grows from the first epochs of the trunk stage in two runs in a row; the author's call
  is to move its start.
- **Taking an early checkpoint (e020) of the present schedule as the model.** At e010 and e020 the walls of the same
  plan are found in part only (pieces of the outer wall missing in the author's screenshots); the heads are not
  ready by then.
- **The heads alone for the whole run.** Not tried; a run of its own if 40 epochs show that the trunk stage is what
  brings the boxes.

## Consequences

- The trunk stage is 160 epochs instead of 180.
- Not promised (not the author's words): the boxes came with the trunk stage, and a longer first stage starts it
  later and from better heads but does not change what it trains on. Whether the count at e060 stays under that of
  `v63` at e040 is what the run shows.
- The runs up to `v63` keep 20 epochs of heads.
