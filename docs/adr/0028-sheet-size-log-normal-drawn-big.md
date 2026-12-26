# 0028. The sheet's size: log-normal by the viewers' galleries, 320-2048, a big sheet drawn big

- Status: the law superseded by [0033](0033-sheet-size-by-a-grid.md) (2026-12-16: a grid of 14 cells, none over
  1024; R94 kept in the code, unused). Was: accepted, implemented (`SHEET_LONG`, `SHEET_MEDIAN`, `SHEET_LOG_SD`, `sheet_scale()`, `scale_plan()`,
  `lw_()` in `tools/training/generator/`; spec_simulator_sheet R28 amended 2026-12-16, R94). Shipped: build v101.14 e200, the first
  one drawn this way (measured below). Not closed: the sliding doors fell further. The audit still
  measures a big sheet in its own pixels, not at the network's input: it fails some of them falsely (sliding doors
  of thick lines read as empty).
- Date: 2026-12-16

## Context

The network sees every sheet at a long side of 1024 at most: a smaller one goes in as it is, at the top left of a
black square ([0014](0014-small-sheets-as-they-are.md)); a bigger one is shrunk (area interpolation), in training by
the loader and at inference by the server, the same way. This part was the same in the old main line and in the v101
line.

The generator was not. The old main line had R94 (2026-12-12): 0.3 of the plans drawn 1.5-3 times bigger, line widths
with them, and shrunk to the sheet, so their walls and lines got the soft grey edges and fractional widths of a real
plan shrunk to the network's input. The v101 generator had lost it: every plan drawn at 1024 and resampled to a short
side of 320-1280, the long side at most 1280 -- a stretch of 1.25 at most, which the loader's shrink undid. The network
hardly saw a soft shrunk plan.

The author's case: one real plan of the dev gallery (2_png, 640 x 640, a soft export) that v101.13 did not read at
the heads stage at all and read with three errors at the last epochs. The author suspected the handling of the
resolution and asked for it to be checked against the old line; the check found the lost R94.

## Decision

The author's, step by step, the same day:

1. No thresholds and no separate share: one law for the sheet's long side over the whole range ("must not jump over
   thresholds").
2. No stretch, ever: a sheet whose factor is over 1 is drawn at its size -- the plan laid out at 1024, its gaps cut,
   then its geometry, frame, canvas, pixel scale and every line width written in pixels multiplied by k, and drawn
   with no resample (R94 restored as the upper part of the one scale). The loader shrinks it as a real one.
3. The law: a bell (the author's idea: "the right half of a normal law"; then "or a log-normal one"), finally
   log-normal fitted to the real sizes in the galleries of the two viewers -- 71 images, the 640 px exports of the
   labelled set (Roboflow names, `.rf.`) left out: median 1141 px, sigma 0.47 of the logarithm (a factor of 1.6).
4. Cut to 320-2048 (the author: the miniatures show the network's quality on small details).
5. The object limits of R28 (median wall 3-40 px, median door 12-240 px) measured at the network's input: a sheet
   over 1024 changes nothing there, so they cut only the small sheets; a plan whose walls would go under 3 px gets no
   sheet under 1024.

The size is drawn by one uniform number through the law's inverse, inside what the limits leave: one random number a
plan whatever the limits, so the rest of the plan's dice never shift with them.

## Alternatives rejected

- **The stretch of 1.25 (the v101 generator before):** a 1024 drawing blown up and shrunk back by the loader -- a
  round trip that only blurs, never the soft lines of a big drawing.
- **R94 as it was in the old line (0.3 of the plans, k 1.5-3):** a separate share is a threshold in the law.
- **Uniform over 640-2048:** taken first; the author asked for a falling law instead.
- **A falling line from 640 (the author's sketch), the right half of a normal law peaked at 640 (2048 two sigmas):**
  the second was in the code for a few hours. The galleries do not peak at 640: their real sizes rise from 640 and
  peak at 1024-1536 (1280 the most common), then fall.
- **A floor of 640:** taken in the morning ("what is pushed on us at 320 is their problem"), lowered to 320 the same
  day for the miniatures.
- **The size through `random.gauss` (a z-score drawn straight) with a redraw outside the range:** the same law, but
  the number of draws would vary with the plan's limits, and every later die of the plan with it.

## Evidence

- Sizes of v101.14's generator, 300 plans (seed 7): 10 under 640, 65 under 1024, the rest 1024-2048; 169 drawn big.
  The plans with thin walls are why fewer are small than the law gives: they start at 1024.
- Synthetic training loss at e20: v101.13 0.887, v101.14 0.878 -- no difference there.
- The real plan 2_png at e020 (heads only): v101.14 found 56 walls, 10 doors, 12 windows; v128 of the old line, which
  had R94, 55 walls, 11 doors, 10 windows; v101.13, without it, read nothing there by the author's look (its e020 is
  gone, docs/adr/0016). The shipped v101.13 at e200: 59, 12, 18.
- The labelled real plans, v101.14 e200 against v101.13 e200 (eval_coco, poly AP50, test / val): walls 0.66 / 0.76
  (0.65 / 0.75), windows 0.74 / 0.85 (0.76 / 0.84), doors 0.63 / 0.76 (0.58 / 0.76), openings 0.46 / 0.77
  (0.42 / 0.78), double doors 0.40 / 0.32 (0.46 / 0.43), sliding doors 0.07 / 0.24 (0.12 / 0.30); long walls short
  of their end 6.0% / 3.6% (5.0% / 2.8%). On the numbers about level, the sliding doors and double doors worse; the
  author shipped it on what he saw in the gallery, the soft plans read at the heads stage already.

## Consequences

- A big sheet costs about k squared to draw: 300 plans in 32 s against about 20 s before.
- The audit's pixel checks see a big sheet at its own size; until they read it at the network's input, part of the
  plans a build drops are false failures (v101.14's validation: 18 of 300 dropped, 9 in v101.13).
