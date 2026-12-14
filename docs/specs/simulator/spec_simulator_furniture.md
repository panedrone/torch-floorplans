# Furniture

**Not drawn in the chaos mode** of [ADR 0023](../../adr/0023-junk-instead-of-furniture.md) (`--chaos` of the build, since
2026-12-12): there the [junk](spec_simulator_junk.md) and the photographs take its place. In the ordinary mode it is
drawn as below; the mode is the author's switch, not a replacement. The plants on the walls (R73) were drawn back in
the chaos mode on 2026-12-13 for `v116` and withdrawn the same day with the look-alikes (ADR 0023).

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/synth/furniture.py`, checked by `tools/evaluate_furniture.py`.
Rule numbers are those of ADR 0006, kept: the code and other ADRs cite them.

## Rules

R1. The weight. Furniture is the lightest line on the sheet: one pixel, at any scale of the plan. A real piece is
    brought to one-pixel lines after scaling. No part of a piece is a solid stroke: a drawn piece whose lines merge
    into one (ink 0.6 of the plan's median wall thick, 3 px at least, two median walls long: the measure of R15) is
    not placed -- a small plant or lamp, the tap of a sink, the narrow rim of R89 on a dense plan.

![rule 1 crops](images/rule_01.png)

*R1, crops of the generator: pieces of furniture as drawn.*

R2. The fill is rare and light, as on the real plans: one piece in ten at most (sofas, beds, a basin, burners), a
    light grey (130-180 and lighter), lighter than every wall tone of the plan by 40 levels at least; the piece keeps
    its dark outline and its inner lines over the fill. Never a whole plan of filled furniture, never the walls'
    tone.

![rule 2 crops](images/rule_02.png)

*R2, crops of the generator: pieces with the most ink: the filled ones among them.*

R3. A piece is a closed outline with its details inside (cushions, a pillow, a basin). Nothing of it is cut away: a
    piece that would reach into the zone of a door or a window is not placed at all.

![rule 3 crops](images/rule_03.png)

*R3, crops of the generator: pieces: closed outlines, details inside.*

R4. A piece never makes one whole with a wall. Standing flush, it stands at the wall's FACE with its own back line;
    no wall is painted over any part of it.

![rule 4 crops](images/rule_04.png)

*R4, crops of the generator: pieces at walls (wall labels green). Labels: walls green.*

R5. Open at the wall are only the fixtures built into it, as on the real drawings (closed in 6-56% of the cases
    in a corner or a niche): a bathtub and a shower are their inner shape between the walls of a corner or a niche,
    a vanity is a counter line from wall to wall with a basin, a stair is its treads between two walls. Always in
    the one-pixel line, never in the walls' tone or thickness. A movable piece (sofa, armchair, bed, table) is
    closed wherever it stands.

   Done 2026-12-11 (the author, on two pool plans with `v107` e100: doors found on an oval basin in a counter at a
   wall, "doors hallucinated in blind corners and at blind walls"): a fixture -- a bathtub, a shower, a vanity, a
   counter, a straight stair -- standing at a wall is drawn open there in `FIX_OPEN` of the cases: its back line is
   not drawn and its side lines run into the wall's face; standing in a corner, the side at the corner's wall is open
   too, so what is left is the front line from wall to wall and the inner shape (the basin, the tub, the treads). The
   wall itself is not touched (R4): the open piece stands with its back right on the face. A side is opened only where
   a wall runs along the whole of it; else the piece stays closed where it stood. Up to then every piece was closed,
   so a curve or a line that ran into a wall's face existed in the set only as a door's leaf and sweep.

R93. A box with one diagonal is no door (the author, 2026-12-11, on a real plan of the labelled set with `v107`
     e100: doors found in the top corners of two bedrooms). A small cabinet, a shaft, a nightstand is often drawn as
     a box with one diagonal from corner to corner; in a room's corner it is two wall faces, a square and a diagonal
     -- the triangle of a door's leaf and sweep. The generator drew boxes with no diagonal or with both (a cross),
     never one. Now `box-diag` is a piece of its own: a small box (as a nightstand), one diagonal either way, in a
     corner mostly, at a wall otherwise; one-pixel lines, unlabelled, as every piece.

R8. The place follows the kind, by these shares: armchairs and sofas stand free
    of the walls mostly (82% and 67%), a double bed has its head on one wall (75%), a toilet and a stove their back on
    one wall (64%, 79%), a vanity lies along one wall or in a corner (56%, 29%), a bathtub and a shower sit in a
    corner or a niche (80%, 87%), a stair between walls (69%). A real piece is pasted where its kind stands, not
    anywhere.

![rule 8 crops](images/rule_08.png)

*R8, crops of the generator: armchairs at empty gaps, then other pieces.*

R9. A piece at a wall is 0-1 px off its face in half of the cases and up to 4 px in three quarters; one piece in five
    stands well off every wall.

![rule 9 crops](images/rule_09.png)

*R9, crops of the generator: pieces at walls (wall labels green). Labels: walls green.*

R10. The size. The short side of a piece is at least two wall thicknesses of its plan (the 10th percentile of the
     real ones is 2.2, the median 4.4). Nothing unlabelled is as narrow as a wall.

![rule 10 crops](images/rule_10.png)

*R10, crops of the generator: piece sizes against the walls. Labels: walls green.*

R11. The line tone. The furniture is drawn in the walls' ink in most plans, lighter than the walls (by 40 levels or
     more) in the rest; never darker. Amended 2026-12-14 (the author, on `example4.png` of the pool with `v124` e070,
     whose kitchen, bathtubs and closets are drawn in black lines as dark as the walls and the text, and whose walls
     are lost where they stand: "perhaps you lighten this furniture quite in vain, for in real nature they do not
     always fuss so"): seven plans in ten dark, three lighter; until then the other way round (71% of the pieces of
     the labelled real plans were lighter, measured on the old hand-labelled set). The more difficult the plan (walls R97,
     2026-12-14), the more rarely lighter: three in ten at the ideal end, none at the mad end.

![rule 11 crops](images/rule_11.png)

*R11, crops of the generator: line tones of pieces against the walls.*

R12. A piece never stands in the zone of a door or a window (3% of the real boxes touch one).

![rule 12 crops](images/rule_12.png)

*R12, crops of the generator: pieces near gaps (gap labels drawn). Labels: windows red, doors orange, sliding doors blue, openings purple.*

R22. An armchair may stand turned by an angle, and a tilted box at a wall is then no door (the author, 2026-12-05).
     Armchairs (the drawn ones and the real pieces of the armchair kind) are turned by 30..60 degrees either way in a
     share of their draws, and stand in a room's corner (0.6 of them) or off the walls, close to them; the other
     rules hold (one-pixel lines, no wall over them, never in the zone of a door, a window or a door frame).
     Unlabelled. An EMPTY gap (no leaf, no sweep, unlabelled by [0001](0001-classes.md)) is no zone for a turned
     armchair: a share of the empty gaps of straight walls gets one at the end of the wall on one side of the gap, by
     one face of the wall, its back 1-4 px off it, mostly along the wall and up to a quarter of it in front of the
     gap. The zone of the labelled doors, windows and door frames holds as before; the arcs of R23 keep away from
     every gap (a swing beside an empty gap is a door).
     From the loop: the only door `v41d2` and `v41dust` found on the 1110 sheet (0.73) was an armchair turned by 45
     degrees at a wall's end, and it went when the armchair was erased; up to v42 furniture turned by 90 degrees only,
     so a tilted box at a wall's end existed in the set only as a door leaf. `v42` e190 still found it: that armchair
     stands beside an empty gap, a place R3 kept every piece away from -- hence the empty-gap clause (v43).

![rule 22 crops](images/rule_22.png)

*R22, crops of the generator: armchairs, some turned. Labels: doors orange.*

R53. Anything may stand right against a window, on either side (the author, 2026-12-07, on a pool plan with `v69`
     e070, where a kitchen counter runs over the windows of a living room and the model puts a sliding door and a
     piece of wall there: "anything may be placed right against a window. Is it taken into account?" -- and, the same
     minute: "and not only furniture and not only from inside"). It was not: R12 kept every piece out of the zone of
     a gap -- the gap dilated by 1.6 of the thickest wall -- so no counter, table, sofa or bed ever stood at a window
     (the 3% of the real boxes touching one were left out); the lines of `distract()` (the dashed cabinets and beams
     inside, the porch and patio outlines outside) were erased 3 px and more around every gap; outside, only the
     balconies (R47) and the look-alikes of R50 came to a window.
     - In `P_AT_WIN` of the plans the windows have no zone, for anything: a piece may stand at the face of a
       window's wall right over the window, as at any wall (R9, 0-4 px off the face), and the lines of `distract()`
       run up to the window's gap. Nothing covers the window itself: its gap stays free (1 px around it); a piece is
       never drawn over a wall (R4), and the window is drawn after them.
     - Outside too: in the same plans `AT_WIN_OUT` of the windows of the outer walls (not tilted) get a piece pressed
       to the outer face, 0-4 px off it, `AT_WIN_OUT_ALONG` of the window's length along it (a table, a bench, a
       planter, a counter, steps, a rug ...: the furniture symbols of the plan, in their ink), on free paper only.
     - A toilet right under a small window (the author, the same day: "I especially noticed on the plans that the
       Europeans like the toilet right up against a small window, and possibly not only the Europeans"): in the
       same plans `AT_WIN_TOILET` of the windows of the outer walls `AT_WIN_SMALL` of the sheet long or shorter get
       a toilet inside, its back 0-2 px off the face, centred on the window.
     - A toilet right under a window of any size (the author, the same day, on a pool plan with `v71` e090: "is it
       only small windows behind our toilet, or any size? There should be no limits there"): `AT_WIN_TOILET_BIG` of
       the other windows of the outer walls get a toilet inside, as large as a toilet of the plan (20 px along the
       wall x PX, 0.9-1.2 of it), anywhere along the window, its back 0-2 px off the face; the rest may get a piece
       outside as above.
     - Inside as often as outside (the author, 2026-12-13, on a pool plan with `v118` and `v119` e200, which lose
       the windows that have a desk, a bed head, a kitchen counter with its sink, washing machines or toilets pressed
       to them inside, the piece's outline touching the window's line, and find the free ones of the same make:
       "the same lost windows -- where they are blocked"; "inside and outside equally"): of the windows that get no
       toilet, `AT_WIN_OUT` get a piece outside as above and as many, `AT_WIN_IN`, a piece inside, its back on the
       inner face with the toilet's paper to the window's line (0-2 px and the step of the window's lines),
       `AT_WIN_IN_ALONG` of the window long (a bed, a desk, a counter, a sink, a washer, a wardrobe, a table, a sofa,
       `AT_WIN_IN_KINDS`), on free paper only.
     - Every window blocked (the author, 2026-12-14, on a pool plan with `v122` e170 whose only errors are at the
       windows that have something standing at them: "what if we block all the windows in a row, without
       exception -- we get something like the chaos, where the result, but for some cases, was not bad"; "half
       right against it and half at a small distance"): every plan has no zone at its windows (`P_AT_WIN` 1.0), and
       every window of the outer walls that gets no toilet gets a piece inside (`AT_WIN_IN` 1.0), on free paper
       where there is room for it: not only furniture, any symbol the generator draws (the author: "not only
       furniture, any fixture" -- a bath, a shower, a stove, a fridge, a fireplace, a piano, stairs and the rest of
       `AT_WIN_IN_KINDS`), never an arc (`arc-free`, `arc-swing`, `stair-arc`: a door's swing at a window). Of the pieces inside, toilets too, half stand right against the window as
       above and half a small distance off it (`AT_WIN_FAR`, the gap 4-12 px x PX more, `AT_WIN_FAR_PX`).
     - Outside as well as inside (the author, the same day: "windows may be blocked from inside the room as well as
       from outside; a sofa under a window must not puzzle us, or a ficus growing"): `AT_WIN_OUT` of the windows of
       the outer walls get a piece outside whatever stands inside, so a window may be blocked on both sides; the
       pieces outside are set off by `AT_WIN_FAR` as the inside ones.
     - The zone stays for the doors, their swings and frames, the openings and the sliding doors (R12 as before).
     - The window is labelled as any window: what stands at it is background.
     - Amended 2026-12-09: every gap above (inside 0-2 px, outside 0-4 px) is counted from two hair widths of
       paper past the face (`WIN_STEP` - 1 hair widths): a toilet's back or a piece pressed right to the face
       merged with the window's line on it, and the window lines evaluator read the window as merged
       (`tools/evaluate_windows.py` on data v86).

![rule 53 crops](images/rule_53.png)

R96. Every wall lined on both sides (the author, 2026-12-14, on a pool plan of four flats with `v124` e030, whose
     kitchens and bathrooms have their counters, wardrobes and fixtures pressed to the thin walls between the rooms,
     and the walls are lost there: "the walls too must not be spared -- blocked with furniture right against them
     on both sides, as we no longer spare the windows"; "right against the walls and close to them, from the rooms
     and from the street alike, and inside the rest of the space as it comes"; "we also remember that we draw
     pseudo-doors right against the walls and the corners, so there is not much room left -- so we fill everything
     that is left in the free stretches with furniture and fixtures, all of it: the way of our chaos pattern, but our
     junk instances are object-oriented"). After everything else is drawn at the walls -- the furniture of the
     rooms, the pieces at the windows (R53, inside and outside), the look-alikes glued to the walls (R50, R51), the
     dashes of the openings, the pseudo-doors with no opening (R24) -- every free stretch along every wall is filled with pieces, one after another, on both faces: an
     inner wall from both rooms, an outer wall from the room and from the street alike. Any symbol the generator
     draws, as at the windows (`WALL_LINE_KINDS`: never an arc, a door's swing); the kind's own size (R10: the short
     side two median wall thicknesses at least). Half of them right against the face (0-2 px), half a small
     distance off it (`WALL_LINE_FAR`, 4-12 px x PX). On free paper only: never in a gap, on a label of a door or an
     opening, its swing, the clearance of a passage, over another drawing; so the middle of a room stays as the
     furniture left it. Unlabelled: what stands at a wall is background. Not on pillars, not on tilted walls, none in
     the chaos mode (ADR 0023).

*R53, crops of the generator: pieces right against windows (window labels red). Labels: windows red.*

![R53, as drawn by `pieces_at_windows()` (every plan, no balconies and no look-alikes of R50, for the picture): toilets under the small windows, pieces outside at the outer face](img/0006-r53-at-windows.png)

R73. A plant may stand on a wall, its leaves over the wall's ink (the author, 2026-12-09, on `3.jpeg` of the viewer's
     pool, a photographed plan, with `v84` e200: a `door-s` and a `door` found in the lower left corner where a ficus
     is drawn: "a slider and a door where there is not a whiff of them; I wonder where in the synthetic set doors grow
     out of sliders over ficuses"). Looked at (not the author's words, from the screenshot: the plan is outside the
     project): the ficus, a star of leaves, is drawn on the end of a short thick wall piece, its leaves across the
     wall's line. The generator never lets a piece touch a wall: on a wall it stands 0-4 px off the face (R4, R9),
     and a piece that would reach into a wall or a gap is moved or dropped (R3, R12). So thin lines fanning out of a
     wall's end over its ink were, in the set, only ever a leaf at a jamb or the snake of a sliding door.
     - In `P_WALL_PLANT` of the plans `WALL_PLANT_N` round symbols (a ficus mostly, a floor lamp) stand on a wall,
       their middle within half their size of a face, so that the leaves cross the wall's ink: at a wall's end (a
       corner), at the jamb of a gap or anywhere along the wall, by `WALL_PLANT_AT`. Drawn after the walls, in the
       furniture's ink or the walls'; where the wall is darker than the ink the leaves vanish in it, where it is grey
       they show.
     - Unlabelled; the wall stays labelled whole. Never on a gap's label or a door's swing (the labels of every class
       but the walls, grown by 2 px, stay free of it).
     - Not changed: the furniture of `furnish()` and its rules (R3, R4, R9, R12): these symbols come on top of it.


![rule 73 crops](images/rule_73.png)

*R73, crops of the generator: plants on walls. Labels: walls green.*
R89. A double outline at a wall with no gap is no window (the author, 2026-12-09, on `avito4.jpg` with `v91` e050:
     windows found on a bathtub at the wall). A bathtub, a counter, a wardrobe stand flush at a wall, and their outline
     and its rim make two or three parallel lines a few pixels apart along the face -- the look of a window's band,
     with no gap. The generator draws the rim close: a bathtub's inner outline 2-4 px in from the outer one in half of
     the bathtubs, a counter's back line 2-4 px off its back in half of the counters. Unlabelled.

R90. A stair with a turn is no window (the author, 2026-12-09, on a pool plan with `v95` e020: a window found on the
     short flight of a stair butting a wall). A real stair often turns: a long flight with its arrow, a fan of
     winders in the corner of the turn, then a short flight of 2-4 treads at a right angle, in a narrow box whose
     end butts a wall -- a few parallel lines with paper between them, against a wall, the look of a window of a
     thin wall. The generator drew only straight flights of 7-15 treads. Now a stair with a turn is drawn too, as
     often as a straight one: the long flight along the depth, the winders as 3-4 lines from the inner corner, the
     short flight along the back, its open end at the side of the box (in a corner, against the wall). Unlabelled,
     as every stair.

## As drawn by the generator

| rule | how the generator does it | state |
|---|---|---|
| R1 | every procedural piece in one-pixel lines (a real piece, share 0 since R29: its lines taken by an adaptive threshold and thinned to one pixel); a drawn piece with a solid stroke not placed (`solid_stroke()`: the rooms, the armchairs at gaps, the plants on walls of R73, the pieces at windows) | done (2026-12-10) |
| R2 | a fill tone in 25% of the plans, 45% of their pieces with inner lines filled under their own lines; the tone from max(130, furniture ink + 40, every wall tone + 40) to 235; measured 4% of the pieces filled | done, rarer than the real 12% |
| R3, R12 | a piece that would reach into a gap, a label, a door swing or the zone of a door frame (1.6 of the thickest wall around a gap) is not placed | done |
| R4, R9 | a piece is moved to the nearest place no wall covers (away from the wall at its back, then along it) and stands 0-4 px off the face (0 0 1 1 1 2 3 4, equally likely) | done |
| R5 | a bathtub, a shower, a vanity (`sink`), a counter, a straight stair at a wall: in `FIX_OPEN` of them it stands flush (0 px off the face), the back line and, in a corner, the corner's side line are erased and the piece moved 1 px onto the face's ring so that its side lines run into the wall; a side opens only where the ring of the wall runs along the whole of it | done 2026-12-11; no data built by it |
| R93 | `box-diag` in `FURN`: a box and one diagonal (either way), `_FURN_SIZE` as a nightstand, `_OFF_WALL` 0.1, `_CORNER` 0.6 | done 2026-12-11; no data built by it |
| R8 | off every wall / in a corner by the kind's measured share | done; niches (three walls) not sought |
| R10 | a piece whose short side is under max(8 px, two median wall thicknesses) is not placed | done |
| R11 | the furniture ink is lighter than the walls' ink by 40 or more (up to 170) in `FURN_LIGHT` of the plans, the walls' ink otherwise (the furniture, the pieces at the windows and along the walls, the plants on the walls) | done against the ink, not against a grey wall tone |
| R73 | `wall_plants()` in `render()` after R69, before R68, in `P_WALL_PLANT` of the plans (no random number drawn when off): `WALL_PLANT_N` symbols (`_symbol()`: a plant in `WALL_PLANT_FICUS`, else a lamp) of `_FURN_SIZE` x `PX` x 0.8-1.4 (R10: two median wall thicknesses at least) on straight walls, the middle by `WALL_PLANT_AT` at an end / a jamb / anywhere along and 0.5 of the size either side of a face; tried up to 20 times each, kept when no pixel of it lies on the labels of the gaps and doors (grown by 2 px) or outside the frame; `np.minimum` into the image, unlabelled | done; no data built by it |
| R53 | `render()` rolls `P_AT_WIN` once a plan: then `furnish()` leaves the window gaps and their labels out of the zone of R12 and `distract()` erases its lines only on the window gaps themselves (the gap kept free, 1 px around it); `pieces_at_windows()` after R51 puts a toilet inside at `AT_WIN_TOILET` of the small windows (`AT_WIN_SMALL`), at `AT_WIN_TOILET_BIG` of the larger ones a toilet of its own size anywhere along the window and presses a furniture symbol to the outer face of `AT_WIN_OUT` of the other windows of the outer walls (axis-aligned walls only; free paper as R50) | done; no data built by it |
| R96 | `pieces_along_walls()` in `render()` last at the walls: after `glued_dashes()`, the pieces outside the windows and the doors with no opening (R24), in `P_WALL_LINE` of the plans (no random number drawn when off), not in the chaos mode: every wall but pillars and tilted ones, both faces, in random order; on each face the free runs (`_free_runs()`, a strip of the shortest depth clear of `_glued_forbid()`), filled from their start: a kind of `WALL_LINE_KINDS`, its `_FURN_SIZE` x `PX` x 0.8-1.2, the short side at least max(8 px, two median thicknesses); 0-2 px off the face, or in `WALL_LINE_FAR` of them `WALL_LINE_FAR_PX` x `PX`; placed where `_glued_place()` finds free paper, else the next try a few px on; the next piece 1-6 px past it; the furniture ink of R11 | done 2026-12-14; golden cases `furniture/walls_lined`, `furniture/walls_lined_far` |

## The recipe

| what | share / value | from |
|---|---|---|
| the furniture's line tone (R11) | 0.3 of the plans lighter than the walls' ink, the rest in it (the other way round until 2026-12-14) | R11 |
| every wall lined on both sides (R96) | 1.0 of the plans: every free stretch of every wall filled with pieces on both faces, the outer walls from the street too; 0.5 of the pieces 4.0-12.0 px x PX off the face, the rest right against it; none in the chaos mode | R96 |
| anything right against a window (R53) | 1.0 of the plans (half of them until 2026-12-14): the windows have no zone of R12 or of the lines inside and outside; 0.6 of the small windows (0.045 of the sheet or shorter) a toilet inside, right against it; 0.2 of the larger ones a toilet of its own size anywhere along the window; 0.5 of the windows of the outer walls a piece outside at the outer face, whatever stands inside (2026-12-14; until then a share of the windows with nothing inside), 0.6-1.4 of the window long, and a piece inside at the inner face of every window with no toilet, 1.0, 0.6-1.1 of the window long; the pieces on either side, toilets too, 0.5 right against the window and the rest 4-12 px x PX farther (2026-12-14); none in the chaos mode (ADR 0023) | R53 |
| fixtures open at the wall (R5) | 0.7 of the bathtubs, showers, vanities, counters and straight stairs standing at a wall, flush; none in the chaos mode (ADR 0023) | R5, the author 2026-12-11 |
| boxes with one diagonal (R93) | weight 0.8 among the pieces; 0.6 of those at a wall in a corner; none in the chaos mode (ADR 0023) | R93 |
| stairs with a turn (R90) | as often as the straight stairs (weight 0.5); the short flight 2-4 treads, the flights 0.45-0.6 of the box wide; unlabelled; none in the chaos mode (ADR 0023) | R90 |
| narrow rims at the wall (R89) | 0.5 of the bathtubs: the inner outline 2.0-4.0 px in; 0.5 of the counters: a back line 2.0-4.0 px off the back; unlabelled; none in the chaos mode (ADR 0023) | R89 |
| plants on walls (R73) | 0.4 of the plans; 1-3 symbols, at a wall's end, at a jamb, anywhere along in 0.4, 0.3, 0.3; a ficus in 0.8 of them, a floor lamp in the rest | here |
| furniture | by R1-R13, drawn symbols only: the real pieces of R29 (an old hand-labelled set) none since R29, their code removed 2026-12-11 (no drawing outside the specs); none in the chaos mode (ADR 0023) | here, R29 |
| armchairs turned by an angle (R22) | 0.4 of the armchairs; 30..60 degrees; 0.6 of them in a corner; at a wall's end beside an empty gap: 0.3 of the empty gaps try one; none in the chaos mode (ADR 0023) | here |

## The audit

(none)
