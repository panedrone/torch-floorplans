# Windows

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/training/generator/windows/windows.py`,
checked by `tools/training/generator/windows/evaluate_windows.py`.

The author, 2026-12-09, after the rules of windows had grown to 600 lines of thresholds that fought each other (a
paper threshold of one rule silently removed the windows of many lines another rule asked for): "if you cannot say
it in one paragraph, you do not understand it; the rules of drawing and of common sense cannot be a textbook of
aerobatics". The rules of windows are the three paragraphs below, confirmed by the author the same day. Everything
the generator does to windows serves them; a number in the code is a way to draw them, never a rule of its own.

## The rules

**What a window is.** A window is a gap in a wall across which two or more parallel lines run along the wall; one
line is never a window. The two outer lines are the sill and the outer face: the faces of the wall going on across
the gap; ~~or, with no faces across the gap, two lines and more close to each other, paper round them in the gap (a
double line is never a garage door or a thin wall, R82 amended 2026-12-09). A window of two close lines inside the
gap is that band alone: no sill, no outer face across the gap, no sill line off it.~~ (Withdrawn 2026-12-10: real
windows almost always show the faces across the gap; a band of two lines alone, in a grey or dark wall, is a white
framed box, the look of a wall. A band inside the gap now always has the faces with it: two glass lines and the
faces are the real window of four lines.) Between them there may be lines of glass, mullions across (lines, or boxes filled black, each section still
mostly paper), one thick line in the middle. A window may be
sunk into the wall, with no sill and no reveal; its gap may be figured rather than straight. A window is as long as
real ones, two thicknesses of its wall at least; there are rows of small windows through piers, and long bands of
shop fronts. The two ends of a window are independent: one may run right up to a door, a joint or a wall across,
the other stand off it. A bay window is the windows round its projection; the floor inside the bay is no door. Windows stand in walls as thick as real windows do: in a wall under 6 px at the network's input as
rarely as on real drawings (7% of the real windows).

![every kind of window: lines, glass, mullions, a thick middle line, sunk, figured gaps](images/rule_45.png)

*Windows of the generator, their labels red (R45).*

![mullions](images/rule_48.png) ![one thick line in the middle](images/rule_75.png)

![sunk into the wall](images/rule_66.png) ![figured gaps and inset windows](images/windows_v87s_fig_inset.png)

![rows of small windows in thin walls](images/rule_86.png) ![long windows](images/rule_76.png)

*Mullions; one thick line; sunk; figured and inset; rows of small windows; long bands.*

**How it looks.** A window is mostly paper: its lines take less room than the background between them and are
plainly darker than it. A window is drawn in the sheet's own ink on the sheet's own paper: its gap is cleared to
the paper from face to face (no floor tone, no grey under it), its lines are in the walls' ink, on every wall, grey
ones too (the lines may be darker than their wall, the author, 2026-12-09). The generator plays no game with the
tone of a window: a sheet darkened, faded or greyed is the augmentation's (ADR 0008: grey paper, bad light; the
author, 2026-12-10). ~~In a grey-framed wall they are in the ink of its frame; on a grey wall with no frame they are
in the wall's colour in half of the plans and in the walls' ink in the other half.~~ (Withdrawn 2026-12-10.) ~~The number of lines follows the
thickness of the wall as on real drawings (measured at the network's input: a third line from walls of 6-8 px, in
most windows from 10 px, a fourth from 13 px),~~ (withdrawn 2026-12-10: that count was made on the 640 px export,
where the pale thin middle line of a real window merges or fades; the generator shrinks its sheet itself, R28, R63,
so the cap took the lines away twice.) Counted across the middle of real windows at their full resolution (the
viewer galleries, 44 windows, each checked on a zoomed crop with its lines marked), a window is mostly the two faces
and one glass line between them (about two thirds), then the faces and two close glass lines (about a quarter);
the faces alone, an empty white box, are rare (about one in eleven). The lines keep 1-2 px of clean paper between them. ~~A dense window of a thin wall (three lines and more in a wall under 10 px
at the network's input; the narrow part of a figured gap counted as its wall) draws its lines pale, as the real ones do.~~
(Withdrawn 2026-12-10: the paleness of a real scan is the augmentation's.) No window disappears or
loses lines for the sake of technical neatness.

![windows of two lines](images/windows_lines_2.png)

![windows of three lines](images/windows_lines_3.png)

![windows of four lines and more](images/windows_lines_4.png)

*Windows by the number of their lines, edges counted: two, three, four and more.*

![windows in grey walls, half in the wall's colour, half in the walls' ink](images/rule_78.png)

**How it is labelled.** The label of a window runs from jamb to jamb across the band of its lines. In a window of
four lines and more the label leaves out the edges; the sill and the reveal are background. Not labelled as a
window: one line at a face, thin lines at the edge of a gap, a line along the wall between windows, a balcony, the
look-alikes of windows glued to walls.

![two-edge windows labelled face to face](images/rule_82.png)

![no window: thin lines at the edge of a gap, loggias](images/rule_56.png) ![no window: a line along the wall between windows](images/rule_69.png)

![no window: balconies](images/rule_47.png) ![no window: look-alikes glued to walls](images/rule_50.png)

*Labelled face to face; and what is not a window: lines at a gap's edge, a line between windows, balconies, glued
look-alikes.*

**What may cover it.** Anything may stand right against a window, on either side: furniture inside (a counter, a
bed, a toilet right under it, of any size), a table, a bench, a planter or steps pressed to the outer face, the
dashed lines of cabinets and beams running up to its gap -- in half of the plans (`P_AT_WIN` 0.5; in the others the
pieces keep the zone of R12 away from it). Nothing is drawn over the window itself: its gap stays free.

**The details.** Small things the paragraphs above do not name, each a case the model once got wrong:

- The band of lines is of any width against the gap and stands anywhere across the wall, never past a face (R45).
- A window pressed to one face: a sill and no outer reveal, the rest of the gap a niche of paper (R45).
- The frame blocks at the ends of an inset band may be outlined boxes, paper inside, about as long as the band is
  wide; with the outlined mullion boxes of R48 on the lines between them (a real plan, 2026-12-10).
- ~~A window of two lines stands on paper lighter than the palest wall there is (grey 190, R41, and R14's 40):
  two dark lines with grey between are a grey-framed wall. A window of three lines and more may keep the floor's
  tone under it (no wall has its spacing), but never a dark grey: 207 at least, as nine real windows of ten
  (R83, amended 2026-12-10).~~ Withdrawn the same day: every window stands on the sheet's paper (R83, "How it looks").
- A wide window with a narrow sill and a narrow outer reveal: the faces run on across the gap, a wide band between (R45).
- Lines across the band at its ends, ink blocks of the frame at the ends of an inset band, a sill line off one face a
  little longer than the gap; the blocks and end lines are in the label, the sill line is not (R45).
- An inset band is 3 px wide at least; two lines pressed together at a face would read as one line (R45).
- No run of thin parallel lines outside a gap: a hollow wall would be the window's picture under another answer (R45).
- Mullions: 1-3 across the band, as lines or filled boxes; each section 1.5 wall thicknesses long at least, a box at
  most a quarter of its section; the sills in door gaps take the plan's mullions too (R48, R80).
- One end of a window may run flush to a corner or a joined partition, with no wall piece there (R52).
- A balcony door beside a window, a post thinner than any pier between them; the post is no labelled wall (R52).
- A short pier between two windows is a wall, each window labelled up to its own jamb; rows of 2-4 small windows
  through such piers, each its own length (R69, R86).
- A line or two along the outer face, running past the piers from window to window, is background (R69).
- A loggia: a long empty gap in a thick outer wall with 1-3 hair lines along one face, or a solid stroke there that
  is a wall; neither is a window (R56).
- A balcony: an outline off the outer face of a window or a door, single or double, sometimes with a cross corner
  to corner, in the windows' ink, unlabelled -- neither a sill nor a niche, background; a way out drawn as window lines only, with no leaf, is a window (R47).
- A figured window whose narrow part would be under 6 px at the network's input stays straight (R55).
- Sunk: the band runs on into each wall end over a white fill, a square there and a small box between it and the
  gap; the squares are wall, the label stays in the gap (R66).
- One thick line: in walls of 10 px and more, a hair line along each face and a solid line between them, near the
  axis; sometimes split by knots (small squares or dots) into equal sections; paper kept between the line, the
  knots and the face lines (R75).
- A bay: a V of two legs, a trapezoid of three or an arc of 5-7 out from the outer face; every leg a band of 2-3
  lines labelled on its own, tilted; the gap and the floor inside unlabelled; only where the bay meets no other wall
  (R72).
- Long bands on straight outer walls longer than 0.2 of the frame: shop fronts, glazed bands, drawn and labelled as
  every window of the plan (R76).
- Grey or black mush in a gap is never a window (R77); a window that cannot keep its paper even at the sheet's
  largest scale becomes wall before the last drawing (R86).

## Where the old rules went

The code and the other specs cite the numbers of ADR 0006; each is now a sentence of the paragraphs above. Their
full text as it stood: [archive/spec_simulator_windows_until_2026-12-09.md](archive/spec_simulator_windows_until_2026-12-09.md).

| rules | paragraph |
|---|---|
| R45 (the band of lines), R82 (two edges or a band of two lines and more, never one line), R48 and R80 (mullions), R75 (a thick middle line), R66 (sunk), R79 and R84 (the length), R86 (rows of small windows), R76 (long bands), R52 (ends against joints), R72 (bay windows) | what a window is |
| R77 (mostly paper), R83 (darker than the paper), R78 (the window's ink by its wall), R81 (the paper between the lines), R86 (windows in thin walls; amended: no window lost) | how it looks |
| R45 (the label), R82 (edges left out of a window of four lines), R56 (lines at a gap's edge), R69 (a line between windows), R47 (balconies), R50 (glued look-alikes, in the look-alikes' spec) | how it is labelled |
| R20 | withdrawn by R59 |

## The recipe

| what | share / value | from |
|---|---|---|
| windows with ends of their own (R52) | 0.25 of the windows of the outer walls flush with a joint at one end; 0.15 with a balcony door on one side through a post 0.15-0.6 thicknesses | R52 |
| windows sunk into the wall (R66) | 0.25 of the plans whose windows have an inset band of 2 lines or more, every such window with wall enough at both ends; 0.5-1.0 of the thickness into each wall end | R66 |
| windows with mullions (R48) | 0.5 of the plans: 1, 2 or 3 mullions in 0.6, 0.3, 0.1 (as many as leave sections of 6 px); a small box across the band in 0.5 of those plans, filled in 0.5 of those, else two close lines | R48 |
| window lines against their wall and paper (R78-R83) | a window only in a wall 4.0 px thick at least (R86: and where the sheet keeps its paper); the lines 80.0 levels under the paper of the gap at least; the gap 2.0 wall thicknesses long at least; mullion sections 1.5 thicknesses at least (and 6 px), a mullion box at most 0.25 of its section; the lines 2 hair widths apart; the paper of the resample counted less 1.0 px of antialiasing; a hair 0.9 px of the sheet at least; every window in the walls' ink, grey walls too (was half of the plans on grey walls, until 2026-12-10) | R78-R83 |
| window lengths (R84) | the small windows and those by a pier: thicknesses of the wall by the real deciles 2.0, 2.4, 3.1, 3.7, 4.2, 4.7, 5.3, 5.9, 8.0, 10.0, 20.0 | here |
| rows of small windows (R86) | 0.4 of the windows followed by a pier go on to a row of 3 or 4 windows | here |
| windows as one thick line (R75) | 0.2 of the plans (walls of 10 px and more); the line 0.0-0.33 of the thickness (a hair at least), its middle within 0.15 of it off the axis; knots in 0.2 of those plans, equal sections of 1.5-8.0 wall thicknesses | here |
| long windows (R76) | 0.25 of the plans; 0.3 of their straight outer walls; 0.4-0.85 of the wall long | here |
| balconies (R47) | 0.3 of the plans: 0.5 of the windows and doors of their outer walls, a cross in 0.5 of the balconies, a double outline in 0.5; unlabelled | R47 |
| thin lines at the edge of a gap (R56) | 0.35 of the plans: a loggia in 1-2 outer walls 7 px (x PX) thick or more, 0.4-0.9 of the longest free run; 0.3 of the other empty gaps of such walls; the edge on one face: a stick of 1-3 hair lines, unlabelled, or in 0.35 a solid stroke 0.25-0.5 of the thickness (4 px at least), labelled wall | R56 |
| windows by the thickness of their wall | no cap of the lines by the wall's thickness (withdrawn 2026-12-10: it came from the 640 px export; a third line was let from walls of six px, a fourth from thirteen); in walls under 6.0 px 0.08 of the windows placed are kept; 1.75 px of paper between the lines and 1.0 of antialiasing (the real: about 1 px clean) | the real windows, 2026-12-09 |
| the background of a window | the sheet's paper, 255.0 levels, from face to face, whatever the lines (was 230 for two lines and 207 for more, 2026-12-10 morning; the floor's tone before) | R83 |
| pale lines of dense windows | withdrawn 2026-12-10: 0.0 of the windows (was every window of 3 lines and more in walls under 10 px, 45-65 levels under the paper); the paleness is the augmentation's | the real windows, 2026-12-09 |
| windows (R45) | 2, 3 or 4 parallel lines in 0.09, 0.68, 0.23 (2026-12-10, the real windows at full resolution; was three tenths, forty-five hundredths, a quarter, cut further by the thickness cap: the generator drew 51%, 46%, 3%); inset in 0.5 of the plans, the band 0.15-1.0 of the wall thickness, pressed to one face in 0.4 of those (the sill without an outer reveal; then 5 px and 0.2 of the thickness at least), else anywhere between the faces, never past one; the faces drawn across the gap in 1.0 of those plans (the sill and the outer face, R82), unlabelled (2026-12-10: was half, the band alone in the others, a band of two lines always alone); lines across the ends in 0.5; frame blocks at the ends of an inset band in 0.3, outlined boxes with paper inside (as long as the band is wide) in 0.5 of those; a sill line off a face in 0.25, unlabelled; the label the band plus 1 px a side | R45 |
| a small picture blown up (R20) | 0.0 of the plans (withdrawn by R59; was a quarter) | R59 |
| bay windows (R72) | 0.4 of the plans; 0.3 of the windows of their straight outer walls, one at least; 0.25-0.6 of the gap deep; a V, a trapezoid, an arc of 5-7 legs in 0.4, 0.3, 0.3 | here |
| a line along the outer face; piers between windows (R69) | 0.3 of the plans, 1-2 outer walls with two windows or more, 1-2 hair lines 2-5 hair widths off the face; a pier after 0.5 of the windows, 0.5-2.0 thicknesses long | here |

## The audit

| check | rule | limit |
|---|---|---|
| a window of lines with fewer lines inside its label than drawn: merged (`tools/training/generator/windows/evaluate_windows.py`) | R45, R63 | 13% of the windows of lines |
| a window of lines with more lines inside its label than drawn: a face line, a sill or a reveal in it | R45 | 3% of the windows of lines |
| a thick-line window that is not one: not three lines, the face lines off the faces, the line wider than `WIN_THICK_W` allows or off the axis, a face line over 0.6 of the line's width | R75 | 25% of the thick-line windows |
| a window that is not mostly its paper: the dark over half of its label, or a grey light level less than 100 over its lines (`tools/training/generator/windows/evaluate_windows.py`, every window of a set whose `wins` carry the gap's axis, from v87) | R77 | 9% of the windows (5.1% of the real ones break it; 8% until 2026-12-09, before the windows of grey-framed walls took the ink of their frame) |
| a straight window with fewer than two lines seen across its gap from face to face (`tools/training/generator/windows/evaluate_windows.py`) | R82 | 2% of the straight windows |
| a window whose lines stand less than 60 levels under its background as seen (the label's 80th percentile against its 5th; R83 draws 80, the resample and the antialiasing take some); a pale window (`pale`) less than 25 | R83 | 5% of the windows |
| a window shorter than 2 thicknesses of its wall (`tools/training/generator/windows/evaluate_windows.py`, the image entry's `wins` with the gap's axis) | R79 | 1% of the windows |
| a window whose lines are darker than the darkest 5% of the wall round it by 30 levels and more, the thick line of R75 and the windows marked `dark` (R78, amended) left out | R78 | measured, no limit (2% until 2026-12-09: a window may be darker than its wall) |
| a window that gave up lines to the sheet's paper (`tools/training/generator/windows/evaluate_windows.py`, the `lost` of `wins`) | how it looks | 5% of the windows |
| a window that became wall at the sheet's ceiling (`win_walls` of the image entry) | how it looks | 1% of the windows |
| a window in a wall under 6 px at the network's input | what a window is | 12% of the windows (the real: 7%) |
