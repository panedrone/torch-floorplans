# 0048. Openings and sliding doors drawn again: the model got worse

- Status: proposed by the author, 2026-12-17, on v101.23 e100. Nothing in the generator changed. Not closed: the same
  plans not yet compared side by side with v101.22 e200 (openings and sliders off); which of the two classes does the
  harm not separated; whether to switch them off again or to change how they are drawn not decided.
  2026-12-18: openings labelled across the whole wall (below); not yet trained.
- Date: 2026-12-17

## Context

v101.23 is the first build since v101.18 with the openings and the sliding doors drawn and labelled again
(`OPEN_DRAWN`, `SLIDE_DRAWN` on, spec_simulator_changelog 2026-12-17; the author: the cause of the vanishing windows
was not in them, so we risk it). It also took the joints out of the windows
([0035](0035-no-section-joints-across-a-window.md)).

v101.23 e100 on the pool plan `1ecc3b3c...` (a one-storey house with a garage, 640 x 640):

![v101.23 e100: openings on the garage's outlines, the car a fireplace, doors without swings as boxes, no sliding door found](img/0048-openings-sliders-back-v101.23-e100.webp)

- the thin outlines of the garage -- the porch's roof above it, the dashed line of the garage door below -- taken
  for two openings (thin brown frames);
- the car in the garage taken for a fireplace;
- the passages and the sliding doors of the inner walls found as boxes of `door` with no swing, none as a sliding
  door (`door-s` 0);
- the folding door of the living room taken for a double door.

The second case, v101.23 e130 on the pool plan `2_x0.5.jpg` (a photographed ground floor of a house, 968 x 968; the
agent's contacts and the address blurred here): openings everywhere -- on the thin dashed lines of the kitchen and
the breakfast room, on stretches of plain inner walls, in the doorways of the hall and the mud room; double doors
along the French doors of the breakfast and family rooms; a sliding door on the front of the three-car garage (in
the collection of anti-sliders, [0046](0046-empty-gap-with-a-letter-read-as-a-sliding-door.md)).

![v101.23 e130 on 2_x0.5.jpg: openings on dashed lines and on walls, a slider on the garage front](img/0048-openings-everywhere-2_x0.5-v101.23-e130.webp)

The author: bringing the openings and the sliding doors back led to a degradation.

## Suspects (none measured)

- **Openings teach that a thin outline is a class.** An opening is drawn as two thin lines or dashes across a gap;
  the garage's dashed door line and the porch's thin roof line are the same picture outside a wall.
- **The sliding doors' shares** ([0046](0046-empty-gap-with-a-letter-read-as-a-sliding-door.md)): 0.57 of the
  filled gaps of the outer walls, pale leaves, bare paper under the label -- a slider learnt as "a gap with little
  in it", which the doors without swings of this plan are, so they land between `door` and `door-s`.
- **Two changes in one build** (with 0035): the windows' joints gone at the same time; what moved which is not
  separable from this build alone.

## Decision (proposed)

First the comparison: the same pool plans with v101.22 e200 and v101.23 at the same epoch, windows, doors, sliders
and openings found, missed and taken for another class. Then, by the result, either the openings and the sliding
doors switched off again, or each brought back on its own (one class a build) with the fixes of 0046.

## The author's direction, 2026-12-17

What has to be forbidden is any labelled object close to a single hair line across a gap -- the garage's front, a
threshold, the thin line of a doorway: none of these is an opening or a sliding door. Most likely by many negative
examples: hair lines and the like across gaps, unlabelled.

Not settled yet, and to be settled before the code:

- **Against [0040](0040-dark-dashes-are-walls-chopped-by-empty-passages.md).** An empty gap holds nothing but text and
  watermarks since 2026-12-17; a hair line across an empty gap as a negative reverses that for this one picture.
  Where the negatives stand -- in empty gaps, in gaps of their own, or outside the walls (a garage front, a porch's
  edge) -- is the author's call.
- **What stays an opening.** An opening is drawn as dashes along the faces (spec_simulator_openings: 5 dashes at least
  a line, 3-7 px, down to 2 hair widths each on a short gap); the negative has to stay apart from it -- a solid hair
  line against dashed lines -- or the two teach the same picture under two labels again.
- **The sliding doors' leaves.** A grey outline leaf washed pale by the augmentation is close to a hair line
  ([0046](0046-empty-gap-with-a-letter-read-as-a-sliding-door.md)); the slider's leaves have to stay far from it at the
  network's input, after the augmentation, not only as drawn.

## Queued, 2026-12-18: an opening across the whole thickness, in a thick wall too

The author, on v101.26 e200 (two photographed plans of the pool, `2.jpeg` and `1.jpeg`): an opening may take the gap's
whole thickness, and that thickness may be large. The generator's opening brushes (`tools/training/generator/doors/open_brushes.py`) draw
dashed lines on the faces or on the axis, the dashes never growing with the wall; whether a wide opening through a
thick wall is drawn as the real ones are, and labelled across the whole wall, is to be checked against the real
openings. Queued by the author.

Done the same day: the generator labelled an opening by its dashed line alone, a strip 1-2 px wide (the length 16-37
times the width at p10/p50), the real labels span the wall (3.0 at p5, 6.75 at the median, 283 openings); now the
label runs from face to face whatever the brush. The dashes as they were.

![v101.26 e200 on 2.jpeg](img/0048-wide-openings-2jpeg-v101.26-e200.webp)

![v101.26 e200 on 1.jpeg](img/0048-wide-openings-1jpeg-v101.26-e200.webp)
