# 0014. A small sheet is shown as it is, in a black square; the augmentation barely scales

- Status: accepted by the author (2026-12-06), implemented: `tools/model.py` (`PadTransform`, the `pad` key of a
  checkpoint), `tools/plan_io.prepare(up=False)`, `tools/scenes.sheet_polys` (no upscale), `tools/train.py`
  (always: every pass keeps a small sheet as it is; the branch for the passes made before this decision, the
  `pad` key of `pass.json`, removed 2026-12-12), [0008](0008-augmentation-recipe.md) S2 / S4. Replaces points 2-3 of
  [0003](0003-inference-at-model-size.md) and its rejection of padding, for the checkpoints trained this way; the
  older ones keep 0003. Not closed: the runs on it (`v53`-`v58`) were seen in the viewer stretched until
  2026-12-06 (Amendments); `v59` was the first looked at through the square: at e060 the thin inner walls
  are back (Amendments); the ONNX path (`tools/export_onnx.py`,
  `tools/predict_onnx.py`) is not brought to it; whether a black frame edge brings
  wall boxes along the border is not measured.
- Date: 2026-12-06

## Context

The model takes a 1024 input. Until now every sheet was brought to a long side of 1024 both ways (0003): a big one
shrunk, a small one stretched by `INTER_CUBIC`, in training and at inference. Since R28 of
[0006](0006-synthetic-set.md) the generator also makes sheets with a short side down to 320, so about a third of the
training sheets reached the net stretched 1.6-3 times, and the augmentation shrank and stretched again (scale
0.65..1.4, x / y apart 0.8..1.25, shear +-4, a rescale round trip to 0.7..0.95). `v51` at e200 was worse on long
walls and lost openings (the author); in data v51 32% of the sheets had a short side under 640.

The author, 2026-12-06: "any blur works against us. Shrinking big pictures to fit into 1024 is justified, but the
sides must be shrunk in proportion. Small pictures must be shown as they are. In the augmentation stretching and
shrinking must be minimal; the variety comes from the synthetic data, where we are the full masters. We do not teach
the net smudge and distortions, we simply do not expect them, expecting the inference to be done by sane people.
The unavoidable margins are filled strictly with black." And on the colour of the fill: "not white, black: we
already teach the net drawings hanging in the air."

## Decision

1. **A big sheet is shrunk, in proportion**, to a long side of 1024 (`INTER_AREA`), as before.
2. **A small sheet is not stretched.** It goes in at its own pixels, in the top left corner of a 1024 x 1024 square;
   the rest of the square is black (0 in the 0..1 input). The coordinates of the sheet stay as they are; the boxes
   are clipped to the sheet.
3. **The square is made by the model** (`tools/model.py`, `PadTransform`, a torchvision `GeneralizedRCNNTransform`
   whose resize only shrinks and whose batch is that square), so training, validation and inference cannot differ.
   A checkpoint trained so carries `"pad": true`; `model.load()` builds its model with the square and
   `plan_io.prepare` then does not stretch (`up=False`). A checkpoint without the key is the old model of 0003 and
   is served as before.
4. **The training pass** (`tools/augment_set.py`, [0012](0012-augmentation-as-a-pass.md)) keeps a sheet at its own
   size when it is not bigger than 1024 and writes `"pad": true` into `pass.json`; `train.py --pre` trains with the
   square only on such a pass, and refuses to resume a run of the other kind.
5. **The augmentation barely scales** ([0008](0008-augmentation-recipe.md)): S2 scale 0.9..1.1, no shear, no
   stretching of x and y apart; S4 (the rescale round trip) off in the recipe and in the run's config. The rest of
   the steps stay.
6. The variety of scale comes from the generator: R28 of 0006, the sheet at a short side of 320-2048, now means a
   small sharp drawing, not a blown-up one.

## Rejected

- **A white (paper) fill**: invisible on a white sheet, but the generator already draws plans hanging on a white
  field, and a fill of the paper colour is the "unknown fill" of 0003 that changes with every sheet. Black is one
  value, the same for every sheet, and the frame is always where the sheet ends.
- **The sheet centred in the square**: it moves every coordinate by an offset that has to be taken back; top left
  needs nothing.
- **Keeping the stretch and only cutting R28 at 640** (data v52): its audit stopped it (`object_px` 0.62% over the
  limit of 0.5%: big plans with thin walls cannot be shrunk to a short side of 640 inside the object limits), and it
  would keep the blur of every sheet from 640 to 1024.

## Consequences

- A user of the weights without our code (plain torchvision) would stretch a small sheet; the square is part of the
  model in `tools/model.py`, and the checkpoint says so (`pad`).
- The masks of a small sheet are made at its size, the memory of a scene drops with it.
- 0003's measurements (the cubic stretch losing fewer objects than torchvision's) hold for the old checkpoints only.

## Amendments

- 2026-12-06. Two faults found on `v58` e050 over the office plan (the predictions of a script and of the viewer
  disagreed). (1) torchvision's ROI poolers (`MultiScaleRoIAlign`) infer the scale of each FPN level once, from the
  tallest image of their first call, and keep it; with the square the image sizes are the sheets' own, so a first
  sheet of 724 px or less in height gave 1/2 instead of 1/4 and every level one off for the rest of the process --
  no object at all on any plan after it. `build(pad=True)` now fixes the scales (strides 4..32 of the square). A
  training sets them at its first batch of four (the tallest of the four over 724 px almost always); `v58` was
  checked to have trained with the right ones (134 objects on `2_x0.5.jpg` by the fixed code). (2) The viewer's
  server had been started before this decision and ran every `pad` checkpoint (`v53`-`v58`) stretched to 1024, the
  old way: what the author saw of those runs was not the black square. Restarted on the current code, its
  gallery cache cleared. On the office plan the fixed path draws the same pillar boxes on the small squares
  (`v54` e090, `v58` e030-e070).
- 2026-12-06. Point 5 confirmed by eye (the author, on `v59` e060, `classic3_b.jpg` of the viewer pool: "less
  smearing in the training brought the thin walls back"): the thin inner walls of the bathrooms, the closets and
  the corridor are found again, each one a wall of its own. Not measured: by eye on one plan.

  ![v59 e060 on classic3_b.jpg: the drawing and the walls, windows and doors found](img/0014-thin-walls-v59-e060.png)

  A second plan the author gave as an example of the same ("one more fine example of the harm of the blur"): the
  walls of the closets, the bath and the utility room, thin and close to each other, each found on its own.

  ![a second plan: the thin walls of the closets, the bath and the utility room found](img/0014-thin-walls-2.png)
