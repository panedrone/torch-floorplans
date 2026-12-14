# 0032. Colour input

- Status: withdrawn by the author (2026-12-05, "we remove the colour one: it does not find doors"): `v46c`
  stopped at epoch 36 (e030 the last checkpoint); the generator draws no colour plan any more (0028 R30 share 0.0)
  and the next runs are grey. Kept: the inference reads `"colour"` from a checkpoint, so `v46c` still loads. Not
  measured: `v46c` e030 had seen half the images of `v45d2` e030 (318 against 636 a epoch). Was: accepted by the
  author (2026-12-05), implemented: the generator draws half of the plans in colour
  (0028 R30), the augmentation of a colour run keeps the colour (0031, `runs/augment_v46colour.json`), a checkpoint
  says whether it takes colour (`"colour"`) and the inference follows it. Not closed: no colour run has been
  trained yet (`runs/r50v2_1024_v46c`, data v46, `runs/build_v46.cmd`; `v45d2` was stopped at epoch 60 for it); whether colour
  helps on real sheets is not measured -- `v46c` against `v43` e220 and `v45d2` e050 on the viewer pool and the ruler when it ends (neither
  is a clean grey twin: other data);
  `tools/predict_onnx.py` and the ONNX export still feed grey (a colour checkpoint exported to ONNX would get grey).
- Date: 2026-12-05

## Context

Up to `v45d2` the whole pipeline is grey: the augmentation turns every training image grey (0031 S1) and again after
the light tint (S5), the validation is grey (`scenes.scene`), and `plan_io.prepare` greys every sheet at inference.
The net sees brightness only. Many real sheets are in colour: walls filled yellow, beige, brick red or blue-grey,
rooms painted by zone, furniture and dimension lines in their own colours. In grey a red wall and a green zone of the
same brightness are one tone.

The editor proposed to stay grey and draw colour palettes that only reach the net as grey tones (an R30 "through the
grey"). The author chose colour input.

## Decision

1. **The net takes RGB.** A checkpoint trained on colour stores `"colour": true` (`tools/train.py`; kept by the slim
   copies and `tools/slim_ckpt.py`). `model.load` puts it on the net (`net.colour`); `plan_io.prepare(bgr, size,
   colour)` then gives the RGB image instead of the grey one, and `plan_io.tensor` makes the input of either.
   Checkpoints without the key are grey, as before: the old runs, the server and the WinForms client go on unchanged.
2. **A run is colour when its augmentation keeps colour**: `"gray": false` in its JSON (0031). The same flag makes
   the validation colour (`data.PlanDataset`), and `train.py` writes it into the checkpoints. There is no separate
   switch: a colour net trained on grey images, or the other way round, would be a mistake no one asked for.
3. **The generator draws colour by roles, keeping the brightness** (0028 R30): every pixel keeps its grey level and
   gets the hue of what it belongs to (wall, opening, furniture, floor, text, dimension, background). Converted to
   grey the colour plan is the grey plan, so every tone rule of 0028 (R7, R11, R14 ...) holds in colour too and the
   invariant tests still check the grey. Rooms painted by zone are the one thing added in brightness: a light tint
   (215-245) on the empty floor, the level of the floor fills of R14.
4. **Training from scratch** (COCO weights, colour by nature), as for the earlier new sets.

## Alternatives rejected

- **Colour palettes through the grey** (the editor's proposal): cheap, no change of the pipeline, but the hue is lost;
  the author's call.
- **Colour drawn freely, not brightness-preserving**: every tone rule of 0028 would have to be re-derived in colour
  and the tests could no longer check them in grey; the yellow walls lighter than the floors are a question of tone,
  to be decided as a rule of its own if the loop finds them.
- **A switch in `train.py` (`--colour`)**: two flags (augmentation and model input) that must agree; one source is
  safer.
- **Colour for the old checkpoints**: they were trained on grey; fed colour they would see a shift of the
  distribution. They stay grey by the missing key.

## Consequences

- The scene cache holds RGB images: three times the bytes of a grey image in the same uint8 HxWx3 (the grey was
  already three equal channels), so no change of memory.
- `tools/predict.py`, `tools/eval_coco.py`, `tools/prelabel.py`, `tools/probe_region.py` and `tools/serve.py` follow
  the checkpoint.
