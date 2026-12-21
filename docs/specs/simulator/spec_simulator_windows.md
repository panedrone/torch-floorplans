# Windows

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/synth/windows.py`,
checked by `tools/evaluate_windows.py`.

The author, 2026-12-10: windows are of four types, each drawn after its real originals, and nothing else -- "we
switch fantasy off completely". The types were sorted by the author on real windows, one by one (keys A: the
author's own crops; R, G, P: windows of the galleries of both viewers): [The originals](#the-originals). What the
texts as they stood: [...until_2026-12-10](archive/spec_simulator_windows_until_2026-12-10.md),
[...until_2026-12-09](archive/spec_simulator_windows_until_2026-12-09.md).

## What a window is

A window is a gap in a wall across which parallel lines run along the wall; one line is never a window. Its type is
decided first by whether a line runs across the gap at the level of the wall -- the wall's face, the sill on the
face -- or the window has sunk into the gap, nothing at the wall's level across it (type 4, the author,
2026-12-15); not by the count of lines, not by how wide its band is. A window with a line at the wall's level is
then told by its lines: two alone, a middle that differs from the faces, all equal, or symmetric but unequal; a band
narrower than the wall between the faces drawn across the gap is type 3.

**Type 1: the faces and a middle that differs from them.** The sill edge and the outer face on the faces of the
wall; between them, about in the centre, a middle of another make: a filled bar (R01, R15, the thick middle line of
R75; not drawn since 2026-12-10: drawn, the bar filled most of the wall between the two face lines), a hair line with knots of frames and section joints on
it (A9), ~~or a dashed line (G14)~~ (out of the generator and the spec: the author, 2026-12-18, on a crop of two grey dashes in a window). A paler middle is no difference: the tone is the scan's and the augmentation's (R46,
G20, R19 are type 3). Labelled face to face over the whole gap.


**Type 2: strictly two lines at the faces.** The two faces across the gap and paper between, nothing else. The most
treacherous: it creeps into openings and passes for a wall. Rare, and found only in thin walls -- a wall drawn as one
thick line (A10, A11) or a thin tilted wall (G41, G56); never in a thick wall, never as a white box in a grey or a
black wall. Labelled face to face.

~~**CRUTCH (audit 2026-12-16; closed in the rules by "One look a plan", 3, still in the code):** the code breaks this rule. Two redraw loops take a flush window of type 1, 3 or a wide box down to two lines in a wall of any thickness (`sheet.py` `render()`: `window_need()` before drawing, `window_unseen()` after it), and `window_type()` then records it as type 2. In `v101.18`, 1 324 of 1 724 two-line windows stand in walls of 6 px and more at the network's input. Two thin lines far apart, labelled a window: the false window on the front veranda of `2_png`. Not fixed yet.~~ (2026-12-16: out of the code -- the generator rewritten by this spec, `tools/synth/windows.py`.)


**Type 3: symmetry -- lines flush with the gap, symmetric about the middle.** Three lines and more, the band flush
with the wall on both faces, and a mirror across the wall's axis. Mostly all alike at an equal step: three, four or
five lines. Joints may cross all the lines -- cells (R18, R42), paired ticks (R30), frame knots over a thin wall,
black blocks at the ends and in the middle that do not span the whole width (G26) -- or there are none. The step may
be unequal: a wide paper gap at each face and a group of lines in the middle (A25, G50), Labelled face to face.


**The band as thick as the gap** is type 3 too, by three signs: its outer lines run flush with the gap (the sill edge
and the outer face); the lines are about equal; joints and frames may be on them. Pressed to one face with paper to
the other (A23, A24), sashes with frame blocks (A15), joints (A13, R24) are not drawn. Labelled face to face, from the
sill edge to the outer face, and along to the widest part of the gap: the network does not leave the sill edge and the
outer face out of such a band.

**A band narrower than the wall, the faces across the gap** is type 3 too (the author, 2026-12-15): the faces, the
sill on the face, are lines at the wall's level, so nothing has sunk. The band of equal lines stands anywhere between
the faces or pressed to one (A14, A16, A21); frame blocks, posts, joints and lines across the ends may be on it; a
sill may stand out of the face as a box of hair lines, a little longer than the gap (A14); its frame may run into the
wall ends (R66). Labelled over the whole gap, face to face, with the sill box past the face and the frame's strip in
the wall ends (the author, 2026-12-15, on the stand: the network takes in the whole opening with its sill, the labels
help it; was: the band alone). ~~With the sill box past the face and the frame's strip in the wall ends~~ -- since
2026-12-17 (the author): a window with a sill box is labelled strictly by a rectangle, along by the gap's own bounds,
jamb to jamb (never grown into the wall, R102), across from the window's far line to the sill's outer line; the box's
ends past the jambs and a frame sunk into the wall ends stay outside it. Micro-scenes
`tests/test_window_sill_label.py`.

**Wider than its thin wall** (R22, G63): in a thin wall the equal lines of type 3 may run over a box wider than the
wall, out past both faces alike; the outer lines are the box's edges, no face line is drawn across the gap. Labelled
over the whole box, the part out of the wall included. Not in a niche (R55), not under a door's leaf (R46), not in the
look-alikes.

![wider than its thin wall, drawn: plain | labelled](images/windows/gen_wide.png)

**Type 4: the window sunk into the gap** (the author, 2026-12-15: "type 4 is a fall into the opening; with a sill
at the level of the wall there is no fall to speak of -- that is type 3"). Its band stands inside the gap, the wall's
ends above and below it, and nothing runs across the gap at the level of the wall: no face line, no sill on the face.
The faces stop at the jambs; between them and the band lies the gap's paper or a niche (R17, G57, G60, splayed
reveals, R55); the frame may be sunk into the wall ends (R66: A12, R36, R39). Labelled over the whole gap, face to
face, with the band's strip in each wall end where its frame is sunk (the author, 2026-12-15). ~~A band narrower than
the wall is type 4, the faces and the sill across the gap or not~~ (2026-12-10 to 2026-12-15: A14, A16, A21 and every
such band of the generator, drawn with its faces across the gap, are type 3; their label face to face with the sill
box past the face, R45). The generator draws type 4 where a band's look leaves the faces off the gap (the faces across the gap in the recipe's row of window types); a band with its faces across is type 3.


Withdrawn, no real original among the types (2026-12-10, "fantasy off"): long bands of shop fronts (R76).
~~Bay windows (R72)~~: withdrawn for good by the author, 2026-12-17 (below). A kind comes back only on the author's originals, as a case of the type they show (so did the sill off
a face, R45, and the sunk frame, R66).

**Bay windows (R72): withdrawn** (the author, 2026-12-17: the word and the record are not his -- this spec was rebuilt from the code of v101, and the rule came with it; out of the generator with its code, its constants and its tests). The struck text below is history.

~~**Bay windows** (R72, back 2026-12-15, the author: "bring the bays back into the spec too"). A bay is the windows~~
~~round a projection of an outer wall: the gap in the wall stays empty, the room goes on into the bay, and out from~~
~~the outer face stand its legs from jamb to jamb -- a V of two, a trapezoid of three or an arc of 5-7 -- each leg a~~
~~window of the plan's own make, labelled `window`, its own rectangle tilted as the leg is. As on the original, a solid~~
~~post stands at every corner and at both ends, a piece of the outer wall in its style, labelled `wall`; each leg's~~
~~window runs from post to post and is labelled so, the posts outside it (2026-12-15: drawn up to then as one bent band~~
~~of lines with no posts, each leg labelled across the bends, a quarter of the windows of a random sample read as a~~
~~hollow wall). A leg holds a window 3 band widths long between its posts at least (`BAY_LEG_MIN`): an arc whose legs~~
~~are shorter becomes a trapezoid, a trapezoid too short is no bay. The floor inside the bay and~~
~~the empty gap behind it are no door and no window and are not labelled. The original: the living room of~~
~~`2_x0.5` (the viewer's pool), the round bay, a run of short windows through short posts on an arc; found~~
~~2026-12-09 with `v84` e200, which put one `door2` over the whole floor of that bay and three at the V's of the rear~~
~~wall (the author then: "they are bay windows, projections of the windows").~~

![the round bay of the original: windows through posts on an arc](images/windows/bay_found_round.png)

![the V's of the rear wall of the same plan](images/windows/bay_found_v.png)

**Windows through posts** (the author, 2026-12-15: "these are plain posts, that is pieces of the wall; this is not
one single window, there are four of them"). A row of windows in one wall, the same lines in each, parted by short
posts: black blocks across the whole thickness of the wall, face to face, about as long as the wall is thick. A
post is the wall: each window is labelled up to its own jamb at a post, the post is a piece of wall (A7). Told from
the frame of one window by its width: a block that runs from face to face is a post; a block inside the band that
leaves the faces' lines going past it is the window's frame (A15, a band with frame blocks). A window is never drawn
with a post inside it: that teaches the network that a piece of wall belongs to the window, and on the real drawings
it then loses the windows of such a row, or the wall between them. How it was found: [Windows through
posts](#windows-through-posts-how-it-was-found).

Where windows stand: a window is as long as real ones, two thicknesses of its wall at least (R79, R84); rows of small
windows through short piers (R69, R86); the two ends independent, one may run up to a door, a joint or a wall across
(R52); in a wall under 6 px at the network's input as rarely as on real drawings (7% of the real windows).

Not a window, unlabelled: one line at a face, thin lines at the edge of a gap (a loggia, R56), a line along the
outer face between windows (R69), a balcony (R47), the look-alikes of windows glued to walls (R50, the look-alikes'
spec).

## How it looks

**No frame blocks at the ends of a band** (the author, 2026-12-18, on a plan of the generator's: grey blocks at the
band's ends against the black wall ends, "I do not know which spec you took it from"). The blocks were read off G26 and
A15 (blocks across equal flush lines; blocks between sashes) and put on every narrow band; on a band beside thick wall
ends they merge with the wall. Out; with them goes the band in the middle with the faces across (drawn with the blocks
alone), so a band with the faces across is pressed to a face.

**One manner a plan** (the author, 2026-12-18: "let us not tempt fate with extreme cases; usually every line of a
drawing is in one style, and with refined windows nobody draws drafting furniture"). The plan's thin lines -- the
windows, their sills, the balconies, the furniture -- are drawn in one tone: the walls' ink, or in a pale plan the
pale windows' tone (`thin_ink()`). Found on a balcony drawn in the full ink by a pale window: its side along the face
lay on the window's outer line, one black stick by pale lines.

**A line never wider than the paper beside it** (the author, 2026-12-18, on a crop of the generator's: slits of paper
between heavy lines, the outer ones merged with the wall -- "the network will surely lose its head"; "if you set out to
draw slits, they can never have such huge frames at their sides, merging with the wall beyond telling"). A look that
keeps it in a wall only with slits is not held there: the band pressed to a face with the faces across goes out of the
walls it no longer fits (the stand's case t3_band_at_face withdrawn; the sill and the sunk frame shown on a band in the
middle).

**The outer lines never the heaviest** (the author, 2026-12-18, on a crop of the generator's: a heavy bar along one
face, a band of thin lines beside it -- "a window looking into the wall", of no type): "inside the opening a thick line
may stand only in the middle -- a cluster; the outer lines are the same or secondary, of a smaller weight". So the
lines at the gap's edges are never wider than the lines between them; a look whose paper at a face could be kept
within three line widths (docs/adr/0026) has its face line thickened inward and the band's lines as wide with it, all
of one weight; where the band cannot hold lines that wide, the look is not drawn in that wall -- the table of window
looks does not hold it there (~~the face line alone thickened inward~~, 2026-12-16, withdrawn). The stand's bands
between the faces widened to the least share that holds it (0.3 -> 0.4, 0.45), the uneven type 3 of two inner lines
to a narrower paper at the faces (2.5 -> 1.25 steps): drawn again, awaiting the author's look.

**One look a plan, reckoned before it is drawn** (the author, 2026-12-16: "for one drawing we take at once, by the
dice, what windows we want here, not knock every window we know into every plan"; "you must not learn of the glitch
after the fact, but reckon so that there is none"). ~~Code to follow: until then the red lines below stand.~~ (2026-12-16: the code follows -- `tools/synth/windows.py` rewritten by this spec: `window_look()` throws the look, `window_in()` reckons it in a wall, `plan_windows()` gives every gap its band before anything is drawn, `draw_window()` draws it once.) (2026-12-18, [ADR 0043](../../adr/0043-wall-brushes-and-window-brushes.md): where too few outer walls
hold the plan's look, the next looks are taken from the table of window looks by wall, `tools/window_brushes.py` and
`tools/window_brushes.json`, reckoned at design time by the same `_lays()` and tested by `tests/test_window_brushes.py`
-- the table cleaned of doubtful looks (a look that reads in less than half of its recipe's range; the box of a thin
wall in a thicker one; a band in the middle with its faces across, drawn only with frame blocks); the plan's look kept
where the table holds it in enough outer walls, else one look taken from the table among those it holds there, once;
the outer walls drawn on whole px of a row that holds the look (spec_simulator_sheet R28, the walls' dictionary). The
rules above unchanged: one look a plan; the 400 blind throws and every throw again gone. Two lines at the faces (type
2) are out of the table in walls WIN_THIN_T thick and more: there they are a white box in the wall, a hollow wall to
the eye (seen on the table's sheets, 2026-12-18). The lines' tone (R78): once the walls' tones are known, the plan's
offset of the ten is thrown among those that leave the opening lighter than the wall in enough outer walls -- once, no
throw again. Left without windows: walls lighter than any of the ten offsets allows (2026-12-18: 4 and 1 plans of 200,
light grey and grey-framed walls). A window whose label would leave the sheet (R27) is no gap:
dropped in `plan_windows()` with the rest that the wall cannot hold.)

1. The windows' look is one a plan, thrown once at its start: the type, the number of lines, the sill, the frame, pale
   or not, mush or not. Every window of the plan is drawn by it; nothing is thrown again, cut or given up wall by wall.
   Pale and mush are whole plans, not a share of their windows.
2. Reckoned before drawing: the sheet's scale is known first (the die of the grid, R27, R28), so for every wall its
   thickness at the network's input is known, and from it the step and the width of the look's lines, so that the
   lines stand 2 px apart at least, each line is 0.9 px wide at least, and the paper between two neighbours is at most
   three widths of the thickest of them (ADR 0026). Every line of a window keeps this, none let off: the faces, the
   middle of type 1 (the knotted line too), a band, a frame, ~~the legs of a bay~~ (bays withdrawn 2026-12-17).
3. A wall that cannot hold the plan's look gets no window: decided where the gaps are placed, not after the drawing.
   Two lines only in a thin wall (under 6 px at the network's input), or in one where three flush lines cannot stand
   apart (2026-12-17: no wall left that no look holds, docs/adr/0041); in a thick wall nobody draws them.
4. No redraw that cuts: the checks "is it seen" and the lines taken off one by one go. Where the reckoning does not
   cover something, the window is thrown again whole, with new dice of the plan's look, as many times as it takes.
5. A window's type is its plan's look, never what was left after a cut.

A window is mostly paper: its lines take less room than the background between them. Its gap is cleared to the paper
from face to face (no floor tone, no grey under it). Its lines stand against their wall as on the real plans: one
offset a plan over the darkest of the wall, by the real deciles, on solid and on grey walls apart (R78, the recipe);
the paper between the lines is never darkened by the drawing; a sheet darkened, faded or greyed as a whole is the augmentation's (ADR 0008). The lines
keep 1-2 px of clean paper between them, as the real ones (the median 1.5-2 px). No window disappears or loses lines
for the sake of technical neatness: a band is planned with the lines that keep their paper at the sheet's largest
scale, two at least; grey or black mush in a gap is never a window (R77).

**Paper no wider than three lines** (the author, 2026-12-15, [ADR 0026](../../adr/0026-window-paper-at-most-three-lines.md)).
The paper between two neighbouring lines of a window is at most 3.0 times as wide as the thickest of its lines: for example,
a line of 3 px keeps at most 9 px of paper beside it (only an example: no line width is set by it). Where the band and the number of lines leave more, the lines are drawn
thicker (a quarter of their step at least), never fewer or moved; a line on a face thickens inward. ~~Type 1's bar
(R75) keeps its own rule.~~ (2026-12-16: every line keeps it, "One look a plan", 2.) Measured on the drawing, so it
holds at every scale.

~~**CRUTCH (audit 2026-12-16):** the knotted hair line of type 1 (`draw_thick_window()`) is let off this rule as if it were the bar, which is never drawn (`WIN1_MID_W` gives the bar 0.0). Its faces and its middle are hair lines (`_HAIR`) with about half the wall's thickness of paper between them: 4 to 9 times the line at walls of 10 px and more. The developer's own exemption; the author never gave it. Closed by "One look a plan", 2; still in the code.~~ (2026-12-16: out of the code -- the generator rewritten by this spec, `tools/synth/windows.py`.)

**Paper between the lines, seen** (the author, 2026-12-15). A window has as many lines at the network's input as it is
drawn with: ~~measured as it is drawn -- the drawing taken to the sheet and the sheet to the network's input, both
resamples --, one whose lines run together is drawn again with a line fewer, two at least (as the whole opening
lighter than the wall is held)~~ (2026-12-16: reckoned before drawing, no redraw that cuts: "One look a plan", 2-4).

~~**CRUTCH (audit 2026-12-16):** "two at least" here, and "three flush lines become two: type 2" in Details, contradict "Type 2 ... never in a thick wall": the redraw takes a thick wall's window down to two lines. The author, 2026-12-16: the rule of the types stands, the redraw goes ("One look a plan", 3-5); still in the code.~~ (2026-12-16: out of the code -- the generator rewritten by this spec, `tools/synth/windows.py`.)


**Never paler than nature** (the author, 2026-12-10). A window's lines stand off its background no less than the real
windows' do, as the network sees them: no window paler than the palest real one, and at every level of contrast no
larger share of windows under it than in the real drawings (0.6% of the windows under 25 levels, 3% under 40, 8%
under 60). The tones of this spec are as seen at the network's input (ADR 0014): a thin line loses some of its tone in
the resample, so the generator draws it deep enough to keep the seen one.

## What may cover it

Anything may stand right against a window, on either side: furniture inside (a counter, a bed, a toilet right under
it, of any size), a table, a bench, a planter or steps pressed to the outer face, in every plan (`P_AT_WIN` 1.0 since 2026-12-15,
the author: "walls and windows are stood against everywhere, flush or too close for a person to pass"). Nothing is drawn over the window itself: its gap
stays free.

## Details

- The joints, knots and frame blocks of a window are inside its label.
- A pale window: its lines 40-80 levels under the paper of the gap as drawn, their step as every window's,
  often merged into a light band; any type, two lines too. A light band is the real look of a pale window (The
  originals: pale windows; 205 of the 1573 straight real windows, in 59 of 253 plans; 27% of the windows of walls
  under 10 px at the network's input, 16% of 10-16 px, 6% of thicker).
- The whole opening lighter than the wall (the author on the main line, 2026-12-14: "the cases where the mean
  brightness of the window over the whole area of the gap is lower than the intensity of the walls that form the gap
  are to be banned too"; "not only lower: even the same is not allowed"). Measured on the finished drawing at the
  network's input: the plain mean of the profile across the gap from face to face, lines and paper together, stands
  over the plain mean across the wall's body beside it -- the lightest of its stretches a thickness long, a quarter,
  one and two thicknesses off either jamb, on the wall and clear of other cuts; equal breaks it. And its light part
  (the author on the main line, 2026-12-13: "we take the mean over the opening, then from that mean the mean of the
  light part"): the mean of the points of the gap's profile lighter than the profile's own mean stands 40 levels over
  the same measure across the wall beside it (the darkest of the stretches); a solid grey has no light part. Dense
  lines merged at the network's input into a flat grey band between dark faces, the picture of a grey framed wall,
  break it. ~~A window that breaks either is drawn again with one line fewer, in the same ink, its lines spread over
  the same band at a wider step so that paper shows between them; again until it holds or two lines are left (the
  author, 2026-12-15: "fewer lines, the same colour").~~ (2026-12-16: reckoned so that none breaks it, else thrown
  again whole: "One look a plan".) Never paler: the pale redraw of the main line took the
  windows under the contrast of the palest real ones (never paler than nature). ~~Its type follows what is drawn (three
  flush lines become two: type 2); its label as it was. The bar and the knotted line of type 1 are left as drawn.~~

  ![A real wall: a dark grey framed stretch between lighter stretches of the same wall](images/windows/dark_stretch_real.png) ![A prediction: a window over it](images/windows/dark_stretch_predicted.png)

  *What it fights: a stretch of wall darker than the wall on either side of it, taken for a window; left the real
  drawing, right the window predicted over it. `v101.3` e170 did the same on the 1_png plan: the grey framed pier
  between the two windows over the master bedroom called a window (0.58).*
- A window's lines stand 2 px from line to line at the network's input at least, as the dense real ones (The
  originals: dense windows of thin walls), at the largest scale the sheet may take (the top of SHEET_LONG and R28; the sheet is
  never blown past them for a window); ~~two lines where three do not fit (type 2), never fewer.~~ (2026-12-16: a wall that cannot hold the look gets no window, "One look a plan", 3.) A narrow band (types 3 and 4) is never
  narrower than its lines' step at that scale; with no room for that, the equal lines.
- A narrow band (the band plans: type 3 with its faces across, type 4 without) is never in a thin wall (under the
  thin limit at the network's input): no room for a sill and a reveal besides the window; ~~its plans draw the windows of thin walls as type 3 (or type 2).~~ (2026-12-16: its thin walls get no window, "One look a plan", 3 and 5.) Its plans always have
  thick outer walls and are never dense; the type of the plan is drawn first, then its walls. The originals of the narrow bands
  sit in walls of 18-26 px at the network's input (the hatched about 37), against 9-13 of type 3.
- A narrow band between faces drawn across the gap whose gaps, the faces included, are all within one and a half of
  each other reads as equal lines flush: drawn and labelled as type 3. A band pressed to a face whose outer lines run
  flush with the gap is type 3 (A23, A24). The type is decided once, from what is drawn (`window_type()`), and
  recorded per window.
- Type 2 keeps less paper than the other types: its two lines stand as close as on the real thin walls (G41, G56),
  straight or tilted. It is never drawn in a wall thicker than a real thin wall.
- ~~Joints across the lines (R48, R80): in type 1 as knots on the middle, in type 3 across all the lines (or blocks not
  over the whole width), in a narrow band (types 3 and 4) across the band; a joint is a small outlined box across the band, or two close lines (a
  filled box across the whole wall is a post: windows through posts); each section 1.5 wall thicknesses long at least, a box at most a quarter of its section.~~
  Withdrawn 2026-12-17 (the author, ADR 0035): nothing crosses a window over the whole of its
  label; what divides it across is a wall, and the windows either side are two (windows through posts). Type 1's
  knots on the middle, the frame blocks and the lines across the ends of a band stay.
- ~~A long window is assembled: in a drawing that draws joints, their number follows the length -- sections of one
  length per drawing, 4-10 wall thicknesses, about 7 (P479, R30: about 4; P302, R27, R71, R40, P482: about 7; G17:
  about 10); a short window has none. Half of the drawings draw no joints, long windows included (P111, G33, P376,
  P427).~~ Withdrawn 2026-12-17 with the joints (ADR 0035).
- A window's lines stand on the pixels of the network's input: each line of a straight window covers whole pixels
  there, never half of two (a 1 px line between two pixels is seen at half its tone). A tilted wall, a turned sheet
  (R91) keep their lines as drawn.
- ~~Frame blocks at the ends of a narrow band (types 3 and 4) may be outlined boxes, paper inside, about as long as the band is wide.~~ (2026-12-18: no frame blocks, below)
- A narrow band (types 3 and 4) is 3 px wide at least: two lines pressed together at a face would read as one line (R45).
- No run of thin parallel lines outside a gap: a hollow wall would be the window's picture under another answer (R45).
- The gap of a window may be figured, its jambs splayed or stepped (R55, the walls' spec), in the band plans
  alone: its lines span the narrow part (R17, G57, G60).
- One end of a window may run flush to a corner or a joined partition, with no wall piece there; a balcony door
  beside a window through a post thinner than any pier, the post no labelled wall (R52).
- A short pier between two windows is a wall, each window labelled up to its own jamb; rows of 2-4 small windows
  through such piers (R69, R86). A pier may be as long as a small window, up to 3 thicknesses (the 1_png plan).
- A sill box is drawn on clean paper or an even floor alone: its strip and 2 px round it off every line, letter and
  wall (2026-12-15: a box laid over a room's furniture ran the furniture's line on past the window's label); where
  the strip is not clean the window is drawn without its sill box.
- A line or two along the outer face, running past the piers from window to window, is background (R69). Never on a
  wall whose window has its sill box on the outer face: the line would run through the box, inside the window's label
  (2026-12-15, the audit's lines run on past a label).
- A loggia: a long empty gap in a thick outer wall with 1-3 hair lines along one face, or a solid stroke there that
  is a wall; neither is a window (R56).
- A balcony: an outline off the outer face of a window or a door, single or double, sometimes with a cross corner to
  corner, in the windows' ink, unlabelled; out of a door or a sliding door the outline is open along the wall's face
  and has no cross -- no line crosses a passage (R54, 2026-12-15: a balcony's side along the face read as one more
  track of a sliding door), its far side 7 px past the passage's clearance (the second outline lies 1.5-3 px in); a way out drawn as window lines only, with no leaf, is a window (R47).

## The stand: what is drawn

Every look kept, drawn by the generator's own `window_band()`, `draw_window()` and `window_label()` in a fixed gap
(`tools/stand.py windows`): each case bare on the left, its labels as a pale fill on the right. The author approved
the sheet (2026-12-15, all 24); `tests/test_stand_windows.py` then holds every case to its picture, and every build
runs it first.

![the stand of the windows](images/windows/stand.png)

## Windows through posts: how it was found

The author, 2026-12-15, looking at the stand of the windows: the case of a window with filled boxes across it.
"Here go plain posts, that is pieces of the wall. It has long been an eyesore to me. This is not one single
window, there are four of them."

![the stand's case: one window with filled boxes across, labelled whole](images/windows/posts_found_stand.png)

And at once the glitch it gives on a real drawing (v101.2 e200): the right part of the top wall, a row of windows
through posts, barely survived; in the left part the windows are lost. The drawing was parsed perfectly before.

![a row of windows through posts in the top wall: the left part lost](images/windows/posts_found_office.png)

"This situation comes out sideways not in one place but en masse": the same on an old plan of a house, whose
windows through posts are lost or run together.

![the windows through posts of an old house plan, lost or run together](images/windows/posts_found_house.png)

The decision (the author): the case becomes a subtype of its own, windows through posts; the filled box across a
window is withdrawn. The spec had the original all along (A7, two windows labelled apart at a post) while the
generator drew the opposite.

## The originals

Every real window the types stand on, one row each: its crop with the label (red), then the fields the generator
draws by; the last column why it is that type. The wall's thickness is in px at the network's input; "author's crop"
has no scale. The sample was picked for the review, not drawn at random: the rows say what exists, not how often. A
new original is added as a row. Each crop is a pair, the original on the left, where its source was at hand.

Fields: **wall** -- fill, thickness; **lines** -- how many along the gap, their step, where across the wall;
**faces** -- whether the wall's faces go on across the gap as lines; **details** -- the middle, joints, ends, frame
blocks, sill, sunk frame, figured jambs, the length in thicknesses; **label** -- what the red box takes.

### Type 1: the faces and a middle that differs from them

What it is: the two faces of the wall run across the gap, and between them, about in the middle, one line of another
make -- a bar, a hair line with knots, ~~a dashed line~~ (2026-12-18). What tells it from the others: only the middle differs; in
type 3 every line is alike, in type 2 there is no middle at all.

| crop | wall | lines | faces | details | label | why type 1 |
|---|---|---|---|---|---|---|
| ![A6](images/windows/A6.png) | solid black; author's crop | 3: the faces and a hair middle | yes, they are the outer lines | the middle ends in small knots at the jambs | face to face | the middle is of another make (knotted) than the faces |
| ![A9](images/windows/A9.png) | grey, a scan; author's crop | 3: the faces and a dark middle | yes | three knots of frames on the middle line | face to face | a knotted middle between plain faces |
| ~~G14~~ | solid black, 11 px | 3: the faces and a dashed middle | yes | one post across the whole width in the middle; L 4.5 t | face to face | the dashed middle differs from the solid faces |
| ![R01](images/windows/R01.png) | two-line outline, 9 px | the faces and a dark bar | yes | the bar a close dark pair, as wide as a third of the wall; L 8 t | face to face | the bar (R75) differs from the hair faces |
| ![R15](images/windows/R15.png) | two-line outline, 11 px | the faces and a dark bar | yes | as R01, the same drawing family; L 5 t | face to face | the bar differs from the faces |

### Type 2: two lines at the gap's edges

What it is: the two faces across the gap and paper between them, nothing else, in a thin wall. What tells it from the
others: two lines only -- no middle (type 1), no third equal line (type 3); in a thick wall two lines are never type
2. The most treacherous type: it passes for an opening or a wall.

| crop | wall | lines | faces | details | label | why type 2 |
|---|---|---|---|---|---|---|
| ![A10](images/windows/A10.png) | solid black, thin; author's crop | 2, at the faces | they are the two lines | paper between, nothing else | face to face | two lines only, in a thin wall |
| ![A11](images/windows/A11.png) | solid black, thin; author's crop | 2, grey, at the faces | they are the two lines | long, no joint | face to face | two lines only, in a thin wall |
| ![G41](images/windows/G41.png) | solid black, thin, tilted | 2, at the faces | they are the two lines | a tilted wall | face to face | two lines only; type 2 lives in thin walls, tilted ones included |
| ![G56](images/windows/G56.png) | solid black, thin, tilted | 2, at the faces | they are the two lines | a tilted wall | face to face | as G41 |

### Type 3: a mirror -- equal lines face to face

What it is: three lines and more of one make, the outer ones at the wall's level (the faces, the sill on the face),
the whole symmetric about the wall's axis or a band of equal lines between the faces. What tells it from the others:
the lines are alike (type 1 has a middle of another make), more than two (type 2), and something runs across the gap
at the wall's level (type 4 has sunk below it). The variants below -- unequal gaps, a band as thick as the gap, a band
narrower than the wall between the faces -- keep all three signs.

| crop | wall | lines | faces | details | label | why type 3 |
|---|---|---|---|---|---|---|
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
| ![G26](images/windows/G26.png) | solid black, 6 px | 3, equal, flush | yes | black blocks at the ends and at a middle joint; L 13 t | face to face | equal lines; blocks across do not break the mirror |

The uneven variant: a mirror about the axis whose gaps are not equal. What tells it from the plain mirror: the
gaps between the lines differ (a close pair at each face, a group in the middle), the two halves still mirror each
other.

| crop | wall | lines | faces | details | label | why type 3 (uneven) |
|---|---|---|---|---|---|---|
| ![A25](images/windows/A25.png) | solid grey; author's crop | 4: a close pair at each face | yes | wide paper in the middle | face to face | the two halves mirror each other; the gaps differ, so not the equal lines |

The band as thick as the gap: the outer lines flush with the gap, the lines about equal, joints and frames allowed.
What tells it from the plain mirror: it may be pressed to one face, carry sashes, frame blocks and joints; it is still
flush with the gap on both sides.
Each crop is a pair, the window without a label on the left (a red frame hides the lines under it), with it on the
right.

| crop | wall | lines | faces | details | label | why type 3 (the band as thick as the gap) |
|---|---|---|---|---|---|---|
| ![A15](images/windows/A15.png) | solid black, blurred; author's crop | 2-3, a band | no | three filled sashes in a row, frame blocks between | face to face: the sill edge to the outer face | three sashes across the whole wall |
| ![A23](images/windows/A23.png) | solid grey; author's crop | 2, pressed to the outer face | yes | long, no joint | face to face: the sill edge to the outer face | the band pressed to the outer face, paper to the other |
| ![R24](images/windows/R24.png) | solid grey, 13 px | 2, a band at a face | no | two joints | face to face: the sill edge to the outer face | the band at a face, nearly the wall's thickness |
| ![A24](images/windows/A24.png) | solid black; author's crop | 2, pressed to a face | yes | a frame with a joint | face to face: the sill edge to the outer face | as A23 |
| ![R22](images/windows/R22.png) | solid black, 5 px | 2, a box wider than the wall | -- | the window sticks out of the thin wall | face to face, the box out of the wall in it | equal lines over the whole box, out of both faces: drawn |
| ![G63](images/windows/G63.png) | solid black, 6 px | 2, wider than the wall | -- | a blurred band standing out of a thin wall | face to face: all four lines | equal lines over the whole window, out of both faces: drawn |

A band narrower than the wall, the faces across the gap (type 4 until 2026-12-15). What tells it from the band as
thick as the gap: paper or the wall's ends between the band and a face; from type 4: the faces, the sill on the face,
run across the gap.

| crop | wall | lines | faces | details | label | why type 3 (a band between the faces) |
|---|---|---|---|---|---|---|
| ![A21](images/windows/A21.png) | solid black; author's crop | 2, a band | yes | lines across the ends | face to face (since 2026-12-15; was: the band) | the faces run across the gap: nothing has sunk |
| ![M02](images/windows/M02.png) | solid grey, 113 (the 2_png plan, the author's) | 3-4, equal, flush, in the wall's fill tone | yes | small knots of frames on the inner line; a sill box of hair lines off the outer face, past the jambs | face to face, the sill box with it (the author, 2026-12-16) | moved from the mush windows (the author, 2026-12-16): its lines told apart, a window of type 3 |

### Type 4: the window sunk into the gap

What it is: the window's band inside the gap with nothing across the gap at the wall's level -- the faces stop at the
jambs, the band stands deeper, in the gap's paper, in a niche or with its frame sunk into the wall ends. What tells it
from the others: every other type has a line at the wall's level across the gap; here the window has fallen into the
opening. Drawn by the generator as a band whose look leaves the faces off the gap (t4_no_faces on the stand).

| crop | wall | lines | faces | details | label | why type 4 |
|---|---|---|---|---|---|---|
| ![A14](images/windows/A14.png) | grey, a scan; author's crop | 2, a band at the inner face | yes | the sill a box out of the face (R45) | face to face, the sill box with it (since 2026-12-15; was: the band) | moved from type 3 (the author, 2026-12-16): the band dips into the wall's depth -- type 4 |
| ![A16](images/windows/A16.png) | solid black; author's crop | 2, a band at the outer face | yes | small dark knots on the band | face to face, the sill box with it (since 2026-12-15; was: the band) | moved from type 3 (the author, 2026-12-16): the band dips into the wall's depth -- type 4 |
| ![A12](images/windows/A12.png) | solid grey; author's crop | 2, a band in the middle | no | the frame sunk into the wall ends: box and post at each end (R66) | the band with its sunk frame (as labelled then; drawn: face to face since 2026-12-15) | no face across the gap: the window has sunk into it |
| ![R36](images/windows/R36.png) | solid grey, 25 px | 2, the band most of the wall | no | the frame sunk into the wall ends | the band with its sunk frame | the band inside the wall ends; the outer lines not flush with the gap |
| ![R39](images/windows/R39.png) | solid grey, 26 px | 2, a wide band | no | the frame sunk into the wall ends; short | the band with its sunk frame | as R36 |
| ![R17](images/windows/R17.png) | hatched, about 37 px | 2, a band | no | figured jambs: the reveals splayed (R55) | the band | the band far narrower than the wall, in a niche |
| ![G57](images/windows/G57.png) | hatched, about 37 px | 2, a band | no | figured jambs, splayed | the band | as R17 |
| ![G60](images/windows/G60.png) | hatched, about 37 px | 2, a band | no | figured jambs, splayed; short | the band | as R17 |

### Dense windows of thin walls (types 1-3)

What it is: not a type of its own but how types 1-3 look in a thin wall -- three lines and more pressed into a few
px, about one px of paper between them. What tells it from a wall or a grey band: the lines still stand apart at the
network's input; from type 2: more than two lines.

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

### Mush windows (any type but 2)

**One style a drawing** (the author, 2026-12-18): "if its walls are crisp, its windows are never mush; if it set out
to draw 'realism', then walls and windows alike, as a rule". Crisp walls -- an even fill, black or grey -- never take
mush windows; mush only in plans whose outer walls (where the windows stand) are drawn with a texture themselves: a
grey with the stripes (R95), a black with the faint pattern (R44). The table of window looks is there to draw first
as nature does, then to bring nature, the table and this spec into balance (the author, the same day).

No grey emptiness (the author, 2026-12-18: "a grey void, or nearly one, in two-line windows, in the mush or anywhere
else -- and above all a grey void in a dark frame"; the dark ends of the wall beside a gap are no harm by
themselves): measured on 200 plans, 78 of 766 windows (10%) were a grey strip with no line seen in it, 48 of them in
black walls (the heavy mush: its lines 20-30 levels under the grey between them); on the real drawings 4.3% of the
windows.
So: a plan of type 2 never draws its windows as mush (two lines at the faces and nothing between them: made grey, a
grey wall); by black walls the mush keeps its lines as far under the paper between them as the lightest mush does,
whatever the plan's degree, the gap darkened to make room for them -- the strip stays grey, blurred, with no white,
its stripes seen.

What it is (the author, 2026-12-16): a window drawn small and blurred (first seen on grey drawings; A7, A8 on black
walls) -- its strip grey all through,
no white in it, its lines barely told apart. What tells it from the others: its tone is reckoned from the walls of
its own drawing, not from a constant -- on average it stands 0.2-0.85 of the way from the tone of its walls to the
tone round it -- the paper, or the floor of a toned room (P249, P253); 0.6-0.85 by black walls, where the real stand
(darker, it merges with the wall; paler, it is an ordinary window); its lines are never darker than the fill of
its drawing's walls. It has no dark frame, so that it never reads as the grey wall with a dark frame allowed elsewhere (the author,
2026-12-16). A joint is what crosses the whole gap or the whole label -- a part of the wall, never drawn in a mush
window; the window's own parts, the frame at the ends of its gap ~~and the joints inside its band~~ (no joint in any window since 2026-12-17, ADR 0035), are allowed (the
author, 2026-12-16). Its lines, or at least the rectangle of the mush, are told apart by the eye (the author,
2026-12-16, on a candidate of Urban Compact House, a pale strip with nothing to be seen in it: "unreal"). Measured on the 2_png plan (640 px): a window over a bedroom, the lines in the wall's fill tone
(115-156) 2 px apart, the paper between them 160-230, the strip 170 on average against the wall 113 and the paper
252; a window in a bedroom's side wall a grey strip 185-205 with lines 163-175, no white at all, 170 on average.

The originals, chosen with the author one at a time (docs/adr/0027) from the windows of the grey real plans (their
walls 60 levels under the paper at least) that stand 0.3-0.6 of the way from the walls to the paper with under 0.15
of their strip white; and the windows moved here from type 3 (the author, 2026-12-16). Measured on the plan as it
is: **walls** the median of its walls, **paper** the tone round the window (a floor where the room is toned),
**window** the mean of its strip, **way** from the walls to the paper.

| crop | walls | paper | window | way | details |
|---|---|---|---|---|---|
| ![M01](images/windows/M01.png) | 147 | 255 | 197 | 0.46 | a tilted window, grey framed walls, its lines barely seen (ID_13220) |
| ![M03](images/windows/M03.png) | 113 | 252 | 170 | 0.41 | in a bedroom's side wall: a grey strip 185-205, lines 163-175, no white at all (the 2_png plan, the author's; labelled by its box alone) |
| ![A7](images/windows/A7.png) | 14 | 255 | 180 | 0.69 | moved from type 3 (the author, 2026-12-16): a hair outline, black walls; three equal lines merged into a grey band; two windows on both sides of a filled post, the post a pier of the wall, each labelled from the post's face to its other end; author's crop |
| ![A8](images/windows/A8.png) | 77 | 255 | 190 | 0.63 | moved from type 3 (the author, 2026-12-16): a solid black wall, a blurred scan; blur merges three equal lines into a grey band, labelled face to face; author's crop |
| ![R30](images/windows/R30.png) | 140 | 255 | 204 | 0.55 | moved from type 3 (the author, 2026-12-16): a solid grey wall, 11 px; 4-5 equal lines face to face, two joints across (a single bar and a close pair) |
| ![G50](images/windows/G50.png) | 126 | 255 | 175 | 0.38 | moved from type 3 (the author, 2026-12-16): a solid grey wall, 9 px; the faces and a close inner group, wide paper between them |
| ![A13](images/windows/A13.png) | 160 | 255 | 181 | 0.22 | moved from type 3 (the author, 2026-12-16): a solid grey wall; a band with a frame and two joints (posts), labelled from the sill edge to the outer face; author's crop |
| ![P249](images/windows/P249.png) | 37 | 212 | 179 | 0.81 | moved from type 3 (the author, 2026-12-16): a solid black wall, 7 px, a tiled room -- the paper round the window the room's grey (212); three dense lines face to face, L 13 t |
| ![P253](images/windows/P253.png) | 42 | 220 | 185 | 0.80 | moved from type 3 (the author, 2026-12-16): the drawing of P249, its grey room round the window (220); L 7 t |

### Pale windows (any type)

What it is: not a type of its own but a window of any type whose lines are drawn far paler than its wall. What tells it
from the others: only the tone of its lines; the lines, their count and their place keep the rules of its type.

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

## Where the old rules went

The code and the other specs cite the numbers of ADR 0006; their old texts are in the archive (linked above).

| rules | now |
|---|---|
| R45 (the band of lines), R82 (never one line) | the four types |
| ~~R48, R80 (mullions)~~ | withdrawn 2026-12-17 (ADR 0035) |
| R79, R84 (the length), R86 (rows of small windows, windows in thin walls), R52 (the ends), R69 (piers, a line along the face) | where windows stand; Details |
| R77, R78, R81, R83 (mostly paper, the ink, the paper between the lines, the background) | how it looks |
| R56 (lines at a gap's edge), R47 (balconies), R50 (glued look-alikes) | what a window is; Details |
| R75 (one thick line) | the middle bar of type 1, and its knots |
| R66 (sunk) | the frame sunk into the wall ends, type 4 |
| the sill line of R45 | the sill box of type 4 |
| ~~R72 (bays)~~ | ~~bay windows (back 2026-12-15)~~ withdrawn 2026-12-17 |
| R76 (long bands) | withdrawn 2026-12-10 |
| R20 | withdrawn by R59 |

## Code past the spec

(2026-12-16: the list of that day's audit is closed. The generator, `tools/synth/windows.py`, was rewritten by this
spec and everything on the list went out of the code: the redraw loops with `window_need()` and `window_unseen()`,
`draw_thick_window()`, `on_pixels()`, `bay_lines()`, `win_lines_cap()` and the dice thrown by a wall's thickness, the
measures of the redraw (`SILL_CLEAN`, `WIN_SEEN_PROM`, `WIN_SEEN_APART`), the allowance for antialiasing (`WIN_AA`,
`WIN_PAPER`), the bar's numbers (`WIN_THICK_W`, `WIN_THICK_OFF`), the minima and jitters of dashes, joints and
blocks, the mush's percentiles and caps. The list itself is in this file's history.)

<span style="color:red">**Decided by the rewrite where the spec is silent (2026-12-16); each waits for the author's word:**</span>

<span style="color:red">

- Type 1's knots: filled squares three line widths a side at the joints of equal sections; a window of one section
  has its knots at the jambs.
- ~~The dashed middle: the pattern centred on the gap, no least dash.~~ (2026-12-18, out)
- ~~A joint of two close lines: one least step apart. A joint's box: as long as the band's step and a line.~~ (2026-12-17, ADR 0035)
- A frame block and the box of a sunk frame: as long as the band is wide.
- A sunk frame needs its depth of wall at each end, twice that between two windows; a gap with no such room is no gap
  (dropped before anything is drawn) -- in mush plans too, though they sink no frame: the mush is thrown after the gaps.
- The sill box stands off the face its band stands at; the paper between its hair line and the face is its depth,
  over three lines (the one line let off "One look a plan", 2: a box of hair lines by its own rule).
- ~~The legs and the posts of a bay: as thick as the outer wall (the original's legs are thinner).~~ Withdrawn with
  the bays, 2026-12-17.
- A band narrower than the wall keeps a reveal of one least step to each face.
- A plan of type 2 comes only where the sheet's scale leaves thin outer walls: the scale is raised for a look, never
  lowered.
- The tone of the lines against the wall (R78) is part of the look and is thrown again with it.
- Where the drawing is coarser than the network's input (a small sheet cell drawn on a big sheet) a straight window's
  lines stand on the drawing's pixels, a whole number of them wide: a line thinner than a pixel of the drawing is not
  drawn sharp.
- A band with the faces across the gap is recorded as type 3 (A14, A16: type 4 in the originals' table).
- The box wider than its thin wall has three lines at least (its originals R22, G63: two).
- Kept as they were, their numbers not in this spec: the balcony, the pieces at windows (R53), the lines along the
  outer face (R69).

</span>

<span style="color:red">**Not closed (2026-12-16):**</span>

<span style="color:red">

- "The whole opening lighter than the wall" is reckoned before a wall is asked for a window, over the whole gap as
  the author measures it: the lines along the gap and what lies across it -- joints, the lines across its ends, frame
  blocks, knots -- from the same list of parts the drawing paints (`_parts()`), at the shortest window a wall is given
  and at every length where a joint, a knot or a dash is added, against the wall's fill and frame (the walls' tones
  are thrown before the windows for it). What the reckoning does not know is the softening of the sheet (R94), thrown
  after everything is drawn: it takes the paper between close lines down and smears the wall's ends into a short gap.
  On 300 probe plans (seed 7) 1 of 373 straight windows is not lighter than its wall (163 against 168: reckoned 173
  against 170 before the softening) and 5 of 273, all of one sheet, have their light part under 40 levels over the
  wall's (198 against 186: paper between lines 2 px apart). The limit is none: the audit fails on both. The author,
  2026-12-16: the light blur of the sheet stays as it is, and the reckoning does not count it.
- Merged lines: 51 of 242 windows of lines (21%, the limit 13%), in the plans looked at on sheets made soft (R20,
  R94): the row of paper between two lines 2 px apart comes out nearer the lines than the paper. The audit's reading
  is new (two lines are two where the row between them is nearer the paper than either); by the weaker one (any
  lighter row between) 8 of 242. Which reading the limit stands for, and whether a soft sheet may merge a dense
  window, is not decided.
- One window of 208 read with a line under 0.9 px and one with paper over three lines, both not traced to the
  generator: a soft sheet, and a line along the outer face (R69) read as a line of the window.
- The lines along the outer face (R69) run across the gap of a band with no faces and read as its face: 5 of 242
  windows with a line more than drawn (the limit 3%: held).
- ~~The stand is redrawn and not approved: all 24 cases of the windows, the sill of the doors, the sill and the
  sidelights of the double doors. Their tests fail until the author approves.~~ (2026-12-16: the author approved all; the references of the windows, the doors and
  the double doors written, the tests pass.)

</span>

## The recipe

| what | share / value | from |
|---|---|---|
| window types (R45) | type 1, 2, 3, 4, 5 in 0.1, 0.3, 0.4, 0.15, 0.05 of the windows drawn (2026-12-20, the author: type 5, the cluster, moved into type 1 as its middle, and the exotic types, type 1 with its cluster and type 4, drawn less; the shares not from the author; ~~0.2 each~~, the author the same day: every type equally; the changelog keeps the shares before), the plans picked in the same shares and those of type 4 with thick outer walls (provisional, 2026-12-10: the 39 gallery windows the author sorted; that sample was picked for the review, not drawn at random); type 1's middle a bar, a hair line with knots, a dashed line in 1.0, 0.0, 0.0 (the knots out 2026-12-20, A9 moved to type 3, the author; 2026-12-20: the bar back, a third of the wall thick (R01, R15), ~~not drawn since 2026-12-10~~ (the knots had all of type 1); the dashed line out, the author, 2026-12-18; it had half of the plans of type 1), the knots at the ends only in 0.0 of those with knots (~~half, A6~~: A6 moved to type 3, the author, 2026-12-20; along the line, A9), the dashes (none drawn) 0.6 of the thickness long with gaps of 0.3; type 2 only in a wall under the thin limit of the row below, ~~else drawn as type 3~~ (2026-12-16: a thicker wall gets no window); type 3 of 3, 4, 5 lines in 0.56, 0.33, 0.11 (ten, six and two of its originals); type 4 a band of 2 or 3 lines in 0.65, 0.35, its width 0.2-0.6 of the thickness (its originals; was fifteen hundredths to the whole) (never past the room between the faces), pressed to a face in 0.4 of the plans, else anywhere between the faces, and pressed to a face where the faces go on and no frame blocks are drawn (the mirror of type 3 broken), a pressed band 5 px and 0.2 of the thickness wide at least, the faces across the gap in 0.75 of the plans (twenty-two of its thirty originals), lines across the ends in 0.5 of the plans of types 3 and 4, ~~frame blocks at the ends in 0.3, outlined boxes in 0.5 of those~~ (2026-12-18: frame blocks at the ends in 0.0, outlined boxes in 0.5 of those); type 3 with the wide paper at the faces (A25, G50) in 0.07 of ~~its windows~~ its plans (2026-12-16: one look a plan): 2 or 3 inner lines in 0.5, 0.5, the paper at each face 2.0-3.0 of their steps wide, labelled face to face; a type 4 band between drawn faces with its gaps within 1.5 of each other is type 3  (the author, 2026-12-15: the look called type 4 in this row draws a band between the faces drawn across the gap, which is type 3; its plans without the faces across the gap draw type 4, the window sunk into the gap) | the real windows, 2026-12-10 |
| windows wider than their thin wall (R22, G63) | in 0.5 of the plans of type 3 the windows of their thin walls (under the thin limit of the row "windows by the thickness of their wall") are a box 1.5-2.2 of the thickness wide, out past both faces alike, labelled over the whole box | R22, G63, the author, 2026-12-14 |
| windows with ends of their own (R52) | 0.25 of the windows of the outer walls flush with a joint at one end; 0.15 with a balcony door on one side through a post 0.15-0.6 thicknesses | R52 |
| windows sunk into the wall (R66) | type 4: 0.15 of its plans (four of its thirty originals: A12, R24, R36, R39), the frame 0.5-1.0 of the thickness into each wall end, labelled with it | R66, the real windows, 2026-12-10 |
| ~~windows with mullions (R48)~~ | ~~0.5 of the plans (13 of the 24 drawings with long windows): the joints by the length, a section of 4.0-10.0 wall thicknesses drawn per plan, as many joints as the window holds sections less one (none under one and a half sections); a small outlined box across the band in 0.5 of those plans, else two close lines (the filled box: none: withdrawn 2026-12-15, a post)~~ none: withdrawn 2026-12-17 (ADR 0035) | R48, the real windows, 2026-12-10 |
| the paper between a window's lines | 3.0 times its thickest line at most (ADR 0026) | the author, 2026-12-15 |
| mush windows | never type 2 (2026-12-18); never on crisp walls -- only where the outer walls carry the stripes (grey) or the faint pattern (black) (2026-12-18); made, never thrown (2026-12-20, the author): a window of type 3 or 5 in a grey wall whose lines stand 1 px of paper apart or closer at the network's input (spec_simulator_windows_from_pictures, Spoiling the windows), ~~one draw a plan after its walls: in half of the plans with grey or grey-framed walls among their walls, in a tenth of those with black walls alone (A7, A8); mush or not, every window of the plan alike,~~ each reckoned from its own wall (the grey's fill, the black's ink): the window drawn as its type, then made over by the degree of the draughtsman's madness, one a plan from 0 (light, M02) to 1 (heavy, M03), the light more often (a uniform squared: half the plans under 0.25) -- its strip blurred 0.3-1.2 px at the network's input (a third of the step of its lines at most) so that no edge stays sharp and the stripes stay, its lines ~~90-20 levels under the paper between them after the blur, by black walls 90 whatever the degree~~ 90 levels under the paper between them after the blur by any wall, whatever the degree, a wall too light for it (paper under 110 over its fill) drawing no mush (the author, 2026-12-18: two crops of pale strips with nothing seen in them on light grey walls) (M02: 115-156 on 160-230; M03: 163-175 on 185-205): some stripes always told apart by the eye, its lines never under the walls' fill; never a dark frame: no sill box, no frame sunk into the wall ends, nothing drawn past its gap and label, a band thicker than its wall made mush whole with its outline; one strip: no joint across the whole gap (a pier of the wall, the window read as two -- the author, 2026-12-16); the parts of the window itself stay, made mush with it: the frame blocks at its ends and the joints inside a band narrower than the wall (R30, A13), the gap 0.2-0.85 of the way from its walls' fill to the tone round it on average (0.6-0.85 by black walls), the tone round it the median of a ring of 4 px round its gap and label in the sheet before it, the wall left out (20 levels over its fill at least): the paper, or a toned floor; labelled as its type | the author, 2026-12-16; M01-M03; the first try (sharp lines in the walls' fill on a grey gap, no blur) withdrawn the same day: "no mush in it" |
| window lines against their wall and paper (R78-R83) | a window only in a wall 4.0 px thick at least; the lines 120.0 levels under the paper of the gap at least (as drawn, deep enough that the dark windows are seen as the real ones); the gap 2.0 wall thicknesses long at least; ~~mullion sections 1.5 thicknesses at least (and 6 px), a mullion box at most 0.25 of its section~~ (withdrawn 2026-12-17, ADR 0035); the lines 2 hair widths apart; ~~the paper of the resample counted less 1.5 px of antialiasing at each side of a line;~~ (2026-12-16: no resample is measured, the lines are reckoned) a hair 0.9 px at the network's input at least (of the sheet until 2026-12-10) | R78-R83 |
| window lengths (R84) | the small windows and those by a pier: thicknesses of the wall by the real deciles 2.0, 2.4, 3.1, 3.7, 4.2, 4.7, 5.3, 5.9, 8.0, 10.0, 20.0 | here |
| rows of small windows (R86) | 0.4 of the windows followed by a pier go on to a row of 3 or 4 windows | here |
| type 1's middle bar and knots (R75) | ~~the bar 0.25-0.4 of the thickness (R01, R15; was up to a third), its middle within 0.15 of it off the axis, on walls of 10 px and more (thinner: the dashed middle);~~ (2026-12-16: the bar is not drawn, its numbers are out of the code; the knotted line in walls of 10 px and more at the network's input, a thinner wall gets no window) the knots on a hair line, equal sections of 1.5-2.5 wall thicknesses (A9: four sections of about that, three knots; was up to eight, one knot in most windows) | R75, the real windows |
| long windows (R76) | none: withdrawn 2026-12-10 (was a quarter of the plans), its last constant removed in v101.5 | here |
| balconies (R47) | 0.3 of the plans: 0.5 of the windows and doors of their outer walls, a cross in 0.5 of the balconies, a double outline in 0.5; unlabelled; open at the wall, out of a window too (the author, 2026-12-18: its side along the face lay on the window's outer line in the full ink, a black stick by a pale window) | R47 |
| thin lines at the edge of a gap (R56) | 0.35 of the plans: a loggia in 1-2 outer walls 7 px (x PX) thick or more, 0.4-0.9 of the longest free run; 0.3 of the other empty gaps of such walls; the edge on one face: a stick of 1-3 hair lines, unlabelled, or in 0.35 a solid stroke 0.25-0.5 of the thickness (4 px at least), labelled wall | R56 |
| the lines a wall's windows take | the plan's look ("One look a plan", 1), none given up or added: a wall under 6.0 px at the network's input takes the two-line windows of type 2 alone, the other looks where their lines stand 2.0 px apart there at least on its pixels, 3.0 on no grid of pixels (2026-12-17; ~~the same everywhere~~ 2026-12-16); ~~edges counted, by the wall's thickness at the network's input: from 0.0, 6.0, 10.0, 13.0 px a third line and a fourth or more in 0.19 and 0.0, 0.66 and 0.14, 0.86 and 0.31, 0.9 and 0.43 of the walls; the third line is dealt (two lines on the rest) (2026-12-16: the lines are the plan's look, two only in a thin wall: "One look a plan"), the fourth is not: type 3's 3, 4 or 5 equal lines and type 4's band and faces, up to five lines, are their looks', the step of the dense windows permitting (the author, 2026-12-10: type 3 comes in four and five lines, type 4 in five; dealt as a cap over the looks, the fourth line was 1-3% of the windows against the real 14-43%, type 4 gave up its faces or fell to two flush lines) (the wall's own dice; the real windows by the width of their label, 2026-12-10: the monolith's shares, a third line from 6 px and a fourth only from 13 px, left the thin walls two-line boxes); a pale window (the row of pale windows below) is not capped~~ | the monolith's rule, back 2026-12-10 (the author: the lines as they were); the shares measured on the real windows 2026-12-10 (dense windows by the originals) |
| windows by the thickness of their wall | in walls under 6.0 px 0.08 of the windows placed are kept; the lines 2.0 px from line to line at the network's input at least where they stand on its pixels (a white pixel between, as the stand draws them), 3.0 where they stand on no grid of pixels (a sheet drawn at a scale off the input's pixels) -- two px of paper between hair lines smeared over two pixels each, white as in every picture of this spec; a mush window as on the pixels, grey through by its own rule (M02), every window, pale ones too (the author, 2026-12-17: "not one picture of the spec has such black windows"; at ~~2.0~~ off the grid the one px of paper was greyed to 145 by the lines, the window a dark bar; the real dense windows had the 10th percentile of the step at 2 px in labels under 10 px, the median 3: 2026-12-10, the originals D01-D10); ~~the legs of a bay and the thick windows (R72, R75) keep 1.75 px of paper between their lines and 1.5 of antialiasing at each side~~ (2026-12-16: every line keeps the same measures, "One look a plan", 2) | the real windows, 2026-12-09, 2026-12-10 |
| the background of a window | the sheet's paper, 255.0 levels, from face to face, whatever the lines | R83 |
| the windows' lines against their wall (R78) | one of ten offsets a plan over the darkest of the wall, the deciles of the 372 real plans less the thin line's own loss: on solid walls 20.0 darker, then 0.0, 25.0, 40.0, 55.0, 65.0, 75.0, 95.0, 115.0, 145.0 lighter; on grey walls 30.0 and 10.0 darker, then 10.0, 25.0, 45.0, 55.0, 70.0, 75.0, 90.0, 105.0 lighter | the real plans, 2026-12-10 |
| pale windows | 0.15 of the plans (fewer than the real, 59 of the 253 real plans with windows of lines: the author, 2026-12-15, "fewer pale plans" -- they come by whole plans and one plan swings a set past the audit of the windows paler than nature); ~~in such a plan a share of its windows picked from 0.12, 0.17, 0.36, 0.81, 1.0 (the real quartiles: most pale plans mix pale and dark windows), the wall's own dice;~~ (2026-12-16: every window of such a plan pale, "One look a plan", 1); any type and any count of lines, two included (a third of the real ones); the lines 40.0-80.0 levels under the paper of the gap as drawn (seen at the network's input a median of 52-58, the real 54), their step as every window's (the row of windows by the thickness of their wall) -- a light band with its lines barely seen is a pale window, as the originals L02, L05, L09 | the real windows, 2026-12-10 (The originals: pale windows) |
| a sill off a face (R45) | type 4: 0.2 of its plans with the faces drawn (six of its thirty originals: A17, A19, R23, R21, G02, A14), a box of hair lines off the face into the room, never to the street (the author, 2026-12-18; was: off the face the band stands at), 0.2-0.6 of the thickness deep, past the jambs by up to 0.3 of the thickness a side; labelled with its window (since 2026-12-15) | R45, the real windows, 2026-12-10 |
| a small picture blown up (R20) | 0.0 of the plans (withdrawn by R59; was a quarter) | R59 |
| ~~bay windows (R72)~~ | withdrawn by the author, 2026-12-17; ~~0.4 of the plans (back 2026-12-15; off since 2026-12-10); 0.3 of the windows of their straight outer walls, one at least, 0.04 of the frame long or longer; the legs 0.25-0.6 of the gap length deep; a V, a trapezoid, an arc of 5-7 legs 0.4 / 0.3 / 0.3; only where the bay's box meets no other wall~~ | here |
| windows through posts | 0.4 of the windows followed by a pier go on as a row through posts instead: 2-4 windows of one length, the posts 0.4-1.2 thicknesses long, 4.0 px at least (half that until 2026-12-15: unseen in a thin wall, three labels on what read as one pale window); each window labelled to its jamb, the posts wall | windows through posts, 2026-12-15 |
| a line along the outer face; piers between windows (R69) | 0.3 of the plans, 1-2 outer walls with two windows or more, 1-2 hair lines 2-5 hair widths off the face; a pier after 0.5 of the windows, 0.5-3.0 thicknesses long | here |

## The audit

**The audit loosened to the generator** (the author, 2026-12-17). The generator rewritten by this spec (v101.19) broke four checks on its validation set -- fewer lines seen than drawn 14.9% (the limit 13%), more lines 4.6% (3%), a window not lighter than its wall 1.2% (none), its light part 4.9% (none) -- and at e140 found every window of the `2_png` plan, the ones v101.14-v101.18 kept losing. The author: a hard audit kept out the ugly windows the world is full of, which the eye still reads as windows; the audit is fitted to the code. The four are measured and reported, and stop no build.

| check | rule | limit |
|---|---|---|
| a mush window: left out of the checks of pale lines (`window_paler_*`) and of the lines and the paper between them (`window_merged`, `window_extra`, `window_edges`, `window_paper`, `window_bg`), pale and blurred by its rule; its length and its lines against the wall checked as any window's | mush windows | the author, 2026-12-16 |
| the share of each type among the windows drawn (`tools/evaluate_windows.py`) | the four types | measured, no limit until the real shares are measured |
| a type 2 window in a wall thicker than the thin walls it is found in | type 2 | none |
| a line of a window running on past its label over paper, into no wall and no other label: a part left unlabelled (`tools/evaluate_window_runs.py`, 2026-12-15) | every window labelled whole | none (0 of 1292 on the 300 check plans; 204 of 247 labels cut short caught) |
| a window with fewer lines inside its label than drawn: merged | R45, R63 | ~~13% of the windows~~ measured, no limit (the author, 2026-12-17: the audit fitted to the generator written by the spec, see below) |
| a window with more lines inside its label than drawn (a band narrower than the wall, labelled face to face since 2026-12-15, counts its faces across the gap and its sill as drawn) | types 3 and 4 | ~~3% of the windows~~ measured, no limit (the author, 2026-12-17: the audit fitted to the generator written by the spec, see below) |
| a window that is not mostly its paper: the dark over half of its box at the network's input, or a grey light level less than 100 over its lines | R77 | 22% of the windows (the real by the same measure 18.9%: 26.7% of those whose label is under 10 px, 9.3% of the wider; three seeds 19.1%) |
| a window of lines (not type 2) whose box at the network's input is darker than the paper less 12 levels (its 80th percentile under 243) | R83 | 50% of those windows (the real by the same measure 49%: dense windows keep no paper of 255 between 1 px lines; three seeds 30%) |
| a straight window with fewer than two lines seen across its gap from face to face | R82 | 2% of the straight windows |
| a window paler than nature: its contrast at the network's input (its box, the 80th percentile against the 5th, the measure of the real windows) under 25, 40, 60 levels; one check a level | never paler than nature | the real share and the seeds' spread: 1%, 4%, 10% of the windows (the real 0.6%, 3%, 8.2% of 2225; three seeds of 200 plans with the dense windows 0.1-0.4%, 1.3-3.3%, 6.5-9.7%) |
| a pale window (`pale`): only the contrast (never paler than nature) and the length; its lines merge into a light band as the real pale windows do, so the checks of the paper between dark lines (merged, extra, mostly paper, the background, the edges seen) leave it out (2026-12-10) | pale lines | -- |
| a window shorter than 2 thicknesses of its wall | R79 | 1% of the windows |
| a window in a wall under 6 px at the network's input | where windows stand | 12% of the windows (the real: 7%) |
| a plan whose windows differ in type, in pale or in mush (`window_one_look`) | "One look a plan", 1 | none |
| the lines of a straight window, read where every line drawn is told apart at the network's input: two neighbours under 2 px from line to line (`window_step`), a line under 0.9 px (`window_hair`), the paper between two neighbours over three widths of the thicker (`window_wide_paper`; the sill box's line left out). A line's width is the ink it holds in px of the window's darkest tone, a thick line's its rows at half its depth; read to a quarter of a pixel, as the drawing fills | "One look a plan", 2; ADR 0026 | none |
| a band narrower than the wall in a wall under 6 px at the network's input (`window_band_thin`); the knotted line in a wall under 10 px (`window_knots_thin`) | "One look a plan", 3; R75 | none |
| a straight window not lighter than its wall: the plain mean over its gap from face to face against the wall beside it, the lightest of the stretches a thickness long a quarter, one and two thicknesses off either end of the window's label, on the wall and clear of every other label and of the door frames drawn over the wall's ends (the plan's record, `frames`); equal breaks it (`window_not_lighter`) | Details, "the whole opening lighter than the wall" | ~~none~~ measured, no limit (the author, 2026-12-17: the audit fitted to the generator written by the spec, see below) |
| the same window's light part under 40 levels over the wall's, the darkest of the stretches, read on the wall's own rows (its label is filled half a pixel past each face: the outer row may be the paper beside it) (`window_light_part`); mush windows left out | Details | ~~none~~ measured, no limit (the author, 2026-12-17: the audit fitted to the generator written by the spec, see below) |
| a window's lines darker than the wall beside it by more than the darkest offset of the recipe (`window_dark_lines`) | R78 | measured, no limit |
| a window of lines with no paper inside: its middle third darker than 100 in more than 0.8 of its pixels (`window_black`; the sheet's spec, R28, R63) | R28, R63 | 4% of the windows of lines |

2026-12-16: `tools/evaluate_windows.py` rewritten by this spec with the generator. Every check reads the finished
sheet at the network's input; the image entry gives only where a window is and what its plan's look is. Out: the bar's
width (`window_thick`: the bar is not drawn), `window_lines_lost` and `window_to_wall` (the redraw they counted is
gone), the `--ink` run (now the check `window_black`). The lines are read by their ink, so that the softness of a sheet
(R94) does not change their number: the profile across the gap is cut at its lightest rows, two tops being two lines
where the row between them is nearer the paper than either.
