# 0021. The backend gives out a polygon for a door only, the rectangle for every other class

- Status: accepted by the author (2026-12-08), implemented (`tools/plan_io.py` `mask_poly(mask, cls)` with
  `POLY_CLASSES`, used by `tools/predict.py` `detect()` -- so `tools/serve.py` -- and `tools/predict_onnx.py`;
  `tests/test_mask_poly.py`); amended the same day: the doors, not the windows; then the sliding door its rectangle too (below). Since 2026-12-10 the double door (door2) its rectangle too (Amendments). Replaces the part of [0020](0020-predictions-are-polygons.md) that gave every class
  the polygon of its mask; the rest of 0020 (how the polygon is made) stands. Not closed: a wall at a figured gap
  (R55 of [0006](0006-synthetic-set.md)) is given out as its rectangle again, the niche covered -- the very reason
  0020 was taken; not looked at on the pool.
- Date: 2026-12-08

## Context

Since 0020 every predicted object left the backend as the outline of its mask (four corners where the mask is a
rectangle, else the simplified contour). Since R57 and R58 of 0006 the labels follow the drawing: a door is its
swing sectors, a sliding door the stepped strip of its leaves (R61: the snake), and the model learns those shapes.
The backend gave them out as they came from the masks: ragged sectors, stepped strips.

## Decision

The author, 2026-12-08: "a new policy of the recognizer and the drawer, without touching the principle of the
labelling itself: the windows are drawn as now, everything else as before"; then: "not even the drawing, but how the
backend gives it out ready".

- `mask_poly(mask, cls)`: for a class in `POLY_CLASSES` -- the doors that swing or fold: `door`, `door2`, `door-f` --
  the polygon of 0020 (a swing door its sectors, R57); for every other class (the wall, the window, the opening, the
  sliding door `door-s`) the rotated rectangle of the mask's largest outer contour (`cv2.minAreaRect`), as
  before 0020.
- ~~The first version, the same day: the window alone in `POLY_CLASSES`~~ -- the author, on the WinForms client
  showing the doors as squares: "the windows not as any polygon. Only the doors as a polygon".
- ~~The second version, the same day: `door-s` among the doors, its snake (R58 / R61) given out as the polygon~~ --
  the author, on the WinForms client showing the sliding doors as thin crooked strips: "why do I see polygons for the
  sliding doors? ... the rest as it was before".
- Only what the backend gives out: `predict.detect()` (the server of both viewers, `tools/predict.py`) and
  `tools/predict_onnx.py` pass the class.
- The labels are not touched: the generator labels as 0006 says (R45 bands, R57 swings, R58 / R61 leaves), and the
  model is trained on those shapes. `tools/prelabel.py` (draft labels of real plans) and `tools/eval_coco.py` (the
  model against the labels) call `mask_poly()` without a class and keep the polygon of 0020.
- The COCO file of 0004 / 0020 is unchanged: one polygon in `segmentation`, now four corners for every class but the
  swing and folding doors. The web viewer and the WinForms client get the same objects (the author: "React and the WinForms client
  must get identical labels"); only the client's pixels differ (the model input's size, 0004).

## Rejected

- **The rectangle drawn by the viewer** while the backend gives the polygon (the first reading of the author's
  words): the author -- it is the backend's answer that changes, every reader gets the same.
- **Going back to the labels of before** (a door as its box, a sliding door as the whole gap): the author -- the
  principle of the labelling stays.

## Consequences

- 0020 rejected "the polygon for walls only" because a class list is a second place to keep in step; this ADR takes
  that cost: `POLY_CLASSES` is that list.
- The band the model learned for a window (R45) stays inside the network and inside `eval_coco.py`; the viewers see
  its rectangle.

## Amendments

- 2026-12-10. The double door (`door2`) is given out as its rectangle, as before 0020: the author -- its two swing
  sectors, horns on the eye, weigh on the drawing. The swing door and the folding door keep their polygons. The
  list of polygon classes is in the key of the server's prediction cache (`tools/serve.py`), so a prediction made
  under another list is not given out again.
