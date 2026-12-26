# Furniture

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/training/generator/common/furniture.py`, checked by `tools/training/generator/common/evaluate_furniture.py`.
Rule numbers are those of ADR 0006, kept: the code and other ADRs cite them.

## Rules

R1. The weight. Furniture is the lightest line on the sheet: one pixel, at any scale of the plan. A real piece is
    brought to one-pixel lines after scaling. No part of a piece is a solid stroke: a drawn piece whose lines merge
    into one (ink 0.6 of the plan's median wall thick, 3 px at least, two median walls long: the measure of R15) is
    not placed -- a small plant or lamp, the tap of a sink, the narrow rim of R89 on a dense plan.

R2. The fill is rare and light, as on the real plans: one piece in ten at most (sofas, beds, a basin, burners), a
    light grey (130-180 and lighter), lighter than every wall tone of the plan by 40 levels at least; the piece keeps
    its dark outline and its inner lines over the fill. Never a whole plan of filled furniture, never the walls'
    tone.

R3. A piece is a closed outline with its details inside (cushions, a pillow, a basin). Nothing of it is cut away: a
    piece that would reach into the zone of a door or a window is not placed at all.

R4. A piece never makes one whole with a wall. Standing flush, it stands at the wall's FACE with its own back line;
    no wall is painted over any part of it.

R5. Open at the wall are only the fixtures built into it, as on the real drawings (closed in 6-56% of the cases
    in a corner or a niche): a bathtub and a shower are their inner shape between the walls of a corner or a niche,
    a vanity is a counter line from wall to wall with a basin, a stair is its treads between two walls. Always in
    the one-pixel line, never in the walls' tone or thickness. A movable piece (sofa, armchair, bed, table) is
    closed wherever it stands.

R8. The place follows the kind, by these shares: armchairs and sofas stand free
    of the walls mostly (82% and 67%), a double bed has its head on one wall (75%), a toilet and a stove their back on
    one wall (64%, 79%), a vanity lies along one wall or in a corner (56%, 29%), a bathtub and a shower sit in a
    corner or a niche (80%, 87%), a stair between walls (69%). A real piece is pasted where its kind stands, not
    anywhere.

R9. A piece at a wall is 0-1 px off its face in half of the cases and up to 4 px in three quarters; one piece in five
    stands well off every wall.

R10. The size. The short side of a piece is at least two wall thicknesses of its plan (the 10th percentile of the
     real ones is 2.2, the median 4.4). Nothing unlabelled is as narrow as a wall.

R11. The line tone. ~~In 71% of the pieces the furniture is drawn lighter than the walls (by 40 levels or more),
     otherwise in the walls' ink; never darker.~~ (2026-12-18, the author: "usually every line of a drawing is in one
     style; with refined windows nobody draws drafting furniture" -- one manner a plan: the furniture in the tone of
     the plan's windows, the walls' ink, or the pale windows' tone in a pale plan. The 71% of the real pieces stays a
     measurement; the generator no longer mixes the tones within a plan.)

R12. A piece never stands in the zone of a door or a window (3% of the real boxes touch one).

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
     - The zone stays for the doors, their swings and frames, the openings and the sliding doors (R12 as before).
     - The window is labelled as any window: what stands at it is background.
     - Amended 2026-12-09: every gap above (inside 0-2 px, outside 0-4 px) is counted from two hair widths of
       paper past the face (`WIN_STEP` - 1 hair widths): a toilet's back or a piece pressed right to the face
       merged with the window's line on it, and the window lines evaluator read the window as merged
       (`tools/training/generator/windows/evaluate_windows.py` on data v86).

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
| R8 | off every wall / in a corner by the kind's measured share | done; niches (three walls) not sought |
| R10 | a piece whose short side is under max(8 px, two median wall thicknesses) is not placed | done |
| R11 | ~~the furniture ink is lighter than the walls' ink by 40 or more (up to 170) in 70% of the plans, the walls' ink otherwise~~ (2026-12-18) the plan's thin lines' tone: the walls' ink, the pale windows' tone in a pale plan | done against the ink, not against a grey wall tone |
| R73 | `wall_plants()` in `render()` after R69, before R68, in `P_WALL_PLANT` of the plans (no random number drawn when off): `WALL_PLANT_N` symbols (`_symbol()`: a plant in `WALL_PLANT_FICUS`, else a lamp) of `_FURN_SIZE` x `PX` x 0.8-1.4 (R10: two median wall thicknesses at least) on straight walls, the middle by `WALL_PLANT_AT` at an end / a jamb / anywhere along and 0.5 of the size either side of a face; tried up to 20 times each, kept when no pixel of it lies on the labels of the gaps and doors (grown by 2 px) or outside the frame; `np.minimum` into the image, unlabelled | done; no data built by it |
| R53 | `render()` rolls `P_AT_WIN` once a plan: then `furnish()` leaves the window gaps and their labels out of the zone of R12 and `distract()` erases its lines only on the window gaps themselves (the gap kept free, 1 px around it); `pieces_at_windows()` after R51 puts a toilet inside at `AT_WIN_TOILET` of the small windows (`AT_WIN_SMALL`), at `AT_WIN_TOILET_BIG` of the larger ones a toilet of its own size anywhere along the window and presses a furniture symbol to the outer face of `AT_WIN_OUT` of the other windows of the outer walls (axis-aligned walls only; free paper as R50) | done; no data built by it |

## The recipe

| what | share / value | from |
|---|---|---|
| anything right against a window (R53) | 1.0 of the plans (every plan since 2026-12-15, the author: walls and windows stood against everywhere): the windows have no zone of R12 or of the lines inside and outside; 0.6 of the small windows (0.045 of the sheet or shorter) a toilet inside, right against it; 0.2 of the larger ones a toilet of its own size anywhere along the window; 0.3 of the other windows of the outer walls a piece outside at the outer face, 0.6-1.4 of the window long; besides (the author, 2026-12-17: "right against, from the street side too, not only furniture but any piece, on top of what there is"), on each side of a window of an outer wall apart, inside and outside, 0.3 of them a piece of any furniture the plan draws (not a fireplace, not the arcs read as doors) right against the face, no paper between, 0.9-1.4 of the window long, its own depth; where it finds no free paper, thrown again (another piece, length and place) up to 8 times; 0.25 of the windows of the outer walls a row of 2-4 built-in cabinets inside along the window, 0-3 px off it, 1.0-1.6 of the window long, 0.35-0.8 of the plan's single door deep, an inner frame in each box in half of the rows (the author, 2026-12-24, ADR 0063, his drawing: a column of cabinets by a window; the shares not the author's); unlabelled | R53 |
| stairs with a turn (R90) | as often as the straight stairs (weight 0.5); the short flight 2-4 treads, the flights 0.45-0.6 of the box wide; unlabelled | R90 |
| narrow rims at the wall (R89) | 0.5 of the bathtubs: the inner outline 2.0-4.0 px in; 0.5 of the counters: a back line 2.0-4.0 px off the back; unlabelled | R89 |
| plants on walls (R73) | 0.4 of the plans; 1-3 symbols, at a wall's end, at a jamb, anywhere along in 0.4, 0.3, 0.3; a ficus in 0.8 of them, a floor lamp in the rest | here |
| furniture | by R1-R13; a real piece (`stamps_furniture_internal`, at 1.2-1.9 of its scale) instead of a drawn one in 0.0 of the pieces (none since R29) | here, R29 |
| armchairs turned by an angle (R22) | 0.4 of the armchairs; 30..60 degrees; 0.6 of them in a corner; at a wall's end beside an empty gap: 0.3 of the empty gaps try one, out of its clearance (R54, 2026-12-15) | here |

## The audit

(none)
