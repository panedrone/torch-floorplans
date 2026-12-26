# Windows

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/training/generator/windows/windows.py`, checked by `tools/training/generator/windows/evaluate_windows.py`.
Rule numbers are those of ADR 0006, kept: the code and other ADRs cite them.

## Rules

R20. (Withdrawn by R59, 2026-12-08.) A blurred window is a window. A drawing often comes as a small picture blown up: the thin lines of a window
     smear into a grey band in the wall's line. The set shows such pictures, with the labels unchanged.
     Measured (220 windows of 30 clean synthetic plans, `v40d2` e140): found 0.90 clean and at blur 0.8 px (the most
     the training showed), 0.76 at blur 2.5 px or x0.35 with JPEG 60, and a wall in their place 0.05 -> 0.14.

*No crops (R20): withdrawn.*

R45. A window is the band of its parallel lines (the author, 2026-12-06, on two pool plans and their predictions:
     "a window, I think, is not one stick in the gap of the walls ... usually it is two parallel sticks, three, and I
     think four came up too. What has to be taken is not all the sections including the inner joints, but only the
     parallel parts and a little at the edges"; "there are two cases: a thin window inside a thick wall, with
     offsets, and parallel lines running flush with the wall"; "if there is a sill and an offset, we do not take them
     ... they breed the 'variety of forms' nobody needs, harmful even").
     Looked at (not the author's words): the 24 windows the model found on the 7 plans of the viewer's gallery and the
     two plans of the finding. None is one line; 2, 3 or 4 parallel lines, three most often. Both cases are there:
     lines from face to face of the wall, and a thinner band of 2-3 lines inside a thick wall, in the middle or
     pressed to one face, with short ink blocks of the frame at its ends and paper between the band and the faces.
     Twice the outer line runs past the wall's face: the sill. Up to now the generator labelled every window as the
     whole wall gap, and in 30% of the plans drew its two lines 0.2 of the thickness off the faces, in 15% one line on
     the axis: the label held paper the drawing did not.
     - A window is drawn as 2-4 parallel lines along the wall from jamb to jamb (the one line on the axis of a sketch
       is withdrawn by R56). The band of the lines is of any width against the gap and stands anywhere across the wall, but
       never past a face, neither out nor in (amended 2026-12-07, the author: "better to write the rule that a window
       may be of any width relative to the opening and shift by any distance from the centre, but not stick out
       either outward or inward"): the whole thickness (flush with the faces), or thinner, 0.15-1.0 of the thickness
       -- pressed to one face, or anywhere between the faces, its offset from the axis even over the room left. A
       band within 2 px of the thickness is flush. One look of the windows a plan. A band pressed to a face is
       `WIN_FACE_MIN` 5 px and 0.2 of the thickness wide at least (R56: thinner lines at a face are no window).
     - A window is never one thin line at the edge of the gap (the author, 2026-12-07: "what is impossible for windows
       is the way the drives into a garage are drawn: a single thin line at the edge of the opening"): that is the
       garage door (Plan features, `add_garage_front()`, unlabelled). An inset band is `WIN_BAND_MIN` 3 px wide at
       least: before, 5% of the inset bands on walls of 4-13 px were two lines 2 px apart pressed to a face, which a
       blur or a resample (R20, R28) makes one line at the edge. `tools/training/torch/eval_garage.py` measures it (the author,
       the same day: "such cases have to be covered by an evaluator"): the generator writes the gaps with the
       garage line into the image entry (`"garage"`), and the evaluator gives the share of them a checkpoint finds a
       window (or a door, an opening) over, next to its recall of the labelled windows.
     - Pressed to a face is the window with a sill and no outer reveal (amended 2026-12-07, the author, on the 1951
       plan of the viewer's gallery: "most likely the case when there is a sill but no outer reveal is not taken
       into account"): the lines run along one face of the wall, the rest of the gap up to the other face is
       paper, the niche of the sill. Measured on that plan (not the author's words): two lines, the band 0.21 and
       0.25 of a wall of 28-30 px, the paper niche on the room side; the generator drew it in 0.2 of the plans and
       never thinner than 0.25 of the wall.
     - A wide window with a narrow sill and a narrow outer reveal (amended 2026-12-07, the author, on a pool plan
       whose windows `v66` e150 does not find: "it seems not to know such windows -- when the window is wide and the
       sill and the outer reveal are small"): the faces of the wall run on across the gap as lines, and between them
       a wide band. Measured across one window of that plan (not the author's words): a wall of 29 px, four lines,
       at 0, 6, 22 and 28 px -- a band of 16 px, 0.55 of the wall, in the middle, and strips of 6 px at the faces.
       The generator drew an inset band of 0.6 of the wall at most, and never a face line over the gap. In
       `P_WIN_RIMS` of the plans with an inset band the two faces are drawn across every window gap as lines (one
       face only where the band is pressed to the other); the label stays the band, the strips at the faces and
       their lines are the sill and the reveal: background (the rule above).
       ![R45 amended, as drawn (inset bands only, for the picture): any width, anywhere across the wall, never past a face; the face lines over the gap in some; the label in red.](img/0006-r45-wide-windows.png)
     - In some plans lines across the band at its two ends, ink blocks of the frame at the ends of an inset band (on
       a flush one a block would be the wall going on), a sill line off one face of the wall, a little longer than
       the gap.
     - The label is the band: from the outermost line to the outermost line plus `WIN_MARGIN` 1 px a side (never
       past the faces), from jamb to jamb along the wall; the frame blocks and the end lines are in it. The sill, the
       reveal (the paper between the band and a face) and whatever stands out of the wall are not: they are
       background, not wall. A flush window is labelled as before, the whole gap.
     - Not a sliding door: the leaves of `door-s` are staggered across the thickness with a step in the middle; the
       lines of a window run whole from end to end.
     - No unlabelled run of thin parallel lines outside a gap is drawn against it (the author, 2026-12-06: the hollow
       walls were not so much the counter-example of a window as "a source of a conflict of classes, and of no
       decision as the consequence"): the same picture under two answers -- a wall on a long run, a window between
       jambs -- left the model nothing to decide by; drawn as background it would be the same conflict with
       background instead of the wall. The cost, the one R42 took: a real hollow wall may be found as windows.
     Not known: whether a band of 3-5 px at the model's size is found as surely as the whole gap was. The validation
     sets of the earlier data label the whole gap; a measurement against them says nothing about this rule.

![rule 45 crops](../images/rule_45.png)

*R45, crops of the generator: windows and their labels (red). Labels: windows red.*

![R45, as drawn (16 plans at the drawing's scale): windows of 1-4 lines, flush or inset, with end lines, frame blocks or a sill; the label in red.](img/0006-r45-windows.png)

R47. A balcony is drawn and not labelled (the author, 2026-12-07, on three pool plans with `v66` e200, where many
     windows have a balcony outside -- an outline, often with a cross: "balconies, by the way, also need to be drawn,
     but not labelled"). The generator drew none; the sill and the reveal are background by R45, and so is the
     balcony.
     - In `P_WIN_BALCONY` of the plans `BALCONY_GAPS` of the windows and of the doors (`door`, `door2`, `door-s`) of
       the outer walls get a balcony: an outline off the outer face (the face whose point lies outside the plan's
       outline), about as long as the gap (from 0.1 shorter to 0.15 longer at each end) and 0.3-1 of its length deep,
       6 px at least, with a cross corner to corner in `P_BALCONY_CROSS` of them; in the ink of the windows; not drawn
       where it would cover another wall, the swing of a door that opens out, or leave the canvas. A balcony is
       always outside a window or a door: there is no balcony without a way out to it (amended 2026-12-07, the
       author: "the door exits to a balcony must be labelled" -- as doors, by their class; the balcony behind them
       not).
     - Unlabelled: the window keeps its band (R45), the door its gap and swing; nothing of the balcony is in a label.
     - The label follows the drawing, not what the opening is for (the author, 2026-12-07: "if the door to a balcony
       looks like a window, and so it often is, it must be labelled as a window"): a way out drawn as window lines
       only, with no leaf and no swing, is a window with a balcony; a leaf or a swing makes it a door, a sill under
       it too (R46).
     Not done with it (the author, the same day: "we hurried with the sections; the main thing was not to take in the
     sills and the reveals, and we rushed to mix in a second experiment"): the mullions that split a real window into
     sections, seen on the same plans, were left out of it -- and taken up as R48 the same day.

![rule 47 crops](../images/rule_47.png)

*R47, crops of the generator: balconies, unlabelled. Labels: windows red.*

![R47, as drawn (every outer window offered a balcony, for the picture): outlines off the outer face, some with a cross; the window labels in blue.](img/0006-r47-balconies.png)

R48. A window with mullions is one window (the author, 2026-12-07, on three pool plans with `v66` e200: "it seems
     not to recognise the sections inside a window, and it very much likes to confuse windows with the green"; and:
     "the generator must draw the mullions, but label them as part of the window; take it in as one region").
     Looked at (not the author's words): the 12 windows and sliding doors `v66` e200 found on those plans. The
     windows are 2-3 thin lines from jamb to jamb, split in the middle by a mullion -- two close lines across the band
     or a small box. The three found as sliding doors are all windows with a mullion in the middle; twice a box found
     stops at the mullion, one section of two; one window of three with mullions is not found. The generator drew no
     mullion (R45: whole lines), while the two leaves of a `door-s` meet and overlap right in the middle of the gap: a
     step in the middle was the sliding door's alone.
     - In `P_WIN_MULLION` of the plans the band of every window is split by 1-3 mullions (`WIN_MULLIONS_W`), one in the
       middle most often, the sections near equal (each place moved by up to 5% of a section); as many as leave
       sections of 6 px. A mullion is two close lines across the band, 1.5-3 px apart, or a small outlined box across
       it, 2-5 px long (`P_MULLION_BOX`).
     - The box filled (the author, 2026-12-08, sending `looking-for-feedback` at `v81`; looked at by the editor):
       two windows there with a small box in the middle were found as sliding doors, half of one and the whole of
       the other with the slider next to it. On the drawing the box is filled black across both lines; the generator
       drew it outlined only, close to the stile box of a sliding door (R61). In `MULLION_BOX_FILL` of the plans with
       boxes the box is filled with the window's ink.
     - Amended 2026-12-09 (R80): the sections 1.5 wall thicknesses at least, a box at most a quarter of its section.
     - The label does not change: one region, the band from jamb to jamb (R45), the mullions in it.
     - The sills of R46 take the plan's mullions too: a door gap that looks like a window still.
     - Not changed: the leaves of `door-s` stay staggered across the wall's thickness; the lines of a window and its
       mullions stay in one band.

![rule 48 crops](../images/rule_48.png)

*R48, crops of the generator: windows with mullions. Labels: windows red.*

![R48, as drawn (every plan given mullions, for the picture): one, two or three, as close lines or small boxes; the window label in red, one region from jamb to jamb.](img/0006-r48-mullions.png)

R52. The two ends of a window are independent (the author, 2026-12-07, on two photographed pool plans with `v68`
     e060: "but there is a separate kind of windows that have a door or a wall on one side, not very symmetric to
     the other side of the opening, and even across"). Looked at (not the author's words): a window starting right
     at the face of a wall that meets its wall -- in a corner, or where a partition joins it -- with no piece of
     wall at that end; a balcony door in the same wall right next to a window, only a thin post between them; the
     other end a common jamb. The generator kept every window `wl.t + 3` off the end of its wall and off every joint
     and every other gap, so a window always had two equal jambs and a piece of wall at both ends; the only gap
     next to a window was the sidelight of an entry door (narrow, by its door).
     - Flush with a joint: `P_WIN_FLUSH` of the windows of the outer walls are tried first with one end at the face
       of a wall meeting their wall (a corner or a joined partition, the spots of `block_junctions()`), with no
       wall piece at that end; the other end as any window's. The window's label is its band (R45) up to that
       face.
     - A balcony door by the window: `P_WIN_DOOR` of the windows of the outer walls get a single swing door in the
       same wall on one side, a post of `WIN_DOOR_POST` thicknesses between them (thinner than any pier: a post of
       3 px or less is no labelled wall); the door labelled as any door, the window as any window.
     - Never more than that: the jambs at the other end, the gaps and the joints elsewhere keep the distances they
       had.

![rule 52 crops](../images/rule_52.png)

*R52, crops of the generator: ends of windows. Labels: walls green, windows red.*

R56. Thin lines at the edge of a gap are no window (the author, 2026-12-07, on a plan of the viewer's gallery with
     `v72` e200: "we taught the synthetic set, very wrongly, to label windows made of one stick that lie at the edge of
     an opening ... more such examples without labels are needed, to teach it to ignore them; or, if the line is thick
     enough, let it be a wall"; then: "rather, my example is how windows must not be labelled; the garage lines are
     not that case, there the openings are clear and the lines thin"). The plan: a loggia, its open sides closed by
     glazing of 3-4 hair lines about 3 px across in all, along the outer edge, from a wall's end round a corner to the
     next wall; `v72` e200 found both runs as windows. Looked at (not the author's words): the generator labelled a
     band of 2 lines pressed to a face from 0.15 of the wall and 3 px (R45), and one line on the axis in 0.05 of the
     plans, a window; nothing thin at the edge of a long gap was ever drawn unlabelled -- the garage line stands only
     in bays of a garage front and in the empty gaps of a share of the plans.
     - A loggia: in `P_LOGGIA` of the plans 1-2 outer walls `EDGE_T_MIN` px thick or more (x PX, never under 7 px) get one long empty
       gap, `LOGGIA_LEN` of the longest run free of junctions and other gaps, with an edge.
     - The edge, one of two, along one face of the gap from jamb to jamb: the stick -- 1-3 hair lines 1 px apart in
       the windows' ink, unlabelled (the gap stays an empty passage); or, in `EDGE_SOLID` of them, a solid stroke of
       the walls' ink `EDGE_SOLID_W` of the thickness (`EDGE_SOLID_MIN` px at least, 2 px short of the thickness at
       most), labelled wall: a line thick enough is a wall (R6).
     - `EDGE_GAPS` of the other empty gaps of the outer walls `EDGE_T_MIN` thick or more, in the plans with a
       loggia, get an edge too (a gap with the garage line of Plan features keeps it).
     - Not a window: the band of a window pressed to a face is `WIN_FACE_MIN` 5 px and 0.2 of the thickness wide at
       least (R45), the stick 3 px at most; the one-line window on the axis (R45, 0.05 of the plans) is withdrawn.
     - An edge gap is not figured (R55), as a garage bay is not.
     Not drawn: the glazing turning a corner of the outline (each wall gets its own gap); the stick is not written
     into the image entry, no evaluator measures it.

![rule 56 crops](../images/rule_56.png)

*R56, crops of the generator: thin lines at gap edges, loggias: no window. Labels: windows red, doors orange, sliding doors blue, openings purple.*

R66. A window may be sunk into the wall (the author, 2026-12-08, on `example4` at `v81` e140, its two lower windows
     not found: "maybe the synthetic set has no cases of this being set into the wall"). There the wall (16 px) stops
     at the faces of the gap, but the window runs on into both wall ends by about 0.75 of the thickness: a white
     square outlined in ink sunk into the wall at each end, about as wide as the band (half the thickness), a small
     box beside it, and the band of the window's lines from box to box; the faces drawn across the gap. The
     generator drew a window's ends only inside the gap (the ink blocks of `P_WIN_BOSS`).
     - In `P_WIN_SUNK` of the plans whose windows have an inset band (R45) of 2 lines or more, every window that has
       enough wall at both ends is sunk: its band runs on `WIN_SUNK_DEPTH` of the thickness into each wall end over
       a white fill, there a square outlined in the window's ink, the band wide, and between it and the gap a small
       box half its size; the lines run from box to box.
     - The label stays the window's band inside the gap (R45, R65): the squares and the band's run in the wall lie
       in the wall's label, the wall's pieces unchanged.

![rule 66 crops](../images/rule_66.png)

*R66, crops of the generator: windows sunk into the wall. Labels: windows red.*

![The generator of v87 (300 plans, seed 2): figured gaps (rows 1-2), windows inset in the gap, labelled without the sill and the outer face (rows 3-4), sunk into the wall ends with their boxes (row 3, crops 1, 2, 8)](../images/windows_v87s_fig_inset.png)

*The generator of v87 (300 plans, seed 2): figured gaps (rows 1-2), windows inset in the gap, labelled without the sill and the outer face (rows 3-4), sunk into the wall ends with their boxes (row 3, crops 1, 2, 8).*

R69. The wall between two windows is a wall, and a line along its face does not make it a window (the author,
     2026-12-09, on two pool plans with `v84`: "windows and walls tend to overlap"). Looked at (not the author's
     words), `v84` e080-e200:
     - `2_png_jpg.rf.a8e43ce4...`: the right outer wall is grey-framed, 7 px (dark face lines, a flat grey of about
       130 between them). Its piece from the living-room window to the corner was found as a window over the wall
       at e080-e160 (0.52-0.64, the threshold 0.5), not before e080 and not from e170. The bedroom window above it
       (a light band with dots, a sill line off the outer face, a wardrobe right against it inside) was found weakly
       (0.52-0.65) up to e130, running onto the wall piece next to it, and is lost from e140: a wall from face to
       face in its place.
     - `1_png_jpg.rf.b577c0ab...`: a grey-framed piece of the right outer wall between two windows, with a light line
       along the outer face that runs past both windows and over the piece; found as a window 0.53 over a wall 0.82.
     - `1ecc3b3c...`: a window of three light lines in a black wall is found (0.99); a wall box (0.79) runs through it
       from jamb to jamb.
     In the generator the lines of a window end at its jambs (R45), the sill line a little past them; nothing runs
     along the outer face of a wall past a window, so a light line along the face was always part of a window. How
     often the generator draws a short wall piece between two windows, per wall style, is not measured.
     - In `P_FACE_LINE` of the plans, on 1-2 outer walls with two windows or more, a line along the outer face: 1-2
       hair lines (R63) in the windows' ink, `WIN_STEP` - 1 to `WIN_STEP` + 2 hair widths off the face and
       `WIN_STEP` apart (0-3 off and 2 apart before 2026-12-09: a line right at the face merged with the window's
       line on it, data v86, `tools/training/generator/windows/evaluate_windows.py`), from a window past the wall pieces
       between the windows to the next window or to the wall's end. Unlabelled, background: outside the wall's
       thickness, as what stands off the outer face (R49). Not the run R45 forbids: one or two lines off the face,
       never inside the wall.
     - A short wall piece between two windows, `PIER_WIN_LEN` thicknesses long, in every wall style (solid, grey,
       grey-framed): a wall, labelled as a wall; each window labelled from its own jamb to its own jamb (R45, R52),
       never onto the piece. `place_openings()` drew such a pier after 0.35 of the windows, 0.7-1.8 thicknesses
       (never in the recipe); now after `PIER_WIN` of them (amended the same day, when the rule went into the
       generator; the author on `trehetajnyj...` and `2.jpeg`: "and the small piers on the large sheets too").
     - Not covered: the wall box running through a window (`1ecc3b3c...`): the labels already stop the wall at the
       jambs; left to the loop. The lost bedroom window is looked at, not decided.
     Not known: whether the line along the face costs the windows whose sill line is long (R45).

![rule 69 crops](../images/rule_69.png)

*R69, crops of the generator: lines along the face of walls between windows. Labels: walls green, windows red.*

R72. A bay window is the windows round its projection; the floor inside it is no door (the author, 2026-12-09, on
     `2_x0.5` of the viewer's pool, a photographed plan, with `v84` e200: three `door2` found at the V's on the rear
     wall of the breakfast room and the family room, and one over the whole floor of the round bay of the living
     room; asked what the V's are: "they are bay windows, projections of the windows"). Looked at (not the author's
     words): a V is two lines from the jambs of a gap meeting at a point off the face -- exactly the generator's
     partially open double door with no arc or with the chord (arc modes 1 and 3), the only V the set ever drew at a
     wall; the round bay is a run of short window pieces on an arc, and the generator drew a projection of the
     outline (`outer_polygon()`) but never a bay of windows standing out of one gap.
     - In `P_BAY` of the plans `BAY_WINS` of the windows of the straight outer walls (one at least), 0.04 of the
       frame long or longer, become bays: the gap in the wall stays empty (the room goes on into the bay), and out
       from the outer face stand its legs, from jamb to jamb -- a V of two, a trapezoid of three or an arc of 5-7,
       by `BAY_SHAPE` -- `BAY_DEPTH` of the gap length deep.
     - Every leg is a window band (R45): 2 or 3 lines along it, the band half the wall's thickness (3 px at least, 8
       at most); labelled `window`, each leg its own rectangle, tilted as the leg is. The floor inside the bay and
       the gap in the wall are unlabelled.
     - Only where the bay stands free: its box meets no other wall; a bay out of the frame makes the plan drawn again,
       as any label out of it.
     - Not changed: the windows in the wall (the rest), the balconies (R47, never at a bay), the projections of the
       outline.
     Not known: whether a V of one thin line (as on `2_x0.5`, seen small) is then read as a window band; a window
     is never one thin line (R45, R56), so the V of the set has two lines at least.

![rule 72 crops](../images/rule_72.png)

*R72, crops of the generator: bay windows. Labels: windows red, doors orange, sliding doors blue, openings purple.*

R75. A window may be one thick line in the middle of the gap between two face lines (the author, 2026-12-09, with
     a crop of a real plan: a gap between two hatched wall ends, two thin lines along the faces and one thicker
     line between them with small knots on it: "there are two categories of windows: 1) a fat thick line, maybe with
     knots on it; 2) two lines and more. The first category has to be limited in thickness against the thickness of
     the gap, and in its position inside the gap: a thin line nearer the middle. Otherwise it cannot be told from a
     thin wall or from a garage door -- and a sill and an outer line to the street must be there. The second may be
     anything, in relative thickness and in position, and that is most likely described by the rules already. The
     first category is labelled by the gap, the second as it was, by its outermost lines"). Not the one line of
     a sketch withdrawn by R56: with the sill and the outer line it is three lines, and its label is the band of its
     outermost lines (R45) -- the whole gap.
     - In `P_WIN_THICK` of the plans the windows of the walls 10 px thick and more (`WIN_THICK_T`) are drawn so: a
       hair line along each face across the gap (the sill inside, the outer line to the street), and between them
       one solid line `WIN_THICK_W` of the wall's thickness wide (a hair at least), its middle at most
       `WIN_THICK_OFF` of the thickness off the axis, with `WIN_STEP` hair widths of paper at least between it and
       each face line (narrowed to keep them). The face lines are hair lines, never thicker than the line
       (amended 2026-12-09, the author: "the line in the middle need not be thick: it may be like the outer
       ones, and so we pass smoothly into type two" -- three equal hair lines on a gap, with its outer ones on
       the faces, are a window of R45 labelled the same; until then the line was `WIN_THICK_RATIO` 3 hair widths
       at least, 2 px at least, `WIN_THICK_W` 0.12-0.33; the author before that, the same day, on a window of three equally fat bars: "such a thing does not
       exist in nature: if the window is a thick line, the sill and the outer reveal are much thinner"; the bars
       came from the hair of R63 chosen for the factor the dice threw, before the paper of R28 raised it -- the
       plan is drawn again with the hair of the raised factor). The windows of thinner walls of the plan are drawn as the plan's other
       windows (R45).
     - Knots: in `WIN_THICK_KNOTS` of those plans the line is split by knots into equal sections, the section
       `WIN_THICK_KNOT_STEP` 1.5-8 wall thicknesses (log-uniform; 6 line widths at least), as many knots as the
       length gives (none where it gives one section); small filled squares or dots 1.8-2.6 times the line's width (1.3-1.8 in the draft: hardly seen; on the
       example about 2-2.5), never closer to a face line than a hair width of paper.
       The author, the same day: on the first crops "your knots for the thick lines are too frequent; let us not
       forget these are windows, and the knots are far from the main thing in them"; "and that there may be no
       knots at all"; then "I did not see windows with several knots on the crops; and we understand that it may
       be a very long window too -- a shop window of life, not only the little embrasures you showed me" (R76); and,
       with the example again, "we realise our insignificance: both the period of the knots and the length of the
       window may be very varied". Measured on that example (not the author's words): a gap of about 8.4 wall
       thicknesses, three knots, four equal sections of about 2.1 thicknesses. A step of 0.8-1.5 m and none on a
       window shorter than two steps (the draft of the same day) gave it no knots.
     - Labelled `window`, the whole gap from face to face (R45: its outermost lines are the faces).
     - Not changed: the windows of two lines and more (R45-R48, R66); their labels.
     - The paper of R28 is kept for them too: a shrink leaves `WIN_PAPER` between the thick line and each face
       line, and between every knot and each face line (amended the same day: square knots on walls of 8 px on a
       sheet shrunk to 0.72 came up to the face lines and the window read as a dash across the band).
     The evaluator `tools/training/generator/windows/evaluate_windows.py` (the author, the same day: "and we understand that the second
     category takes in neither the edge of the sill nor the edge of the outer wall; the evaluator has to check")
     reads every window of a set across its middle, after the resample of R28, as the network gets it: a window of
     R75 has three runs of ink, the outer two on the faces, the middle one not wider than `WIN_THICK_W` allows and
     near the axis, the face lines much thinner than it; a window of two lines and more has as many runs inside its label as it has lines, the
     outermost at the label's edges -- no face line, no sill, no reveal inside it -- and its lines not merged.

![rule 75 crops](../images/rule_75.png)

*R75, crops of the generator: one thick line between two face lines. Labels: windows red.*

![windows as one thick line between the sill and the outer face; the first five with knots](../images/windows_thick_v87i.png)

*windows as one thick line between the sill and the outer face; the first five with knots.*

R76. A window may be long: a shop front, a glazed band (the author, 2026-12-09, on the crops of R75: "it may be a
     very long window too -- a shop window of life, not only the little embrasures you showed me"). Measured on 150
     plans of the generator before this rule: a window was at most 0.17 of the sheet long (the lengths of R45:
     0.035-0.17 of the frame, or 6-22 px), its median 3.6 wall thicknesses; nothing like a front glazed from end
     to end.
     - In `P_WIN_LONG` of the plans `WIN_LONG_WALLS` of the straight outer walls longer than 0.2 of the frame get
       one long window first, `WIN_LONG_LEN` of the wall long, 1.5 thicknesses and 3 px off its ends at least; the
       wall's other windows and doors take what is left of it.
     - Drawn and labelled as every window of its plan (R45-R48, R75): its lines, mullions, the thick line and its
       knots at the step of a frame.

![rule 76 crops](../images/rule_76.png)

*R76, crops of the generator: long windows (over 10 wall thicknesses). Labels: windows red.*

R77. A window is mostly its paper; its lines are a small share of it (the author, 2026-12-09, on the crops of v87:
     "the area of the lines is only a small share of the label's area -- I see black rectangles with little white
     holes, or it may all be grey; the lines are the dark, the background is always much lighter than the lines;
     the share of the dark to the grey may vary but there is always more background; how much exactly, look at
     the human drawings, and how much lighter one is than the other there too"). On the sheet, inside the label
     (`WIN_DARK_MAX`, `WIN_FILL_OVER`):
     - the dark -- the pixels nearer the label's dark level (its 5th percentile) than its light level (its 80th)
       -- is at most half of the label;
     - the light level is paper (200 and lighter), or a flat fill (glass) at least 100 levels over the lines.
     - Measured on the real plans (the labelled real plans, the 118 window labels whose pictures are there): the dark 0.33
       of the label at the median, 0.48 at the 95th percentile, over half in 5 (thin labels taking in the outlines
       of the wall); the light level under 200 in 5, filled glass of 140-175 with lines of 4-30; 6 of 118 break
       the rule (5.1%). (Withdrawn 2026-12-09: ~~light grey lines (160-210) on white paper in a quarter of them~~ --
       the blur of the 640 px pictures, not grey ink.) On 300 plans of the generator of v87 (2229 windows): the dark 0.45 at the median,
       over half in 33%; a grey light level with lines less than 100 under it in 16%; 43% break it.
     - Grey or black mush in a window is never a window (the earlier attempts by the tone of the wall around it are
       withdrawn: the colours may be anything).

![rule 77 crops](../images/rule_77.png)

*R77, crops of the generator: windows: mostly paper. Labels: windows red.*

![48 random windows of the generator of v87 after the window audit closed (R77, R78, R81-R83, R86)](../images/windows_v87s.png)

*48 random windows of the generator of v87 after the window audit closed (R77, R78, R81-R83, R86).*

R78. The lines of a window are never darker than their wall (the author, 2026-12-09, on the crops of v87: "I have
     never once seen the lines of a window darker than the wall, and you have it all over the place -- except, true,
     the thick single one"). The darkest of a wall is its ink where it has one (solid, grey-framed), its grey where
     it has none (grey); the lines of a window, its sill line, its mullions and the legs of a bay take that, not
     darker. The one thick line of R75 may be the walls' ink.
     - Measured, the window lines against the darkest 5% of the wall round them, on the real plans (the labelled real plans,
       51 windows with a wall labelled round them) and on 300 plans of the generator of v87 (2458), both at 640 px:
       darker by 30 levels and more in 0 of 51 real windows, in 25.5% of the synthetic ones -- the light windows' ink
       withdrawn in R62 the same day had put the walls' ink (0-60) into grey walls of 110-190.
     - Where the paper of the gap is not INK_CONTRAST (R62) over that darkest, the lines do not go darker: the paper
       of the gap is lifted to it (the floor stops at the face, as on the real plans, whose window paper is 207 and
       lighter in nine windows of ten).
     - Amended 2026-12-09 (the author, on the crops after R83, where the edges in the grey of their wall, a hair at a
       shrunk sheet, left a white slit in a grey wall, its lines not told from the paper: asked to choose between the
       walls' ink and the wall's grey, "rather make it half and half"): on a grey wall half the plans
       (`P_WIN_DARK_ON_GREY` 0.5, drawn per plan) draw the lines of a window in the walls' ink, the other half in the
       wall's grey as above. Measured on 300 plans (seed 2): the walls' ink everywhere, lines not told from the
       paper (R83) 0%, darker than the wall 23%; the wall's grey everywhere, 5.3% and 5.9%; half and half, 1.1% and
       15%. A window drawn darker than its wall on purpose carries `dark` in the image entry's `wins`; the audit
       counts R78 over the other windows only.
     - Amended 2026-12-09 (the same audit, `window_dark_lines` 4.1%, nearly all on grey-framed walls): a grey wall
       with a frame (R7's grey-framed) is a grey wall for its windows -- its frame is a hair that the resample turns
       grey, so the walls' ink in its windows read darker than the wall; the half and half of the amendment above
       holds for it too (`dark` marked). 4.1% -> 0.9%.

![rule 78 crops](../images/rule_78.png)

*R78, crops of the generator: windows on grey walls in the walls' ink, then others. Labels: windows red.*

![half and half (R78 amended): the windows of grey walls in the walls' ink in half of the plans](../images/windows_try3.png)

*half and half (R78 amended): the windows of grey walls in the walls' ink in half of the plans.*

R79. A window is at least two wall thicknesses long (the author, 2026-12-09, asking which missing rule draws the black
     boxes with white holes). The gap of every window is `WIN_MIN_T` thicknesses of its wall long at least: the small
     ones, those by a pier (R69), the sidelights of a door and those flush with a joint (R52) too.
     - Measured: the length of a real window label over its thickness, 2.0 at the 5th percentile, 4.7 at the median,
       under 2 in 4.7% (192 labels); on the generator of v87 the gap over the wall's thickness was under 2 in 38%,
       under 1 in 15% -- a quarter of the windows took 6-22 px whatever the wall, so a thick wall made a square hole
       with every line and mullion of the band in it.

![rule 79 crops](../images/rule_79.png)

*R79, crops of the generator: the shortest windows (under 3 wall thicknesses). Labels: windows red.*

R80. The mullions leave a window its paper (the author, 2026-12-09, on the same crops). The mullions a window takes
     leave sections `WIN_MULL_SEC` wall thicknesses long at least (and 6 px); a box across the band is at most
     `MULLION_BOX_SEC` of its section long; the filled box of R48 stays, it counts in the dark of R77.
     - The cause: sections of 6 px and boxes of 2-5 px, filled in half of the plans with boxes, on windows as short
       as R79 now forbids -- black blocks with paper left only between them.

![rule 80 crops](../images/rule_80.png)

*R80, crops of the generator: mullions leave the paper. Labels: windows red.*

R81. The paper between the lines is wider than a line as the sheet shows it (the author, 2026-12-09: "the area of
     the lines in pixels is always less than the area of the background"). The lines of a window band stand 4 hair
     widths apart (`WIN_STEP`; three of paper between); the paper the resample leaves (R28, `WIN_PAPER`) is counted
     less `WIN_AA` px of antialiasing; a hair is `HAIR_SEEN` px of the sheet at least (R63: the smallest whole
     number of drawing px that gives it), so that a hair is ink, not a grey haze.
     - The cause: the step of 3 hairs and the paper of R28 were counted in geometry; a line drawn with antialiasing and
       shrunk spreads over about as much as the paper between, and 649 of 2700 windows of v87 had their paper under
       190, greyer than the free paper round them (it was not the plan's tone). Real: the dark 0.33 of the label at
       the median, over half in 4.2% (118, at 640 px); v87: 0.47, over half in 36%.
     - Amended 2026-12-09 (the audit of v87's trial: `window_paper` 25.9% after R63's exact hair, 26% of the windows
       of two edges in walls under 6 px of the sheet): the edges of R82 stand ON the faces, a line straddling the
       face, half of it over the wall (as on the real plans: the sill line is the face line going on), no longer
       half a pixel inside the gap; the thick window's face lines too (R75). And the paper of R28 is `WIN_PAPER`
       3.5 px: at 2 and 3 px two edges with their antialiasing and the resample took over half the label of a thin
       window (25.9% and 10.2% of the windows), at 4 px no window was left in walls of 5 px and less at the input of
       1024 (R86's case), at 3.5 px 7.0% fail and 6% of the windows stand in such walls. Measured on 300 plans (seed
       2): `window_paper` 25.9% (inside) -> 13.9% (on the faces) -> 7.0% (and 3.5 px).

![rule 81 crops](../images/rule_81.png)

*R81, crops of the generator: windows in thin walls: paper between lines. Labels: windows red.*

R82. A window always has its two edges, the sill and the outer face; one line alone is never a window (the author,
     2026-12-09: "if a window is drawn as a single line, we drift by its meaning either into a garage door or into a
     thin wall between two thick ones"; and, on a crop of one line in a gap: "if a window is drawn as one line, it
     must also have the sill line and the outer wall line, thinner or the same"). One line across a gap is the
     garage door (R45, R56: a thin line at the edge of a gap is no window) or a thin wall joining two thick pieces.
     The forms of a window, counted with its edges (the author, the same day, on two pool plans, `classic3_b` and
     `avito1`: "a window may hold two lines too, when it is about outer walls; or else it is two lines close to each
     other inside, away from the sill and the outer wall, which are drawn"):
     - two lines: the edges alone, the sill line and the outer face across the gap, paper between (an outer wall);
     - three lines: the edges and one line between them, thin or thick (R75's type);
     - four and more: the edges and two or more lines between them, close to each other, away from the edges.
     The label (the author, the same day: "in the second case the label must not take in the sill and the outer
     wall"): the two-line and the three-line window are labelled from face to face, the gap; a window of four lines
     and more by its inner lines alone, never as far as the edges (its margin at most half the paper to them).
     By the thickness (amended the same day, R83): the edges and the middle only where the paper between them is
     `WIN_STEP` - 1 hair widths at least; on a thinner wall (from `WIN_EDGES_T`) the window is its two edges alone.
     The window of the edges alone takes no mullion (R80: a box across the whole thickness was a black block).
     So: the edges run across the gap over every window; a band of one line becomes the three lines of the whole
     thickness -- a face, the middle, a face (as R75); a flush band of two lines is the two edges, of three the
     edges and the middle; a band of more, or an inset band, puts its lines between the edges, `WIN_STEP` hair
     widths off each at least (an inset band is never pressed to a face any more: R56's band at a face would put a
     glass line on an edge); where two lines do not fit between them, the edges and the middle. The edges are drawn in the window's ink and its hair: never thicker than the
     middle line. A wall under `WIN_EDGES_T` px holds no window, and a window gap gets no niche of R55 whose narrow
     part is under it: the lines with paper between do not fit (amended 2026-12-09, on the crops after R83:
     `WIN_EDGES_T` 5 -> 7 px (~~7~~ 4 px since R86 the same day, the sheet's paper deciding); at 5-6 px the two edges a hair each at a shrunk sheet left a slit of 1-2 px, a wall
     with a crack rather than a window; the real window labels are 6.0 px at p10, 8.3 median at 640; on the first trial a band of three lines in walls
     of 3-4 px ran past its own label; in the narrow part of a niche, 3-4 px, the lines of a band merged into one).
     The audit counts the lines seen across every straight window (`window_edges`: fewer than two).
     - Found on the first trial of R78-R81 (300 plans, seed 2): the step of R81 on walls under 9 px left one line,
       its label a strip round it, ink through and through; R77 failed in 46% of the windows, most of them such.
     - Amended the same day: "two lines on the faces are the edges alone, an empty gap" (written first, with the
       bands of two such lines turned into three) is withdrawn by the author's words on `classic3_b` and `avito1`
       above: the two edges with paper between are a window.

![rule 82 crops](../images/rule_82.png)

*R82, crops of the generator: two-edge windows. Labels: windows red.*

![two-edge windows whose lines took over half the label, before R81's amendment of the edges on the faces](../images/windows_v87j_paper.png)

*two-edge windows whose lines took over half the label, before R81's amendment of the edges on the faces.*

R83. The background of a window is paper, and its lines are plainly darker than it (the author, 2026-12-09, on two
     crops of v87, grey lines in a grey gap: "the colour of the lines and the colour of the background must differ
     visibly; the lines are darker; the sill and the outer reveal belong to the background too; how much darker
     the lines are than the background we have found out several times"). From the sill to the outer face, whatever
     is not a line of the window is its background: the gap is cleared to paper before the lines are drawn -- the
     floor's tone of the room when it is light enough, else lighter -- and the lines stand `WIN_BG_OVER` levels
     under it at least.
     - Measured on the real plans (118 window labels at 640 px, the label's 80th percentile against its 5th): the
       paper 207 and lighter in nine windows of ten (median 242), the lines under it by 80 at the 10th percentile,
       136 at the median. `WIN_BG_OVER` is the 10th percentile.
     - With R78: the lines take the darkest of their wall, but never lighter than `255 - WIN_BG_OVER`; a grey wall of
       176-190 thus gets lines up to 15 levels darker than its fill, under the 30 levels R78 counts as darker.
     - Found on v87f: a window gap left in the grey of the wall, or a thin wall whose three lines left no paper
       between them -- grey lines on grey, the window a strip of wall.

![rule 83 crops](../images/rule_83.png)

*R83, crops of the generator: windows: lines darker than paper. Labels: windows red.*

![before R83 was closed: windows whose lines were not told from their background (c: levels)](../images/windows_v87g_contrast.png)

*before R83 was closed: windows whose lines were not told from their background (c: levels).*

R84. A window is as long as the real ones, in thicknesses of its wall (the author, 2026-12-09, on the lengths of
     the windows of v87 against the real: "yes, by the real ones"). The gap of a small window and of one by a pier
     (R69) is drawn as a number of thicknesses of its wall, from the deciles of the real `WIN_LEN_T` (straight
     between them), not as a share of the frame raised to R79's least; a gap that does not fit its wall is drawn
     again. The long windows of R76, the sidelights of a door and those flush with a joint (R52) keep their own
     lengths (R79 still holds for them).
     - Measured: the length of a real window label over its short side (192 labels of the labelled real plans, a rotated
       box), deciles 1.1, 2.4, 3.1, 3.7, 4.2, 4.7, 5.3, 5.9, 8.0, 10.0, 27.4; the table starts at R79's 2.0 and ends
       at 20.0 (the one label of 27 is a band, R76's). On 300 plans of the generator of v87 (seed 2): 2.0 at the
       25th percentile (a quarter of the windows raised to the least of R79, all of one length), 2.8 at the median,
       against 3.4 and 4.7 real; 30 px median at 640 against 43 real.

![rule 84 crops](../images/rule_84.png)

*R84, crops of the generator: windows of random lengths. Labels: windows red.*

![48 random windows after R84 (lengths by the real)](../images/windows_v87j.png)

*48 random windows after R84 (lengths by the real).*

R86. Small windows in thin walls and rows of them (the author, 2026-12-09, on a pool plan of 1951 style, a small plan
     under a large drawing of the house, its windows short light gaps with two thin lines in black walls of 4-5 px at
     the input of 1024, three of them in a row through piers of about a thickness: "provide labels for such small
     windows in the synthetic data, since for such small things the mass users of our detector will value it").
     - A window stands in a wall `WIN_EDGES_T` 4 px thick at least (the drawing), and it is kept by the sheet as it is
       resampled: the scale of R28 is raised for every sheet, not only a shrunk one, until the two edges of every
       window keep `WIN_PAPER` + `WIN_AA` px of paper between them (`LONG_MAX` the ceiling); a window that keeps less
       at that ceiling becomes wall, before the sheet is drawn for the last time. The threshold is so the sheet's,
       not the drawing's: a thin wall holds a window where the sheet shows its paper, a hair of the edges 1 px of
       the sheet.
     - The rows: `P_WIN_ROW` of the windows followed by a pier (R69) go on to a row of `WIN_ROW_N` windows, each
       through a pier of `PIER_WIN_LEN` thicknesses, each its own length (R84), each labelled on its own.
     - Measured, the windows in walls of 6 px and less at the input of 1024: 11% of the windows of v87 before R82's
       threshold of 7 px (2026-12-09), 0% after it; on the pool plan, walls of 4-5 px, windows of 15-22 px, 3-5
       thicknesses. The threshold of 7 px had been set against the slits of the same day (two edges of 2 px of a
       shrunk sheet in a wall of 5 px); it is replaced by the sheet's paper above.

![rule 86 crops](../images/rule_86.png)

*R86, crops of the generator: small windows in walls of 6 px and less. Labels: windows red.*

![windows in walls of 6 px and less at the input of 1024, after R86; rows of windows among them](../images/windows_v87k_small.png)

*windows in walls of 6 px and less at the input of 1024, after R86; rows of windows among them.*

## As drawn by the generator

| rule | how the generator does it | state |
|---|---|---|
| R69 | `face_lines()` in `render()` after the gaps are drawn, before R68, in `P_FACE_LINE` of the plans (no random number drawn when off): `FACE_LINE_WALLS` straight outer walls whose cuts are 2 windows or more and nothing but windows and plain empty gaps, 1-2 hair lines (2 hair widths apart) in the windows' ink, 0-3 hair widths off the outer face, from the first window to the last, each end run on to the wall's end in 0.5; `place_openings()`: the pier after a window in `PIER_WIN` of them, `PIER_WIN_LEN` thicknesses | done; no data built by it |
| R76 | `place_openings()`: in `P_WIN_LONG` of the plans (no random number drawn when off), on an outer straight wall longer than 0.2 x `S` with `WIN_LONG_WALLS`, one window of `WIN_LONG_LEN` x its length placed first where the wall is free; `n_win` one less | done; no data built by it |
| R83 | `window_paper()`: the gap cleared to paper (the floor median, at least the ink + `WIN_BG_OVER`), the window ink at most 255 - `WIN_BG_OVER` | done; no data built by it |
| R82 | `add_openings()`: no window in a wall under `WIN_EDGES_T`, `figured_gaps()`: no niche whose narrow part is under it; `P_WIN_RIMS` 1.0; `window_band()`: one line -> the three lines of the whole thickness | done; no data built by it |
| R81 | `window_band()`: `WIN_STEP` 4; `window_paper_scale()`: the paper less `WIN_AA`; `sheet_scale` loop: `hair_of(f)`, the least whole hair of `HAIR_SEEN` sheet px | done; no data built by it |
| R80 | `window_mullions()`: sections of `WIN_MULL_SEC` thicknesses (and 6 px); `draw_window()`: a box at most `MULLION_BOX_SEC` of its section | done; no data built by it |
| R86 | `drop_tight_windows()` in `_one_plan()`: the scale raised for every sheet by `window_paper_scale()`, the windows whose paper does not fit at `LONG_MAX` turned to wall; `place_openings()`: the rows after a pier (`P_WIN_ROW`, `WIN_ROW_N`); `WIN_EDGES_T` 4 | done; no data built by it |
| R84 | `win_len_t()`: the small windows and those by a pier of `place_openings()`, `WIN_LEN_T` thicknesses of the wall, drawn again when they do not fit | done; no data built by it |
| R79 | `win_len()` at every window cut of `add_openings()` (small, by a pier, sidelights, flush) | done; no data built by it |
| R78 | `render()`: `wall_dark()` per wall, the windows, sills and bay legs in it, the walls' ink on grey walls in `P_WIN_DARK_ON_GREY` of the plans (`dark` in `wins`); `seen_ink()` lifts the paper of the gap instead of darkening | done; no data built by it |
| R77 | -- the generator does not keep it on its own (R78-R81 are its causes); `tools/training/generator/windows/evaluate_windows.py` (`paper`) and the audit (`window_paper`, sets with the gap's axis in their `wins`, from v87) measure it | NOT done |
| R75 | `window_look()` `thick` in `P_WIN_THICK`; `window_band()`: the whole thickness (k 3) on a wall of `WIN_THICK_T` px or more; `draw_thick_window()`: the face lines (`_HAIR`), the thick line (`seg_rect`, `WIN_THICK_W` x t, the middle within `WIN_THICK_OFF` x t, `WIN_STEP` `_HAIR` of paper to each face line kept), knots in `WIN_THICK_KNOTS`; kept in `wl.thick` for `window_paper_scale()`; every window in the image entry (`"wins"`: the label, the thickness, the lines, the thick line) for `tools/training/generator/windows/evaluate_windows.py` | done; no data built by it |
| R72 | `add_bays()` after `clear_sweeps()`, in `P_BAY` of the plans (no random number drawn when off): the window cuts of straight outer walls 0.04 of the frame (x `_DK`) long or longer, `BAY_WINS` of them (one at least) whose bay box meets no other wall, turned into empty cuts with the depth and the shape in the fields (hinge 20 + legs, + 100 when the outside is the - side); `bay_legs()` the points; `annotate()` a `window` per leg (`seg_rect()` of the band); `render()` 2 or 3 hair lines per leg in the windows' ink | done; no data built by it |
| R20 | withdrawn by R59 (`P_SOFT` 0); was: the last step of `render()`: a Gaussian blur of 1 px up to min(2.5, 1 + a quarter of the median wall thickness), or a downscale to 0.3-0.5 of the side (never under 1.5 px of a median wall), JPEG 40-75 and back up; each in half of the soft plans | withdrawn |
| R66 | `window_look()`: `sunk` in `P_WIN_SUNK`; `draw_window()`: on a sunk look, an inset band of 2 lines or more, no figured gap and `WIN_SUNK_DEPTH` x thickness + a thickness of wall to the next cut or the wall's end at both ends, the band's run into the wall filled white, the square and the small box outlined, the lines drawn over the run | done; no data built by it |
| R56 | `add_loggias()` before `place_openings()` (after the garage front, junctions blocked as there): `P_LOGGIA` of the plans, 1-2 outer walls; `edge_spec()` the edge of an empty cut, kept in its side and hinge fields (4 / 5 the stick of `side` lines on the +/- face, 6 / 7 the solid stroke `side` px wide); `balance_empty()` gives `EDGE_GAPS` of the other outer empty gaps an edge in those plans; `render()` draws the stick in the windows' ink, the stroke in the walls' ink; `annotate()` labels the stroke wall; `figure_gaps()` skips every empty gap with a line; `window_band()` keeps a band at a face `WIN_FACE_MIN` wide; `P_WIN_ONE_LINE` removed | done; no data built by it |
| R52 | `place_openings()`, the windows of the outer walls: `flush_window()` in `P_WIN_FLUSH` of them (one end at the face of a joint of `wl.blocked`, the rest of the wall as `Wall.free()`), else as before; then a single swing door on one side in `P_WIN_DOOR` of them through a post of `WIN_DOOR_POST` thicknesses (`Wall.free_edges()`) | done; no data built by it |
| R48 | `window_look()`: `mull` (0 or 1-3) and `mbox`; `window_mullions()`: the mullions a window of length L takes (sections of 6 px at least, none on a one-line window); `draw_window()` draws them across the band at even places, jittered by 5% of a section; the label stays the band; 300 plans: the audit passed | done; no data built by it |
| R47 | `window_look()`: `balcony` (`P_WIN_BALCONY`); in `render()` after a window or a door of an outer wall, `BALCONY_GAPS` of them: `draw_balcony()` (for a swing door with its label to keep clear of) -- the face whose point 3 px off it is outside the outline, an outline (and a cross in `P_BALCONY_CROSS`) in the windows' ink, skipped over another wall or off the canvas; 300 plans: the audit passed | done; no data built by it |
| R45 | `render()` first: `window_look()`, one a plan (lines, inset, face, face lines over the gap, end lines, frame blocks, sill), and for every window cut its band, `window_band()` (the lines kept 2 px apart at least, fewer lines on a thin wall; an inset band that leaves no 1 px of reveal is flush), kept on the wall (`wl.win`); `draw_window()` draws by it, the look-alike windows too; `annotate()` labels a window as its band plus `WIN_MARGIN`; 300 plans: the audit passed | done; no data built by it |

## The recipe

| what | share / value | from |
|---|---|---|
| windows with ends of their own (R52) | 0.25 of the windows of the outer walls flush with a joint at one end; 0.15 with a balcony door on one side through a post 0.15-0.6 thicknesses | R52 |
| windows sunk into the wall (R66) | 0.25 of the plans whose windows have an inset band of 2 lines or more, every such window with wall enough at both ends; 0.5-1.0 of the thickness into each wall end | R66 |
| windows with mullions (R48) | 0.5 of the plans: 1, 2 or 3 mullions in 0.6, 0.3, 0.1 (as many as leave sections of 6 px); a small box across the band in 0.5 of those plans, filled in 0.5 of those, else two close lines | R48 |
| window lines against their wall and paper (R78-R83) | a window only in a wall 4.0 px thick at least (R86: and where the sheet keeps its paper); the lines 80.0 levels under the paper of the gap at least; the gap 2.0 wall thicknesses long at least; mullion sections 1.5 thicknesses at least (and 6 px), a mullion box at most 0.25 of its section; the lines 4 hair widths apart; the paper of the resample counted less 1.0 px of antialiasing; a hair 0.9 px of the sheet at least; on grey walls 0.5 of the plans draw the windows in the walls' ink | R78-R83 |
| window lengths (R84) | the small windows and those by a pier: thicknesses of the wall by the real deciles 2.0, 2.4, 3.1, 3.7, 4.2, 4.7, 5.3, 5.9, 8.0, 10.0, 20.0 | here |
| rows of small windows (R86) | 0.4 of the windows followed by a pier go on to a row of 3 or 4 windows | here |
| windows as one thick line (R75) | 0.2 of the plans (walls of 10 px and more); the line 0.0-0.33 of the thickness (a hair at least), its middle within 0.15 of it off the axis; knots in 0.2 of those plans, equal sections of 1.5-8.0 wall thicknesses | here |
| long windows (R76) | 0.25 of the plans; 0.3 of their straight outer walls; 0.4-0.85 of the wall long | here |
| balconies (R47) | 0.3 of the plans: 0.5 of the windows and doors of their outer walls, a cross in 0.5 of the balconies; unlabelled | R47 |
| thin lines at the edge of a gap (R56) | 0.35 of the plans: a loggia in 1-2 outer walls 7 px (x PX) thick or more, 0.4-0.9 of the longest free run; 0.3 of the other empty gaps of such walls; the edge on one face: a stick of 1-3 hair lines, unlabelled, or in 0.35 a solid stroke 0.25-0.5 of the thickness (4 px at least), labelled wall | R56 |
| windows (R45) | 2, 3 or 4 parallel lines in 0.3, 0.45, 0.25; inset in 0.5 of the plans, the band 0.15-1.0 of the wall thickness, pressed to one face in 0.4 of those (the sill without an outer reveal; then 5 px and 0.2 of the thickness at least), else anywhere between the faces, never past one; the faces drawn across the gap in 1.0 of those plans (the sill and the outer face, R82), unlabelled; lines across the ends in 0.5; frame blocks at the ends of an inset band in 0.3; a sill line off a face in 0.25, unlabelled; the label the band plus 1 px a side | R45 |
| a small picture blown up (R20) | 0.0 of the plans (withdrawn by R59; was a quarter) | R59 |
| bay windows (R72) | 0.4 of the plans; 0.3 of the windows of their straight outer walls, one at least; 0.25-0.6 of the gap deep; a V, a trapezoid, an arc of 5-7 legs in 0.4, 0.3, 0.3 | here |
| a line along the outer face; piers between windows (R69) | 0.3 of the plans, 1-2 outer walls with two windows or more, 1-2 hair lines 2-5 hair widths off the face; a pier after 0.5 of the windows, 0.5-2.0 thicknesses long | here |

## The audit

| check | rule | limit |
|---|---|---|
| a window of lines with fewer lines inside its label than drawn: merged (`tools/training/generator/windows/evaluate_windows.py`) | R45, R63 | 13% of the windows of lines |
| a window of lines with more lines inside its label than drawn: a face line, a sill or a reveal in it | R45 | 3% of the windows of lines |
| a thick-line window that is not one: not three lines, the face lines off the faces, the line wider than `WIN_THICK_W` allows or off the axis, a face line over 0.6 of the line's width | R75 | 25% of the thick-line windows |
| a window that is not mostly its paper: the dark over half of its label, or a grey light level less than 100 over its lines (`tools/training/generator/windows/evaluate_windows.py`, every window of a set whose `wins` carry the gap's axis, from v87) | R77 | 8% of the windows (5.1% of the real ones break it) |
| a straight window with fewer than two lines seen across its gap from face to face (`tools/training/generator/windows/evaluate_windows.py`) | R82 | 2% of the straight windows |
| a window whose lines stand less than 60 levels under its background as seen (the label's 80th percentile against its 5th; R83 draws 80, the resample and the antialiasing take some) | R83 | 5% of the windows |
| a window shorter than 2 thicknesses of its wall (`tools/training/generator/windows/evaluate_windows.py`, the image entry's `wins` with the gap's axis) | R79 | 1% of the windows |
| a window whose lines are darker than the darkest 5% of the wall round it by 30 levels and more, the thick line of R75 and the windows marked `dark` (R78, amended) left out | R78 | 2% of the windows |
