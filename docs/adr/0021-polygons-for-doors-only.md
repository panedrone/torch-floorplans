# 0021. The backend gives out a polygon for a swing or folding door, the rectangle for every other class

- Status: accepted, implemented (`tools/common/plan_io.py` `mask_poly(mask, cls)` with `POLY_CLASSES`, used by `tools/inference/predict.py` `detect()` -- so `tools/serve.py` -- and `tools/inference/predict_onnx.py`; `tests/test_mask_poly.py`).
- Date: 2026-12-08

## Context

The labels follow the drawing: a wall piece at a figured gap is the rectangle less its niche (R55,
[walls spec](../specs/simulator/spec_simulator_walls.md)), a swing door is its gap and swing sectors (R57,
[doors spec](../specs/simulator/spec_simulator_doors.md)), and the model learns those shapes. What the backend gives
out to the viewers is a separate question from what the model learns: the viewers draw a plain plan and want a
plain shape where the drawing is one.

## Decision

How a mask becomes a polygon (`mask_poly()`):

- the rotated rectangle of the mask's largest outer contour (`cv2.minAreaRect`, 4 corners) when no point of the
  contour lies deeper inside it than the tolerance -- `POLY_TOL` 0.15 of the rectangle's short side, `POLY_TOL_MIN`
  2 px at least (a tilted wall's raster edge lies up to 1.7 px inside its rectangle), `POLY_TOL_MAX` 3 px at most;
- else the contour simplified by `cv2.approxPolyDP` with the same tolerance: a straight run of the edge becomes one
  side, the step or the splay of a figured gap stays.

What the backend gives out (`mask_poly(mask, cls)`):

- for a class in `POLY_CLASSES` -- the swing door `door`, the folding door `door-f` and, since 2026-12-17, the
  fireplace `fireplace` -- the polygon above;
- for every other class (the wall, the window, the sliding door `door-s`, the double door `door2`, the opening)
  the rotated rectangle, whatever the mask.
- `predict.detect()` (the server of both viewers) and `tools/inference/predict_onnx.py` pass the class; the web viewer and the
  WinForms client get the same objects. The list of polygon classes is in the key of the server's prediction cache
  (`backend/`, `tools/serve.py` until 2026-12-26), so a prediction made under another list is not given out again.
- The labels are not touched: the generator labels as its specs say, and the model is trained on those shapes.
  `tools/inference/prelabel.py` (draft labels of real plans) and `tools/inference/eval_coco.py` (the model against the labels) call
  `mask_poly()` without a class and keep the polygon for every class.
- The COCO file of [0004](0004-predictions-are-coco.md) holds the one polygon in `segmentation`; `bbox` and `area`
  are of it.

## Alternatives rejected

- **The raw contour**: hundreds of points along a straight wall from the mask's stair-stepped edge.
- **The rectangle when the mask fills 0.97 of it**: a thin tilted wall fills less of its rectangle than that from
  its raster edge alone and comes out as 5-6 corners.
- **The polygon for every class**: ragged sectors and stepped strips where the viewer wants a window, a sliding door
  or a double door as one plain shape; a double door's two sectors weigh on the drawing.
- **A switch** (the rectangle by default, the polygon on request): two shapes of one answer, every reader has to ask
  which one it holds.
- **The rectangle drawn by the viewer** while the backend gives the polygon: every reader of the backend's answer
  should get the same objects.
- **Labels of a door as its box, a sliding door as the whole gap**: the labels follow the drawing; only what is
  given out changes.

**Amended 2026-12-17 (the author):** the fireplace is given out by its contour too. Its label has followed its
silhouette since 2026-12-16 (spec_simulator_fireplaces: the breast, or the box, and the hearth), so the model's mask
holds the shape; the rectangle threw it away. `POLY_CLASSES` = `door`, `door-f`, `fireplace`; the server's cache key
changes with the list, so the old rectangles of fireplaces are not given out again.
