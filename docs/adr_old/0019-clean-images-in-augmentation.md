# 0019. Clean images in the augmentation

- Status: accepted by the author (2026-12-03), implemented (`augment.json` `p_clean` 0.4), on in v37w1 from epoch 63
  (resumed; epochs 1-62 without it); v37w1 stopped by the author at epoch 121 (e120 kept): the doors and the annex
  stayed lost on every kept epoch after e040. Not closed: v37c1 / v39c1 had it from the start, with two
  other changes, and are below v37w1 on the ruler; v39b1 (`p_clean` 0) is training to tell (0026); the share not compared with others;
  whether it keeps the grey walls of the late epochs is not known -- v37w1 did not show it by e120
- Date: 2026-12-03

## Context

v36w1 e200 loses on `example4.png` (viewer pool, grey walls with a darker outline) the closet wall at the entry, the
door in it and a piece of wall at the master bedroom; e030 of the same run had them (0017). Measured on CPU, score
0.5: share of the grey-wall pixels of the plan (grey 70-200 in strokes that survive a 5 x 5 opening) covered by
predicted walls, and the number of walls:

| v36w1 | e010 | e020 | e030 | e040 | e050 | e060 | e080 | e090 | e100 | e120 | e150 | e200 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `example4` grey covered | 0.906 | 0.909 | 0.921 | 0.928 | 0.920 | 0.900 | 0.899 | 0.887 | 0.889 | 0.886 | 0.890 | 0.890 |
| `example4` walls | 73 | 76 | 58 | 57 | 59 | 54 | 55 | 53 | 51 | 49 | 51 | 51 |

The loss is gradual, from e040 on, and it starts inside the `4+` stage, not at the `all` stage (e081) or the LR drop
(e170) -- my guess that the late stage alone does it is not borne out. Three other plans (`example5_...`,
`3-Bedroom-single-floor-plan-1110-sq.ft.png`, `2bed-1-bath.jpg`) show no trend (the second one jumps between 0.58
and 1.00 from one kept epoch to the next).

The author's explanation: the longer the training, the more the network is told that the world is darkened, lit
up, turned and mirrored, while most real drawings are clean and upright. Counted from `augment.json` before this
change:

| an image that is | share |
|---|---|
| in its own orientation (Rot90 0..3 and the mirror are drawn always) | 1/8 |
| free of the photometric steps (grey paper, bad light, blur, noise, salt and pepper, JPEG) | ~20% |
| that and free of rescale, watermark, badges | ~6% |
| grey walls on white, clean, upright | ~1% |

Bad light (`p_light` 0.4) goes darker in three draws out of four, down to -5 stops.

## Decision

The author: `p_clean` -- with that share the image is returned as drawn: grey, upright, no geometry, no rescale, no
watermark or badges, no noise (`augment.py`, 0 by default: no random draw then, the earlier runs unchanged).
`augment.json` 0.4: the clean share becomes 0.44 (checked on 500 draws). The other images keep the full augmentation.
The 640 export-like copies of `mix_sets.py` are clean or not the same way -- their resize dirt is in the file.

Turned on in v37w1 at epoch 63 by a resume (the data v37, `hollow-piers` of 0017, unchanged). The two changes are
mixed in that run: the late grey walls are the measure for this one, the hollow walls of the 2024 set for 0017.

## v37w1 repeats it (2026-12-03, the author: "the doors are gone, the annex bitten off again")

Same CPU check, score 0.5, objects by class (`example4` / `example5_...`):

| v37w1 | e040 | e060 | e070 | e080 |
|---|---|---|---|---|
| `example4` walls / doors | 61 / 6 | 58 / 5 | 56 / 5 (+1 door-s) | 54 / 6 |
| `example5` walls / doors | 56 / 12 | 53 / 10 | 47 / 11 | 52 / 11 |

The loss comes between e040 and e060, as in v36w1 -- before `p_clean` was on (e063). e070 and e080 (8 and 18 epochs
with it) have not got it back. Not enough to judge `p_clean`; the same drop in two runs with different data says
the cause sits in what both share: the schedule, the augmentation as it was, the stage `4+` from e021 with LR
2e-3 (batch 2) / 4e-3 (batch 4).

## Rejected

- Waiting for a run of its own (v36 data, `p_clean` only, from the start): one more full run on the one GPU; the
  author chose to turn it on in the run that is going.
- Lowering each step's own probability: the steps are independent, so the clean share grows slowly and the mixes
  stay; one switch gives a known share of drawings as they are.

See also [0015](0015-one-wall-class-and-grey-paper.md), [0017](0017-hollow-walls-with-piers.md),
[0002](0002-training-schedule.md).

## The annex of `example5`: tiles, checked (2026-12-03)

v37c1 e120 bites the annex off as well (the author: "a shot in the dark" -- four changes at once, none aimed at a
diagnosed cause). Checked on the plan itself instead: the floor tiles of the dining room (a grid of grey ~200 lines on
white, 10 px apart, right against the grey walls ~115) erased (grey 180-235 -> white), walls at score 0.5:

| | as is | tiles erased |
|---|---|---|
| v36w1 e030 | 70 | 74 |
| v36w1 e200 | 60 | 66 |
| v37c1 e120 | 58 | 65 |

- The tiles cost 4-7 walls on this plan at every checkpoint; the late ones lose more with them (e200 and e120 lose
  the wall between the annex and the dining room, given back with the tiles erased).
- The short outer wall on the left of the annex is lost by all three, with tiles and without, e030 included: another
  cause, not found.
- The generator has tiles (`floor_fills`, v29): a grid in 20% of the floored rooms of 40% of the plans -- about 2%
  of the rooms, on floor tones 185-248 (a near-white floor only at the top of that range).

## `example4`: tone, doors and jambs, checked (2026-12-03)

The author: no tiles there, and the doors are still not found. `example4` draws the walls flat grey 126 without an
outline, 45-degree seams at the corners, door leaves as thin outlined (white) rectangles, door jambs as small
outlined white blocks standing in the wall line. Walls / doors at score 0.5:

| | as is | walls black / dark 60 / light 190 | door leaves and arcs erased | jambs filled grey |
|---|---|---|---|---|
| v36w1 e030 | 58 / 6 | 58-65 / 6 | 56 / 4 | 60 / 6 |
| v36w1 e200 | 51 / 5 | 46-56 / 5-6 | 47 / 4 | 53 / 6 |
| v37c1 e120 | 53 / 6 | 52-56 / 5-6 | 50 / 5 | 53 / 6 |

- The tone is not it: at every tone e030 has the walls of the entry closet and e200 / e120 do not.
- The hollow jambs: filled grey, v36w1 e200 finds the closet door again (it called the leaf a wall before). The
  generator draws no such jambs -- the inverse of `hollow-piers` (0017), where the jambs are filled.
- The wall between the bath and the entry closet (8 px, grey) is lost by all three checkpoints in every variant,
  e030 included. Not explained.
- The bottom wall of the entry closet: e030 has it, the late ones lose it in every variant. Not explained.
