# 0050. Phantom walls: single thin lines found as walls

- Status: proposed by the author, 2026-12-17, on v101.23 e150. Nothing in the generator changed. Not closed: the
  suspects below not measured; whether v101.22 did the same on the same plan not checked; the rule not written; on
  v101.26 e200 the phantoms stay (cases 3-5). Every wall found where the drawing has none goes into this collection.
- Date: 2026-12-17

## The collection

**1. Grundriss Kleinsiedlung 1951.** v101.23 e150 on the pool plan `Grundriss Kleinsiedlung 1951.png` (a scanned
plan of a small settlement house, 1920 x 1329; thick black walls below, thin lines of the attic and the furniture
above them): besides the real walls, walls found on single thin lines --

- the thin line of the overhang above the loft (`BODEN`), run on to the right edge of the plan;
- the side line of the stair between `FLUR` and `BODEN`, standing free in the middle of the plan;
- the thin lines inside the bedroom and the chamber (`SCHLAFZIMMER`, `KAMMER`): the edge of the bed alcove, the
  line of the furniture along the bottom.

![v101.23 e150 on Grundriss Kleinsiedlung 1951: walls on the overhang's line, the stair's side and the furniture's lines](img/0050-phantom-walls-kleinsiedlung-v101.23-e150.webp)

**2. vpo-2.0-foto-10.** v101.23 e150 on the pool plan `vpo-2.0-foto-10-512x414.jpg` (a coloured plan of a floor of
flats, 1024 x 828): pieces of wall found standing free -- a short wall alone in the upper flat, the lines of the
stair in the hall as two loose walls, a short wall across the middle flat -- none of them joined to the plan's walls.

![v101.23 e150 on vpo-2.0-foto-10: loose pieces of wall in the flats and on the stair](img/0050-free-walls-vpo-v101.23-e150.webp)

The author: it has taken to finding phantom walls.

What the cases have in common: a single thin line, a hair or two, with nothing beside it, found as a wall.

**3. Grundriss Kleinsiedlung 1951 again, v101.26 e200** (2026-12-18): the overhang's line, the stair's side and the
lines along the bottom of the bedroom and the chamber still found as walls -- each of them two thin parallel lines
with paper between, a hollow wall to the eye.

**4. The edge of the sheet** (v101.26 e200, the three-bedroom plan of [0046](0046-empty-gap-with-a-letter-read-as-a-sliding-door.md),
1200 x 1091 brought to 1024 x 931): a wall found along the whole bottom edge of the picture, where the sheet ends and
the black of the network's square input begins.

![v101.26 e200: a wall along the bottom edge of the picture (right panel, bottom)](img/0046-d1-gaps-v101.26-e200.webp)

**5. A hollow strip in a bedroom** (v101.26 e200, the pool plan `d0a981a354a439d257e8f2c48fbb611d.jpg`, 425 x 284, a
coloured bedroom plan going in at its own pixels): two thin vertical lines about 8 px apart, white between, by the
ladder at the right -- found as a thick wall from the floor's line up to the closet.

![v101.26 e200: a hollow strip of two thin lines found as a thick wall](img/0050-hollow-strip-d0a981-v101.26-e200.webp)

What 3 and 5 have in common: two thin parallel lines with paper between them -- a hollow wall.

## Suspects (none measured)

1. **Thin walls drawn as a line or two hair lines.** If the generator labels as a wall a line about as thin as a
   furniture's edge or a stair's side -- the thin walls, the hollow walls of two hair lines, the outer walls brought
   up to `WIN_EDGES_T` -- a lone thin line is a wall to the network.
   2026-12-18: the generator's grey-framed walls take a fill up to 210 (`GREY_FRAMED_MAX`): a black frame of two hairs
   with a fill near the paper, which the augmentation can lighten further -- the hollow strip of cases 3 and 5 under a
   wall's label. Not measured; the outer walls drawn up to `WIN_EDGES_T` are gone (the walls' dictionary, ADR 0043).
2. **Too few unlabelled thin lines.** The furniture lined against the walls and the terraces' lines are not drawn
   here ([0044](0044-walls-and-windows-crowded-with-furniture.md), [0047](0047-tiles-and-parquet-square-and-turned.md));
   stairs come seldom; so most long thin lines the network has seen are walls.
3. **The dummies left in the gaps.** A gap left empty holds nothing since
   [0040](0040-dark-dashes-are-walls-chopped-by-empty-passages.md); the lines that used to stand across gaps no longer
   teach that a thin line is not a wall.

## Decision (proposed)

First the measure: on a built set, the thinnest walls labelled (at the network's input) against the lines of the
furniture, the stairs and the dimensions; how many long single lines a plan holds unlabelled. Then a rule: a least
wall thickness that no unlabelled line comes near, and unlabelled long thin lines -- stairs, overhangs, furniture's
edges, terrace lines -- drawn often enough to teach the difference.

## ~~The author's rule, 2026-12-17: no wall and no pillar stands free~~ -- withdrawn the same day

~~The generator never draws a wall or a pillar that stands on its own: every wall and every pillar is joined to the~~
~~other walls, butted right against them, one whole construction with them.~~

~~What in the generator breaks it today (tools/training/generator/common/plan.py, `add_small_walls()`):~~

- ~~single pillars, 1-5 in 0.45 of the plans, inside rooms and away from the walls (squares, some turned);~~
- ~~rows of 2-5 equal pillars (R16, `P_PILLAR_ROW` 0.35), inside the outline or outside it (a porch, a carport);~~
- ~~the rules that serve them: R16, R38, R41-R43 of spec_simulator_walls (the pillars' tones and styles), R34 (a small~~
~~  mark is no pillar).~~

~~The stubs sticking out of a wall grow from it and keep the rule.~~

~~The cost, to be known: a real free-standing column (a carport, an open hall) will not be found as a wall.~~

Withdrawn by the author the same day: walls and pillars may really stand free -- a Roman colonnade, a gallery. The
free-standing pillars and their rows (R16) stay in the generator; the phantom walls of this collection are to be
fought by the suspects above, not by taking the pillars away.
