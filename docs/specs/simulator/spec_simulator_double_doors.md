# Double doors

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/training/generator/doors/doors.py`
(`draw_door()`, `door_label()`) and placed by `place_openings()`; labelled `door2` (orange in the viewer). Split from
the doors' spec on 2026-12-09. A folding (bi-fold) door is a `door2` too: one class since
[0001](../../adr/0001-classes.md) (2026-12-03); the generator draws no `door-f`.

## The rules

**What a double door is.** Two leaves hinged at the two jambs of one gap, meeting in the middle, each with its arc
in front; wider than a single door. The leaves may stop short of the middle, paper between their tips when closed
(2026-12-19, the author, on a crop of a real plan: "no training examples where the leaves stand apart"). The leaves may be open to any angle; partially open, their sweeps may run back to
the middle of the gap, a W touching the wall in the middle; the arcs may be drawn whole, as chords or short; a partially open
pair may have no arcs. A fully open double door always has its arcs: two sticks square to the wall are no double
door (2026-12-09, the author, on `v88` e110: double doors found where there are none). A bi-fold door, a zigzag in front of the gap with no arcs, is a double door too; ~~its leaves may stand apart as well, a V at each jamb and nothing between them (2026-12-19, the author's crop), labelled as one door over both V's and the paper between~~ its leaves always meet (the author, 2026-12-25, ADR 0072: a folding door has no single door to be). Two
double doors may stand in a row through a narrow pier (French doors), each a door of its own; sidelights may stand
by them.

![double doors and bi-fold doors with their labels, orange](images/double_doors.png)

**What is not a double door.** The leaves of two gaps are two doors, not one double door, however close they
stand; a partially open double door next to another stays two double doors, not a folding door. The mark of an
entrance beside the swing of a single door is no second leaf ([the doors' spec](spec_simulator_doors.md)). A double
door never lies over a wall and never has a wall inside it (the author, 2026-12-11, on `v103` over a 1951 plan: a
double door predicted across an outer wall and the inner walls at an entrance): two single doors on both sides of
a wall that joins theirs, hinged at their far jambs, swinging to the side of that wall, their arcs meeting at it,
are two doors, each labelled as a door.

**How it is labelled.** A swing double door whose leaves stand apart is two single doors, `door`, each from its jamb to the middle of the gap, round its own leaf as drawn (the author, 2026-12-25, ADR 0072: one `door2` label over it set the two classes against each other, both laid over such doors in the inference; `DOOR2_APART_SINGLES`). A double door whose leaves meet: one polygon, the gap across the wall and both swings in front of it, meeting in the middle,
each from its leaf closed along the wall round the arc to the tip and back along the leaf; a partially open pair up
to its leaves; a pair with short arcs or none, the sectors the whole arcs would close; a bi-fold door, the gap and
its zigzag, the W the label's edge. The leaves and the arcs lie on the label's edge.

**What may cover it.** As a single door: nothing stands in the swings or right at the frame; only text, room names
and dimensions, may lie over the swings, never in the gap, the leaves and the arcs drawn over it.

**The details.**

- By brushes (the author, 2026-12-24, `DOOR_BRUSHES`, spec_simulator_doors.md): one of five at random, every one
  alike -- the single doors' three on both leaves (the sector at 45, 90 and the whole quarters, the stick at 45), the
  leaves at 135 degrees (90 + 45) with the whole sweeps, the bi-fold zigzag; the leaves a line or hollow as the plan's
  single doors. ~~0.25 of the double doors are bi-fold; half of the others partially open, half of those with the
  sweep drawn back to the middle of the gap (the W).~~
- A third of the swing doors double, over the set (the author, 2026-12-24: "two thirds single, one third double"):
  the coin of the passages weighs the double door 0.45 against 1 (spec_simulator_plan.md); a third of the doors with no
  opening (R24) and of those glued to a wall (R51) double.
- Apart in 0.3 of the double doors, ~~any brush~~ the swing ones alone (the folding one's leaves meet, 2026-12-25), 10-50% of the gap between the leaves (the author, 2026-12-24: "as
  before"), labelled two single doors (ADR 0072). ~~None apart (the author, 2026-12-24, the doors as v101.35, `DOORS_V101`): the leaves always meet in the
  middle.~~
  ~~0.25 of the swing double doors~~ ~~0.3 of the double doors, swing and folding alike, whatever their opening (2026-12-19, the author: "the openness should not concern you; all as before, but 30% with emptiness between the leaves"), have their leaves apart, ~~10-30%~~ ~~10-45%~~ 10-50% (2026-12-19, the author's crop: about 40%) of the gap between the closed tips (2026-12-19); the
  label as ever, one polygon over the gap and both swings, across the paper between them.~~
- French doors: a second double door through a pier of 0.6-1.6 thicknesses, partially open at 25-60 degrees when the
  first is fully open; two double doors, never a folding one.
- Two close single doors, each labelled as a door and no double door (the author, 2026-12-11: "the yellow close
  doors labelled and the double one not, more of such examples"): a pair on both sides of an inner wall's joint,
  each 0.3-1.0 thicknesses off the joining wall's face, the arcs towards it; or a pair in one inner wall through a
  pier of 0.3-1.0 thicknesses, hinged at the far jambs, the arcs meeting over the pier.
- Sills, sidelights and the entrance mark as for the single doors; no sticks (R71 withdrawn).

## Where the old rules went

| rules | paragraph |
|---|---|
| R57 (a double door one polygon, the two sectors meeting in the middle; a folding door the gap and its zigzag) | how it is labelled |
| R68 (the entrance mark beside a door's swing read as two leaves) | what is not a double door |
| R46 (a sill under the leaves, a double line at the faces; the author, 2026-12-22) | what a double door is, as for every swing door |
| R71 (the leaf alone): single doors only since 2026-12-09 | what a double door is |

## As the generator draws them

0.35 of the doors placed are double, ~~0.055-0.15 of the side wide~~ two single doors wide, the single door one width a plan in 0.025-0.08 of the side (the author, 2026-12-23); 0.25 of the double doors are
bi-fold; the others at 90 degrees by a coin, half of them (`P_DOOR_90`, the author, 2026-12-22, later: the double doors lost at the real test when 90 was one in a hundred), the rest ~~the others~~ at an angle even from 20 to 120 degrees (the author, 2026-12-22; ~~half of the others partially open (20-70 degrees)~~), under 90 half of those with the whole sweep back to the middle
(`P_DOOR2_SWEEP`); ~~0.25 of the swing ones~~ 0.3 of all, the folding ones too, with the leaves apart, ~~10-30%~~ ~~10-45%~~ 10-50% of the gap between (`P_DOOR2_APART`,
`DOOR2_APART`, 2026-12-19); 0.4 of the double doors that are not bi-fold get a second one through a pier of 0.6-1.6
thicknesses. These shares live in `place_openings()` and were never in a recipe table; they are named here, not
mirrored by the tests.

## The stand: what is drawn

`tools/training/generator/common/stand.py double_doors`, approved by the author 2026-12-15 (all 15): every look of the paragraphs above drawn
by `draw_door()` and `door_label()` for `door2` at a fixed gap of a fixed wall -- fully open in a thin, a middle and a
thick wall, partly open with short arcs, with none, with the sweeps back to the middle (the W) and as chords, the
French doors, the leaves apart, fully open and as on the author's crop, partly open with the sweeps back to the wall (2026-12-19), the sidelights, the sill, a room label over the swings, the mark of an entrance -- and
what is no double door: the two single doors at a joining wall and through a pier, labelled as two doors. Bare on the
left, the label as a pale fill on the right; `tests/test_stand_double_doors.py` holds them to it, and a build does
not start when one is not drawn as approved.

![the stand of the double doors](images/double_doors/stand.png)

The bi-fold door, `door-f`, has a stand of its own since 2026-12-16 (the author: "each class has its own laws of
labelling"; it was the case `bifold` here): `tools/training/generator/common/stand.py folding_doors`, ~~seven~~ ~~eight~~ eight cases -- the W with knobs and with
none, in a thin and a thick wall, a narrow and a wide gap, folded to the other side, hollow, ~~the leaves apart (2026-12-19)~~ (2026-12-25: the folding door's leaves meet) -- by `draw_door()` and
`door_label()` for `door2` with the hinge field 2.

![the stand of the folding doors](images/folding_doors/stand.png)

## The recipe

| what | share / value | from |
|---|---|---|
| two doors at a joining wall | 0.7 of the plans (was four tenths); there 0.5 of the joints of an inner wall (was three tenths), the doors 0.3-1.0 thicknesses off the joining wall's face, single door lengths | here, 2026-12-11 |
| two doors through a pier | 0.5 of the plans; there 0.3 of the inner walls with room for them, the pier 0.3-1.0 thicknesses, single door lengths, the arcs on one side | here, 2026-12-11 |

The other shares of the double doors live in `place_openings()`, named above.

## The audit

`tools/training/generator/doors/evaluate_doors.py` (2026-12-15), with the doors' checks. Measured on seeds 3, 4, 5, 11-13, 300 plans each:
63-70% of the plans with two single doors side by side.

| check | rule | limit |
|---|---|---|
| the plans with two single door labels side by side, at most 3.5 median wall thicknesses apart (at a joining wall, through a pier, or as the plan has them) | two close single doors, the recipe rows above | at least 55% |

## The ADRs

The forks decided on these doors, each a record of its own (what was chosen, what was rejected); how the doors are
drawn now is this spec.

- [ADR 0001](../../adr/0001-classes.md) -- the classes: one drawing one class; the folding door a double door (`door2`), no `door-f`. Accepted, in the code.
- [ADR 0021](../../adr/0021-polygons-for-doors-only.md) -- the backend gives a swing or a folding door its polygon (the gap and the swing), every other class its rectangle. Accepted, in the code.
- [ADR 0062](../../adr/0062-gap-widths-of-the-instances.md) -- the widths of the doors' gaps measured on the real drawings; one single door's width a plan, a double door's two. Proposed; not closed: the grid of the gaps in door widths not in the code.
- [ADR 0072](../../adr/0072-a-double-door-apart-is-two-single-doors.md) -- a swing double door whose leaves stand apart is labelled two single doors; one whose leaves meet stays one double door; the folding door's leaves always meet. Decided 2026-12-25, in the code; trained in v202 and v204.
