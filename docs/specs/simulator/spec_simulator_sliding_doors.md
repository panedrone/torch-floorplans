# Sliding doors

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/synth/doors.py`
(`draw_sliding()`), labelled `door-s`. Split from the doors' spec and pressed into paragraphs on 2026-12-09, as the
windows' spec was, the paragraphs confirmed by the author the same day; the rules as they stood:
[archive/spec_simulator_sliding_doors_until_2026-12-09.md](archive/spec_simulator_sliding_doors_until_2026-12-09.md).

~~**Switched off from `v101.18`** (`SLIDE_DRAWN = False`, the author, 2026-12-16, by elimination: three vertical
windows of `2_png` went on missing from about e100): the sliding doors are placed and their gaps cut as before, but
nothing is drawn in them and nothing labelled -- no leaves, no frames at the ends. The rules below stand for when they
are drawn again (`tests/test_gaps_off.py`; the openings switched off with them).~~ Drawn and labelled again from `v101.23` (the
author, 2026-12-17: the cause was not in them; the openings with them).

## The rules

**First of all: no sliding door the generator draws looks like a window or an opening, not even nearly** (the
author, 2026-12-15). A look that can be taken for a window is not drawn, however often real plans have it. Seen in
the gap, every sliding door: no straight line runs whole from jamb to jamb (a leaf ending inside the gap, or a shift
across the wall, always tells it); where the leaves close the whole gap, the shift across the wall is a leaf wide at
least; ink in the gap (an empty gap is an opening); no frame across the gap. A thin leaf is a door as long as the eye
reads it on the plan at the network's input (the author: "if the eye tells the meaning, so must the network"): the
thin leaf slid open below. The stepped line keeps: its two
halves on two tracks, a leaf of paper apart, are no window's line. Checked on every set by the audit below.

**What a sliding door is.** A sliding door is a gap in a wall closed by leaves that slide along it: two, three or
four leaves of one length, each on its own track across the wall and each overlapping the next -- the snake; a
door of three leaves or more may run on three tracks. A leaf is an outline, an outline filled grey or with the ink,
never hair lines. White squares may stand at the jambs, else lines across the wall at the jambs. A sliding door is
never one bar in the gap (that is a window or a closed leaf), never two lines from jamb to jamb with small marks, and
never stands in a frame of the faces drawn across the gap (that is a window's drawing).

**How it is told from a window.** A window's lines run whole from jamb to jamb; a sliding door's leaves are broken
and overlap in the middle, or a pocket tells them. Lines at a face with no box and no break are no
sliding door. Look-alikes glued to walls and snakes with no opening are drawn the same way and are not labelled.

**How it is labelled.** The label is a rectangle: along the wall from jamb to jamb (between the jamb squares when
they are drawn), across it the band the snake takes, from the outer edge of one outer track to that of the other,
plus a margin a side, never past the faces. The jamb squares lie outside the label.

**What may cover it.** No furniture: in front of a sliding door, the wardrobe sliders too, on both faces of its wall,
a clearance as long as the gap and 0.6 of its length deep (1.6 thicknesses of the wall at least) is kept free of
furniture, the pieces at windows and the look-alikes, and no other wall or door's swing reaches into it (a sliding door
so blocked is not made, a wardrobe's excepted) -- people walk through it and open the wardrobes (R54; the author,
2026-12-15: "passages for people are blocked neither by fittings nor by any other crazy lines"). Only text and a
watermark may lie there; the wardrobe's name stands beside the door.

**The details.** Small things the paragraphs above do not name, each a case the model once got wrong:

- No lone leaf: one leaf along the middle of the gap is two parallel lines, a window (R60). A pocket door is no lone
  leaf: its slot in the wall and its box at the other jamb tell it (R60 amended 2026-12-10, subtype 6).
- Each leaf overlaps the next by 0.06-0.15 of a leaf; the leaves go on the tracks 0, 1, 2, 1, 0 on a triple snake (R61).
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

1. **Snake in the wall.** Two to four leaves, each its own piece, on two or three tracks inside the wall's
   thickness, overlapping in the middle (or by a little at each joint); any texture (R61).
2. **Stepped line.** The leaves drawn as one stroke that steps from one track to the other where they overlap: no
   two separate pieces; two or three leaves, so one or two steps; a bar a leaf wide in the ink, never a hair line.
   Labelled as the snake.
3. **A straight line with a mark**: withdrawn 2026-12-15, not drawn (a window with a post).
4. **Symmetric.** The leaves mirror about the middle: two fixed panels at the jambs and two sliding ones between
   (bi-parting: four leaves on the tracks 0, 1, 1, 0, the middle two meeting), or a long multi-panel front with
   posts. The long front is not drawn: a hair pair with posts across is a window with joints, and drawn as door-s it
   would teach the network the windows' look under two labels (2026-12-10).
5. **On the face.** The leaves hang outside the wall along one face (a barn or surface door), overlapping the wall
   past the jamb; the gap itself empty or with jamb lines. Two leaves, overlapping (one bar off a face is a line, R60),
   2-4 px thick whatever the wall (3 px at least), outlined or filled, a leaf of paper between the two, 1-3 px off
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

## The stand: what is drawn

Every look kept, drawn by the generator's own `draw_sliding()` in a fixed gap (`tools/stand.py sliding`): bare on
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
| the subtypes of a sliding door | snake, stepped line, symmetric, on the face, pocket, thin leaf slid open in 0.52, 0.09, 0.05, 0.11, 0.08, 0.15 of the plans (the thin leaf 2026-12-15, the others scaled down to make room) (the line with a mark: none: withdrawn 2026-12-15), one subtype a plan (provisional: 93 real ones counted by eye, not drawn at random); on the face the leaves past each jamb by 0.0-0.25 of the gap; the pocket's slot 0.33-0.67 of the gap long, its leaf pulled out over 0.5-0.85 of the gap; the thin leaf beside the wall's end by 0.15-0.4 of the gap, over 0.5-0.85 of it, 1.5-2.5 px wide at the network's input, grey 120-200, 12.0 px long at least | the originals, 2026-12-10; the author's two plans, 2026-12-15 |
| the snake of a sliding door (R61) | 2, 3 or 4 leaves in 0.5, 0.2, 0.3 (a wardrobe 2-4); each overlapping the next by 0.06-0.15 of a leaf; three tracks in 0.3 of the doors of 3 leaves or more; a leaf 3 px at least, a leaf of paper between two tracks, a wall 11 px at least (at the network's input); the texture an outline, an outline filled grey, the ink in 0.42, 0.41, 0.17 (an empty outline under 4 px filled grey; hair lines: none: withdrawn 2026-12-15); jamb boxes in 0.5 of the doors (any texture, no wardrobe), 0.6-1.0 of the thickness a side, only where the leaves keep 0.6 of the gap; the frame: none: withdrawn 2026-12-15 | R61 |

## The audit

`tools/evaluate_sliding.py`, run by `tools/audit_synth.py` on every set (2026-12-15): the picture inside each sliding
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
