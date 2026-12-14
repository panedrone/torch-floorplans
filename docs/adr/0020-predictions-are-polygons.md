# 0020. A predicted object is the polygon of its mask, not its rectangle

- Status: accepted by the author (2026-12-07); since 2026-12-08 the backend gives the polygon to the swing and folding doors only,
  the rectangle to every other class ([0021](0021-polygons-for-doors-only.md)); implemented (`tools/plan_io.py` `mask_poly()`, used by
  `tools/predict.py`, `tools/predict_onnx.py`, `tools/serve.py`, `tools/eval_coco.py`, `tools/prelabel.py`;
  `tests/test_mask_poly.py`). Replaces the "one 4-corner polygon" of [0004](0004-predictions-are-coco.md); the rest
  of 0004 stands. Not closed: the WinForms client (outside this repository) has not been seen drawing a polygon of
  more than four corners; the poly AP of `eval_coco.py` before and after is not measured; the polygon of a real plan
  with figured gaps is to be looked at with `v72`, the first run trained on them.
- Date: 2026-12-07

## Context

Every predicted object left the project as the rotated rectangle around the largest contour of its mask
(`cv2.minAreaRect`): a wall, a window, a door were each four corners, whatever the mask was. That held while every
label was a rectangle too. Since R55 of [0006](0006-synthetic-set.md) (figured gaps, the same day) a wall piece at a
figured gap is labelled as a polygon of 5 to 8 corners -- the rectangle less the niche -- and the model learns that
shape, but the rectangle around it covers the niche again. The author: "and it is probably time for us to move away
from the delusion that a wall is a region of four points".

## Decision

`mask_poly()` returns the outline of the mask:

- the rotated rectangle (4 corners) as before when no point of the largest outer contour lies deeper inside it than
  the tolerance -- `POLY_TOL` of the rectangle's short side, `POLY_TOL_MIN` 2 px at least (a tilted wall's raster
  edge lies up to 1.7 px inside its rectangle), `POLY_TOL_MAX` 3 px at most: a plain wall, a window, a door stay
  the very four corners of before;
- else the contour simplified by `cv2.approxPolyDP` with the same tolerance: a straight run of the edge becomes one
  side, the step or the splay of a figured gap (R55: 0.4 of a thickness of 8 px or more deep, over 3 px) stays.

The COCO file of 0004 is unchanged otherwise: `segmentation` holds the one polygon, `bbox` and `area` are of it.
Every class gets the same treatment; the server's schema says "one polygon" instead of "one 4-corner polygon".

## Rejected

- **A switch** (four corners by default, the polygon on request, the viewer asking for it): the author, the same
  day: "we switch at once". Two shapes of one answer, every reader has to ask which one it holds (as 0004 rejected
  two formats).
- **The raw contour**: hundreds of points along a straight wall from the mask's stair-stepped edge.
- **The rectangle when the mask fills 0.97 of it** (the first try, the same day): a thin tilted wall fills less of
  its rectangle than that from its raster edge alone and came out as 5-6 corners.
- **The polygon for walls only**: the masks of the other classes become polygons only where they are not
  rectangles; a class list in the output would be a second place to keep in step with the labels.
