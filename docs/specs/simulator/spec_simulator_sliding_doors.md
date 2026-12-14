# Sliding doors

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/synth/doors.py`
(`draw_sliding()`), labelled `door-s`. Split from the doors' spec and pressed into paragraphs on 2026-12-09, as the
windows' spec was, the paragraphs confirmed by the author the same day; the rules as they stood:
[archive/spec_simulator_sliding_doors_until_2026-12-09.md](archive/spec_simulator_sliding_doors_until_2026-12-09.md).

## The rules

**What a sliding door is.** A sliding door is a gap in a wall closed by leaves that slide along it: two, three or
four leaves of one length, each on its own track across the wall and each overlapping the next -- the snake; a
door of three leaves or more may run on three tracks. A leaf is an outline, an outline filled grey or with the ink,
one hair line or two. White squares may stand at the jambs, else lines across the wall at the jambs; the faces may
be drawn across the gap as a pale frame, never a dark one (the dark frame withdrawn 2026-12-08). A sliding door is
never one bar in the gap (that is a window or a closed leaf) and never stands in a frame of the windows' ink (that
is a window).

![sliding doors: snakes of two, three and four leaves in every texture, labels blue](images/rule_61.png)

![never one bar in the gap](images/rule_60.png)

**How it is told from a window.** A window's lines run whole from jamb to jamb; a sliding door's leaves are broken
and overlap in the middle, or a stile, a mark, a pocket tells them. Lines at a face with no box and no break are no
sliding door. Look-alikes glued to walls and snakes with no opening are drawn the same way and are not labelled.

![look-alikes glued to walls, not labelled](images/rule_51.png)

**How it is labelled.** The label is a rectangle: along the wall from jamb to jamb (between the jamb squares when
they are drawn), across it the band the snake takes, from the outer edge of one outer track to that of the other,
plus a margin a side, never past the faces. The jamb squares lie outside the label.

![the label: the band of the snake](images/rule_67.png)

**What may cover it.** Nothing: in front of a sliding door, the wardrobe sliders too, on both faces of its wall, a
clearance as long as the gap and 0.6 of its length deep (1.6 thicknesses of the wall at least) is kept free of
furniture, look-alikes and the pieces at windows -- people walk through it and open the wardrobes (R54). Only the
dashed lines of a beam or a cabinet overhead may cross it; the wardrobe's name stands beside the door.

**The details.** Small things the paragraphs above do not name, each a case the model once got wrong:

- No lone leaf: one leaf along the middle of the gap is two parallel lines, a window (R60). A pocket door is no lone
  leaf: its slot in the wall and its box at the other jamb tell it (R60 amended 2026-12-10, subtype 6).
- Each leaf overlaps the next by 0.06-0.15 of a leaf; the leaves go on the tracks 0, 1, 2, 1, 0 on a triple snake (R61).
- The tracks keep 1 px of paper between them and stay off the faces; where three do not fit, two; the leaves are thinned
  till the tracks stay apart, and only on a wall too thin even for hair lines do the tracks stand past the faces (R61).
- Leaves 0.15-0.45 of the thickness (1.5 px at least); grey fills 140-215; two hair lines 2-4 hair widths apart (R61).
- The stile: the box in the middle of the one-line door of subtype 3, 0.25-0.45 of the thickness (3 px at least) (R61).
- The jamb squares: white, outlined in the snake's ink, 0.6-1.0 of the wall's thickness a side; else, in 0.6 of the
  other doors, jamb lines across the wall at the ends (R61).
- The frame: the faces drawn across the gap, pale only, 25-60 levels under the paper of the gap and 40 or more lighter
  than the snake's lightest line, else none; never on the face subtype (R61; the dark frame withdrawn 2026-12-08).
- A wardrobe slider has 2-4 leaves and the wardrobe's name beside it (ROBE, LINEN, W.I.R. ...) (R61).

## The subtypes (from the originals, 2026-12-10)

Read from 93 sliding doors of the labelled real plans (one or two a drawing, 159 drawings); the originals below. Six subtypes, every one drawn but the long multi-panel front (the author: take all); what tells each from the
others:

1. **Snake in the wall.** Two to four leaves, each its own piece, on two or three tracks inside the wall's
   thickness, overlapping in the middle (or by a little at each joint); any texture (R61).
2. **Stepped line.** The leaves drawn as one stroke that steps from one track to the other where they overlap: no
   two separate pieces; two or three leaves, so one or two steps; a hair line or a dark bar. Labelled as the snake.
3. **A straight line with a mark.** One line from jamb to jamb, the leaves told only by a small box, a dot or a
   short tick in the middle (and often boxes at the jambs): the stile of R61, always of hair lines; the middle box at
   least 3 px, past the faces of a thin wall (Q5), never shrunk to a dot. The mark may be two short dark ticks across
   the line instead of the box, the jambs then often bare wall ends (Q7, a row of patio sliders).
4. **Symmetric.** The leaves mirror about the middle: two fixed panels at the jambs and two sliding ones between
   (bi-parting: four leaves on the tracks 0, 1, 1, 0, the middle two meeting), or a long multi-panel front with
   posts. The long front is not drawn: a hair pair with posts across is a window with joints, and drawn as door-s it
   would teach the network the windows' look under two labels (2026-12-10).
5. **On the face.** The leaves hang outside the wall along one face (a barn or surface door), overlapping the wall
   past the jamb; the gap itself empty or with jamb lines. Two leaves, overlapping (one bar off a face is a line, R60),
   2-4 px thick whatever the wall (a leaf, not a share of the wall), outlined, filled or two hair lines, never one
   hair line, 1-3 px off the face, past each jamb by up to a quarter of the gap, on free paper only. Labelled: along
   the gap, across from the far face to the outer edge of the leaves -- the gap and the leaves together, the
   overhang past the jambs outside the label.
6. **Pocket.** One leaf running into the wall: into a pocket, the gap's other end a small box or square. The pocket
   is a slot in the wall beside one jamb, a third to two thirds of the gap long and nearly the wall wide, hollow
   (paper between two lines); the leaf outlined or two hair lines, half the wall wide (never one hair line or a solid
   bar: that is a window), its tail in the slot; only in walls of 7 px and more; at the other jamb a white box.
   Labelled as the snake: along the gap, across the leaf's band; the pocket in the wall is not labelled. R60
   amended: a lone leaf in the gap is still no door, a pocket door shows its pocket and its box.

The face and the pocket fall back to the snake where they find no room. The label (blue on the crops) is the hand
label of the source set: mostly the whole gap face to face, on the face subtype the leaves off the wall, on the
pocket the gap and the leaf in it. Ours is R67, the band of the snake; for the face and the pocket as written above
(the editor's choice of 2026-12-10, after the hand labels; the author: take every subtype). The subtype is one a
plan, as the windows' type.

## The originals

Every real sliding door the subtypes stand on, one row each: its crop with the hand label of the source set (blue),
then the fields the generator draws by. The fields are what is seen, the last column why it is that subtype. The
sample was picked for the review, not drawn at random: the rows say what exists, not how often. A new original is
added as a row; a window that a checkpoint took for a sliding door goes to the last table, against the subtype it
was taken for.

Fields: **wall** -- fill, thickness in px of the 640 px drawing (read from the hand label's short side, which
mostly takes the gap face to face); **leaves** -- how many, how drawn; **tracks, where** -- how many, inside the
wall, off a face or into a pocket; **marks** -- boxes, dots, ticks, squares at the jambs, frames, arrows, the length
in thicknesses; **label** -- the hand label's box, across x along.

### Subtype 1: a snake in the wall

| crop | wall | leaves | tracks, where | marks | label | why |
|---|---|---|---|---|---|---|
| ![S02](images/sliding_doors/S02.png) | solid black, 9 px | 2, outlines | 2, in the wall | a white box at one jamb | 9 x 78 px | two pieces overlapping in the middle |
| ![S06](images/sliding_doors/S06.png) | solid grey, 17 px | 2, hair outlines | 2, in the wall | the faces drawn across the gap as a frame | 17 x 154 px | two leaves overlapping, framed |
| ![S16](images/sliding_doors/S16.png) | outline, 9 px | 2, long thin outlines | 2, in the wall | small rollers at the leaf ends; L 20 t (a patio) | 9 x 185 px | two pieces overlapping |
| ![S126](images/sliding_doors/S126.png) | solid grey, 17 px | 2, outlines | 2, in the wall | the faces across as a frame, a small box at a jamb | 17 x 187 px | as the rows above |
| ![S143](images/sliding_doors/S143.png) | outlined grey, 9 px | 2, outlined grey | 2, in the wall | squares at the jambs and at the overlap | 9 x 144 px | a closet slider |
| ![S150](images/sliding_doors/S150.png) | solid grey, 8 px | 2, outlines | 2, in the wall | white squares at the jambs | 8 x 107 px | as the rows above |
| ![S63](images/sliding_doors/S63.png) | solid black, 15 px | 2, grey outlines | 2, in the wall | -- | 15 x 77 px | as the rows above |
| ![S15](images/sliding_doors/S15.png) | outline, 7 px | 2, grey bars | 2, in the wall | a dashed track line beside; a jamb stub | 7 x 99 px | filled leaves overlapping |
| ![S20](images/sliding_doors/S20.png) | solid black, 5 px | 2: a grey line and a grey bar | 2, in a thin wall | -- | 5 x 60 px | two textures, overlapping |
| ![S84](images/sliding_doors/S84.png) | solid black, 7 px | 2, grey bars | 2, in the wall | -- | 7 x 83 px | as the rows above |
| ![S110](images/sliding_doors/S110.png) | solid black, 12 px | 2: a grey and a dark bar | 2, in the wall | -- | 12 x 69 px | filled leaves of two tones |
| ![S04](images/sliding_doors/S04.png) | solid black, 11 px | 2, hair lines | 2, close | an arrow beside | 11 x 82 px | hair leaves overlapping |
| ![S25](images/sliding_doors/S25.png) | solid black, 9 px | 2, hair pairs | 2, close | an arrow beside | 9 x 102 px | as the rows above |
| ![S49](images/sliding_doors/S49.png) | solid black, 6 px | 2, hair pairs | 2 | a small box at the overlap | 6 x 87 px | as the rows above |
| ![S98](images/sliding_doors/S98.png) | solid black, 14 px | 2, grey outlines | 2 | white boxes at the jambs, a stop | 14 x 199 px | a closet slider, L 14 t |
| ![Q1](images/sliding_doors/Q1.png) | solid black, thin | 2, pale hair outlines | 2, in the wall | a closet; the leaves far paler than the wall | 7 x 107 px | found by v98 only late in its training (the author, 2026-12-10) |
| ![Q2](images/sliding_doors/Q2.png) | solid black, thin | 2, pale hair outlines | 2, in the wall | a closet, as Q1 | 8 x 87 px | as Q1 |
| ![Q3](images/sliding_doors/Q3.png) | solid grey, an outer wall to a tiled patio | 2, outlines | 2, in the wall | white squares at the jambs | 9 x 141 px | v98 called it a window -- the same drawing as Q4, in an outer wall |
| ![Q4](images/sliding_doors/Q4.png) | solid grey | 2, outlines | 2, in the wall | white squares at the jambs; a closet | 9 x 96 px | found |

### Subtype 2: a stepped line

| crop | wall | leaves | tracks, where | marks | label | why |
|---|---|---|---|---|---|---|
| ![S18](images/sliding_doors/S18.png) | solid black, 6 px | one dark stroke | 2, stepping in the middle | squares at the jambs; the outer face across | 6 x 89 px | one stroke steps, no two pieces |
| ![S101](images/sliding_doors/S101.png) | solid black, 15 px | one hair stroke | 2, stepping in the middle | -- | 15 x 184 px | as the rows above |
| ![S36](images/sliding_doors/S36.png) | solid black, 7 px | a grey line and an outlined step | 2 | an arrow beside | 7 x 125 px | the middle leaf a raised step of the line |
| ![S87](images/sliding_doors/S87.png) | solid black, 8 px | one grey stroke | 2, stepping | swing marks of a cabinet below | 8 x 77 px | as the rows above |
| ![S113](images/sliding_doors/S113.png) | solid black, 8 px | one dark stroke | 2, dipping twice | ticks under the steps | 8 x 94 px | three leaves as one stroke |
| ![S151](images/sliding_doors/S151.png) | hatched jambs, 13 px | one hair pair | 2, stepping twice | L 27 t | 13 x 347 px | a long stepped line |

### Subtype 3: a straight line with a mark

| crop | wall | leaves | tracks, where | marks | label | why |
|---|---|---|---|---|---|---|
| ![S08](images/sliding_doors/S08.png) | solid grey, 8 px | a hair pair | 1 | boxes at the jambs and in the middle; "slider" written | 8 x 101 px | the leaves told by the middle box |
| ![S104](images/sliding_doors/S104.png) | solid black, 11 px | a close pair | 1 | small marks at the third points; an arrow | 11 x 92 px | as the rows above |
| ![S132](images/sliding_doors/S132.png) | solid black, 11 px | a close pair | 1 | a dot in the middle | 11 x 105 px | as the rows above |
| ![S38](images/sliding_doors/S38.png) | solid black, 13 px | a close pair | 1-2 | dots at the leaf ends; arrows | 13 x 112 px | as the rows above |
| ![Q5](images/sliding_doors/Q5.png) | solid grey, the wall stops at the boxes | one hair line | 1 | boxes at the jambs and in the middle, wider than the line | 12 x 149 px | found; against Q6 the box in the middle tells it |
| ![Q7](images/sliding_doors/Q7.png) | solid black, thin, piers between the doors | one hair line | 1 | two short dark ticks across the line near the middle; bare wall ends at the jambs; a row of sliders to a deck | 50 x 390 px | v98 found them with difficulty (the author, 2026-12-10); the ticks were not drawn |

### Subtype 4: symmetric

| crop | wall | leaves | tracks, where | marks | label | why |
|---|---|---|---|---|---|---|
| ![S76](images/sliding_doors/S76.png) | solid black, 13 px | 4: fixed outlines at the jambs, two grey between | 3, mirrored | -- | 13 x 80 px | a bi-parting mirror |
| ![S89](images/sliding_doors/S89.png) | solid black, 11 px | 3: dark bars at the jambs, a dark panel between | 2, mirrored | a frame line across | 11 x 74 px | as the rows above |
| ![S96](images/sliding_doors/S96.png) | solid black, 9 px | 4, outlines | 2, stepping out and in | a mark in the middle | 9 x 72 px | the steps mirror about the middle |
| ![S99](images/sliding_doors/S99.png) | outline, 5 px | a long hair pair | 1 | posts across at the panel joints; L 35 t | 5 x 177 px | a long multi-panel front -- reads as a window with joints |
| ![S127](images/sliding_doors/S127.png) | solid grey, 11 px | a long hair band | 1 | posts at the panel joints; L 16 t | 11 x 174 px | as S99 |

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
| ![S103](images/sliding_doors/S103.png) | solid black, 11 px | 1, a hair pair | in the wall, into a pocket | a box at the leaf's end, a square at the other jamb | 11 x 110 px | as the rows above |
| ![S91](images/sliding_doors/S91.png) | hatched, 14 px | 1, an outline | out of the hatched wall | -- | 14 x 52 px | as the rows above |
| ![S142](images/sliding_doors/S142.png) | solid black, 12 px | 1, a grey bar | out of the wall | a box at the other jamb | 12 x 52 px | as the rows above |
| ![S47](images/sliding_doors/S47.png) | solid black, 11 px | 2, grey and dark | into the wall at one jamb | -- | 11 x 67 px | the leaves stacked at the pocket |

### Not sliding doors: windows shown against them

| crop | wall | leaves | tracks, where | marks | label | why |
|---|---|---|---|---|---|---|
| ![Q6](images/sliding_doors/Q6.png) | solid grey | a hair pair | 1 | boxes at the jambs, white squares, none in the middle | 9 x 93 px | a window (type 3), not a sliding door: shown against Q5 |

Q1-Q7: the plans of the viewer pool and of the eye-checked set the author showed with v98; the rest from the
labelled real plans.
Counted over the 93 by eye: snake in the wall about half, stepped line and a line with a mark about a tenth each,
on the face about a tenth, symmetric and pocket a few each. Not a random sample of plans, one door a drawing mostly.

## Where the old rules went

| rules | paragraph |
|---|---|
| R61 (the snake, its textures, the stile, the jamb squares, the pale frame), R60 (never one bar) | what a sliding door is |
| R61 (not a window, not the stick at a face), R51 and R24 (look-alikes, in the look-alikes' spec) | how it is told from a window |
| R67 (the band of the snake); R64 (the whole gap) replaced by R67; R58 (the leaves) withdrawn by R64 | how it is labelled |

## The recipe

| what | share / value | from |
|---|---|---|
| the subtypes of a sliding door | snake, stepped line, a line with a mark, symmetric, on the face, pocket in 0.55, 0.10, 0.10, 0.05, 0.12, 0.08 of the plans, one subtype a plan (provisional: 93 real ones counted by eye, not drawn at random); on the face the leaves past each jamb by 0.0-0.25 of the gap; the pocket's slot 0.33-0.67 of the gap long; the mark two short dark ticks in 0.4 of the doors, a white box otherwise | the originals, 2026-12-10 |
| the snake of a sliding door (R61) | 2, 3 or 4 leaves in 0.5, 0.2, 0.3 (a wardrobe 2-4); each overlapping the next by 0.06-0.15 of a leaf; three tracks in 0.3 of the doors of 3 leaves or more; the texture an outline, an outline filled grey, the ink, one hair line, two hair lines in 0.25, 0.25, 0.1, 0.25, 0.15; the stile (subtype 3) 0.25-0.45 of the thickness across; jamb boxes in 0.5 of the doors (any texture, no wardrobe), 0.6-1.0 of the thickness a side; the frame (both faces drawn across the gap, unlabelled) in 0.35 of the doors, pale only: 25-60 levels under the paper, 40 or more lighter than the snake's lines (the dark frame withdrawn 2026-12-08) | R61 |

## The audit

(none)
