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
entrance -- the step, the landing, an arrow pointing in -- is background; it stands at an empty outer gap or at
an outer door, so the mark tells nothing; what is in the gap does.

![arcs that are no door](images/rule_23.png)

![the marks of an entrance at empty gaps, not labelled](images/rule_68.png)

**How it is labelled.** A door is labelled as it is drawn: the gap across the wall and, in front of it, the swing of
its leaf -- from the leaf closed along the wall, round the arc to its tip, back along the leaf to the hinge. A
partially open leaf: its sector up to the leaf; a door with a short arc or none: the sector the whole arc would
close. The leaf and the arc lie on the label's edge; a sill in the gap is inside the label.

**What may cover it.** Nothing stands in a door's swing or right at its frame: furniture, walls, look-alikes and
pieces keep out of the swing and of 1.6 thicknesses of the wall round the gap, and a door whose sweep would cross
another wall is not drawn. Only text may lie over a door: room names and dimensions over the swing (`P_DOOR_TEXT`
0.6 of the plans, 0.35 of their doors), never in the gap; the leaf and the arc are drawn over the text.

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
- Doors partially open at 20-70 degrees, a third of them with no arc; no door is drawn as a stick with no arc when fully open (R71 withdrawn 2026-12-09, see the changelog).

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
| sills in door gaps (R46) | 0.5 of the plans, 0.6 of the gaps of their swing doors, drawn as the plan's windows | R46 |
| door jambs as outlined white blocks | 0.3 | Plan features |
| sidelights; the whole sweep of a double door | 0.3; 0.5 | |
| the mark of an entrance (R68) | 0.5 of the plans; two marks in 0.3 of them; the step 1.0-1.6 gap lengths along, 0.3-0.8 deep; 0.4 of the marks at an outer swing door, the rest at an empty outer gap (measured: 21 marks drawn on 40 plans that all tried, the rest of the outsides taken) | here |
| swing doors as their leaf alone (R71) | 0.0 of the fully open swing doors (withdrawn 2026-12-09; three in ten in `v87`-`v88`), no arc; the partially open ones as before | here |
| arcs that are no door (R23) | the first furnished room of every plan (R35) and 0.2 of the others try one: a curved stair, a free arc or a swing with no opening, equally | here |

## The audit

(none)
