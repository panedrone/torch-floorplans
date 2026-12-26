# 0064. Fewer window brushes, checked against real drawings

- Status: proposed by the author, 2026-12-24; measured the same day against the internal real set (the author's
  choice): every brush drawn has a real twin, plain and pale; no brush removed. Not closed: the 409 cannot show a
  brush absent from nature (few there is not none), so the junk is not found by them alone.
- Date: 2026-12-24

## Context

The author's premise: the more junk the generator draws and labels, the worse the inference on drawings of good
quality. A window look that no real drawing has teaches the network a window where a good drawing has none, and takes
a share of the plans from the looks the good drawings do have.

The windows' looks have grown: 13 brushes in `tools/training/generator/windows/window_brushes.json` (`t1_bar`, `t2`, `t2_wide`, `t2_wide1`,
`t3_k3`, `t3_k3_free`, `t3_k3_wide`, `t3_k4`, `t3_k5`, `t3_step`, `t4_k2_face_rims`, `t5_k3`, `t5_k4`), each of the
author's four types a quarter of the plans, every brush within a type alike by the coin
(spec_simulator_windows_from_pictures). On top of the brushes, 0.15 of the plans draw every window pale
(`P_WIN_PALE`, lines 90-120 levels under the paper of the gap, `WIN_PALE_UNDER`).

The author's idea: cut the window brushes sharply, the pale ones above all -- but only after checking against nature,
so that no look the real drawings have is removed.

## Where the real drawings are

- The internal real set (`real_internal/src`, not published): 409 drawings labelled by hand (train 307, val 61, test 41)
  in COCO, 3 216 windows among them (2 383, 473, 360); the real test set of every comparison (`tools/inference/eval_coco.py`) is its test split.
- The viewer's pool (`preds_web_demo`): drawings put into the viewer by hand, unlabelled.
- A public set, CubiCasa5K (about 5 000 real plans labelled by hand, mostly Finnish; Kalervo et al. 2019, CC BY-NC-SA
  4.0, zenodo record 2613548), was downloaded earlier and converted to COCO as a second ruler; it was judged not ours
  in style or conventions, and it is no longer on disk.

## Measured (2026-12-24)

The drawings of the 2024 project the author pointed to are these same 409 (every file name matches); its viewer's pool
has more, unlabelled.

How pale a window is, measured alike on the real windows and on the drawn ones: the box of the label without a fifth
of its length at each end (the jambs), the paper there (the 95th percentile of its levels) less its darkest lines (the
3rd); the drawn ones on the 300 validation plans of v192, as the network gets them. A thin line in a small picture is
greyed by its own thinness, so the depth is the look at the input, not the ink of the drawing.

- Real, 3 216 windows of 388 drawings (21 drawings with no windows): depth p5 49, p25 88, median 128; under 60 8.6%,
  under 90 26%, under 120 44%, under 150 65%. Drawings with every window under 120: 91 (23%).
- Drawn, 2 649 windows of 300 plans: depth p5 77, p25 105, median 129; under 60 1.8%, under 90 12%, under 120 41%,
  under 150 62%. Plans with every window under 120: 66 (22%).

So the drawn windows are no paler than the real ones: as pale in the middle, and the real drawings have more of the
palest (under 90: 26% against 12%). By depth alone the pale windows are not the junk; what is left to check is the
look of each brush (its lines, their order), on crops.

### Each brush against the real windows (2026-12-24)

The author: the brushes' frequency is not the question -- after the junk is out, the rest are thrown by the coin
alike; the question is whether a brush, plain or pale, has a real twin. Measured automatically: the cross-section of
every axis-aligned window at the network's input (its darkness across the wall over the box and a third of the wall
on each side, 24 bins, the mean along the middle 60% of its length and the spread along it, scaled by its darkest
bin), the depth as above. 900 plans drawn (seed 11, augmented as the training does), 3 301 windows of 12 brushes
(`t4_k2_face_rims` drew none that passed); 3 114 real windows. A real window goes to the brush whose third nearest
drawn window is nearest (shifts by one bin and the flip allowed), if nearer than 95% of the drawn windows are to
those of other plans: 1 695 real windows near some brush.

- Near many real windows: `t3_k3` 624, `t1_bar` 472, `t2_wide1` 184, `t2` 162, `t3_k4` 66, `t3_k3_free` 65,
  `t5_k4` 45, `t5_k3` 28, `t3_k5` 24.
- Near few: `t2_wide` 10, `t3_step` 9, `t3_k3_wide` 6 -- under 1% of the 1 695.
- Paleness: the real windows near each brush spread over depths 60-220 (p10-p90) for every brush; the pale plans
  draw their windows at depths inside that spread for most brushes. Pale variants with almost no real window at
  their depth: `t5_k4` 0, `t3_step` 1, `t3_k3_wide` 1, `t2_wide` 3, `t5_k3` 4.
- The step (`t3_step`) is the author's from his crops of drawings outside the 409 (the drawing of ADR 0063's result
  among them): few in the 409 is not none in nature.

Measured again the same day with every brush drawn alike (each plan's look forced to the brush, 150 windows a brush;
a brush drawn rarely could hardly be nearest to a real window): 1 854 real windows near some brush. Near many:
`t3_k3_free` 442, `t1_bar` 398, `t3_k3` 300, `t2` 155, `t3_k4` 133, `t2_wide1` 96, `t2_wide` 83, `t3_k5` 68,
`t5_k4` 61, `t3_step` 40, `t5_k3` 40, `t4_k2_face_rims` 23 (32 drawn); near few: `t3_k3_wide` 15. Every pale
variant has real windows at its depth (7 to 302). `t2_wide`'s few of the first count were the measure's (4 drawn
windows); on the crops its real twins are boxes out of thin walls like it. `t3_k3_wide` on the crops: the drawn one
a box out of a thin wall with three lines in it, its nearest real windows plain windows inside the wall -- no twin.
`t3_k4_wide`, `t3_k5_wide`, `t3_uneven_k2`, `t3_uneven_k3`, `t4_k3_face_rims` are in the table with no weight: never
drawn.

The author the same day, on a drawing of the viewer's pool (`col2_2`): its windows are `t3_k3_wide`'s -- three lines
through the wall with crossbars; the brush stays. Few in the 409 is not none in nature (the step's case too). So the
409 find no junk among the brushes drawn: every one has a real twin, plain and pale.

## To decide

- The reference: the windows of the internal real set alone (3 216 labelled windows); ~~or a public set taken again
  besides it~~ (the author, 2026-12-24: "with our 409").
- The count: each brush against the real windows it stands for, by eye on crops in pairs (real and drawn), the pale
  windows apart; a brush no real window stands for goes, a brush few stand for gets the share they have.
- The pale plans: what share of the real drawings has every window pale, against the 0.15 drawn.

## Alternatives

- Keeping every brush and leaving the shares to the coin: the premise above says it costs the good drawings.
