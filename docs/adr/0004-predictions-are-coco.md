# 0004. Predictions leave the project as COCO

- Status: accepted by the author (2026-12-04), implemented (`tools/plan_io.py` `coco()`, `tools/predict.py`,
  `tools/predict_onnx.py`, `tools/serve.py` on port 8000, `web/src/api.js`, `tests/test_predictions_coco.py`);
  checked by the tests, by pycocotools reading back a prediction of the shipped weights, and by the viewer in `web/`.
  Not closed: the answer of port 9003 (the .NET viewer) keeps its own 23 categories and carries no `score`; opening a
  prediction in a labelling tool was not tried; the working files of `eval_coco.py --save` and `neg_review.py` keep
  their own shapes.
- Date: 2026-12-04

## Context

A prediction used to be written, and answered on port 8000, in a simple format of the project:
`{image, width, height, model, objects: [{class, score, poly}]}`. No decision recorded a reason for it; it was a
convenience. The labels were COCO all along: the generator writes `instances_synth.json`, `mix_sets.py` takes COCO,
`eval_coco.py` measures against COCO. The author: "what made us introduce a special format, even a simple one? can
we redo it?", and then: "Yes, COCO everywhere".

## Decision

A prediction for one image is one COCO file:

- `info.description`: the checkpoint;
- `images`: the one image, `id` 1, `file_name`, `width`, `height`;
- `categories`: the names, order and ids (0..6) the generator writes into its labels (`CATS` of
  `tools/synth_plans.py`; a test holds the two lists together);
- `annotations`: `id` from 1, `image_id` 1, `category_id`, `score`, `bbox` [x, y, width, height] of the polygon cut
  to the image, `area` of the polygon, `segmentation` with the one ~~4-corner~~ polygon as found (2026-12-07: the polygon of the mask, four corners or
  more, [0020](0020-predictions-are-polygons.md)), `iscrowd` 0.

`score` is the only field plain COCO labels lack; it is the field of COCO results. The server declares the answer as
pydantic models (`CocoPrediction` and its parts), so the schema is in `/docs`.

## Rejected

- **Both formats** (the simple one in files and on port 8000, COCO on request): two formats of one thing, every
  reader has to ask which one it holds, the docs describe both.
- **The COCO results format** (a bare list of `{image_id, category_id, bbox, score, segmentation}`): not a file a
  COCO viewer or a labelling tool opens, no `images`, no `categories`.
- **Category ids from 1 in the order of the model's outputs** (`plan_io.CLASSES`): a prediction and a label file
  would number the same class differently.

## Consequences

- The README example is longer, and a class is a number next to a table of names.
- Inside the tools the list `{class, score, poly}` stays as the in-memory shape between `detect()` and the writers;
  it is not written anywhere a user reads it.
