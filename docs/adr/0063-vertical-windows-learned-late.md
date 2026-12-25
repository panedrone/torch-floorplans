# 0063. Vertical windows learned late

- Status: raised by the author, 2026-12-24; measured the same day (below): no lean to the horizontal; the missed
  windows are those with something pressed to their side. Decided by the author the same day: tiles run up to the
  windows and built-in cabinets along them, in the generator (spec of the floors and of the furniture). Trained in
  v191 (below, "Result"): the author's check on a drawing of type 3's step windows passed. Not closed: the real test
  set's windows by direction not counted. The tiles withdrawn by the author, 2026-12-24, after v197: "we brought it
  in too harshly" (`P_TILES` 0); the cabinets along the windows stay.
- Date: 2026-12-24

## Context

One real drawing (`2_png_jpg.rf.a8e43ce407f25bfd5f336ba2346ab603`, 640 x 640, 15 windows labelled: 9 along the
horizontal walls, 6 along the vertical ones) has shown many of the generator's early faults. Its vertical windows
come only after many epochs, and not all of them in every run (v190 e050: several missing). The author suspects a
lean of the dice to the horizontal: in the augmentation (the turns by multiples of 90 degrees) or in the generator.

## Measured (2026-12-24)

- The augmentation turns nothing: `runs/augment_v101.json` has `orient` false and `p_affine` 0 (ADR 0061); only a
  slight rhombus and perspective. The turn is the generator's own (R91): half of the plans turned whole by an angle
  uniform in 0-360, the other half as laid out.
- The generator lays out as many vertical windows as horizontal ones: 150 plans, 503 windows along the horizontal,
  491 along the vertical, 354 at other angles (the turned plans); walls 2101 against 1996, sliding doors 114 against
  109. The real labels lean the other way a little: windows 1653 against 1315, walls 7124 against 6665.
- The drawing turned by 0, 90, 180 and 270 degrees through v190 e070 (CPU, score 0.7), the windows found counted in
  the drawing's own axes: as drawn 9 and 6 of 9 and 6; turned by 180, 8 and 6; turned by 90, 9 and 3; turned by
  270, 9 and 2. Its horizontal windows, standing vertical after a quarter turn, are all found; its vertical windows,
  standing horizontal, are missed. Through v189 e200 every turn finds 9-10 and 6-7.

Window by window (the label's box overlapped by a found window over half its length), the six vertical ones through
e070: as drawn five found, V4 (by the desk of Bedroom 1) missed; turned by 90 degrees three found, V3 (a wardrobe's
parallel lines beside it), V5 and V6 (the tiles of two toilets running up to it) missed. All six are drawn alike: a
light grey band between two hair lines, small dots along it, lighter than the grey wall.

So the direction of a window is not what the network misses: the windows of this drawing that stand along its
vertical walls are hard by their own look, and they stay hard when turned horizontal.

## Next

- Look at these windows, crop by crop, against the brushes of the generator (their walls, their lines, what stands
  beside them), the author's eye first.
- Count the real test set's windows found by direction (along the horizontal walls, along the vertical ones) for a
  checkpoint, to see whether this drawing is a case or a rule -- after the training, not beside it.

## Decision (the author, 2026-12-24)

Furniture right against the windows is already drawn (R53), and as often as on the real drawings: of the axis-aligned
windows, one side covered by lines 2-4 px off the window over half its length in 15.8% of 833 real windows (val and
test) and 17.5% of 257 drawn (80 plans). What the generator lacked is what stands by V3, V5 and V6:

- tiles: the small rooms' floors a grid of thin lines run up to the faces and to the windows' inner lines
  (`P_TILES`, spec_simulator_floors);
- built-in cabinets: a row of boxes inside along a window, a few px off it (`AT_WIN_CLOSET`, spec_simulator_furniture).

Both unlabelled; the shares not the author's.

## Result (v191 e200, 2026-12-24)

The author's check in the viewer (CPU, score 0.7): `looking-for-feedback-on-this-floor-plan-v0-x58vmixxeneh1`
(1080 x 1214), its windows drawn as type 3's step (the brush `t3_step` of v190, crops A26 and A27), 15 windows found,
the vertical ones along the deck, the balcony, the master suite and the guest bedroom among them; by the author's eye
every window of the drawing found, none missed (2026-12-24). On the 41 real test drawings v191 gives windows poly
AP50 0.71 at e110 and 0.69 at e200 against v178 e110's 0.70: the gain is this drawing's, not yet the test set's.

## Alternatives

- Turning the scenes by multiples of 90 degrees in the augmentation (`orient`): not taken -- the measures show no
  lean to the horizontal for it to correct.
