# 0010. Colour input (withdrawn)

- Status: withdrawn by the author (2026-12-05: "we remove the colour one: it does not find doors"). The colour run
  `v46c` was stopped at epoch 36; the generator draws no colour plan (0006 R30, share 0.0) and the runs since are
  grey. ~~What stays in the code: a checkpoint says whether it takes colour (`"colour"`), and the inference follows
  it, so `v46c` still loads.~~ Removed 2026-12-12 (the author: the rest of the legacy goes): no code writes or
  reads a colour key, the inference greys every image, the augmentation has no `gray` switch; `v46c` is not kept. Not measured: `v46c` e030 had seen half the images of its grey predecessor at e030 (318
  against 636 an epoch), so the withdrawal rests on the author's look, not on a like-for-like comparison.
- Date: 2026-12-05

## Context

The pipeline was grey end to end: the augmentation turns every training image grey (S1) and again after the light
tint (S5), the validation is grey (`scenes.scene`), and `plan_io.prepare` greys every sheet at inference. The net
sees brightness only. Many real sheets are in colour: walls filled yellow, beige, brick red or blue-grey, rooms
painted by zone, furniture and dimension lines in their own colours. In grey a red wall and a green zone of the
same brightness are one tone.

## Decision (as built, before the withdrawal)

1. **The net takes RGB.** A checkpoint trained on colour stores `"colour": true` (`tools/train.py`; kept by the slim
   copies and `tools/slim_ckpt.py`). `model.load` puts it on the net (`net.colour`); `plan_io.prepare(bgr, size,
   colour)` then gives the RGB image instead of the grey one. Checkpoints without the key are grey: the old runs,
   the server and the WinForms client go on unchanged. `tools/predict.py`, `tools/eval_coco.py`,
   `tools/prelabel.py`, `tools/probe_region.py` and `tools/serve.py` follow the checkpoint.
2. **A run is colour when its augmentation keeps colour**: `"gray": false` in its JSON
   ([0008](0008-augmentation-recipe.md); S1 and S6 skipped). The same flag makes the validation colour
   (`data.PlanDataset`), and `train.py` writes it into the checkpoints. No separate switch.
3. **The generator draws colour by roles, keeping the brightness** ([0006](0006-synthetic-set.md) R30): every pixel
   keeps its grey level and gets the hue of what it belongs to (wall, opening, furniture, floor, text, dimension,
   background). Converted to grey the colour plan is the grey plan, so every tone rule of 0006 (R7, R11, R14 ...)
   holds in colour and the invariant tests still check the grey. Rooms painted by zone are the one thing added in
   brightness: a light tint (215-245) on the empty floor, the level of the floor fills of R14. Half of the plans
   were drawn so.
4. **Training from scratch** (COCO weights, colour by nature).

## Rejected

- **Colour palettes that reach the net only as grey tones** (the editor's proposal): cheap, no change of the
  pipeline, but the hue is lost; the author chose colour input.
- **Colour drawn freely, not brightness-preserving**: every tone rule of 0006 would have to be re-derived in colour
  and the tests could no longer check them in grey.
- **A `--colour` switch in `train.py`**: two flags (augmentation and model input) that must agree; one source is
  safer.
- **Colour for the old checkpoints**: trained on grey, fed colour they would see a shift of the distribution. They
  stay grey by the missing key.
- **Colour input itself**: withdrawn by the author after `v46c` -- it did not find doors.

## Consequences

- The colour path stays in the code, dormant: `P_COLOUR = 0.0` in `tools/synth_plans.py`, `gray` true in
  `tools/augment.json`, and grey checkpoints carry no `"colour"` key.
- `tools/predict_onnx.py` and the ONNX export feed grey; a colour checkpoint exported to ONNX would get grey.
- The scene cache costs nothing more in colour: the grey was already three equal uint8 channels.
