# 0065. The network sees the negative

- Status: withdrawn by the author, 2026-12-24, after v194: "it does not work better -- the negatives are cancelled".
  `NEG = False` in `tools/training/build_run.py`; the code stays, so that a checkpoint with the key "neg" (v194) is still fed
  the negative. ~~Decided by the author, 2026-12-24, for the build after v193; v194 trained on it.~~
- Date: 2026-12-24

## Context

Every plan is drawn dark lines on light paper, and the network gets it so, in the training and in the inference
alike; nothing turns a picture's brightness over (the augmentation has no inversion, the inference feeds the picture
as it is). A real drawing white on black (one in the internal real set, `KurveFloorPlan_26`) is seen as nothing the
network was taught.

The author, 2026-12-24: in the 2024 project the network was given the negative, and it did better; he does not
remember why. His guess: Mask R-CNN takes a signal that appears (a bright line on a dark field) better than one that
goes away (a dark line on paper).

## Decision

The network sees the negative of every picture, in the training and in the inference: one place where a picture
becomes the network's input turns it over (255 less every level), on both paths alike. The generator, the labels, the
augmentation and what the viewer shows stay on the positive.

## In the code (2026-12-24)

The picture itself is turned over, 255 less every level, before it becomes a tensor, as the author did it in 2024
(the author, 2026-12-24: "in 2024 I turned it over myself, when passing it to the inference and to the training"):
the training's scenes in `tools/training/generator/common/plan_scene.py` (`Plans(neg=True)`, the scene workers too), the validation in
`data.PlanDataset(neg=True)`, the inference in `plan_io.prepare(neg=net.neg)` -- `eval_coco.py`, `predict.py`, the
server, `prelabel.py`, the probes; `predict_onnx.py --neg` (the ONNX graph takes the picture as it comes). The model
does not turn anything over; `train.py --neg` (with `--draw` only) writes `"neg": true` into every checkpoint
(`slim_ckpt.py` keeps it), `model.load()` reads it into `net.neg`, the weights before it run as they did. The black
square of 0014 is filled with 0 after the turn, so it is the paper's colour of the negative.
~~First (the same day) the turn sat in the model's own transform, before the normalisation; v194 was trained so. The
same numbers (1 - x/255 is (255 - x)/255, the square 0 in both): v194 e200 on the coloured plan below gives the same 83
walls on either.~~ `tests/test_negative_input.py`.

## To measure

- The build on the negative against the same build on the positive (v193) on the real test set (`tools/inference/eval_coco.py`),
  every class and the long walls' ends.
- The white-on-black real drawings: whether to turn them back to the positive first (a picture darker than its
  paper), or leave them, once the network sees negatives.

## Result (v194, 2026-12-24)

The same generator as v193, on the real test set (`eval_coco.py`), poly AP50: v194 e200 0.537 against v193 e200 0.489
(e110 0.497 against 0.512); window 0.65 against 0.61, door 0.81 against 0.78, door2 0.32 against 0.24, opening 0.50
against 0.42, wall 0.68 against 0.67; the long walls' ends under 7.4% against 6.0%. v178 e110, shipped on GitHub: 0.544.
A server started before the change does not read the key and feeds v194 the positive: on a coloured plan of the
viewer v194 e200 so gave 13 walls, on the negative 83; the server is to be restarted.

## Alternatives

- Keep the positive: no reason measured against the author's experience of 2024.
- Both, at random in the augmentation: not the author's word; a network then learns two looks of every line.

## Withdrawn (2026-12-24)

The author looked at v194 in the viewer and withdrew it: "it does not work better -- the negatives are cancelled". The
test set's 0.537 against 0.489 of v193 did not decide it; v194 is one build, the spread of a build by its seed was not
measured (v190-v193 went 0.489-0.516 on the same test set).

