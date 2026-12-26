# Sliding doors

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/training/generator/doors/doors.py`
(`draw_sliding()`), labelled `door-s`. Split from the doors' spec and pressed into paragraphs on 2026-12-09, as the
windows' spec was, the paragraphs confirmed by the author the same day; the rules as they stood:
[archive/spec_simulator_sliding_doors_until_2026-12-09.md](archive/spec_simulator_sliding_doors_until_2026-12-09.md).

~~**Switched off from `v101.18`** (`SLIDE_DRAWN = False`, the author, 2026-12-16, by elimination: three vertical
windows of `2_png` went on missing from about e100): the sliding doors are placed and their gaps cut as before, but
nothing is drawn in them and nothing labelled -- no leaves, no frames at the ends. The rules below stand for when they
are drawn again (`tests/test_gaps_off.py`; the openings switched off with them).~~ Drawn and labelled again from `v101.23` (the
author, 2026-12-17: the cause was not in them; the openings with them).

## The rules

**At a cross wall** (the author, 2026-12-18: an instance set in a corner, not between two piers). A sliding door often closes a closet from wall to wall. On the real
labels 43% of the sliders stand at a cross wall, 21% between two; the gaps (not the windows, R52) placed against a cross wall in 0.4 of the tries -- an end at its face,
or in half of them the whole free stretch between two cross walls -- and the kinds shared out between those gaps and
the rest so that each kind stands at a cross wall as often as on the real plans, as many of it as before (the doors
take what is left). Measured on 200 plans: 59%, 30% between two (before: 11%, 4%).

**Its gap three thicknesses of its wall long at least** (the author, 2026-12-18): a gap near a square -- a dormer, a
small window in a lavatory -- never takes a sliding door; the shorter gap gets another kind or nothing. On the real
labels 5% of the 344 sliders are under 2.14 times as long as wide, the windows 5% under 1.5.

**First of all: no sliding door the generator draws looks like a window or an opening, not even nearly** (the
author, 2026-12-15). A look that can be taken for a window is not drawn, however often real plans have it. Seen in
the gap, every sliding door: no straight line runs whole from jamb to jamb (a leaf ending inside the gap, or a shift
across the wall, always tells it); where the leaves close the whole gap, the shift across the wall is a leaf wide at
least; ink in the gap (an empty gap is an opening); no frame across the gap. A thin leaf is a door as long as the eye
reads it on the plan at the network's input (the author: "if the eye tells the meaning, so must the network"): the
thin leaf slid open below. The stepped line keeps: its two
halves on two tracks, ~~a leaf of paper apart~~ half a leaf apart at most (2026-12-18), are no window's line. Checked on every set by the audit below.

**What a sliding door is.** A sliding door is a gap in a wall closed by leaves that slide along it: two, three or
four leaves of one length, on two tracks across the wall in turn, each overlapping the next -- the snake; ~~a
door of three leaves or more may run on three tracks~~ never three tracks (the author, 2026-12-20: "the waterfall
constructions out of the generator" -- three or four leaves stepping down the tracks one after another). A leaf is an outline, an outline filled grey or with the ink,
never hair lines; an outline white within, its own ground, never the floor showing through it (the author, 2026-12-25, as the hollow swing leaves). A sliding door has no ground of its own: its gap, face to face, takes the floor of the room beside it, of two rooms with a floor the one by a coin, paper where both sides are paper (the author, 2026-12-25, on a real drawing: the grey floor runs on under the slider to the street face; `SLIDE_FLOOR`). White squares may stand at the jambs, else lines across the wall at the jambs. A sliding door is
never one bar in the gap (that is a window or a closed leaf), never two lines from jamb to jamb with small marks, and
never stands in a frame of the faces drawn across the gap (that is a window's drawing).

**How it is told from a window.** A window's lines run whole from jamb to jamb; a sliding door's leaves are broken
and overlap in the middle, or a pocket tells them. Lines at a face with no box and no break are no
sliding door. Look-alikes glued to walls and snakes with no opening are drawn the same way and are not labelled.

**How it is labelled.** The label is a rectangle: along the wall from jamb to jamb, ~~between the jamb squares when
they are drawn~~, across it the band the snake takes, from the outer edge of one outer track to that of the other,
plus a margin a side, never past the faces but where the leaves hang on one. ~~The jamb squares lie outside the
label.~~ ~~**The frame is a part of the door, and the label takes it whole** (the author, 2026-12-17): the jamb
squares and the pocket's box inside the label along and across, the pocket's slot whole, the jamb lines across the
wall making it take the wall's whole thickness; so the door frames at its jambs, past the faces too. Along, the label
also runs 3 px into the wall at each end~~ (2026-12-16/17 to 2026-12-21). **Since 2026-12-21: along from wall to wall,
across the leaves alone** (the author, on v157 e150, which read the empty D1 gaps of a real plan as sliding doors:
"uniformly, the rectangle of the zipper itself; take the crutch of grabbing the wall out"; then "frames at the ends do
not cancel wall to wall"): along, the gap from jamb to jamb, the jamb squares under it, never into the wall; across,
the band of the leaves plus the margin, never the squares, the jamb lines, the door frames nor the wall's thickness
for their sake. The leaf slid past a jamb: to its end; the pocket: from its leaf's free end to the slot's end, the
box at the other jamb left out. [ADR 0029](../../adr/0029-gap-labels-take-the-wall-ends.md) struck the same day.

**Never at the sheet's edge** (the author, 2026-12-23: a label cut at the frame teaches a piece of a door as a door).
A gap whose slider's label could reach past the frame -- across, a leaf run out along a face, 10 px at the network's
input a side past the faces; along, the slid leaf or the pocket's slot at the most -- takes no slider, the gap goes to
another kind (`slide_ok()`). One past the frame all the same draws the plan again (~~its label cut at the frame,
2026-12-20~~); only on the last try is it still cut.

**What may cover it.** No furniture: in front of a sliding door, the wardrobe sliders too, on both faces of its wall,
a clearance as long as the gap and 0.6 of its length deep (1.6 thicknesses of the wall at least) is kept free of
furniture, the pieces at windows and the look-alikes, and no other wall or door's swing reaches into it (a sliding door
so blocked is not made, a wardrobe's excepted) -- people walk through it and open the wardrobes (R54; the author,
2026-12-15: "passages for people are blocked neither by fittings nor by any other crazy lines"). Only text and a
watermark may lie there; the wardrobe's name stands beside the door.

**The details.** Small things the paragraphs above do not name, each a case the model once got wrong:

- No lone leaf: one leaf along the middle of the gap is two parallel lines, a window (R60). A pocket door is no lone
  leaf: its slot in the wall and its box at the other jamb tell it (R60 amended 2026-12-10, subtype 6).
- Each leaf overlaps the next by 0.06-0.15 of a leaf; ~~the leaves go on the tracks 0, 1, 2, 1, 0 on a triple snake~~ the leaves go on two tracks in turn, 0, 1, 0, 1 (no triple snake: the author, 2026-12-20) (R61).
- The step is seen: neighbouring tracks keep paper a leaf wide between them, the tracks side by side in the middle
  of the wall, 1 px off the faces at least; where three do not fit, two (the author, 2026-12-15, replacing the 1-2 px
  of the same morning: two leaves 1 px apart read as the two lines of a window). A wall under 11 px (two leaves of
  3 px, 3 px of paper, 1 px off each face) takes no sliding door but the thin leaf slid open: it becomes wall before the sheet is drawn; never
  tracks past the faces. Every px of a sliding door is measured at the network's input, the drawing times its scale.
- Round a sliding door nothing is taken back to the floor any more (the clearing of the same morning withdrawn
  2026-12-15, the author: text and watermarks may lie there; furniture, look-alikes and other lines never, R54).
- Leaves 0.15-0.45 of the thickness, 3 px at least; grey fills 140-215; an empty outline at least 4 px wide, a
  thinner one filled grey (an empty one of 3 px reads as two hair lines). No hair lines (withdrawn 2026-12-15) (R61).
- The jamb squares: white, outlined in the snake's ink, 0.6-1.0 of the wall's thickness a side; else, in 0.6 of the
  other doors, jamb lines across the wall at the ends (R61). Only where the leaves between them keep 0.6 of the gap
  (2026-12-15: in a short gap two squares left the leaves a stub, a grid of boxes in the wall).
- No frame: the faces are never drawn across the gap (the pale frame withdrawn 2026-12-15, the dark 2026-12-08).
- A wardrobe slider has 2-4 leaves and the wardrobe's name beside it (ROBE, LINEN, W.I.R. ...) (R61).

## The subtypes (from the originals, 2026-12-10)

Read from 93 sliding doors of the labelled real plans (one or two a drawing, 159 drawings); the originals below. Six subtypes drawn; what tells each from the others:

1. **Snake in the wall.** Two to four leaves, each its own piece, on two ~~or three~~ tracks (three not drawn since 2026-12-20) inside the wall's
   thickness, overlapping in the middle (or by a little at each joint); any texture (R61).
2. **Stepped line.** The leaves drawn as one stroke that steps from one track to the other where they overlap: no
   two separate pieces; two or three leaves, so one or two steps; a bar a leaf wide in the ink, never a hair line.
   Labelled as the snake.
3. **A straight line with a mark**: withdrawn 2026-12-15, not drawn (a window with a post).
4. **Symmetric.** The leaves mirror about the middle: two fixed panels at the jambs and two sliding ones between
   (bi-parting: four leaves on the tracks 0, 1, 1, 0, the middle two meeting), or a long multi-panel front with
   posts. The long front is not drawn: a hair pair with posts across is a window with joints, and drawn as door-s it
   would teach the network the windows' look under two labels (2026-12-10).
5. **On the face** (not drawn since 2026-12-18, the brushes below). The leaves hang outside the wall along one face (a barn or surface door), overlapping the wall
   past the jamb; the gap itself empty or with jamb lines. Two leaves, overlapping (one bar off a face is a line, R60),
   2-4 px thick whatever the wall (3 px at least), outlined or filled, ~~a leaf of paper between the two~~ half a leaf at most between the two (2026-12-18), 1-3 px off
   the face, past each jamb by up to a quarter of the gap, on free paper only. Labelled: along
   the gap, across from the far face to the outer edge of the leaves -- the gap and the leaves together, the
   overhang past the jambs outside the label.
6. **Pocket.** One leaf running into the wall: into a pocket, the gap's other end a small box or square. The pocket
   is a slot in the wall beside one jamb, a third to two thirds of the gap long and nearly the wall wide, hollow
   (paper between two lines); the leaf outlined, half the wall wide (never a solid bar: that is a window), its tail in the slot,
   pulled out over 0.5-0.85 of the gap: the rest of the gap open (2026-12-15: a leaf from the slot to the box is a
   window's line); only in walls of 7 px and more; at the other jamb a white box.
   Labelled as the snake: along the gap, across the leaf's band; the pocket in the wall is not labelled. R60
   amended: a lone leaf in the gap is still no door, a pocket door shows its pocket and its box.

7. **A thin leaf slid open** (the author's two real plans, 2026-12-15, missed by v101.3: "it must be in the spec and
   generated"). One leaf, a thin grey line, along one face of the wall just off it: it starts beside one jamb,
   overlapping the wall's end by 0.15-0.4 of the gap where there is paper, and runs over 0.5-0.85 of the gap; at least
   a third of the gap and 3 px at the network's input stay open; the leaf 12 px long at the network's input at least
   (a shorter one read as a dash on the 300 check plans). The leaf 1.5-2.5 px at the network's input, grey
   120-200, 80 levels darker than the floor under it and 80 paler than its wall (it never reads as the wall going on).
   Drawn only on clean paper or an even floor: the leaf and 2 px round it off every other wall, door swing, fireplace,
   line and letter (2026-12-15, the author on a leaf laid along a room's line and one under a door's swing: "you keep
   showing me this nonsense"); no jamb squares, no jamb lines. The room names and areas keep off its strip -- the gap
   and as far past each jamb as the leaf may overlap the wall's end, from face to 4 px at the network's input past
   either face --, tried in another place in the room, else not written (2026-12-15: a name along the open part of the
   gap read with the leaf as one line from jamb to jamb; the names are written before the doors are drawn). Where it finds no such room: the snake where the wall
   holds one, else the gap becomes wall. Any wall, the thin ones too (both originals stand in walls of a few px).
   Labelled along the gap jamb to jamb, across from the far face to the leaf's outer edge (as the face subtype); the
   part beside the wall's end is outside the label.

The face, the pocket and the thin leaf fall back to the snake where they find no room. The label (blue on the crops) is the hand
label of the source set: mostly the whole gap face to face, on the face subtype the leaves off the wall, on the
pocket the gap and the leaf in it. Ours is R67, the band of the snake; for the face and the pocket as written above
(the editor's choice of 2026-12-10, after the hand labels; the author: take every subtype). The subtype is one a
plan, as the windows' type.

## The brushes: which sliding doors a wall takes ([ADR 0043](../../adr/0043-wall-brushes-and-window-brushes.md))

The author, 2026-12-17: not everything goes everywhere at random. A wall of a given thickness, style and tone takes a
few sliding doors that real drawings put there; this list is that common sense, the table of the brushes is made
from it. Read from the labelled real plans (train, validation and test): of 211 sliding doors 28 were kept, one by
one with the author; every other one was dropped (below). Every crop is a pair, bare and with the label as a pale fill
(the label as fixed for this list: along from wall to wall and 3 px into each wall end at the network's input, as
[ADR 0029](../../adr/0029-gap-labels-take-the-wall-ends.md) has it; across the wall and the leaves, junk such as an
arrow, a letter or a tick left out; the red outline is the source set's label). The walls' px are at the network's
input (the 640 px drawings times 1.6).

**A thin wall, up to about 9 px.** One or two leaves filled grey, by a face or in the middle: closets, a washer and
dryer. A rare case: in a thin wall a real sliding door is mostly a thread or a window's two lines, both dropped.

![thin walls](images/sliding_doors/KB1_thin.png)

**A middle wall, about 9-13 px: two leaves on two tracks.** Outlines with white inside, about half the wall each,
overlapping in the middle; white boxes at the jambs in some; to a patio and in closets.

![two tracks in a middle wall](images/sliding_doors/KB2_mid_tracks.png)

**A middle wall: the stepped line.** A dark bar a leaf wide stepping from one track to the other; inner rooms, a door
to a terrace.

![the stepped line](images/sliding_doors/KB3_mid_step.png)

**A leaf slid past the jamb.** One leaf in the wall, the other run out past the jamb along it; baths, inner walls,
hatched walls too. The leaves out of the wall stay in the label.

![a leaf slid past the jamb](images/sliding_doors/KB4_slid_past.png)

**A thick wall, about 14-27 px: the leaves stay thin.** No thick zip in a thick wall: the leaves are 2-4 px, about a
quarter to a third of the wall, outlined with white inside or filled grey, on two tracks, sunk in the middle of the
wall or near one face.

![thin leaves sunk into thick walls](images/sliding_doors/KB5_thick_sunk.png)

**A thick outer wall: wide doors.** Three or four leaves on a wide door to a deck or an alfresco, on two ~~or three~~
tracks (three not drawn since 2026-12-20); symmetric, with fixed panels at the jambs.

![wide doors in thick outer walls](images/sliding_doors/KB6_thick_wide.png)

**A pocket, and the grey walls.** A leaf running into the wall (a grey-framed wall here); in grey walls the leaves
grey, outlined or filled.

![a pocket and grey walls](images/sliding_doors/KB7_pocket_grey.png)

**The tone.** A leaf is never darker than its wall. By a black wall: an outline with white inside, or a grey fill; a
dark bar only as the stepped line. By a grey wall: a grey outline with white inside, or a grey fill.

**The place.** Wide doors of two to four leaves in outer walls, to a patio, a deck, a terrace, an alfresco, a
balcony; narrow ones in inner walls, of closets, robes, baths.

**A patio door: a thick wall, a thin brush** (the author, 2026-12-17: "the wall may be thicker than a partition,
even a main wall, but the slider's brush stays thin"). The door to a patio stands in an outer wall, often a load-bearing
one far thicker than the partitions; its leaves do not grow with it. The slider's brush keeps its own thin leaves,
2-4 px at the network's input whatever the wall, and only takes its place in the wall -- sunk in the middle or near
one face. The multiplier that scales a wall brush ([ADR 0043](../../adr/0043-wall-brushes-and-window-brushes.md))
thickens the wall round a sliding door, not its leaves.

**The brushes in numbers** (the author, 2026-12-17, "yes" to each; ~~the frame, the jamb squares or lines and the
pocket's box, inside the label whole~~ the label along wall to wall, across the leaves, 2026-12-21 -- "How it is
labelled"). Every px at the network's input. The wall
brushes for a sliding door: thin 4-9 px, middle 9-14 px, thick 14-28 px; their style as the walls' spec has it
(black, grey, grey-framed). The leaves of every brush are thin and never follow the wall: 3-4 px, an outline with white
inside at 4 px, filled grey at 3 px.

1. ~~**Leaves on a face** -- a thin wall: two leaves filled grey, 3 px, along one face 1-3 px off it, overlapping;
   inner walls only (closets, a washer and dryer).~~ (the author, 2026-12-18, [ADR 0046](../../adr/0046-empty-gap-with-a-letter-read-as-a-sliding-door.md):
   its gap is empty, the leaves beside the wall -- to the network an empty gap of a thin wall with something thin
   by it, as a plan's empty gap with its door mark; a thin wall under 7 px takes no sliding door, from 7 px the
   pocket.) ~~Two tracks inside a thin wall are never drawn: the paper a leaf wide between them does not fit, and two
   leaves with less read as a window's two lines.~~ (the author, 2026-12-18: forbidden "out of despair"; brush 8.)
2. **The snake on two tracks** -- a middle or a thick wall: two leaves 3-4 px, ~~a leaf of paper between the tracks~~ paper half a leaf at most between them (a 1 px leaf 1 px; the author, 2026-12-18: "never as thick as a door"),
   overlapping by 0.06-0.15 of a leaf; white boxes at the jambs in half of them; outer walls to a patio, and closets.
3. **The stepped line** -- a middle wall: a dark bar 3-4 px with one or two steps; inner rooms, a door to a terrace.
4. **A leaf slid past the jamb** -- a middle wall: one leaf in the wall, the other run out along a face past the
   jamb over 0.3-0.6 of the gap; baths, inner walls.
5. **The sunk snake** -- a thick wall: brush 2, its band of leaves (~~9-12 px~~ 7.5-10 px, 2026-12-18: half a leaf between the tracks) sunk in the middle of the wall or by one
   face; the patio door in a main wall.
6. **The wide outer door** -- a thick wall: three or four leaves of 3-4 px on two ~~or three~~ tracks in turn, or
   symmetric with fixed panels at the jambs; outer walls only. Never three tracks (the author, 2026-12-20: the leaves
   stepping down three tracks one after another, "the waterfall constructions", out of the generator).
7. **The pocket** -- walls of 7 px and more: one leaf of 3-4 px running into a slot in the wall; inner walls. ~~Since
   2026-12-18 the only sliding door of a thin wall.~~
8. **The halves** (the author, 2026-12-18: "you see yourself that they exist" -- 167 of the 344 real sliders stand in
   walls thinner than 9 px, drawn so) -- a thin wall, ~~3-9 px~~ 5-9 px, and a middle one (9-11 px held no brush, 2026-12-18): two leaves of 1-2 px in the ink, ~~one on each
   face~~ about the wall's axis, ~~a leaf of paper between them~~ half a leaf at most, a 1 px leaf 1 px (2026-12-18), and 1 px off each face (the author, the same day: the
   two leaves together never as thick as the thin wall -- on the faces they read as the wall itself, and the garage
   gate does not help there), each about half the gap, overlapping in the middle; no frame, no jamb lines; outer and
   inner walls. A wall under 5 px takes no sliding door. In a pale plan the leaves no paler than 175 (215 "very pale",
   175 yes; the author, 2026-12-18). Labelled across the band of the two leaves, never face to face over the empty
   wall (the author, the same day: the label by the widest element of the door).
   **The tips** (the author's example, 2026-12-18): every leaf's two ends in the ink for 3-5 px at the network's
   input, at the jambs and where the leaves overlap; in half the doors the leaves grey (~~175-205~~ 175, the palest the
   pale plan allows, 2026-12-20: up to 205 they read as an empty gap) between their black
   ends, in the other half all in the ink with the tips a px thicker; in a wall of 8 px and more the black tips keep a
   slit of paper between them in the overlap (the tracks half a px further apart each). The leaves and their tips
   darker than the floor under them by R62 (2026-12-20: a grey leaf on a grey floor vanished). The pixel of paper
   between the leaves kept at 1 px (the author, 2026-12-20, against 2 px that always outlives the sheet's shrinking):
   shrunk, it may close and the leaves read as one line. ~~One line on the axis with a
   block in the middle~~ ("the thread", drawn and dropped the same day: the author's example is two leaves).
~~9. **The thread** (the author's example, the same day) -- any wall from 3 px: one hair line on the wall's axis from
   jamb to jamb, a small block where the two leaves meet in the middle. Never the garage gate's line
   (spec_simulator_plan): that one lies on a face, whole and bare.~~ (the author, the same day: "I hope you do not draw sliders with one line" --
   one line in a gap is the garage gate's, unlabelled)

The leaves of brush 8 are 1-2 px whatever the wall, in the plan's hair ink (one manner a drawing). A wall from
3 px up to the thin class counts as thin for the sliders alone.

The choice: one slider brush a wall brush and place a plan, thrown among the brushes of its row with equal weights
(the author, 2026-12-17: the plans are drawn on purpose with no regard to how often a look is met on real drawings,
so every brush of a row is as likely as any other); each door of that brush its own leaf, tracks, texture and jamb
marks.

The tone: a leaf never darker than its wall -- by a black wall an outline in the ink with white inside, or a grey
fill of 140-215; by a grey wall a fill 30 levels lighter than the wall at least, or a grey outline with white inside.
The wall's multiplier thickens the wall alone: the leaves stay 3-4 px, only their place across the wall moves. No
brush draws the mush, lines from jamb to jamb or threads.

**Never drawn** (the author, 2026-12-17), each a pair:

- The mush (spec_simulator_windows, "Mush windows"): a strip grey all through, no white in it, between the wall's
  tone and the paper's -- a window to the network.

  ![the mush](images/sliding_doors/KB8_out_mush.png)

- Lines running from jamb to jamb with only a tick or an arrow on them: a window's lines.

  ![lines from jamb to jamb](images/sliding_doors/KB9_out_line.png)

- ~~Threads: a leaf one hair line, the closets' robes and linen mostly ("we teach the network thread-like objects; let
  it reach for something drawn properly").

  ![threads](images/sliding_doors/KB10_out_thread.png)~~ (the author, 2026-12-18: forbidden "out of despair"; ~~the thread
  is brush 9 now~~ -- the same day: a slider is never one line; the threads stay out)

- Anything doubtful (the author: "we take no risk"; what may be read either way is left out).

A label that took junk by chance (an arrow over the wall) keeps its sliding door: the label is fixed, the door kept.

## The stand: what is drawn

Every look kept, drawn by the generator's own `draw_sliding()` in a fixed gap (`tools/training/generator/common/stand.py sliding`): bare on
the left, its label as a pale fill on the right. The author approves the sheet; `tests/test_stand_sliding.py` then
fails when a case no longer draws its approved picture. 

![the stand of the sliding doors](images/sliding_doors/stand.png)

## The originals

Every real sliding door the subtypes stand on, one row each: its crop with the hand label of the source set (blue),
then the fields the generator draws by. The fields are what is seen, the last column why it is that subtype. The
sample was picked for the review, not drawn at random: the rows say what exists, not how often. A new original is
added as a row; the crops of what is not a sliding door (two lines from jamb to jamb with marks, frames of the
faces, hair and pale leaves) were taken out on 2026-12-15 (the author: "examples of sliders that kill windows").

Fields: **wall** -- fill, thickness in px of the 640 px drawing (read from the hand label's short side, which
mostly takes the gap face to face); **leaves** -- how many, how drawn; **tracks, where** -- how many, inside the
wall, off a face or into a pocket; **marks** -- boxes, dots, ticks, squares at the jambs, frames, arrows, the length
in thicknesses; **label** -- the hand label's box, across x along.

### Subtype 1: a snake in the wall

| crop | wall | leaves | tracks, where | marks | label | why |
|---|---|---|---|---|---|---|
| ![S02](images/sliding_doors/S02.png) | solid black, 9 px | 2, outlines | 2, in the wall | a white box at one jamb | 9 x 78 px | two pieces overlapping in the middle |
| ![S98](images/sliding_doors/S98.png) | solid black, 14 px | 2, grey outlines | 2 | white boxes at the jambs, a stop | 14 x 199 px | a closet slider, L 14 t |
| ![Q4](images/sliding_doors/Q4.png) | solid grey | 2, outlines | 2, in the wall | white squares at the jambs; a closet | 9 x 96 px | found |

### Subtype 2: a stepped line

No original left: S36, S87 and S113 were taken out on 2026-12-15 (the author: a line from jamb to jamb with a
barely seen step reads as a window). The subtype is drawn by its rule above.

### Subtype 4: symmetric

| crop | wall | leaves | tracks, where | marks | label | why |
|---|---|---|---|---|---|---|
| ![S76](images/sliding_doors/S76.png) | solid black, 13 px | 4: fixed outlines at the jambs, two grey between | 3, mirrored | -- | 13 x 80 px | a bi-parting mirror |
| ![S96](images/sliding_doors/S96.png) | solid black, 9 px | 4, outlines | 2, stepping out and in | a mark in the middle | 9 x 72 px | the steps mirror about the middle |

### Subtype 5: on the face

| crop | wall | leaves | tracks, where | marks | label | why |
|---|---|---|---|---|---|---|
| ![S07](images/sliding_doors/S07.png) | solid black, 6 px | 1, an outline | off the wall, along one face | over the wall past the jamb | 6 x 28 px | the leaf hangs on the face |
| ![S30](images/sliding_doors/S30.png) | solid black, 23 px | 2, outlines | off the wall, stepped | -- | 23 x 71 px | two leaves on the face |
| ![S62](images/sliding_doors/S62.png) | solid black, 10 px | 2, grey bars | off the wall, along the face | -- | 10 x 74 px | as the rows above |
| ![S64](images/sliding_doors/S64.png) | solid grey, 9 px | 1-2, grey | off the wall | -- | 9 x 34 px | as the rows above |
| ![S122](images/sliding_doors/S122.png) | solid black, 8 px | 2, a grey line and a bar | off the wall | a robe's name beside | 8 x 47 px | wardrobe leaves on the face |
| ![S139](images/sliding_doors/S139.png) | solid black, 17 px | 1, an outline | on the face, over the jamb | the gap with one line | 17 x 47 px | as the rows above |
| ![S106](images/sliding_doors/S106.png) | outline, 9 px | 1, a dark outline | on the face | a striped floor | 9 x 104 px | as the rows above |

### Subtype 6: a pocket

| crop | wall | leaves | tracks, where | marks | label | why |
|---|---|---|---|---|---|---|
| ![S93](images/sliding_doors/S93.png) | hatched, 18 px | 2, outlines | into the wall's pocket | a dimension below | 18 x 185 px | the leaves run into the hatched wall |
| ![S91](images/sliding_doors/S91.png) | hatched, 14 px | 1, an outline | out of the hatched wall | -- | 14 x 52 px | as the rows above |
| ![S142](images/sliding_doors/S142.png) | solid black, 12 px | 1, a grey bar | out of the wall | a box at the other jamb | 12 x 52 px | as the rows above |
| ![S47](images/sliding_doors/S47.png) | solid black, 11 px | 2, grey and dark | into the wall at one jamb | -- | 11 x 67 px | the leaves stacked at the pocket |

### Subtype 7: a thin leaf slid open

The author's two real plans of 2026-12-15, both missed by v101.3 (no hand label: shown bare, as sent).

| crop | wall | leaves | tracks, where | marks | label | why |
|---|---|---|---|---|---|---|
| ![T1](images/sliding_doors/T1.png) | solid grey, a few px, tilted | 1, a thin pale grey line | off the axis, beside one jamb's wall end | -- | -- | the leaf ends inside the gap, the rest open |
| ![T2](images/sliding_doors/T2.png) | solid grey, a few px | 1, a thin pale grey line | along one face, past the upper jamb | a room's area beside | -- | as T1 |

## Where the old rules went

| rules | paragraph |
|---|---|
| R61 (the snake, its textures, the jamb squares; the frame withdrawn), R60 (never one bar) | what a sliding door is |
| R61 (not a window, not the stick at a face), R51 and R24 (look-alikes, in the look-alikes' spec) | how it is told from a window |
| R67 (the band of the snake); R64 (the whole gap) replaced by R67; R58 (the leaves) withdrawn by R64 | how it is labelled |

## The recipe

| what | share / value | from |
|---|---|---|
| the subtypes of a sliding door | ~~snake, stepped line, symmetric, on the face, pocket, thin leaf slid open in 0.52, 0.09, 0.05, 0.11, 0.08, 0.15 of the plans, one subtype a plan~~ (replaced 2026-12-17 by the brushes, ADR 0043: one slider brush a wall brush and place, thrown among its row); ~~on the face the leaves past each jamb by 0.0-0.25 of the gap~~ (withdrawn 2026-12-18, ADR 0046); the pocket's slot 0.33-0.67 of the gap long, its leaf pulled out over 0.5-0.85 of the gap; ~~the thin leaf beside the wall's end by 0.15-0.4 of the gap, over 0.5-0.85 of it, 1.5-2.5 px wide at the network's input, grey 120-200, 12.0 px long at least~~ (withdrawn 2026-12-17: a thread) | the originals, 2026-12-10; the author, 2026-12-17 |
| the brushes of a sliding door (ADR 0043, "The brushes in numbers"; tools/training/generator/doors/slide_brushes.py) | wall brushes thin 4-9, middle 9-14, thick 14-28 px; leaves 3-4 px whatever the wall (outline at 4, grey fill at 3); 1 on a face (thin; inner), 2 the snake on two tracks (middle, thick), 3 the stepped line 3-4 px (middle), 4 a leaf slid past the jamb over 0.3-0.6 of the gap (middle), 5 the sunk snake, a band of ~~9-12~~ 7.5-10 px (2026-12-18) in the middle or by a face (thick), 6 the wide outer door, 3-4 leaves on two tracks or symmetric (thick; outer; three tracks out 2026-12-20), 7 the pocket (7 px and more; inner); a grey fill 140-215, by a grey wall 30 levels over it at least; the wall's multiplier thickens the wall alone | the author, 2026-12-17 |
| the snake of a sliding door (R61) | ~~2, 3 or 4 leaves in 0.5, 0.2, 0.3 (a wardrobe 2-4)~~ the leaves and tracks by the brush (a wardrobe 2-4 leaves); each overlapping the next by 0.06-0.15 of a leaf; ~~three tracks in 0.3 of the doors of 3 leaves or more~~ ~~three tracks on the wide door where they fit~~ two tracks only (the author, 2026-12-20); a leaf 3-4 px whatever the wall, ~~a leaf of paper between two tracks~~ half a leaf at most between two tracks, 2026-12-18 (at the network's input); ~~the texture an outline, an outline filled grey, the ink in 0.42, 0.41, 0.17~~ the texture by the leaf (an outline at 4 px, grey at 3, the stepped line's bar in the ink); jamb boxes in 0.5 of the snakes (no wardrobe), 0.6-1.0 of the thickness a side, only where the leaves keep 0.6 of the gap; the frame: none: withdrawn 2026-12-15 | R61; ADR 0043 |

## The audit

`tools/training/generator/doors/evaluate_sliding.py`, run by `tools/training/generator/common/audit_synth.py` on every set (2026-12-15): the picture inside each sliding
door's label, straightened along its wall (the wall's direction read from the wall labels round it), ink being 50
levels under the paper.

| check | rule | limit |
|---|---|---|
| a row of ink along 0.9 of the label or more: a straight line from jamb to jamb | first of all, no window | none |
| ink along 0.9 of the label or more and its middles across the wall within 2 px of the drawing: the whole gap closed by one bar | first of all, no window | none |
| ink in less than half the label's length | first of all, no opening | none |

Measured on the 300 check plans of v101.4 (seed 2; 42 sliding doors): 5 fail (12%), all seen on the crops -- two
pockets (the leaf one line from the slot to the box, one of them between two lines at the faces), a snake on a tilted
wall with its leaves on one line, a snake in an outline wall whose face runs on across the gap, one door of a few px
drawn as a toothed mess. Every case of the stand passes but the pocket. The next build fails here until the
generator is mended.

2026-12-20: the halves pass the first two checks by design (NOT_HALVES in `tools/training/generator/doors/evaluate_sliding.py`; their pixel
of paper may close, the author keeps it): v101.49's 300 check plans, 208 halves, 48 over the straight line and 9 over
the one bar, every other brush none. With the halves' grey at 175 and R62 the 300 plans of seed 2 keep 10 sliding
doors of 476 over a check (6 straight: steps read as a wall's jog, a sunk band by a face, a slid leaf under its
wardrobe's name; 4 empty: hair-thin halves) -- their plans dropped by the audit.

## The ADRs

The forks decided on these doors, each a record of its own (what was chosen, what was rejected); how the doors are
drawn now is this spec.

- [ADR 0025](../../adr/0025-overlapping-slider-read-as-two-windows.md) -- a sliding door whose leaves overlap read as two windows with a wall between. Proposed; no way chosen.
- [ADR 0029](../../adr/0029-gap-labels-take-the-wall-ends.md) -- the labels of a gap took a piece of the wall at each end. Struck 2026-12-21: a gap's label is the gap alone.
- [ADR 0031](../../adr/0031-sliders-cleaned-of-window-looks.md) -- the sliders cleaned of the window looks (2026-12-15) and what it cost. Accepted, a milestone.
- [ADR 0036](../../adr/0036-thin-walls-against-sliders.md) -- thin walls against sliders: a hair line is neither. Proposed; nothing in the generator.
- [ADR 0043](../../adr/0043-wall-brushes-and-window-brushes.md) -- the sliders by their brushes, which a wall's thickness takes, reckoned at design time. Proposed, in the code for the sliders.
- [ADR 0046](../../adr/0046-empty-gap-with-a-letter-read-as-a-sliding-door.md) -- anti-sliders: sliding doors found where there are none (an empty gap with a letter). Proposed; the leaves on a face withdrawn.
- [ADR 0048](../../adr/0048-openings-and-sliders-back-made-it-worse.md) -- openings and sliders drawn again made the model worse (v101.23). Proposed; not closed.
