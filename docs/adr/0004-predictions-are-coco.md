# 0004. Predictions leave the project as COCO

- Status: accepted, implemented (`tools/common/plan_io.py` `coco()`, `tools/inference/predict.py`, `tools/inference/predict_onnx.py`, `tools/serve.py` on port 8000, `web/src/api.js`, `tests/test_predictions_coco.py`).
- Date: 2026-12-04

## Context

The labels are COCO throughout: the generator writes `instances_synth.json`, `mix_sets.py` takes COCO,
`eval_coco.py` measures against COCO. A prediction in a format of the project's own would be a second format of one
thing, which every reader has to learn and every tool has to convert.

## Decision

A prediction for one image is one COCO file:

- `info.description`: the checkpoint;
- `images`: the one image, `id` 1, `file_name`, `width`, `height`;
- `categories`: the names, order and ids (0..6) the generator writes into its labels (`CATS` of
  `tools/training/generator/common/geom.py`; a test holds the two lists together);
- `annotations`: `id` from 1, `image_id` 1, `category_id`, `score`, `bbox` [x, y, width, height] of the polygon cut
  to the image, `area` of the polygon, `segmentation` with the one polygon of the object (how it is made:
  [0021](0021-polygons-for-doors-only.md)), `iscrowd` 0.

`score` is the only field plain COCO labels lack; it is the field of COCO results. The server declares the answer as
pydantic models (`CocoPrediction` and its parts), so the schema is in `/docs`. The answer of port 9003 (the .NET
viewer) keeps the categories and shape that client expects. Inside the tools the list `{class, score, poly}` is the
in-memory shape between `detect()` and the writers; it is not written anywhere a user reads it.

## Alternatives rejected

- **Both formats** (a simple one of the project and COCO on request): two formats of one thing, every reader has to
  ask which one it holds, the docs describe both.
- **The COCO results format** (a bare list of `{image_id, category_id, bbox, score, segmentation}`): not a file a
  COCO viewer or a labelling tool opens, no `images`, no `categories`.
- **Category ids from 1 in the order of the model's outputs** (`plan_io.CLASSES`): a prediction and a label file
  would number the same class differently.
