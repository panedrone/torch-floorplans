# The sheet: its size, scale, resolution, colour and hair lines

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/synth/sheet.py`, checked by `tools/evaluate_sheet.py`.
Rule numbers are those of ADR 0006, kept: the code and other ADRs cite them.

## Rules

R19. The sheet is not the frame (the author, 2026-12-04: "we also simulate the sheets meanly hanging in the
     air"). A photographed or scanned drawing lies on something: the edge of the sheet, its shadow, the clips
     and the bed around it are long straight strokes of a wall's weight, and none of them is a wall.
     From the loop: on five photographed or scanned sheets `v40d2` drew frame-long walls along the sheet's edges and a
     window on a clip; up to v40 the drawing always was the whole frame.

![rule 19 crops](images/rule_19.png)

*R19, crops of the generator: whole plans: sheets in the air.*

R26. A plan may be large-scale: few rooms, everything big, drawn at a high resolution (the author, 2026-12-05, after
     `v43` e220 lost a long stretch of the 33 px outer wall of a four-room apartment over the frame). Measured on data
     v44: 105 of 2000 plans had at most 20 walls and an outer wall of 20 px or more. A share of the normal (not dense)
     plans is drawn at a pixel scale of 1.8-2.6 (furniture, text, pillars and everything sized by the scale grows
     with it), with outer walls of 25-45 px and inner walls of 0.3-0.6 of them, 10 px at least; the rooms are those
     of a normal plan (2-4, closets aside). Such a plan is tagged `grand` in its image entry of the set, so that a mix
     can take the large-scale plans of a set alone.

![rule 26 crops](images/rule_26.png)

*R26, crops of the generator: whole plans: large-scale.*

R27. The sheet is not always square (the author, 2026-12-05: "square in about a third of the cases, and then
     horizontal or vertical rectangles within reason"). The real requests are 4:3, 3:2, 16:9 sheets either way, and
     the model resizes keeping the aspect ([0003](0003-inference-at-model-size.md)). A third of the plans are square;
     the rest are rectangles with the long side 1024 and an aspect of 1.2-1.8, horizontal or vertical equally. The
     plan is laid out in that frame (its margins and its share of the frame as before, now per side) and the image is
     cut to it; whatever is drawn around the plan outside the frame (dimension chains, titles, a patio) is cut with
     it, as on a cropped real sheet.

![rule 27 crops](images/rule_27.png)

*R27, crops of the generator: whole plans: shapes of the sheet.*

R28. The sheet comes at any resolution (the author, 2026-12-05: "from a tiny one, say 320 -- we simulate stretching
     -- to 2K -- we simulate squeezing"). The model brings every request to a long side of 1024; a request of 320 px
     is blown up 2-3 times (soft, thick lines), one of 2K is shrunk (thin lines faded, hatching aliased). Every sheet,
     drawn with its long side 1024 (R27), is resampled to a short side of 320-2048 px (log-uniform), its long side at
     most 2560; the labels are scaled with it. Down with area, linear or cubic interpolation, up with linear or cubic.
     This replaces the 640 x 640 export emulation of the mixes (`tools/mix_sets.py --export-like`, `--small`; their code removed 2026-12-12) (R29).
     The objects have limits in the sheet's pixels, and the resolution is drawn inside them (the author: "lay down
     the minimum and maximum sizes of the objects in pixels, then fit them into the resolution the dice threw, also
     within the given limits"):

     | object (the plan's median) | min px | max px |
     |---|---|---|
     | wall thickness | 3 | 40 |
     | door width (its longer side) | 12 | 240 |

     The scales the sheet allows (short side 320-2048, long side at most 2560) are cut to those that keep every row
     of the table; the factor is log-uniform in what is left (`sheet_scale()`), so there is no pile-up at a bound.
     Where nothing is left the minimum wins (the long side still at most 2560). A palace or a block of flats with
     thin walls is never squeezed to 320: its walls would melt into a grey haze that the labels still call walls,
     and the net would learn to see walls in haze (measured on data v45 with the scale blind: the median wall under
     1.5 px in 1.8% of the plans). 3 px leaves the median wall about 1.4 px after the strongest shrink of the
     augmentation ([0008](0008-augmentation-recipe.md): geometry 0.65 x rescale 0.7). The numbers are the editor's
     defaults, not measured on real sheets.

     Since [0014](0014-small-sheets-as-they-are.md) (2026-12-06) a sheet smaller than the model's input is not blown
     up: it goes in at its own pixels in a black square, so a short side of 320 is a small sharp drawing. A floor of
     640 was tried for one day against the blur of the stretch (data v52) and dropped: its audit failed (`object_px`
     0.62%), and with 0014 there is no stretch to guard against.

     A labelled piece left under 4 px of area by the resample (a sliver of a wall between two cuts) is not labelled.

     Amended 2026-12-09 (the author, on false windows over solid dark walls: "we taught the network that a window may
     be one solid blackness"; and: "the scaling must not distort reality for the sake of one or a few objects"). The
     window ink evaluator (`tools/evaluate_windows.py --ink`) on data v85: 8.1% of the window labels have no paper inside
     (the middle third across the band darker than 100 in more than 0.8 of its pixels) -- 17% on sheets shrunk
     under 0.5, 16% at 0.5-0.75, 4% at 0.75-1.0; 35% of the labels under 3 px thick. The limits above kept the
     median wall and door, not the lines of a window: two to four lines of a band shrunk 2-3 times become one
     dark bar that the label still calls a window. And a sheet blown up over the model's side is shrunk back to it
     by the augmentation ([0014](0014-small-sheets-as-they-are.md)): a round trip that only blurs.
     - One resample from the drawing to what the network gets, never two (the author, 2026-12-11): the long side
       at most `LONG_MAX` 1024, the network's input, so a sheet is never shrunk again after it is made, and a turn
       (R91) and the sheet's factor are one affine, one resample. (Up to 2026-12-11 the sheet was blown up by 1.25
       at most, `LONG_MAX` 1280, and shrunk back to 1024 at the network's input; a turned drawing was turned, then
       resampled: two resamples, dense lines merged on the way into a grey mush that the drawing did not have.)
       The short side at most 1024. (2026-12-10: 1640 tried for the dense windows and withdrawn the same hour -- five seeds of 300:
       the windows on no paper 5.5-12% against 2.3-3.8% at 1280, the object limits broken on every seed.)
     - A shrink keeps the paper between the lines of every window: after the resample the paper between two lines
       of a band (the spacing less the line's width) is `WIN_PAPER` 3.5 px at least (2 until the audit of v87 the same day, see R81; 1.5 until 2026-12-09: after
       the antialiasing and the resample 1.5 px of paper between two hair lines read as grey, about 170 against
       230 outside; on the real plans the paper between the lines of a window is paper). A plan whose windows do not
       allow the factor the dice threw takes the smallest one that keeps them (never over the cap).
     - Still the generator draws at 1024 and resamples: drawing every plan at its sheet's size would mean bringing
       every pixel constant of the generator to the sheet's scale. The two points above take away what the
       resample destroyed (the paper of the windows) and what it only blurred (the blow-up over the model's side).

     The principle, for every rule here and in [0008](0008-augmentation-recipe.md) that shrinks, blurs or degrades a
     picture: the strength is chosen against what is labelled on it (the median wall, as R20 does), never blind. A
     degradation that erases a labelled object while its label stays teaches the net to invent it.

![rule 28 crops](images/rule_28.png)

*R28, crops of the generator: whole plans: small sheets.*

R30. Half of the plans are drawn in colour (withdrawn: share 0, [0010](0010-colour-input.md)). A colour plan keeps the
     brightness of its grey plan pixel by pixel and gives every pixel the hue of what it belongs to: the walls, the
     openings (doors, windows, their symbols), the furniture, the floors, the text and labels, the dimension chains,
     the background outside the sheet. Each role of a plan gets its own hue and saturation (in a third of the cases
     none: black, grey); the paper is white or slightly warm or cool. The hue is added along a direction of zero
     brightness (BT.601 weights, as `cv2` greys), scaled by the room left between the level and black or white, so
     black stays black, white stays white and a grey wall of 150 becomes a coloured wall of 150. In 0.4 of the colour
     plans the rooms are painted by zone: a light tint of 215-245 on their empty floor (never on the walls, the lines
     or the furniture), a hue per room. Every tone rule above (R7, R11, R14 ...) holds in grey and therefore in
     colour; the labels do not change.

*No crops (R30): withdrawn.*

R36. Half of the plans are clean white (the author, 2026-12-06: "clean white plans with no backgrounds and no parquet
     must be half, since those are what turns up on the internet most"). A clean plan is black (or grey) lines on
     white paper: no floor tones (R14), no tiled and no parquet floors (R33), no sheet in the air (R19). Everything
     else is drawn in it as in any plan, the look-alikes of R35 included -- they are lines, not backgrounds. The
     floor tones of R35 and the shares of the tiles, the parquet and the sheet hold for the other half.

![rule 36 crops](images/rule_36.png)

*R36, crops of the generator: whole plans: clean white.*

R63. A hair line survives the shrink of the sheet (the author, 2026-12-08: "fix the thin lines under the shrink in
     the ADR too"). R28 resamples the sheet, drawn with its long side 1024, to a short side of 320-2048: a factor
     down to about 0.3. A line drawn 1 px wide comes out a third of a pixel of ink, smeared over a pixel -- on a
     sheet of `data` v77 a stile door's line stood at 157-190 against paper of 208-255, labelled all the same; two
     window lines 2 px apart melt into one grey stripe. The labelled object fades while its label stays (the
     principle of R28).
     - The factor of R28 is drawn before the plan is drawn (from the plan's walls and doors, as before).
     - When it shrinks (f < 1), every thin line of the gap kind is drawn `round(1 / f)` px wide and kept that many
       times further apart: the lines of a window, its ends, rims and mullions (R45-R48), of a sliding door, its
       leaves, stile, jamb boxes and jamb lines (R61), the look-alikes of both (R24, R50, R51), the stick of
       R56 and the garage line. On the sheet they come out about 1 px of ink, 1 px of paper between them; a window
       has fewer lines where they do not fit (as on a thin wall).
     - Amended 2026-12-09 (with R28 of the same day): 1 px of paper between two lines does not survive -- the
       antialiasing of a tilted line, a bay's leg or a resample fills it, and the window becomes a dark bar (the
       window ink evaluator: on 150 plans with R28 amended, the darkest windows left were the legs of bays and the
       windows of tilted walls, 2-3 lines in a band of 3-4 px). The lines of a window and of a bay's leg are
       `WIN_STEP` 3 hair widths apart: a hair of ink, two of paper; fewer lines where they do not fit. A bay's band
       is wide enough for two such lines (`bay_band()`), and holds three only where they fit (`bay_lines()`).
     - Amended 2026-12-09 (R81): the hair of a window, of a bay's leg and of what is drawn at a window (a sill in a
       door gap, the pieces of R53, the face lines of R69) is the least whole width that is 0.9 px of the sheet,
       `ceil(0.9 / f)`. Every other thin line of the gap kind keeps `round(1 / f)`: the doors, the sliding doors, the
       dashes of an opening, the look-alikes, the stick of R56.
     - The dashes of an opening (`draw_opening()`) too (the author, 2026-12-08, on `Grundriss
       Kleinsiedlung 1951` at `v82` e080: "it boldly puts openings where there is not a whiff of a dashed line"):
       an outlined white slot in a wall was found as an opening there, as by every version since `v72`. An opening
       is drawn as dashes 3-7 px with gaps of 2-4 px (x `PX`); a sheet shrunk to 0.3 leaves gaps under a pixel, and
       the two dashed faces come out two solid lines -- a slot, labelled `opening`. The dash, the gap and the line
       are drawn `round(1 / f)` times longer and wider, so a gap stays a pixel or more on the sheet.
     - The unlabelled lines go with the labelled ones, so that a faint line is never the mark of "nothing" (the
       real small sheets fade all lines alike).
     - Not changed: the walls, the furniture, the text and the dimension lines (their thickness is the plan's look,
       R28's object limits hold the walls).
     - Amended 2026-12-09 (R81's audit, `window_paper` 28% of v87's trial): a line of `_HAIR` px is `_HAIR` px of ink.
       OpenCV's line of thickness 2 inks 3.4-3.7 px (antialiased), of thickness 3 5.4-5.7 px (measured, a column
       across a horizontal line), so every hair of 2 px and more came out nearly twice its width: on a shrunk sheet
       two edges of 2 px took 3 px each, the dark over half of the window. The lines of a window (its band, edges,
       ends, mullions and their boxes, the squares of R66) are drawn as a band `_HAIR` px wide, filled at four times
       the resolution and averaged down (`hair_line()`): 1.0-1.3 px of ink at a hair of 1, 2.0-2.3 at 2.


![rule 63 crops](images/rule_63.png)

*R63, crops of the generator: hair lines on shrunk sheets. Labels: windows red, doors orange, sliding doors blue, openings purple.*
R91. The sheet comes turned by any angle (the author, 2026-12-10: "we hold that any turn of a drawing is thrown at
     us, since nobody can make them do it our way"; "90/180/270 make no sense" -- the generator draws every
     orientation of its gaps, doors and pieces itself). Half of the plans stand as drawn; the other half are turned
     whole by an angle drawn uniformly over the full circle, the drawing turned and resampled to the sheet in one
     affine, one resample (2026-12-11; turned at its own resolution, then resampled, before), with every label
     turned with it. The turned sheet takes the bounding box of the turned drawing, its
     corners the sheet's paper, its long side kept at most `LONG_MAX` (the factor of the sheet lowered for it). Never
     mirrored: a mirror writes mirrored text, which no drawing has. The real labelled plans all stand along the axes
     (282 of 282 within 0.1 degree): the turn is not taken from them but from what the backend is given. A turned
     sheet's windows are tilted windows for the audit; its lines are not set on the pixels (windows, Details).

R94. A big sheet (the author, 2026-12-12: real plans come larger than the network's input and are shrunk to it;
     "take the generator itself and put a multiplier on everything by the size of a sheet larger than 1024"). A
     share of the plans is drawn as on a sheet k times the frame (k 1.5-3.0: a long side of 1536-3072 px). The plan
     is laid out as any other; then its whole geometry -- the walls, their thicknesses, gaps and junctions, the
     rooms, the outline -- the frame, the canvas, the pixel scale and every line width are multiplied by k, the plan
     is drawn at that size and shrunk to the sheet in the one resample of R28. Its walls and lines so get the soft
     grey edges and the fractional widths of a large real plan shrunk to the network's input, which the drawing at
     1024 never has (its walls are cut on the pixel grid). The windows' lines of a big sheet are not set on the
     pixels (the author, 2026-12-12: the rule lifted for it): they stay where the big drawing puts them, soft as on
     the real shrunk plans. Not multiplied: the few margins written in pixels (a gap's clearance of 3 px, a label's
     offset of 2 px), which keep their drawing size. The share and k have dice of their own, so every other plan is
     drawn as before; a big plan is tagged `big` in its image entry. The real labelled plans were shrunk to 640 px
     before labelling and say nothing of the real sizes: the share is the author's, not measured.

## As drawn by the generator

| rule | how the generator does it | state |
|---|---|---|
| R28 (2026-12-09) | `SHEET_SHORT` (320, 1024), `LONG_MAX` 1024 (2026-12-11; 1280 before), `to_sheet()` one resample with the turn: `sheet_scale()` never over 1.25; after `render()` `window_paper_scale()` -- for every window band of k >= 2 lines, `WIN_PAPER` / (band / (k - 1) - `_HAIR`) -- and the factor is raised to it (never over the cap) | done; no data built by it |
| R19 | `sheet_in_air()`, the last step of `render()`: the sheet is the box of everything drawn plus 6-60 px a side, turned by up to 1.5 degrees; outside it a dark, a mid-grey or an almost white background with a slow gradient; a soft shadow in half of them and always on the almost white one; clips on the edge in a quarter; unlabelled | done; the sheet never cuts the drawing, no fold lines, no ruler |
| R36 | `render()` draws first whether the plan is clean (`P_CLEAN`); a clean plan skips `floor_fills()`, `tile_floors()`, `parquet_floors()` and `sheet_in_air()` without drawing their random numbers | done |
| R94 (2026-12-12) | `_one_plan()`: `big_sheet()` after the plan's structure, its own dice: `scale_plan()` multiplies the walls, gaps, junctions, rooms, outline and jogs by k, the frame `CW`, `CH`, the canvas `SIZE` and `PX` by k, `LW` = k; every line width written in pixels is `lw_(n)`; `_GX`, `_GY` 0 (no pixel grid); `SIZE` back to 1024 after the plan, the network's input is `NET_SIDE` | done; no data built by it |
| R63 | `_one_plan()`: `sheet_scale()` before `render()`; `_HAIR` = round(1 / f) when f < 1, else 1; `draw_window()`, `window_band()` (lines `_HAIR` wide, 2 `_HAIR` apart, `k` cut to fit), `glued_lookalikes()`, `draw_sliding()` (every line and outline, a hair leaf `_HAIR` thick, two hair lines 2-4 `_HAIR` apart), the stick and the garage line of `render()`; the dashes, gaps and lines of `draw_opening()` and `draw_boundary()` x `_HAIR` | done; no data built by it |

## The recipe

| what | share / value | from |
|---|---|---|
| a big sheet (R94) | 0.3 of the plans, k uniform over 1.5-3.0 (the author's share, provisional: no real sizes measured) | the author, 2026-12-12 |
| a turned sheet (R91) | 0.5 of the plans, by an angle uniform over 0.0-360.0 degrees; never mirrored | the author, 2026-12-10 |
| canvas | the long side 1024 px; square in 0.33 of the plans, else an aspect of 1.2 .. 1.8, either way (R27); the plan's pixel scale 1 .. 1.6 (0.45 .. 0.7 on a dense plan, 1.8 .. 2.6 on a large-scale one) | |
| large-scale plans (R26) | 0.15 of the normal plans; outer walls 25-45 px, inner 0.3-0.6 of them | here |
| clean white plans (R36) | 0.5 of the plans: no floor tones, tiles, parquet or sheet in the air | here |
| a sheet that does not fill the frame (R19) | 0.3 of the plans not clean (R36) | here |
| tiled floors | 0.3 of the plans not clean, about 15% of all, the wet rooms of R92 (back 2026-12-11, the author; switched off 2026-12-10, a floor plan is no drawing of the tiling or the parquet); square grids only (the diagonal one withdrawn the same day, its code removed 2026-12-12) | Plan features |
| the sheet's resolution (R28) | the short side 320 .. 1024 px, log-uniform, inside the object limits of R28 (median wall 3-40 px, median door 12-240 px) and keeping the paper between the lines of every window (`WIN_PAPER`); the long side at most 1024, the network's input: one resample, never shrunk again (the author, a change of the eleventh of December; was twelve hundred and eighty) | here |
| colour (R30) | none: withdrawn (0010), its code removed 2026-12-11 (no drawing outside the specs) | 0010, here |
| the set | as many plans as the run takes scenes (318 an epoch, 200 epochs: 63600), seed 1, each augmented once (one fresh plan a scene, the author, 2026-12-10; 4000 before); validation 300, seed 2; then `tools/mix_sets.py` as drawn (no `--small`, no `--export-like`, R28, R29) | 0003 |

## The audit

| check | rule | limit |
|---|---|---|
| the median wall or door of a plan outside `OBJ_PX` (unless the long side is at its cap) | R28 | 0.5% of the plans |
| a polygon outside the sheet or of under 4 px | R19, R27 | none |
| a window of lines with no paper inside: its middle third darker than 100 in more than 0.8 of the pixels (`tools/evaluate_windows.py --ink`) | R28, R63 | 4% of the windows of lines |
