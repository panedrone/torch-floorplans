# Openings: doorless passages labelled `opening`

Part of the [specification of the simulator](spec_simulator_principles.md). A spec of its own since 2026-12-13 (the
author: "openings of one dash do not exist, and of two I have not met either; I did not find a separate spec
for the openings, as if we had no such class"). Until then the class stood on one line of the principles (a single or
double dashed line in a wall gap, nothing else, docs/adr/0001) and on the shrink rule of the sheet's spec (R63); it
was never drawn from real originals. Drawn by `tools/training/generator/doors/doors.py` (`draw_opening()`), placed by
`tools/training/generator/common/plan.py` (`place_openings()`, the dashed passages at junctions); labelled `opening`.

Status: the subtypes written from the author's originals (2026-12-13); the shares of the subtypes and of the line's
place are mine, provisional (five originals); no audit: `tools/training/generator/common/audit_synth.py` and the evaluators `tools/evaluate_*.py`
have no check of the openings yet; the dashed line along a whole wall's face (N1) is not drawn by this generator.

~~**Switched off from `v101.18`** (`OPEN_DRAWN = False`, the author, 2026-12-16, by elimination with the sliding doors:
the window of type 1, faces and a dashed middle, reads as an opening): the openings are placed and their gaps cut as
before, but nothing is drawn in them and nothing labelled. The rules below stand for when they are drawn again
(`tests/test_gaps_off.py`).~~ Drawn and labelled again from `v101.23` (the author, 2026-12-17: the cause was
not in them).

## What it is

A passage in an inner wall with no door in it, its gap crossed by dashed lines from jamb to jamb -- many short
dashes, never one or two (the author, 2026-12-13: "openings of one dash do not exist, and of two I have not met
either"): a line holds 5 dashes at least; ~~on a short gap the dashes and the gaps between them are drawn shorter,
down to 2 hair widths each, and a gap too short for 5 such dashes is no opening, it becomes wall~~. **2026-12-21 (the
author):** the pitch of the dashes and the style of the lines are one a drawing and do not depend on the gap's width
-- dashes shortened on a short gap drew a string of beads, harmful; a gap too short for 5 dashes of the drawing's
pitch takes an empty passage. The dashes 3-7 px
with gaps of 2-4 px (x `PX`), drawn `round(1 / f)` times longer and wider on a shrunk sheet so a gap stays a pixel
(R63, the sheet's spec); the first dash starts at the jamb. No solid line in the gap (a solid line is a window's), no
hatching, no ticks at the ends. Labelled as a rectangle: along the wall from jamb to jamb (R64), across it
from face to face, whatever its lines (the author, 2026-12-18: an opening takes the gap's whole thickness, a thick
wall's too; the real labels: 283 openings, their length 3.0 times their width at p5, 6.75 at the median -- the
generator's had 16 and 37, a strip of the dashed line alone); ~~across it only from the outer edge of one dashed line
to that of the other -- a single line's own width, a double's from face to face (the author, 2026-12-13: "the label
takes only the outer edges of the bands that make the dashes")~~ (withdrawn 2026-12-18). Two
subtypes (the author, 2026-12-13: "I propose only two classes, single and double").

**At a cross wall** (the author, 2026-12-18: an instance set in a corner, not between two piers). An opening often takes a wall from one cross wall to the next. On the real
labels 69% of the openings stand at a cross wall, 32% between two; the gaps (not the windows, R52) placed against a cross wall in 0.4 of the tries -- an end at its face,
or in half of them the whole free stretch between two cross walls -- and the kinds shared out between those gaps and
the rest so that each kind stands at a cross wall as often as on the real plans, as many of it as before (the doors
take what is left). Measured on 200 plans: 53%, 14% between two (before: 30%, 6%).

**Its gap.** No opening without a gap in its wall, as no window and no sliding door (the author, 2026-12-13: "openings,
as windows and sliders, do not exist without gaps, so the rules about the lines and the background of the gap hold"):
the dashes darker than the paper of the gap (R62, as a window's lines). The gap is measured on the finished drawing
shrunk to the network's input (`measure_gaps()`): the profile across the wall from face to face over the middle three
fifths of the gap (the median along it), and its light part -- the mean of its points lighter than its own mean --
stands 40 levels over the light part of the wall beside it (the darkest of the profiles across the wall's body a
thickness long, a quarter, one and two thicknesses off either jamb), or the opening becomes wall (its dashes are hair
lines already; a paler one would be a smear). Only the openings are measured so: the sliding doors are drawn and
placed as in v101 (the changelog, 2026-12-14).

**How it is told from its neighbours.** From an empty gap by the dashes; from a window by the dashes against the
window's solid lines; from a door or a sliding door by the absence of a leaf.

## The originals

The author's crops, 2026-12-13. O4 is cut from a whole plan the author sent the same day.

### Subtype 1: single

~~One dashed line across the gap, along a face of the wall or along its axis (the author, 2026-12-13: "both
positions").~~ **Withdrawn 2026-12-21 (the author): "we throw out drawing and labelling openings with a single dashed
line".** ~~Not drawn; a wall too thin for the double line takes an empty passage.~~ **Back 2026-12-23 (the author:
"v101 drew the openings well, today's draws them poorly"; for now, not by the tables):** a plan's openings are drawn as
v101 drew them -- one dashed line on the axis in ~~0.4~~ 0.1 of them (`OPEN_AXIS`, the author, 2026-12-25: of 206 real openings 182 two lines, 16 one on the axis, 6 one by a face), else one on each face, each opening its own dash 3-7 and
gap 2-4 times the pixel scale and the gap's hair (`OPEN_V101`); the brushes below stand for the stand only. Where they
go is unchanged.

![single: the generator, on the axis and at a face; plain | labelled](images/openings/gen_single.png)

*plain | labelled*

| | crop | wall | the line | dashes | why |
|---|---|---|---|---|---|
| 🔵 | ![O1](images/openings/O1.png) | solid black, T-ends at both jambs | along the upper face | a few, light | one line, at a face |
| 🔵 | ![O2](images/openings/O2.png) | solid black, vertical | along the axis | many, long gap | one line, on the axis |
| 🔵 | ![O3](images/openings/O3.png) | solid black, outlined end left | along the lower face | 14, 4 px with 6 px gaps | one line, at a face |

### Subtype 2: double

Two dashed lines across the gap, along both faces of the wall.

![double: the generator, a long and a short gap; plain | labelled](images/openings/gen_double.png)

*plain | labelled*

| | crop | wall | the lines | dashes | why |
|---|---|---|---|---|---|
| 🔵 | ![O4](images/openings/O4.png) | grey, framed, pillars at the jambs | both faces, right and bottom | many | two lines, the faces carried across |
| 🔵 | ![O5](images/openings/O5.png) | thin solid | both faces | many | two lines; the cross of dashes in it is not drawn |

A whole plan the author showed the same day (no file at hand, no crop): double dashed openings in walls as thick as
any of the plan's, between the hall and the rooms around it, and a double line across a kitchen's whole side, about
0.4 of the sheet long -- "they are thick enough, and long enough too" (the author, 2026-12-13).

### Not openings

A dashed line where the wall goes on whole. The rows of the subtypes are marked blue, these red (the author,
2026-12-13).

| | crop | what | drawn | why |
|---|---|---|---|---|
| 🔴 | ![N1](images/openings/N1.png) | one dashed line along a face, a hair off it, the wall whole behind it | not by this generator | the single opening at a face with no gap: no gap, no opening |
| 🔴 | ![N2](images/openings/N2.png) | dashed lines along both faces of a whole wall | never | the double opening laid over a wall, "a variant of the second" (the author, 2026-12-13: "we ban it") |

Never drawn either: a dashed line running along a solid line as thin as its dashes, in a gap or anywhere (the
author, 2026-12-13: "a dashed line along a wall or parallel to a non-dashed line of the same thickness as the
dashes is banned").

## What may cover it

As an empty gap and a sliding door: on both faces of its wall a clearance as long as the gap and 0.6 of its length
deep (1.6 thicknesses of the wall at least) is kept free of the furniture and the pieces at windows
(R54, the plan's spec; only text and watermarks may lie there); an opening whose clearance meets another wall or a door's swing is not made (`clear_sweeps()`).

## Details

- None in an outer wall (the author, 2026-12-12: "these are drawings of houses, not of caves").
- A dashed passage may start a short stub at a junction of walls (R32, the plan's spec, `JPIER_DASHED`); such a
  passage too short for 5 dashes becomes wall.
- Look-alikes of an opening (R24, R65) are not drawn: they are switched off in the look-alikes' spec.
- A cross of dashed lines over a passage (O5) is not drawn (the author, 2026-12-13); no dashed line is drawn
  anywhere but in an opening (the look-alikes' spec, the dashed background lines withdrawn 2026-12-10).
- On a dense plan its length shrinks with every length of the plan, by `_DK` 0.45-0.7 (the plan's spec).
- Its gap may be figured (R55, the walls' spec): a stepped or splayed niche on either side, as a sliding door's.
- No sill in an opening (the doors' spec): nothing but the lines would tell it from a window.
- A floor's texture stops at it: the opening keeps its own lines (R39, the floors' spec).
- The furniture keeps off it (R12, the furniture's spec) and off its clearance (R54).
- A shrunk sheet: the dashes and their gaps drawn `round(1 / f)` larger (R63, the sheet's spec): the double line
  coming out as two solid lines, a slot labelled `opening`, found as an opening on real slots from `v72` to `v82`
  (the author, 2026-12-08).
- Told from a window of two lines (the windows' spec) only by the dashes.
- An opening drawn as one or two dashes is never drawn: 5 at least, else wall (the author, 2026-12-13).

## Where the old rules went

| rules | paragraph |
|---|---|
| docs/adr/0001 (a dashed line in a gap is an opening), the principles' list of classes | what it is |
| R63 (the dashes survive the shrink), the sheet's spec | what it is |
| the single and double dashed line of docs/adr/0001 | the subtypes |
| R64 (labelled as its gap) | what it is |
| R54 (passages kept clear), the plan's spec | what may cover it |
| R55 (figured gaps), the walls' spec; R39, R12, R65, R24, the sills, `_DK` | details |

## The brushes: which dashed lines a wall takes ([ADR 0043](../../adr/0043-wall-brushes-and-window-brushes.md))

Read from the labelled real plans (train, validation and test), 2026-12-17: of 206 openings 90 were kept, one by one
with the author; the faint, the thread-like and the doubtful dropped. Every px at the network's input
(tools/training/generator/doors/open_brushes.py). The dashes do not grow with the wall: ~~a dash 3-7 px, a gap 3-5 px~~ (2026-12-21, the author: "I have not met
dashes of 3 px"; 148 of the real openings measured at the network's input: a dash 1-3 px, median 2, a gap median 3,
in three of four at least 0.75 of the dash) ~~a dash 1-2 px, a gap from 0.75 of the dash (the author) and never under
2 px (1 px of paper smears into a solid line) to 4 px~~ (withdrawn the same day: dashes as short as the line is wide
read as beads, not as a dashed line drawn by hand) **a dash 5-8 px, a gap 3-4 px**, whole px, read off the author's
drawing of 2026-12-21 (a dash 5-6 px between two rooms, 7-8 px under a kitchen, the gap about 3 px: half the dash), ~~the line 1 px wide in walls
under 9 px and 2 px from 9 px~~ (2026-12-21, the author: the lines "implausibly bold", out of the drawing's style)
thrown once a drawing, the same in all its openings; the line is the drawing's thin line (`_GAP_HAIR`), about 1 px at
the input whatever the wall. The wall sets only where the lines stand. One opening brush a wall brush a plan, thrown
among its row with equal weights:

- **A dashed line on each face** -- any wall from 5 px (two 1 px lines need 3 px of paper between them, else one band).
- ~~**One dashed line on a face** -- any wall.~~ (withdrawn 2026-12-21)
- ~~**One dashed line on the axis** -- any wall~~ (withdrawn 2026-12-21) (the author, 2026-12-18, on 2.jpeg: one dashed line on the axis of a
  thick wall between two piers); ~~thin walls (under 9 px) only~~ -- read off the 90 kept, never the author's word,
  against his "both positions" of 2026-12-13 (withdrawn 2026-12-18).

![thin walls, a line on each face](images/openings/KB1_thin_double.png)

![thin walls, a single line](images/openings/KB2_thin_single.png)

![middle walls, a line on each face](images/openings/KB3_middle_double.png)

![thick walls: the dashes as thin as in any wall](images/openings/KB4_thick_double.png)

The gap of an opening has no paper of its own: face to face it takes the floor of the room beside it, of two rooms with a floor the one by a coin, paper where both sides are paper (the author, 2026-12-25, on the real openings: the floor runs on through them; `FLOOR_GAPS`, as the sliding doors'; ~~every gap cut out of the floors to the paper~~, 2026-12-22). In a grey wall the dashes in its grey, else the ink (darker than the paper of the gap, R62). In half the plans (`P_OPEN_PALE`, the author, 2026-12-25) the dashes pale, one tone a plan of 110-200 (`OPEN_PALE`; the darkest px in the middle of 206 real openings: 113-201 from the 10th to the 90th percentile, median 168; ours till then median 108, drawn in the wall's ink), never darker than the ink and still 60 levels under the paper (R62); the stand's case `pale`. In a third of the plans (`P_OPEN_DOTS`, the author, 2026-12-25) the dashes are dots of 1-2 px at the network's input, the gap between them as before (of the real openings' lines, at their 640 px, a third with dashes of 2 px at most, the median 3; ours till then the median 5); the stand's cases `dots` and `dots_pale`. Never drawn: a faint dashed
line barely told from the paper~~, a thread of dots~~ (withdrawn 2026-12-25, the real openings' dots).

![never drawn: faint](images/openings/KB5_out_faint.png)

## The stand: what is drawn

Every look kept, drawn by the generator's own `draw_opening()` in a fixed gap (`tools/training/generator/common/stand.py openings`), labelled
by `opening_label()`, the plan's own: bare on the left, its label as a pale fill on the right. The author approves the
sheet; `tests/test_stand_openings.py` then fails when a case no longer draws its approved picture.

![the stand of the openings](images/openings/stand.png)

## The recipe

| what | share / value | from |
|---|---|---|
| openings in an inner wall | ~~an inner gap not left empty filled by an opening in 0.29 of them, a tilted wall's in 0.4~~ (2026-12-18: a passage of an inner or a tilted wall, by the coin that evens the kinds of a plan out, spec_simulator_plan step 5) (step 5 of the order of a plan, spec_simulator_plan, `v101.5`; was: the first in three quarters of the inner walls, a second in three tenths of those); 0.035-0.4 of the sheet long (the upper bound the author's, 2026-12-13, on a plan with a double line along a kitchen's side; was thirteen hundredths) | the generator; the length the author |
| the subtypes of an opening | ~~single, double in 0.4, 0.6 of the openings; a single line along the axis in 0.5 of them, else along a face~~ by the brushes (ADR 0043, "The brushes"): one opening brush a wall brush a plan, equal weights -- a dashed line on each face~~, one on a face, one on the axis (thin walls)~~ (single lines withdrawn 2026-12-21) | the author, 2026-12-13 and 2026-12-17 |
| the dashes of an opening | 5 at least a line; ~~3-7 px, gaps 2-4 px (x `PX`)~~ a dash 3-7 px, a gap 3-5 px, ~~the line 1 px wide (2 px from a wall of 9 px)~~, all at the network's input whatever the wall (tools/training/generator/doors/open_brushes.py), ~~shorter on a short gap down to 2 px each, then wall~~; 2026-12-21: a dash 5-8 px, a gap 3-4 px (the author's drawing), whole px, one a drawing, never shortened, the line the drawing's thin line, a gap too short an empty passage | the author, 2026-12-13; the 90 real openings kept 2026-12-17 |
| the gap of an opening | not held since `v101.5`: a drawn opening is not taken back (was: its light part forty levels over the wall's, else the opening became wall; open: the author's); the wall beside a gap measured a thickness long, 0.25, 1.0 and 2.0 thicknesses off either jamb (kept for the windows' rule) | the author, 2026-12-13; the margin of R14 (a floor over the walls' tones) |

## The audit

None yet.
