# Doors: swing doors and entrances

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/training/generator/doors/doors.py`,
checked by `tools/training/generator/doors/evaluate_doors.py`; labelled `door`. The double doors (with the folding ones, one class `door2`)
and the sliding doors have specs of their own: [spec_simulator_double_doors.md](spec_simulator_double_doors.md),
[spec_simulator_sliding_doors.md](spec_simulator_sliding_doors.md). The generator draws no `door-f`. Pressed into paragraphs on
2026-12-09, as the windows' spec was; the rules as they stood:
[archive/spec_simulator_doors_until_2026-12-09.md](archive/spec_simulator_doors_until_2026-12-09.md).

## The rules

**What a door is.** A door is a gap in a wall with a leaf hinged at one jamb and the arc of its swing in front of
it. The leaf may be open to any angle; the arc may be drawn whole, as a straight chord, short or not at all. ~~A sill drawn in the gap, like the plan's windows, leaves it a door.~~ (withdrawn, the author, 2026-12-22: window lines in a door gap are nonsense) Its sweep never
crosses another wall. The jambs may be outlined white blocks; sidelights may stand by an entry door.

**What is not a door.** An arc is a door only at an opening of a wall: a curved stair, a railing, the edge of a
round landing, a swing standing where no wall has a gap are no doors and are not labelled. The mark of an
entrance -- the step, the landing, an arrow pointing in -- is background; it stands at an empty outer gap or at
an outer door, so the mark tells nothing; what is in the gap does.

Two swings with no gap are drawn in the walls' own ink, exactly as the plan's doors, and never labelled (the author,
2026-12-15, on the stand of the doors): a swing grown into a blank wall -- its leaf and its sweep standing on the face
of a whole wall, no gap behind them (R51) -- and the most treacherous, a swing in a corner -- the hinge in the corner
of two blank walls, the leaf along one, the sweep towards the other (R24). The wall behind stays a wall. They are
the look-alikes' (their spec, R24 and R51).

**How it is labelled.** A door is labelled as it is drawn: the gap across the wall and, in front of it, the swing of
its leaf -- from the leaf closed along the wall, round the arc to its tip, back along the leaf to the hinge. A
partially open leaf: its sector up to the leaf; a door with a short arc or none: the sector the whole arc would
close. The leaf and the arc lie on the label's edge; a sill in the gap is inside the label (R46).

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
- **R46 as v101.35 (the author, 2026-12-24, `DOORS_V101`): a sill in a door gap is drawn as a window of type 2, the
  faces alone (`sill_window()`), under the leaf, in a third of the plans (`P_DOOR_SILL_V101`) at every swing door of
  such a plan, single and double; none where the wall cannot hold the look.** ~~R46 (the author, 2026-12-22): a sill in a door gap is a double line alone -- two hair lines across the gap at the wall's faces, under the leaf**; ~~withdrawn the same morning (no sill at all)~~. ~~A sill in a door gap is drawn as the plan's windows of lines are (lines, band, end lines, frame blocks; never a thick
  window of R75), under the leaf, only
  in swing doors; never in an empty gap or an opening, where nothing but the lines would tell it from a window; the
  single threshold line of the floor fills stays as it is (R46).~~
- An arc drawn as a straight chord back to the closed leaf bounds the label as a triangle (R57).
- Door frames (v38, in 0.3 of the plans): a white block with an outline in the wall ink at both jambs of every door,
  double door and sliding door, centred on the wall, one size a plan. ~~0.8-1.5 wall thicknesses along, 1.0-2.6 across;
  the parts past the faces not labelled~~ (the author, 2026-12-18: an ordinary door's box, never deep into the wall nor
  far past its faces) 0.3-0.8 thicknesses along (3 px at the network's input at least), past each face by 1-4 px at
  the network's input. A door's label as before; a sliding door's takes its frames whole (spec_simulator_sliding_doors,
  "How it is labelled"). ~~The wall's label runs on under the frames~~ -- the frames out of the wall's label (the
  author, 2026-12-20: a wall piece no longer than its frame was labelled wall as a white box in a dark outline, a
  hollow wall the network learned as a wall).
- The entrance mark: the step a rectangle along the gap, on the face open to the wall (no line across the empty gap) or a
  few hair widths off it closed; the arrow a line with an open head, a filled triangle, or a head alone, its tip at
  the face or inside the gap; the step alone, the arrow alone or both; on free paper only (R68).
- The mark stands at a real outer swing door in 0.4 of the cases, the door labelled as ever (R68).
- A room's whole label over the swing of its door (the author, 2026-12-11, on `v103` over a pool plan: the doors of a
  half bathroom and a laundry under "Half Bathroom / 25.00 sq ft / 5' x 5'" not found): a block of two or three
  lines -- the name in title case, the area, the dimensions -- lying in the swing from the gap's line on, the leaf
  and the arc drawn over it.
- Amended 2026-12-24, later (the author: "some doors come out very reluctantly"; `DOOR_BRUSHES`, `door_brush()`): a
  swing door by brushes, one of them at random, every one alike. A single door one of three: the sector, the leaf at
  45 degrees and its arc back to the closed place; the leaf at 90 and the whole quarter; the stick, the leaf at 45
  and a straight line from its tip to the wall (strictly 45, the author: "a leaf with no arc and no stick I have seen
  too, but for us strictly 45"). The leaf a line or hollow, one style a plan by a coin (`P_DOOR_HOLLOW` 0.5): hollow,
  an outline `DOOR_HOLLOW_W` 4 px at the network's input wide inside the swing, its hinge end left to the wall. The
  doors with no opening (R24) by the same brushes.
  ~~Amended 2026-12-24 (the author: the doors as v101.35; `DOORS_V101`, `door_v101()`): the leaf at 90 degrees on 0.65
  of the single doors and 0.5 of the double ones, the others 20-70 degrees, as v101.35 drew them (v193 e200 against
  v101.35 on the real test: the double doors 0.24 against 0.49).~~ ~~Amended 2026-12-22, later (the author: "yes, do it"): the leaf at 90 degrees on half of the swing doors, a coin a
  door (`P_DOOR_90`), the others even from 20 to 120 -- with every angle alike a door at 90 fell to one in a hundred,
  and the double doors of the real test fell from 0.39 (v172) to 0.20 (v173).
- ~~The leaf of every swing door at an angle even from 20 to 120 degrees~~ (the author, 2026-12-22, on a commercial plan of
  double doors open past the right angle; none past 90 among 744 real doors checked by eye, the most 120 by his word;
  ~~0.35 of the doors partially open at 20-70 degrees, the rest at 90~~): past 90 the leaf's tip lies past the hinge,
  the whole sweep drawn, the label out to the tip (stand: doors/past_90, double_doors/past_90). Under 90 a third of
  them with no arc; no door is drawn as a stick with no arc when fully open (R71 withdrawn 2026-12-09, see the changelog).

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
| R46 (a sill in the gap, a double line), R71 (the leaf alone), R31 (the sweep crosses no wall) | what a door is |
| R23 (arcs that are no door), R68 (the mark of an entrance), R24 (doors with no opening, in the look-alikes' spec) | what is not a door |
| R57 (labelled as drawn) | how it is labelled |
| R58, R60, R61, R64, R67 | the sliding doors' spec |
| R57 for double and folding doors | the double doors' spec |

## The stand: what is drawn

`tools/training/generator/common/stand.py doors`, approved by the author 2026-12-15 (all 23): every look of the paragraphs above drawn by the
generator's own functions in a fixed gap of a fixed wall -- the swings open and partly open, in thin and thick walls,
a sill (a double line, 2026-12-22), the jambs, a room label over the swing (one line and a block), the marks of an entrance -- and what is no door:
the arcs of stairs and railings, a swing with no gap, a swing grown into a blank wall (single and double, R51), a swing
in a corner (R24), and the two single doors at a joining wall and through a pier (the double doors' spec), labelled
as two doors. Bare on the left, the label as a pale fill on the right; `tests/test_stand_doors.py` holds them to it,
and a build does not start when one is not drawn as approved.

![the stand of the doors](images/doors/stand.png)

## The recipe

| what | share / value | from |
|---|---|---|
| the width of a single door | one a plan (the author, 2026-12-23: "the width of a single door is one a drawing"), thrown in `DOOR_LEN` 0.025-0.08 of the sheet by its own dice, whatever the walls (the author, 2026-12-24, after v195: "big doors in thin walls all over, and the other way round"; ~~`DOOR_T` 6 thicknesses of the plan's inner walls~~, v193-v195, docs/adr/0062); a gap of another length holds no door; a double door two single ones (the author: "the same rules for the double ones"); a door stands in a thick wall too, laid on its face, swinging out of the gap (`GAP_MIN` of the doors no longer in thicknesses; no sunk door, none swinging into its gap: the author's crops) | here |
| room labels over door swings | 0.5 of the doors of the plans with text over doors (was about a third; the plans: the row "text" of the text spec); a block of the name, the area and the dimensions in 0.5 of the labels, else one line | here, 2026-12-15 (from the main line's spec of 2026-12-11) |
| sills in door gaps (R46) | 0.33 of the plans, a third (`P_DOOR_SILL_V101`, the author, 2026-12-24: "for symmetry"), one coin a drawing: every swing door of the plan, single and double, a window of type 2 (the author, 2026-12-24; ~~0.5 of the plans, a double line at the faces~~, 2026-12-22; ~~0.6 of the gaps of their swing doors, drawn as the plan's windows~~) | R46 |
| door jambs as outlined white blocks | 0.3 | Plan features |
| sidelights; the whole sweep of a double door | 0.3; 0.5 | |
| the mark of an entrance (R68) | 0.5 of the plans; two marks in 0.3 of them; the step 1.0-1.6 gap lengths along, 0.3-0.8 deep; 0.4 of the marks at an outer swing door, the rest at an empty outer gap (measured: 21 marks drawn on 40 plans that all tried, the rest of the outsides taken) | here |
| swing doors as their leaf alone (R71) | none: withdrawn 2026-12-09 (three in ten of the fully open swing doors in `v87`-`v88`); its code removed 2026-12-15; the partially open ones with no arc as before | here |
| arcs that are no door (R23) | the first furnished room of every plan (R35) and 0.2 of the others try one: a curved stair, a free arc or a swing with no opening, equally | here |

## The audit

`tools/training/generator/doors/evaluate_doors.py`, run by `tools/training/generator/common/audit_synth.py` on every set (2026-12-15). The doors with no gap are read from
the image entry, where the generator writes them (`"glued"`, R51; `"nogap"`, R24). Measured on seeds 3, 4, 5, 11-13,
300 plans each: none through a wall, none over a gap, a door grown into a wall in 91-95% of the plans, a door in a
corner in 53-61%.

| check | rule | limit |
|---|---|---|
| a labelled wall that spans a labelled door box from side to side | a door is a gap (R24) | 0.5% of the doors |
| a door with no gap (grown into a wall, in a corner) whose outline meets the label of a gap | what is not a door: never over a real one | none |
| the plans with a door grown into a blank wall | the look-alikes' recipe, R51: 1-2 tried in every plan | at least 80% |
| the plans with a door in a corner | the look-alikes' recipe, R24: 1-2 tried in every plan | at least 45% |

## The ADRs

The forks decided on these doors, each a record of its own (what was chosen, what was rejected); how the doors are
drawn now is this spec.

- [ADR 0001](../../adr/0001-classes.md) -- the classes: one drawing one class; the folding door a double door (`door2`), no `door-f`. Accepted, in the code.
- [ADR 0021](../../adr/0021-polygons-for-doors-only.md) -- the backend gives a swing or a folding door its polygon (the gap and the swing), every other class its rectangle. Accepted, in the code.
- [ADR 0029](../../adr/0029-gap-labels-take-the-wall-ends.md) -- the labels of a gap took a piece of the wall at each end. Struck 2026-12-21: a gap's label is the gap alone.
- [ADR 0062](../../adr/0062-gap-widths-of-the-instances.md) -- the widths of the doors' gaps measured on the real drawings; one single door's width a plan, a double door's two. Proposed; not closed: the grid of the gaps in door widths not in the code.
- [ADR 0072](../../adr/0072-a-double-door-apart-is-two-single-doors.md) -- a swing double door whose leaves stand apart is labelled two single doors; one whose leaves meet stays one double door; the folding door's leaves always meet. Decided 2026-12-25, in the code; trained in v202 and v204.
