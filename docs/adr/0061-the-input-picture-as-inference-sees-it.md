# 0061. The input picture as inference sees it

- Status: decided by the author, 2026-12-23, in the code the same day; build v177 trains on it. Not closed: v177 not
  finished, the real test set not measured against v175 / v176.
- Date: 2026-12-23

## Context

The augmentation of v175 turned a 1280 x 512 sheet by 90 degrees into a strip 410 x 1024: the recipe
(`runs/augment_v101.json`) had lost its keys `orient` and `p_affine` on 2026-12-12, and the defaults (on) came back. The
square sheet of 2026-12-22 (the plan's frame in the middle of a square of paper) kept the shape under a turn, but it
fed the network only square pictures, while the real pictures are rectangles, often cut close to the drawing. A turned
drawing was also brought into 1024 by the generator itself, the drawing made smaller for it, and every picture was
shrunk to the network's side before it was augmented.

The author's sketch of the order:

![the author's sketch: the sheet with the area, the area turned, the picture in a black square](img/0061-author-sketch.webp)

## Decision

The training scene is made as the picture inference receives, then handled as inference handles it:

1. The drawing area takes its size and aspect by the sheet grid (spec_simulator_sheet, R27, R28), on a sheet big
   enough for any angle (1600 is enough: a 1024 x 1024 area at 45 degrees is 1448).
2. It is turned whole by any angle (R91) without a corner cut, at the drawing's resolution.
3. The picture is the box round the turned area, the corners the paper's colour; up to the area's diagonal, over 1024
   at most angles.
4. The augmentation works on that picture at its own size: a slight rhombus (ADR 0008 S2b) and a slight perspective
   (S2c, a phone photo), each growing the picture to the box round the warped one so that nothing is cut, then the
   badges, dust, watermark, light and noise. It turns nothing itself (`orient` false, `p_affine` 0 written out).
5. Only then the picture is shrunk to 1024 by INTER_AREA if bigger (`plan_io.prepare()`), and the model puts it in the
   top left corner of a black square of 1024 (ADR 0014).

As built:

![the order as built: the area on the sheet, turned, the box round it warped and spoiled, in the black square](img/0061-input-picture.webp)

In the code: `SQUARE_SHEET` off and the scale by the area's own long side (`_AL`) in `tools/training/generator/common/sheet.py`;
`shear_polys()`, `persp_polys()` in `tools/training/augmentation/augment.py`; the shrink after the augmentation in `tools/training/augmentation/augment_set.py`.

## Rejected

- The square sheet (2026-12-22): every picture square, never a narrow one with the black right at its edge, as the real
  ones come.
- The turned picture kept within 1024 by the generator: the turned drawing came out smaller than the same area
  unturned; now it comes out at the area's scale and is shrunk once, as a big real picture is.
- Shrunk first, augmented after: a phone's noise and a scan's dust are made at the picture's own pixels, then shrunk
  with it at inference.
- The augmentation's own turn (`orient`, `p_affine`): it turned what the generator had already turned, and with the
  white corners of the warp, not the paper's.
- A spoiled scene in which no step fired drawn again (tried the same day): the author, "if it did not fire, it is not
  needed" -- it stays as it came out.

## Consequences

- The turned scenes cost more to augment (up to about twice the pixels).
- A spoiled scene in which no step fired is byte for byte its plan's clean scene; `test_one_clean_scene_a_plan` can
  catch it when the shares of the recipe change.
