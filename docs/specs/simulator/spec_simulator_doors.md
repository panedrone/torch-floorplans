# Doors: swing doors and entrances

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/synth/doors.py`,
checked by `tools/evaluate_doors.py`; labelled `door`. The double doors (with the folding ones, one class `door2`)
and the sliding doors have specs of their own: [spec_simulator_double_doors.md](spec_simulator_double_doors.md),
[spec_simulator_sliding_doors.md](spec_simulator_sliding_doors.md). The generator draws no `door-f`. Pressed into paragraphs on
2026-12-09, as the windows' spec was; the rules as they stood:
[archive/spec_simulator_doors_until_2026-12-09.md](archive/spec_simulator_doors_until_2026-12-09.md).

## The rules

**What a door is.** A door is a gap in a wall with a leaf hinged at one jamb and the arc of its swing in front of
it. The leaf may be open to any angle; the arc may be drawn whole, as a straight chord, short or not at all. A sill drawn in the gap, like the plan's windows, leaves it a door. Its sweep never
crosses another wall. The jambs may be outlined white blocks; sidelights may stand by an entry door.

![doors labelled as drawn](images/rule_57.png)

![doors with a sill in the gap](images/rule_46.png) ![doors as a leaf alone](images/rule_71.png)

![the sweep crosses no wall](images/rule_31.png)

**What is not a door.** An arc is a door only at an opening of a wall: a curved stair, a railing, the edge of a
round landing, a swing standing where no wall has a gap are no doors and are not labelled. The mark of an
entrance -- the step, the landing, an arrow pointing in -- is background; it stands at an outer door (since
2026-12-12 at doors only: an outer wall has no empty gap, the plan's spec, no hole to the street), so the mark tells
nothing; what is in the gap does.

![arcs that are no door](images/rule_23.png)

![the marks of an entrance at empty gaps, not labelled](images/rule_68.png)

**How it is labelled.** A door is labelled as it is drawn: the gap across the wall and, in front of it, the swing of
its leaf -- from the leaf closed along the wall, round the arc to its tip, back along the leaf to the hinge. A
partially open leaf: its sector up to the leaf; a door with a short arc or none: the sector the whole arc would
close. The leaf and the arc lie on the label's edge; a sill in the gap is inside the label.

**What may cover it.** Nothing stands in a door's swing or right at its frame: furniture, walls, look-alikes and
pieces keep out of the swing and of 1.6 thicknesses of the wall round the gap, and a door whose sweep would cross
another wall is not drawn. Only text may lie over a door: room names and dimensions over the swing (`P_DOOR_TEXT`
0.6 of the plans, 0.5 of their doors), never in the gap; the leaf and the arc are drawn over the text.

**The details.** Small things the paragraphs above do not name, each a case the model once got wrong:

- The arcs that are no door, in furniture ink, one pixel, never in the zone of a door or a window: a curved stair (treads
  on radii between two arcs, or a straight flight ending in a half-round landing) at a wall or in a corner; a free
  arc of 90-200 degrees, one line or two close ones, sometimes running on straight, off the walls; a quarter arc
  with a leaf from its centre where no wall has a gap (R23).
- A door whose box would cover another wall beyond its jambs (more than 4 px and a twentieth of the box) is not drawn,
  the wall stays whole (R31).
- A sill in a door gap is drawn as the plan's windows of lines are (lines, band, end lines, frame blocks; never a thick
  window of R75), under the leaf, only
  in swing doors; never in an empty gap or an opening, where nothing but the lines would tell it from a window; the
  single threshold line of the floor fills stays as it is (R46).
- An arc drawn as a straight chord back to the closed leaf bounds the label as a triangle (R57).
- The entrance mark: the step a rectangle along the gap, on the face open to the wall (no line across the empty gap) or a
  few hair widths off it closed; the arrow a line with an open head, a filled triangle, or a head alone, its tip at
  the face or inside the gap; the step alone, the arrow alone or both; on free paper only (R68).
- The mark stands at a real outer swing door in 0.4 of the cases, the door labelled as ever (R68).
- A room's whole label over the swing of its door (the author, 2026-12-11, on `v103` over a pool plan: the doors of a
  half bathroom and a laundry under "Half Bathroom / 25.00 sq ft / 5' x 5'" not found): a block of two or three
  lines -- the name in title case, the area, the dimensions -- lying in the swing from the gap's line on, the leaf
  and the arc drawn over it.
- Doors partially open at 20-70 degrees, a third of them with no arc; no door is drawn as a stick with no arc when fully open (R71 withdrawn 2026-12-09, see the changelog).

## The subtypes and the originals (2026-12-10)

Read from 96 swing doors of the labelled real plans, one a drawing at random (2179 doors on 359 drawings). Four
subtypes, told by the leaf and the arc:

1. **A quarter swing.** The leaf open square to the wall, the whole quarter arc to its tip. Most doors (about six in
   ten of the 96).
2. **Partly open.** The leaf at 20-70 degrees, the arc whole up to it, short at its tip, or a chord back to the
   closed leaf (R57). About one in ten.
3. **The leaf alone.** A partly open leaf, no arc. About one in fifteen.
4. **The arc alone.** The whole quarter arc, no leaf apart from the wall's face. About one in twelve. Not drawn by
   the generator yet.

In every subtype the leaf is a line or an outline of two lines (a thin box), about one door in ten; the generator
draws the line alone. Two of the 96 show no door in the labelled gap and are left out.

Fields: **wall** -- fill, thickness; **leaf** -- how drawn, its angle; **arc** -- whole, short, a chord, none;
**details** -- what stands at it; **label** -- the hand label's box (blue), across x along, a polygon where the source
set has one. The rows say what exists; the shares above are counted over the 96.

### Subtype 1: a quarter swing

| crop | wall | leaf | arc | details | label | why |
|---|---|---|---|---|---|---|
| ![D02](images/doors/D02.png) | grey outline, thin | a hair line, at 90 degrees | whole, hair | -- | 43 x 64 px, the gap and the quarter | the leaf open square, the whole quarter |
| ![D10](images/doors/D10.png) | solid grey | a hair line, at 90 | whole, pale | -- | 33 x 41 px | as D02 |
| ![D33](images/doors/D33.png) | solid black, thin | a hair line, at 90 | whole | a narrow door | 17 x 29 px | as D02 |
| ![D61](images/doors/D61.png) | solid black, a wooden floor | a hair line, at 90 | whole | -- | 37 x 47 px | as D02 |
| ![D66](images/doors/D66.png) | solid black, thick | a hair line, at 90 | whole, thin | -- | 77 x 96 px | as D02 |
| ![D79](images/doors/D79.png) | solid black, thin | a hair line, at 90 | whole, dark | -- | 42 x 49 px | as D02 |
| ![D85](images/doors/D85.png) | solid black | a hair line, at 90 | whole | the jamb stepped | 62 x 42 px | as D02 |
| ![D07](images/doors/D07.png) | a hair outline, posts at the jambs | an outline of two lines, at 90 | whole, hair | -- | 48 x 62 px | as D02; the leaf outlined |
| ![D28](images/doors/D28.png) | grey outline | an outline, pale, at 90 | whole, pale | -- | 33 x 25 px | as D02; the leaf outlined |
| ![D34](images/doors/D34.png) | solid black | an outline, at 90 | whole | -- | 70 x 63 px | as D02; the leaf outlined |
| ![D90](images/doors/D90.png) | solid black | an outline, at 90 | whole | -- | 68 x 48 px | as D02; the leaf outlined |

### Subtype 2: partly open

| crop | wall | leaf | arc | details | label | why |
|---|---|---|---|---|---|---|
| ![D05](images/doors/D05.png) | grey, dark outline | a dark bar, open about 60 | short, apart from the leaf | -- | 26 x 37 px | the leaf stops short of square |
| ![D15](images/doors/D15.png) | solid grey | a hair line, about 50 | whole up to the leaf | -- | 35 x 47 px | as D05 |
| ![D42](images/doors/D42.png) | outlined, pale | a line, about 30 | a chord back to the wall (a zigzag) | -- | 12 x 7 px, over a part of it | the chord of R57; the hand label misses most of it |
| ![D78](images/doors/D78.png) | solid black | a hair line, about 40 | a chord back to the far jamb | -- | 52 x 36 px | as D42 |
| ![D22](images/doors/D22.png) | solid black | an outline, about 45 | whole up to the leaf | -- | 39 x 56 px, a polygon | as D05; the leaf outlined |
| ![D57](images/doors/D57.png) | solid black, on a grey floor | an outline, about 30 | short | dark knobs at the jambs | 40 x 18 px | as D05; the leaf outlined |
| ![D82](images/doors/D82.png) | solid black | an outline, about 45 | a chord back to the jamb | -- | 34 x 35 px | as D42; the leaf outlined |
| ![D87](images/doors/D87.png) | solid black | an outline, about 70 | short at the tip | a yellow floor | 40 x 68 px | as D05; the leaf outlined |

### Subtype 3: the leaf alone

| crop | wall | leaf | arc | details | label | why |
|---|---|---|---|---|---|---|
| ![D18](images/doors/D18.png) | solid black, a pink floor | a hair line, about 20 off the wall | none | -- | 17 x 34 px | the leaf alone, partly open |
| ![D19](images/doors/D19.png) | solid black | a hair line, about 20 | none | -- | 24 x 18 px | as D18 |
| ![D68](images/doors/D68.png) | solid black | a line, about 20 | none | -- | 15 x 26 px | as D18 |
| ![D73](images/doors/D73.png) | solid black | a line, about 30 | none | -- | 24 x 36 px | as D18 |
| ![D92](images/doors/D92.png) | solid black | a pale line, about 45 | none | -- | 29 x 20 px | as D18 |
| ![D95](images/doors/D95.png) | solid black | a line, about 20 | none | a room name beside | 17 x 33 px | as D18 |

### Subtype 4: the arc alone

| crop | wall | leaf | arc | details | label | why |
|---|---|---|---|---|---|---|
| ![D01](images/doors/D01.png) | solid black | not seen apart from the wall | whole, hair | furniture under it | 55 x 30 px | the arc alone |
| ![D03](images/doors/D03.png) | solid black | not seen | whole, pale | text over the swing | 43 x 43 px | as D01 |
| ![D11](images/doors/D11.png) | solid black, a scan | not seen | whole, pale | -- | 19 x 30 px | as D01 |
| ![D14](images/doors/D14.png) | solid black | not seen | whole | a tiled floor, text over the swing | 39 x 28 px | as D01 |
| ![D39](images/doors/D39.png) | solid black | not seen | whole, pale | text over the swing | 50 x 35 px | as D01 |
| ![D41](images/doors/D41.png) | grey outline | not seen | whole, pale | -- | 29 x 33 px | as D01 |
| ![D89](images/doors/D89.png) | grey outline, a pink floor | not seen | whole | -- | 39 x 25 px | as D01 |

## Where the old rules went

| rules | paragraph |
|---|---|
| R46 (a sill in the gap), R71 (the leaf alone), R31 (the sweep crosses no wall) | what a door is |
| R23 (arcs that are no door), R68 (the mark of an entrance), R24 (doors with no opening, in the look-alikes' spec) | what is not a door |
| R57 (labelled as drawn) | how it is labelled |
| R58, R60, R61, R64, R67 | the sliding doors' spec |
| R57 for double and folding doors | the double doors' spec |

## The recipe

| what | share / value | from |
|---|---|---|
| room labels over door swings | 0.5 of the doors of the plans with text over doors (was about a third; the plans: the row "text" of the text spec); a block of the name, the area and the dimensions in 0.5 of the labels, else one line | here, 2026-12-11 |
| sills in door gaps (R46) | 0.5 of the plans, 0.6 of the gaps of their swing doors, drawn as the plan's windows | R46 |
| door jambs as outlined white blocks | 0.3 | Plan features |
| sidelights; the whole sweep of a double door | 0.3; 0.5 | |
| the mark of an entrance (R68) | 0.5 of the plans; two marks in 0.3 of them; the step 1.0-1.6 gap lengths along, 0.3-0.8 deep; every mark at an outer swing door (since 2026-12-12: the empty outer gaps withdrawn) | here |
| swing doors as their leaf alone (R71) | none: withdrawn 2026-12-09 (three in ten of the fully open swing doors in `v87`-`v88`), its code removed 2026-12-12; the partially open ones as before | here |
| arcs that are no door (R23) | the first furnished room of every plan (R35) and 0.2 of the others try one: a curved stair, a free arc or a swing with no opening, equally | here |

## The audit

(none)
