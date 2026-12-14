# Windows

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/synth/windows.py`,
checked by `tools/evaluate_windows.py`.

The author, 2026-12-10: windows are of five types, each drawn after its real originals, and nothing else -- "we
switch fantasy off completely". The types were sorted by the author on real windows, one by one (keys A: the
author's own crops; R, G, P: windows of the galleries of both viewers): [The originals](#the-originals). What the
generator draws for every item is fixed by the golden stand (`tests/golden/windows/`). The texts as they stood:
[archive/spec_simulator_windows_until_2026-12-13.md](archive/spec_simulator_windows_until_2026-12-13.md) (with the
pairs real / generator under each type), [...until_2026-12-10](archive/spec_simulator_windows_until_2026-12-10.md),
[...until_2026-12-09](archive/spec_simulator_windows_until_2026-12-09.md).

## What a window is

A window is a gap in a wall across which parallel lines run along the wall; one line is never a window. Its type is
decided first by whether its lines span the wall's thickness at the jambs -- the two faces of the wall go on across
the gap, and the window is "flush" -- or run in a band narrower than the wall; not by the count of lines (R03, R13,
R17, R24: two or three lines that looked like the faces and a middle are a narrow band). A flush window is then told
by its lines: two alone, a middle that differs from the faces, all equal, or symmetric but unequal. A cluster of close
lines much thinner than a thick wall is type 5, whatever stands at the faces.

**Type 1: the faces and a middle that differs from them.** The sill edge and the outer face on the faces of the
wall; between them, about in the centre, a middle of another make: a filled bar (R01, R15, the thick middle line of
R75; rare, and only in a wall framed by dark lines, its faces in the frame's ink as the bar: in a flat grey or a solid
wall a dark bar is a wall's picture, there the knotted line), a hair line with knots of frames and section joints on
it (A9), or a dashed line (G14). A paler middle is no difference: the tone is the scan's and the augmentation's (R46,
G20, R19 are type 3). Labelled face to face over the whole gap.

![type 1, a bar, a knotted line, a dashed line: the generator, approved 2026-12-13, labels red](images/windows/gen_t1.png)

**Type 2: strictly two lines at the faces.** The two faces across the gap and paper between, nothing else. The most
treacherous: it creeps into openings and passes for a wall. Rare, and found only in thin walls -- a wall drawn as one
thick line (A10, A11) or a thin tilted wall (G41, G56); never in a thick wall, never as a white box in a grey or a
black wall. Labelled face to face.

![type 2, two lines at the faces of a thin wall, the middle one pale: the generator, approved 2026-12-13, labels red](images/windows/gen_t2.png)

**Type 3: symmetry -- lines flush with the gap, symmetric about the middle.** Three lines and more, the band flush
with the wall on both faces, and a mirror across the wall's axis. Mostly all alike at an equal step: three, four or
five lines. Joints may cross all the lines -- cells (R18, R42), paired ticks (R30), frame knots over a thin wall,
black blocks at the ends and in the middle that do not span the whole width (G26) -- or there are none. The step may
be unequal: a wide paper gap at each face and a group of lines in the middle (A25, G50), while the lines do not gather
into a cluster much thinner than the wall (that is type 5). Labelled face to face.

![type 3, three and four equal lines, the band as thick as the gap: the generator, approved 2026-12-13, labels red](images/windows/gen_t3.png)

**The band as thick as the gap** is type 3 too, by three signs: its outer lines run flush with the gap (the sill edge
and the outer face); the lines are about equal; joints and frames may be on them. Pressed to one face with paper to
the other (A23, A24), sashes with frame blocks (A15), joints (A13, R24), lines inset from both faces (Q8); equal lines
over a window wider than its thin wall (R22, G63) were not drawn until 2026-12-14; they are now, as a window thicker
than the gap. Labelled face to face, from the sill edge to the outer
face, and along to the widest part of the gap: the network does not leave the sill edge and the outer face out of such
a band.

**Type 4: a band narrower than the gap.** A band of lines of one kind at an equal step, plainly narrower than the
wall, with paper or the wall's ends between it and both faces; it breaks the mirror of type 3 -- off the axis, or with
frame blocks of its own, or with the faces not going on across the gap. The ends of the wall may stand above and below
the band (R36, R39, R17, G57, G60); the band may be a white box with a line or two inside (A14), a frame with joints
(A16, A21). The sill and the outer face are mostly drawn across the gap; the sill may stand out of the face as a box
of hair lines, a little longer than the gap (A14). The band's frame may be sunk into the wall ends, its posts and
boxes in notches of the jambs (R66: A12, R36, R39): then the label runs into the wall ends with it. Labelled as the
band alone, every detail of its own make whole in it (frame blocks, posts, end boxes, joints), the sill and the outer
reveal never, never the whole gap. The label by the recess (the author, 2026-12-11, as the network labels it): a
recess on both sides of the band -- the band alone; a recess on one side only -- from the band's edge at the recess to
the line on the other side that runs flush with the wall's face, the sill in it. The originals are relabelled by the
author by hand; the generator is not brought to the one-sided recess yet.

![type 4, a band, blocks at the jambs, sunk in the wall: the generator, approved 2026-12-13, labels red](images/windows/gen_t4.png)

**Type 5: a cluster** (the author, 2026-12-11). Three signs, all of them: two or three lines of one kind pressed
close, with their frame blocks, posts and joints, that read as one composite thick line -- 3.0 px from line to line
at most at the network's input (R06, G24: about 2.1-2.2); two plainly separate lines are never a cluster, such a
narrow band is type 4; a thick wall (never under the thin limit; its originals 11-24 px); the cluster 0.4 of the
wall's thickness at most. The sill and the outer face may be drawn across the gap or not, the wall's ends may stand
above and below (R03, R13), a sill box may stand off a face (A17, G02, A19, R21, R23), a balcony before it (A19):
never in the label. Labelled as the cluster alone, from jamb to jamb, its blocks, posts and joints whole in it; the
faces and the paper beside it are background. A plan of type 5, as of type 4, has thick outer walls and is never a
dense plan; in a wall too thin for its paper the cluster falls to the equal lines of type 3.

![type 5, two lines, blocks at the jambs, a sill: the generator, approved 2026-12-13, labels red](images/windows/gen_t5.png)

Withdrawn, no real original among the types (2026-12-10, "fantasy off"): bay windows (R72), long bands of shop
fronts (R76). A kind comes back only on the author's originals, as a case of the type they show (so did the sill off
a face, R45, and the sunk frame, R66).

**Thicker than the gap, any type** (the author, 2026-12-14, on the gallery plan `2_png_jpg.rf.a8e43ce...`, T01-T04,
whose outer windows the networks lost: "the subtype is that the window is thicker than the gap"). A window whose
drawing runs past a face of its wall, past one face or past both, always from the face itself (a frame standing off
the face leaves the window as thick as the gap: type 3, the author). Five makes, one a plan:
- a box of hair lines on the face, longer than the gap, past both jambs (as `v103` drew the sill of type 4, now with
  any type, on either side or both), the band in the gap as its type draws it;
- the window's own lines going on past the face at their step, closed across at the jambs;
- a light band filling the gap face to face under the type's lines (its joints crossing it, T01-T04; 55 levels over
  the lightest wall tone at least, none on a plan whose walls are too pale for it, so that the merged lines' measure
  holds) with a thin closed frame on the face, longer than the gap;
- two outlined strips side by side across the wall, together thicker than it, past both faces and a little past the
  jambs, nothing else in the gap (R22);
- two lines past both faces, one a side, nothing on the faces (G63), open or closed across at the jambs.
The part past the face goes out or in; inside, a piece of furniture at the window keeps off it (it is labelled). The
label follows the outline of what stands past the face and then the outline of the gap, face to face: a figure (a T,
a cross) where the box, the frame or the strips run past the jambs (the author: "the label must follow the outline of
the protrusion, then the outline of the gap; so it is figured sometimes"; R22 and G63 were labelled so; the hand
labels of T01-T04, face to face, are amended by it). The checks of one window's label (R45, the window
audit) leave it apart, as the windows of figured gaps. Not on the bar of type 1 (R75), a figured gap (R55), a frame
sunk into the wall ends (R66), a door's sill (R46), the look-alikes of windows, or where it would leave the sheet.

![thicker than the gap, the five makes: the generator, each crop plain and labelled (red); box, lines going on, a light band with a frame, both faces of a type 4, lines going on of a type 2, two strips, two lines open and closed](images/windows/gen_proud.png)

Where windows stand: a window is as long as real ones, two thicknesses of its wall at least (R79, R84); rows of small
windows through short piers (R69, R86); the two ends independent, one may run up to a door, a joint or a wall across
(R52); in a wall under 6 px at the network's input as rarely as on real drawings (7% of the real windows).

Not a window, unlabelled: one line at a face, thin lines at the edge of a gap (a loggia, R56), a line along the
outer face between windows (R69), a balcony (R47), the look-alikes of windows glued to walls (R50, the look-alikes'
spec).

![no window: thin lines at the edge of a gap, loggias](images/rule_56.png) ![no window: a line along the wall between windows](images/rule_69.png)

![no window: balconies](images/rule_47.png)

## How it looks

A window is mostly paper: its lines take less room than the background between them. Its gap is cleared to the paper
from face to face (no floor tone, no grey, no photograph of the chaos mode through it: the background is drawn first,
then the lines; the author, 2026-12-12). Its lines are of one ink a plan, of any darkness, black to 120 levels under
the paper, whatever their wall, and the more difficult the plan the darker, black at the mad end (walls R97, 2026-12-14) (R78; the author, 2026-12-13: "now we can allow any spread, starting from the extreme
case -- black frames or bands; the main thing is not to darken, in the synthetic, the area outside the bands"). What
tells a window from a wall is the light part of its opening (Details, merged lines): the paper between the lines is
never darkened by the drawing; a sheet darkened, faded or greyed as a whole is the augmentation's (ADR 0008). The lines
keep 1-2 px of clean paper between them, as the real ones (the median 1.5-2 px). No window disappears or loses lines
for the sake of technical neatness: a band is planned with the lines that keep their paper at the sheet's largest
scale, two at least; grey or black mush in a gap is never a window (R77).

![any ink, the paper between the lines kept: five dark lines, a pale window, a dense one drawn again pale for the light part of its opening: the generator, approved 2026-12-13, labels red](images/windows/gen_look.png)

**Never paler than nature** (the author, 2026-12-10). A window's lines stand off its background no less than the real
windows' do, as the network sees them: no window paler than the palest real one, and at every level of contrast no
larger share of windows under it than in the real drawings (0.6% of the windows under 25 levels, 3% under 40, 8%
under 60). The tones of this spec are as seen at the network's input (ADR 0014): a thin line loses some of its tone in
the resample, so the generator draws it deep enough to keep the seen one.

## What may cover it

Anything may stand right against a window, on either side: furniture inside (a counter, a bed, a toilet right under
it, of any size), a table, a bench, a planter or steps pressed to the outer face, in half of the plans (`P_AT_WIN`
0.5; in the others the pieces keep the zone of R12 away from it). Nothing is drawn over the window itself: its gap
stays free.

## Details

- The joints, knots and frame blocks of a window are inside its label.
- Merged lines (the author, 2026-12-11; 2026-12-13: "we take the mean over the opening, then from that mean the mean
  of the light part"; the same for all five types). Every window, the bar of type 1 and the cluster of type 5 too, is
  plainly lighter than the wall beside it: across the gap from face to face, the mean of the points lighter than the
  profile's own mean stands at least 40 levels (R14's margin) over the same measure across the wall's body beside the
  gap. A solid grey window has no light part and is never drawn; a window of light and dark -- its lines of any
  darkness, a dark frame too -- is (the 1_png plan: about 239 over the pale window over the kitchen, about 165 over
  the framed wall beside it). Every profile is the median of the middle three fifths of its stretch, measured on the
  finished drawing as the sheet makes it; the wall's measure is the darkest of its stretches a thickness long, a
  quarter, one and two thicknesses off either jamb, on the wall and clear of other cuts (a sunk frame, R66, a figured
  niche, R55). A window that breaks it is drawn with all its lines in one paler ink, as a pale window, lightened to
  the margin (at most 40 levels under the paper); its lines, type and label as they were. A sliding door is measured
  the same way (its spec, Its ink).
- The whole opening lighter than the wall (the author, 2026-12-14: "the cases where the mean brightness of the window
  over the whole area of the gap is lower than the intensity of the walls that form the gap are to be banned too";
  "not only lower: even the same is not allowed"; for windows, sliding doors and openings, no margin, handled as the
  rule above). Besides the light part, the plain mean of the whole profile across the gap, lines and paper together,
  stands over the plain mean across the wall's body beside it -- the lightest of the stretches measured above; equal
  breaks it. A window that breaks it is drawn paler as above, a sliding door with thinner leaves, an opening becomes
  wall.

  ![A real wall: a dark grey framed stretch between lighter stretches of the same wall](images/windows/dark_stretch_real.png) ![The prediction of v121: a window over it](images/windows/dark_stretch_predicted.png)

  *What it fights (the author, 2026-12-14): a stretch of wall darker than the wall on either side of it, taken for a
  window; left the real drawing, right the window predicted over it.*
- A pale window: its lines 30-62 levels under the paper, dense (3.2 px from line to line at the network's input),
  often merged into a light band; any type, two lines too. A light band is the real look of a pale window (The
  originals: pale windows; 205 of the 1573 straight real windows, in 59 of 253 plans; 27% of the windows of walls
  under 10 px at the network's input, 16% of 10-16 px, 6% of thicker).
- A window's lines stand 2 px from line to line at the network's input at least, as the dense real ones (The
  originals: dense windows of thin walls), at the largest scale the sheet may take (LONG_MAX and R28; the sheet is
  never blown past them for a window); two lines where three do not fit (type 2), never fewer. A type 4 band, and the
  cluster of type 5, is never narrower than its lines' step at that scale; with no room for that, the equal lines.
- Types 4 and 5 are never in a thin wall (under the thin limit at the network's input): no room for a sill and a
  reveal besides the window; their plans draw the windows of thin walls as type 3 (or type 2). Their plans always have
  thick outer walls and are never dense; the type of the plan is drawn first, then its walls. The originals of type 4
  sit in walls of 18-26 px at the network's input (the hatched about 37), against 9-13 of type 3.
- A type 4 band between faces drawn across the gap whose gaps, the faces included, are all within one and a half of
  each other reads as equal lines flush: drawn and labelled as type 3. A band pressed to a face whose outer lines run
  flush with the gap is type 3 (A23, A24). The type is decided once, from what is drawn (`window_type()`), and
  recorded per window.
- Type 2 keeps less paper than the other types: its two lines stand as close as on the real thin walls (G41, G56),
  straight or tilted. It is never drawn in a wall thicker than a real thin wall.
- Joints across the lines (R48, R80): in type 1 as knots on the middle, in type 3 across all the lines (or blocks not
  over the whole width), in types 4 and 5 across the band; a box at a joint comes as a pair, the two sash ends (Q8:
  one box in the middle of a hair line was the mark of a sliding door); a filled box never runs from face to face --
  across a band as thick as the gap it is outlined, a filled post across the whole gap being a pier of the wall (A7);
  each section 1.5 wall thicknesses long at least, a box at most a quarter of its section.
- A long window is assembled: in a drawing that draws joints, their number follows the length -- sections of one
  length per drawing, 4-10 wall thicknesses, about 7 (P479, R30: about 4; P302, R27, R71, R40, P482: about 7; G17:
  about 10); a short window has none. Half of the drawings draw no joints, long windows included (P111, G33, P376,
  P427).
- A window's lines stand on the pixels of the network's input: each line of a straight window covers whole pixels
  there, never half of two (a 1 px line between two pixels is seen at half its tone). A tilted wall, a turned sheet
  (R91) and a big sheet (R94) keep their lines as drawn.
- Frame blocks at the ends of a type 4 band may be outlined boxes, paper inside, about as long as the band is wide.
- A type 4 band is 3 px wide at least: two lines pressed together at a face would read as one line (R45).
- No run of thin parallel lines outside a gap: a hollow wall would be the window's picture under another answer (R45).
- The gap of a window may be figured, its jambs splayed or stepped (R55, the walls' spec), in the plans of type 4
  alone: its lines span the narrow part (R17, G57, G60).
- One end of a window may run flush to a corner or a joined partition, with no wall piece there; a balcony door
  beside a window through a post thinner than any pier, the post no labelled wall (R52).
- A short pier between two windows is a wall, each window labelled up to its own jamb; rows of 2-4 small windows
  through such piers (R69, R86). A pier may be as long as a small window, up to 3 thicknesses (the 1_png plan).
- A line or two along the outer face, running past the piers from window to window, is background (R69).
- A loggia: a long empty gap in a thick outer wall with 1-3 hair lines along one face, or a solid stroke there that
  is a wall; neither is a window (R56).
- A balcony: an outline off the outer face of a window or a door, single or double, sometimes with a cross corner to
  corner, in the windows' ink, unlabelled; a way out drawn as window lines only, with no leaf, is a window (R47).

## The originals

Every real window the types stand on, one row each: its crop with the label (red), then the fields the generator
draws by; the last column why it is that type. The wall's thickness is in px at the network's input; "author's crop"
has no scale. The sample was picked for the review, not drawn at random: the rows say what exists, not how often. A
new original is added as a row. Each crop is a pair, the original on the left, where its source was at hand.

Fields: **wall** -- fill, thickness; **lines** -- how many along the gap, their step, where across the wall;
**faces** -- whether the wall's faces go on across the gap as lines; **details** -- the middle, joints, ends, frame
blocks, sill, sunk frame, figured jambs, the length in thicknesses; **label** -- what the red box takes.

### Type 1: the faces and a middle that differs from them

| crop | wall | lines | faces | details | label | why type 1 |
|---|---|---|---|---|---|---|
| ![A6](images/windows/A6.png) | solid black; author's crop | 3: the faces and a hair middle | yes, they are the outer lines | the middle ends in small knots at the jambs | face to face | the middle is of another make (knotted) than the faces |
| ![A9](images/windows/A9.png) | grey, a scan; author's crop | 3: the faces and a dark middle | yes | three knots of frames on the middle line | face to face | a knotted middle between plain faces |
| ![G14](images/windows/G14.png) | solid black, 11 px | 3: the faces and a dashed middle | yes | one post across the whole width in the middle; L 4.5 t | face to face | the dashed middle differs from the solid faces |
| ![R01](images/windows/R01.png) | two-line outline, 9 px | the faces and a dark bar | yes | the bar a close dark pair, as wide as a third of the wall; L 8 t | face to face | the bar (R75) differs from the hair faces |
| ![R15](images/windows/R15.png) | two-line outline, 11 px | the faces and a dark bar | yes | as R01, the same drawing family; L 5 t | face to face | the bar differs from the faces |

### Type 2: two lines at the gap's edges

| crop | wall | lines | faces | details | label | why type 2 |
|---|---|---|---|---|---|---|
| ![A10](images/windows/A10.png) | solid black, thin; author's crop | 2, at the faces | they are the two lines | paper between, nothing else | face to face | two lines only, in a thin wall |
| ![A11](images/windows/A11.png) | solid black, thin; author's crop | 2, grey, at the faces | they are the two lines | long, no joint | face to face | two lines only, in a thin wall |
| ![G41](images/windows/G41.png) | solid black, thin, tilted | 2, at the faces | they are the two lines | a tilted wall | face to face | two lines only; type 2 lives in thin walls, tilted ones included |
| ![G56](images/windows/G56.png) | solid black, thin, tilted | 2, at the faces | they are the two lines | a tilted wall | face to face | as G41 |

### Type 3: a mirror -- equal lines face to face

| crop | wall | lines | faces | details | label | why type 3 |
|---|---|---|---|---|---|---|
| ![A7](images/windows/A7.png) | a hair outline, thin; author's crop | 3, equal step, flush | they are the outer lines | a filled post across the band: a pier of the wall, the edge of two gaps | face to face, two windows, each from the post's face to its other end (the left one's end out of the crop) | equal lines and equal gaps over the whole wall |
| ![A8](images/windows/A8.png) | solid black, a blurred scan; author's crop | 3, equal, flush | yes | blur merges the lines into a grey band | face to face | the same lines at the same step, a mirror about the axis |
| ![R46](images/windows/R46.png) | solid grey, 16 px | 3, equal, flush | yes | short, L 4 t | face to face | the faces and one middle line of the same make, equal gaps |
| ![R08](images/windows/R08.png) | solid black, 13 px | 4, equal, flush | yes | L 6.5 t | face to face | four equal lines, a mirror |
| ![G04](images/windows/G04.png) | solid black, 12 px | 3, equal, flush | yes | the middle a little greyer, the same width; L 8 t | face to face | a middle of the same make, equal gaps |
| ![G18](images/windows/G18.png) | solid black, 12 px | 3, equal, flush | yes | as G04, the same drawing; L 8 t | face to face | as G04 |
| ![R11](images/windows/R11.png) | two-line outline, 7 px | 3-4, dense, flush | yes | a grey band between the faces, the lines one px apart; L 13 t | face to face | lines of one make filling the wall evenly |
| ![G20](images/windows/G20.png) | solid black, 17 px | 3, equal, flush | yes | a line across each end (the frame); L 9 t, no joint | face to face | equal lines; the ends do not break the mirror |
| ![R19](images/windows/R19.png) | solid black, 17 px | 3, equal, flush | yes | lines across the ends; L 13 t, no joint | face to face | as G20 |
| ![R26](images/windows/R26.png) | solid black, 6 px | 3, dense, flush | yes | dark blocks at both ends | face to face | equal lines; the blocks are the frame's, at the ends |
| ![R18](images/windows/R18.png) | solid grey, 13 px | 3, equal, flush | yes | 2 joints across the whole width, sections of 2 t; L 6.5 t | face to face | equal lines, joints across all of them |
| ![R42](images/windows/R42.png) | solid grey, 14 px | 4, equal, flush | yes | 2 joints across the whole width; L 6 t | face to face | four equal lines, joints across |
| ![G51](images/windows/G51.png) | solid black, 11 px | 3, equal, flush | yes | the middle drawn darker, the same width; L 9 t | face to face | tone is no difference (the augmentation's): a mirror |
| ![G61](images/windows/G61.png) | solid black, 12 px | 3, equal, flush | yes | L 8 t | face to face | equal lines, equal gaps |
| ![R30](images/windows/R30.png) | solid grey, 11 px | 4-5, equal, flush | yes | 2 joints: a single bar and a close pair, sections about 4.5 t; L 14 t | face to face | equal lines over the whole wall, joints across |
| ![G26](images/windows/G26.png) | solid black, 6 px | 3, equal, flush | yes | black blocks at the ends and at a middle joint; L 13 t | face to face | equal lines; blocks across do not break the mirror |
| ![P249](images/windows/P249.png) | solid black, 7 px, a tiled room | 3, dense, flush | yes | L 13 t, no joint | face to face | equal lines face to face |
| ![P253](images/windows/P253.png) | solid black, 7 px | 3, dense, flush | yes | the same drawing as P249; L 7 t | face to face | as P249 |

The uneven variant: a mirror about the axis whose gaps are not equal.

| crop | wall | lines | faces | details | label | why type 3 (uneven) |
|---|---|---|---|---|---|---|
| ![A25](images/windows/A25.png) | solid grey; author's crop | 4: a close pair at each face | yes | wide paper in the middle | face to face | the two halves mirror each other; the gaps differ, so not the equal lines |
| ![G50](images/windows/G50.png) | solid grey, 9 px | 5: the faces and a close inner group | yes | wide paper between the faces and the group; L 11 t | face to face | a mirror with unequal gaps |

The band as thick as the gap: the outer lines flush with the gap, the lines about equal, joints and frames allowed.
Each crop is a pair, the window without a label on the left (a red frame hides the lines under it), with it on the
right.

| crop | wall | lines | faces | details | label | why type 3 (the band as thick as the gap) |
|---|---|---|---|---|---|---|
| ![A15](images/windows/A15.png) | solid black, blurred; author's crop | 2-3, a band | no | three filled sashes in a row, frame blocks between | face to face: the sill edge to the outer face | three sashes across the whole wall |
| ![A23](images/windows/A23.png) | solid grey; author's crop | 2, pressed to the outer face | yes | long, no joint | face to face: the sill edge to the outer face | the band pressed to the outer face, paper to the other |
| ![R24](images/windows/R24.png) | solid grey, 13 px | 2, a band at a face | no | two joints | face to face: the sill edge to the outer face | the band at a face, nearly the wall's thickness |
| ![A13](images/windows/A13.png) | solid grey; author's crop | 2-3, a band | yes | a frame with two joints (posts) | face to face: the sill edge to the outer face | the band fills the wall between the faces |
| ![A24](images/windows/A24.png) | solid black; author's crop | 2, pressed to a face | yes | a frame with a joint | face to face: the sill edge to the outer face | as A23 |
| ![R22](images/windows/R22.png) | solid black, 5 px | 2, a box wider than the wall | -- | the window sticks out of the thin wall | face to face, the box out of the wall in it | equal lines over the whole box; wider than its thin wall: drawn since 2026-12-14 as thicker than the gap |
| ![G63](images/windows/G63.png) | solid black, 6 px | 2, wider than the wall | -- | a blurred band standing out of a thin wall | face to face: all four lines | equal lines over the whole window; wider than its thin wall: drawn since 2026-12-14 as thicker than the gap |
| ![Q8](images/windows/Q8.png) | grey, framed, 7 px; outer wall | 2, pale (about 110-150), 3 px apart, a band in the middle | no | a pale strip (about 200) off the outer face; three sections, a pair of white boxes at each joint, boxes at the jambs; L 12 t | face to face (the hand label) | two lines inset from both faces; `v101` called it door-s: the boxes in pairs at the joints, not one in the middle |

### Type 4: a band narrower than the wall

| crop | wall | lines | faces | details | label | why type 4 |
|---|---|---|---|---|---|---|
| ![A12](images/windows/A12.png) | solid grey; author's crop | 2, a band in the middle | no | the frame sunk into the wall ends: box and post at each end (R66) | the band with its sunk frame | its outer lines inside the wall, not flush with the gap |
| ![A14](images/windows/A14.png) | grey, a scan; author's crop | 2, a band at the inner face | yes | the sill a box out of the face (R45) | the band | its outer lines not flush with the gap |
| ![A16](images/windows/A16.png) | solid black; author's crop | 2, a band at the outer face | yes | small dark knots on the band | the band | its outer lines not flush with the gap |
| ![A21](images/windows/A21.png) | solid black; author's crop | 2, a band | yes | lines across the ends | the band | paper between the band and a face; the outer lines not flush with the gap |
| ![R36](images/windows/R36.png) | solid grey, 25 px | 2, the band most of the wall | no | the frame sunk into the wall ends | the band with its sunk frame | the band inside the wall ends; the outer lines not flush with the gap |
| ![R39](images/windows/R39.png) | solid grey, 26 px | 2, a wide band | no | the frame sunk into the wall ends; short | the band with its sunk frame | as R36 |
| ![R17](images/windows/R17.png) | hatched, about 37 px | 2, a band | no | figured jambs: the reveals splayed (R55) | the band | the band far narrower than the wall, in a niche |
| ![G57](images/windows/G57.png) | hatched, about 37 px | 2, a band | no | figured jambs, splayed | the band | as R17 |
| ![G60](images/windows/G60.png) | hatched, about 37 px | 2, a band | no | figured jambs, splayed; short | the band | as R17 |

### Type 5: a cluster much thinner than a thick wall

| crop | wall | lines | faces | details | label | why type 5 |
|---|---|---|---|---|---|---|
| ![A20](images/windows/A20.png) | solid black; author's crop | 2, a band | yes | a frame with a joint | the cluster, from jamb to jamb | a frame with a joint, much thinner than the wall; the face and the sill box line outside it |
| ![A22](images/windows/A22.png) | solid black; author's crop | 2, a band in the middle | yes | a line or two inside the band, ends | the cluster, from jamb to jamb | a box with a line or two inside, much thinner than the wall |
| ![P234](images/windows/P234.png) | solid grey, a scan, 11 px | 3, a close triple in the middle | yes | short | the cluster, from jamb to jamb | a close triple, much thinner than the wall |
| ![R06](images/windows/R06.png) | outlined grey, 19 px | 2, a glass pair in the middle | yes | frame blocks at the ends | the cluster, from jamb to jamb | a glass pair with frame blocks between faces that go on |
| ![G24](images/windows/G24.png) | outlined grey, 18 px | 2, a glass pair | yes | frame blocks at the ends | the cluster, from jamb to jamb | as R06 |
| ![G02](images/windows/G02.png) | solid black, 19 px | 2, a glass pair | yes | frame blocks at the ends and a post in the middle; a balcony | the cluster, from jamb to jamb | a glass pair with frame blocks and a post; the sill box off the face outside it |
| ![A17](images/windows/A17.png) | outlined grey; author's crop | 2, a band | yes | a post in the middle; the sill a box below, longer than the gap | the cluster, from jamb to jamb | a frame with a post, much thinner than the wall; the sill box outside it |
| ![A18](images/windows/A18.png) | outlined grey; author's crop | 2, a band | yes | a joint (post) in the middle | the cluster, from jamb to jamb | a frame with a post; the sill line outside it |
| ![R03](images/windows/R03.png) | outlined grey, 24 px | 2, a band | no: the wall's ends run above and below | a frame with a double post in the middle, ends; L 11 t of its band | the cluster, from jamb to jamb | a glass pair with a frame and a double post, the wall ends above and below |
| ![R13](images/windows/R13.png) | outlined grey, 24 px | 2, a band | no | as R03, the same drawing family | the cluster, from jamb to jamb | as R03 |
| ![A19](images/windows/A19.png) | solid black; author's crop | 2, a band | yes | a joint; the sill box below; a balcony outline with a cross | the cluster, from jamb to jamb | a frame with blocks and a joint, much thinner than the wall; the outer face, the sill box and the balcony outside it |
| ![R23](images/windows/R23.png) | solid black, 16 px | 2, a band | yes | frame boxes at the ends; the sill a box out of both faces | the cluster, from jamb to jamb | a glass pair with frame boxes, much thinner than the wall; the outer face and the sill box outside it |
| ![R21](images/windows/R21.png) | solid black, a scan, 15 px | 2, a band at the outer face | yes | the sill a box out of the inner face | the cluster, from jamb to jamb | two strips at the outer face, much thinner than the wall; the sill box in the wall outside it |

### Dense windows of thin walls (types 1-3)

Picked from the 306 straight real windows (on 103 plans) whose label is under 10 px across at the network's input,
with three lines and more at most 3 px from line to line and dark (more than 65 levels under the paper of the gap):
D01 from the 2_png plan, the rest one a plan at random. They are the most common real window: 53% of the straight real
windows have a label under 10 px there; of those, 66% have three lines and more in walls of 6-10 px, the step a median
of 3 px, its 10th percentile 2 px. Measured at the network's input: **wall** its darkest; **label** across; **lines**
how many, the step.

| crop | wall | label | lines | depth | label as | why dense |
|---|---|---|---|---|---|---|
| ![D01](images/windows/D01.png) | grey (darkest 39) | 8 px | 3, step 2.5 px | 103 | face to face | 3 lines in 8 px, about 1 px of paper between them |
| ![D02](images/windows/D02.png) | black | 5 px | 3, step 2.0 px | 137 | face to face | 3 lines in 5 px, about 1 px of paper between them |
| ![D03](images/windows/D03.png) | black | 8 px | 3, step 3.0 px | 95 | face to face | 3 lines in 8 px, about 1 px of paper between them |
| ![D04](images/windows/D04.png) | grey (darkest 78) | 7 px | 3, step 2.5 px | 117 | face to face | 3 lines in 7 px, about 1 px of paper between them |
| ![D05](images/windows/D05.png) | grey (darkest 40) | 8 px | 4, step 2.0 px | 120 | face to face | 4 lines in 8 px, about 1 px of paper between them |
| ![D06](images/windows/D06.png) | grey (darkest 46) | 8 px | 4, step 2.0 px | 86 | face to face | 4 lines in 8 px, about 1 px of paper between them |
| ![D07](images/windows/D07.png) | black | 7 px | 3, step 3.0 px | 124 | face to face | 3 lines in 7 px, about 1 px of paper between them |
| ![D08](images/windows/D08.png) | black | 6 px | 3, step 2.0 px | 166 | face to face | 3 lines in 6 px, about 1 px of paper between them |
| ![D09](images/windows/D09.png) | black | 7 px | 3, step 3.0 px | 99 | face to face | 3 lines in 7 px, about 1 px of paper between them |
| ![D10](images/windows/D10.png) | black | 8 px | 3, step 2.5 px | 104 | face to face | 3 lines in 8 px, about 1 px of paper between them |

### Pale windows (any type)

Picked from the 205 straight real windows whose lines stand less than 65 levels under the paper of their gap, one a
plan, at random (L01-L10), and two of the 1_png plan (L11, L12). Measured at the network's input: **wall** the
thickness, its darkest; **lines** how many, the step; **depth** the lines under the paper of the gap.

| crop | wall | lines | depth | details | label | why pale |
|---|---|---|---|---|---|---|
| ![L01](images/windows/L01.png) | black (darkest 0), 11.2 px | 2, step 4.8 px | 63 | a light band with a darker sash in it | as its type | lines 182 levels paler than the wall's darkest, 63 under the paper |
| ![L02](images/windows/L02.png) | black (darkest 3), 9.6 px | 3, step 3.2 px | 33 | a light band, lines barely seen | as its type | lines 202 levels paler than the wall's darkest, 33 under the paper |
| ![L03](images/windows/L03.png) | grey (darkest 48), 14.4 px | 3, step 4.8 px | 59 | the faces and a pale middle | as its type | lines 132 levels paler than the wall's darkest, 59 under the paper |
| ![L04](images/windows/L04.png) | black (darkest 0), 12.8 px | 3, step 4.4 px | 44 | a light grey band with dark frame blocks | as its type | lines 158 levels paler than the wall's darkest, 44 under the paper |
| ![L05](images/windows/L05.png) | black (darkest 0), 14.4 px | 4, step 3.2 px | 53 | a light band, four lines merged | as its type | lines 202 levels paler than the wall's darkest, 53 under the paper |
| ![L06](images/windows/L06.png) | black (darkest 0), 9.6 px | 3, step 4.0 px | 36 | a light band in a thin black wall | as its type | lines 202 levels paler than the wall's darkest, 36 under the paper |
| ![L07](images/windows/L07.png) | grey (darkest 86), 17.6 px | 4, step 6.4 px | 62 | faces and a middle pair, grey framed wall | as its type | lines 104 levels paler than the wall's darkest, 62 under the paper |
| ![L08](images/windows/L08.png) | black (darkest 1), 9.6 px | 3, step 3.2 px | 65 | three pale lines | as its type | lines 184 levels paler than the wall's darkest, 65 under the paper |
| ![L09](images/windows/L09.png) | black (darkest 4), 9.6 px | 3, step 3.2 px | 18 | a light band, the lines all but gone | as its type | lines 213 levels paler than the wall's darkest, 18 under the paper |
| ![L10](images/windows/L10.png) | grey (darkest 68), 16.0 px | 5, step 3.2 px | 60 | five dense pale lines | as its type | lines 110 levels paler than the wall's darkest, 60 under the paper |
| ![L11](images/windows/L11.png) | grey (darkest 67), 17.6 px | 3, step 6.8 px | 65 | the pale window by the pier the networks call window | as its type | lines 106 levels paler than the wall's darkest, 65 under the paper |
| ![L12](images/windows/L12.png) | grey (darkest 46), 12.8 px | 3, step 4.8 px | 79 | pale lines with knots, grey framed wall | as its type | lines 129 levels paler than the wall's darkest, 79 under the paper |

### Thicker than the gap (any type)

The four outer windows of the gallery plan `2_png_jpg.rf.a8e43ce...` (640 x 640, crops x5) that the weights of
`v113` lost (2026-12-14); each crop a pair, plain on the left, its hand label (red) on the right. Fields as for the types.

| crop | wall | lines | faces | details | label | why thicker than the gap |
|---|---|---|---|---|---|---|
| ![T01](images/windows/T01.png) | grey with a dark outline, 8 px | a light band face to face, joints across it | yes | a thin closed frame off the outer face, longer than the gap, past both jambs | face to face, the frame out (by hand; the label of the generator takes it) | the frame runs 4 px past the outer face |
| ![T02](images/windows/T02.png) | grey with a dark outline, 6 px | a light band face to face, joints across it | yes | a thin line off the inner face along the whole window, past the jambs | face to face, the line out (by hand; the label of the generator takes it) | the drawing runs 5 px past the inner face |
| ![T03](images/windows/T03.png) | grey with a dark outline, 7 px | a light band face to face, joints across it | yes | the frame pressed to the face | face to face | the same make, the frame on the face |
| ![T04](images/windows/T04.png) | grey with a dark outline, 7 px | a light band face to face, joints across it | yes | a short window of a WC, the frame pressed to the face | face to face | the same make, the frame on the face |

## Where the old rules went

The code and the other specs cite the numbers of ADR 0006; their old texts are in the archive (linked above).

| rules | now |
|---|---|
| R45 (the band of lines), R82 (never one line) | the five types |
| R48, R80 (mullions) | the joints; Details |
| R79, R84 (the length), R86 (rows of small windows, windows in thin walls), R52 (the ends), R69 (piers, a line along the face) | where windows stand; Details |
| R77, R78, R81, R83 (mostly paper, the ink, the paper between the lines, the background) | how it looks; merged lines |
| R56 (lines at a gap's edge), R47 (balconies), R50 (glued look-alikes) | what a window is; Details |
| R75 (one thick line) | the middle bar of type 1, and its knots |
| R66 (sunk) | the frame sunk into the wall ends, type 4 |
| the sill line of R45 | the sill box of types 4 and 5 |
| R72 (bays), R76 (long bands) | withdrawn 2026-12-10 |
| R20 | withdrawn by R59 |

## The recipe

| what | share / value | from |
|---|---|---|
| window types (R45) | type 1, 2, 3, 4, 5 in 0.08, 0.05, 0.41, 0.22, 0.24 of the windows drawn (2026-12-11: type 5 out of type 4 and out of type 3 with the wide paper at the faces, their sum split as their originals, nine and ten), the plans picked in the same shares and those of types 4 and 5 with thick outer walls (2026-12-10: of the windows, not the plans; provisional, 2026-12-10: the 39 gallery windows the author sorted, 3, 2, 17 and 17 of them; that sample was picked for the review, not drawn at random); type 1's middle a bar, a hair line with knots, a dashed line in 0.2, 0.4, 0.4 (R01 and R15 one drawing, A6 and A9 two, G14 one; the bar withdrawn and back 2026-12-10, was a half), the dashes 0.6 of the thickness long with gaps of 0.3; type 2 only in a wall under the thin limit of the row below, else drawn as type 3; type 3 of 3, 4, 5 lines in 0.56, 0.33, 0.11 (ten, six and two of its originals); type 4 a band of 2 or 3 lines in 0.65, 0.35, its width 0.2-0.6 of the thickness (its originals, R39 alone wider; was fifteen hundredths to the whole) (never past the room between the faces), pressed to a face in 0.56 of the plans (was four tenths), else, where the faces go on and no frame blocks are drawn, off the axis 0.3-0.9 of the way to a face (the mirror of type 3 broken; was always pressed there), a pressed band 5 px and 0.2 of the thickness wide at least -- with the faces drawn across the gap a pressed band is the band as thick as the gap, drawn as it is, recorded and labelled as type 3 face to face (2026-12-11: 13 of the 31 originals of type 4 went there, three quarters of the plans with the faces times the share pressed), the faces across the gap in 0.75 of the plans (twenty-two of its thirty originals; was a half), lines across the ends in 0.5 of the plans of types 3, 4 and 5, frame blocks at the ends in 0.3, outlined boxes in 0.5 of those; type 5 a cluster of two or three lines in 0.7, 0.3 (nine and four of its thirteen originals), about the middle, the paper at each face 2.0-3.0 of its steps wide, a cluster recorded as type 5 when 0.4 of the thickness wide at most in a wall not thin (any band so drawn, type 4's too, not sunk) and its lines 3.0 px apart at most at the network's input, drawn so (two plainly separate lines are never a cluster, 2026-12-11), the faces across the gap in 0.85 of its plans (eleven of thirteen), frame blocks at its ends in 0.55 (seven of thirteen), on a wall too thin for its paper the equal lines (type 3 with the wide paper at the faces no longer drawn: its clusters are type 5); a type 4 band between drawn faces with its gaps within 1.5 of each other is type 3 | the real windows, 2026-12-10 |
| windows with ends of their own (R52) | 0.25 of the windows of the outer walls flush with a joint at one end; 0.15 with a balcony door on one side through a post 0.15-0.6 thicknesses | R52 |
| windows sunk into the wall (R66) | type 4: 0.15 of its plans (four of its thirty originals: A12, R24, R36, R39; R24 type 3 since 2026-12-10, a sunk band pressed to a drawn face is type 3 as well), the frame 0.5-1.0 of the thickness into each wall end, labelled with it | R66, the real windows, 2026-12-10 |
| windows with mullions (R48) | 0.5 of the plans (13 of the 24 drawings with long windows): the joints by the length, a section of 4.0-10.0 wall thicknesses drawn per plan, as many joints as the window holds sections less one (none under one and a half sections); a pair of small boxes across the band in 0.5 of those plans (the two sash ends side by side, never one box: since 2026-12-10), filled in 0.5 of those (outlined where the band runs from face to face: A7, a pier, 2026-12-11), else two close lines | R48, the real windows, 2026-12-10; the pairs: Q8 |
| window lines against their wall and paper (R78-R83) | a window only in a wall 4.0 px thick at least; the lines 120.0 levels under the paper of the gap at least (as drawn, deep enough that the dark windows are seen as the real ones); the gap 2.0 wall thicknesses long at least; mullion sections 1.5 thicknesses at least (and 6 px), a mullion box at most 0.25 of its section; the lines 2 hair widths apart; the paper of the resample counted less 1.5 px of antialiasing at each side of a line; a hair 0.9 px at the network's input at least (of the sheet until 2026-12-10) | R78-R83 |
| window lengths (R84) | the small windows and those by a pier: thicknesses of the wall by the real deciles 2.0, 2.4, 3.1, 3.7, 4.2, 4.7, 5.3, 5.9, 8.0, 10.0, 20.0 | here |
| rows of small windows (R86) | 0.4 of the windows followed by a pier go on to a row of 3 or 4 windows | here |
| type 1's middle bar and knots (R75) | the bar 0.25-0.4 of the thickness (R01, R15; was up to a third), its middle within 0.15 of it off the axis, on walls of 10 px and more (thinner: the dashed middle); the knots on a hair line, equal sections of 1.5-2.5 wall thicknesses (A9: four sections of about that, three knots; was up to eight, one knot in most windows) | R75, the real windows |
| long windows (R76) | none: withdrawn 2026-12-10 (was a quarter of the plans), its code removed 2026-12-12 | here |
| balconies (R47) | 0.3 of the plans: 0.5 of the windows and doors of their outer walls, a cross in 0.5 of the balconies, a double outline in 0.5; unlabelled | R47 |
| thin lines at the edge of a gap (R56) | 0.35 of the plans: a loggia in 1-2 outer walls 7 px (x PX) thick or more, 0.4-0.9 of the longest free run (the other empty gaps of such walls none: withdrawn 2026-12-12 with the empty outer gaps); the edge on one face: a stick of 1-3 hair lines, unlabelled, or in 0.35 a solid stroke 0.25-0.5 of the thickness (4 px at least), labelled wall | R56 |
| the lines a wall's windows take | edges counted, by the wall's thickness at the network's input: from 0.0, 6.0, 10.0, 13.0 px a third line and a fourth or more in 0.19 and 0.0, 0.66 and 0.14, 0.86 and 0.31, 0.9 and 0.43 of the walls; the third line is dealt (two lines on the rest), the fourth is not: type 3's 3, 4 or 5 equal lines and type 4's band and faces, up to five lines, are their looks', the step of the dense windows permitting (the author, 2026-12-10: type 3 comes in four and five lines, type 4 in five; dealt as a cap over the looks, the fourth line was 1-3% of the windows against the real 14-43%, type 4 gave up its faces or fell to two flush lines) (the wall's own dice; the real windows by the width of their label, 2026-12-10: the monolith's shares, a third line from 6 px and a fourth only from 13 px, left the thin walls two-line boxes); a pale window (the row of pale windows below) is not capped | the monolith's rule, back 2026-12-10 (the author: the lines as they were); the shares measured on the real windows 2026-12-10 (dense windows by the originals) |
| windows by the thickness of their wall | in walls under 6.0 px 0.08 of the windows placed are kept; the lines 2.0 px from line to line at the network's input at least, every window, pale ones too (the real dense windows: the 10th percentile of the step in labels under 10 px, the median 3; 2026-12-10, the originals D01-D10); the legs of a bay and the thick windows (R72, R75) keep 1.75 px of paper between their lines and 1.5 of antialiasing at each side | the real windows, 2026-12-09, 2026-12-10 |
| the background of a window | the sheet's paper, 255.0 levels, from face to face, whatever the lines; but the light band of a window thicker than the gap (2026-12-14) | R83 |
| merged lines (2026-12-11, amended 2026-12-13) | every window of every type: the mean of its opening's points lighter than the profile's mean 40.0 levels over the same across the wall beside it; else all its lines in one paler ink, at most 40.0 under the paper, drawn pale | the author, 2026-12-11, 2026-12-13; R14's margin |
| the windows' lines against their wall (R78) | one ink a plan, uniform from 0.0 (black) to 120.0 levels under the paper, whatever the wall; the paper between the lines kept (merged lines) | the author, 2026-12-13 (until then one of ten offsets a plan over the darkest of the wall, the deciles of the 372 real plans: -20 to 145 on solid walls, -30 to 105 on grey) |
| pale windows | 0.23 of the plans (59 of the 253 real plans with windows of lines); in such a plan a share of its windows picked from 0.12, 0.17, 0.36, 0.81, 1.0 (the real quartiles: most pale plans mix pale and dark windows), the wall's own dice; any type and any count of lines, two included (a third of the real ones); the lines 40.0-80.0 levels under the paper of the gap as drawn (seen at the network's input a median of 52-58, the real 54), their step as every window's (the row of windows by the thickness of their wall) -- a light band with its lines barely seen is a pale window, as the originals L02, L05, L09 | the real windows, 2026-12-10 (The originals: pale windows) |
| a sill off a face (R45) | type 4: 0.2 of its plans; type 5: 0.45 of its plans with the faces drawn (A17, A18, G02, A19, R21, R23: six of thirteen) (six of its thirty originals: A17, A19, R23, R21, G02, A14; A19, R23, R21 the band as thick as the gap since 2026-12-10, as the generator's sill under a pressed band), a box of hair lines off the face, 0.2-0.6 of the thickness deep, past the jambs by up to 0.3 of the thickness a side; unlabelled | R45, the real windows, 2026-12-10 |
| windows thicker than the gap | 0.2 of the plans; in such a plan 0.3-1.0 of its windows; one make a plan: a box on the face, the lines going on, a light band with a frame, two strips, two lines (1:1:1:1:1); the first three past both faces in 0.3 of the windows, else one, out or in, the last two past both always; 0.3-0.8 of the thickness past the face; the box and the frame past each jamb by 0.3-1.0 of the thickness, the strips by up to 0.3 of it; the two lines closed at the jambs in 0.5 of the windows; labelled with the gap, a figure | here |
| a small picture blown up (R20) | none: withdrawn by R59 (was a quarter of the plans), its code removed 2026-12-12 | R59 |
| bay windows (R72) | none: withdrawn 2026-12-10 (was four tenths of the plans), its code removed 2026-12-12 | here |
| a line along the outer face; piers between windows (R69) | 0.3 of the plans, 1-2 outer walls with two windows or more, 1-2 hair lines 2-5 hair widths off the face; a pier after 0.5 of the windows, 0.5-3.0 thicknesses long | here |

## The audit

| check | rule | limit |
|---|---|---|
| the share of each type among the windows drawn (`tools/evaluate_windows.py`) | the five types | measured, no limit until the real shares are measured |
| a type 2 window in a wall thicker than the thin walls it is found in | type 2 | none |
| a window with fewer lines inside its label than drawn: merged | R45, R63 | 13% of the windows |
| a window with more lines inside its label than drawn: a face of type 4 or 5 in its label | types 4, 5 | 3% of the type 4 and 5 windows |
| a window that is not mostly its paper: the dark over half of its box at the network's input, or a grey light level less than 100 over its lines | R77 | 22% of the windows (the real by the same measure 18.9%: 26.7% of those whose label is under 10 px, 9.3% of the wider; three seeds 19.1%) |
| a window of lines (not type 2) whose box at the network's input is darker than the paper less 12 levels (its 80th percentile under 243) | R83 | 50% of those windows (the real by the same measure 49%: dense windows keep no paper of 255 between 1 px lines; three seeds 30%) |
| a straight window with fewer than two lines seen across its gap from face to face | R82 | 3% of the straight windows (2% until 2026-12-13, the author: v121 at 2.35%, its twelve windows on two plans of 300; v120 1.23%) |
| a window paler than nature: its contrast at the network's input (its box, the 80th percentile against the 5th, the measure of the real windows) under 25, 40, 60 levels; one check a level | never paler than nature | the real share and the seeds' spread: 2%, 6%, 14% of the windows (25 and 40 levels: 1%, 4% until 2026-12-13; one ink a plan since R78 of that day, so the pale windows come by plans: five seeds of 300 plans 0.1-1.5%, 1.2-5.3%; 60 levels: 11% until 2026-12-12; five seeds of the generator of `v113` 6.2-12.9%) (the real 0.6%, 3%, 8.2% of 2225; three seeds of 200 plans with the dense windows 0.1-0.4%, 1.3-3.3%, 6.5-9.7%; under 60, five seeds of 300 plans 6.0-10.25%, a mean of 7.9%, 2026-12-11: was 10%) |
| a pale window (`pale`): only the contrast (never paler than nature) and the length; its lines merge into a light band as the real pale windows do, so the checks of the paper between dark lines (merged, extra, mostly paper, the background, the edges seen) leave it out (2026-12-10) | pale lines | -- |
| a window shorter than 2 thicknesses of its wall | R79 | 1% of the windows |
| a window whose opening's light part is not 40 levels over the wall's beside it (`window_grey`, 2026-12-13; a mush in a dark frame or not lighter than the wall's fill until then) | merged lines | measured, no limit until three seeds are run |
| a window in a wall under 6 px at the network's input | where windows stand | 12% of the windows (the real: 7%) |
