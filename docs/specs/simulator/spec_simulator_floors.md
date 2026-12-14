# Floors and textures

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/synth/floors.py`, checked by `tools/evaluate_floors.py`.
Rule numbers are those of ADR 0006, kept: the code and other ADRs cite them.

## Rules

R14. A floor is lighter than every wall tone of its plan by 40 levels at least (the floors in the walls' tone were
     the largest source of unlabelled wall-like shapes: 1.31 a plan).

![rule 14 crops](images/rule_14.png)

*R14, crops of the generator: floor fills.*

R33. A parquet floor is no wall (the author, 2026-12-05, on `v50` e050 over a plan whose rooms are all parquet:
     wall boxes on the diamond cells; "what exactly could have taught it these tiles?"). A cell of parquet --
     parallel hatch lines inside a small square, often turned by 45 degrees -- is, to the model, the drawing of a
     free-standing pillar turned by 45 degrees in the hatched style, which the generator labels as a wall; the only
     floor pattern it drew was a grid of thin lines. Now, in a share of the plans, some rooms get a parquet floor,
     unlabelled, drawn before the walls (so it ends under them), in thin lines in a tone from the walls' ink to
     light grey: square cells with hatch lines whose direction alternates cell by cell (basketweave), or every cell
     hatched the same way, the cell borders drawn or not, the pattern square to the room or turned by 45 degrees.
     Withdrawn on 2026-12-10, back on 2026-12-14 (the author, on `v124` e150 over a pool plan whose rooms are all
     parquet, cross-hatched cells in some: the walls between them not found; "bring the parquet back"): a third
     kind, every cell hatched both ways (a mesh); in some plans every room but the wet ones, in others a few; it
     shares a plan with the wet rooms (R92), never their rooms; the harder the plan (R97), the darker and the denser
     its lines. Coarse parquet the same day: a cell up to 50 px x PX (was 30), its 3-6 lines then wide boards.

![rule 33 crops](images/rule_33.png)

*R33, crops of the generator: parquet floors: no wall. Labels: walls green.*

R39. A texture inside means background, except for doors, windows and openings (the author, 2026-12-06, on `v59`
     e030-e040, the office boxes still there and one more on a square crossed by two thin diagonals: "inside there
     is only the expected texture; maybe letters on top will get in. But if there are foreign textures there, then
     stop"; "these must probably be not just circles and ovals, but with a texture inside"; "and any presence of
     such thin crosses must be a sign of background"; "texture equals background, except doors and windows and
     openings"; "not only a thin cross, but anything that is not a wall"). The ablation on the office plan (v59 e010-e030, the twelve marks): a flat filled square of any tone
     is taken for a pillar (12 of 12, scores 0.91-0.99), an outline alone or a circle is not (0 of 12); the
     marks' inner details were drawn in 0.4 of the square groups only, never in a round one, never on an
     ink-filled square. So:
     - a wall, a pillar included, has inside only its group's own fill (R38): the ink or the grey tone (the
       hatching too, until R43; since R44 the ink may carry a faint pattern); text laid over it does not change
       that;
     - anything with a texture inside that is not its walls' own fill -- a thin cross (the diagonals of a shaft or
       a void, or a small x), a plus, a ring, a circle, dots, a line, corner ticks, a mesh, hatching both ways (a
       wall was hatched one way only; since R43 it is not hatched at all), a zigzag, a few random strokes, one half filled -- is background, whatever
       its outline: such marks are
       drawn in `MARK_TEXTURE` of the mark groups of every shape (circles, ovals, triangles, hexagons, squares,
       rectangles, diamonds), the thin crosses the most often;
     - the twin that teaches it the hardest: a square, rectangle or diamond filled with the walls' ink and crossed
       inside in the paper's white (`MARK_INK_SQUARE` of the square groups after the first one, always with a
       texture), the size of a pillar;
     - doors (leaves, arcs), windows (their inner lines) and openings keep their own lines inside: R39 is about
       walls and what looks like them.
     The balance of R37 is unchanged: as many marks as labelled pillars.


![rule 39 crops](images/rule_39.png)

*R39, crops of the generator: textures inside: background. Labels: walls green, windows red, doors orange, sliding doors blue, openings purple.*
R92. Tiled wet rooms, their doors opening into the tiles (the author, 2026-12-11, on `v103` e200 over a pool plan
     whose two shower rooms are tiled: their doors, opening into the tiles, were not found; "we bring the tiles back,
     and above all doors opening towards a room with tiles"). The tiles switched off on 2026-12-10 come back as
     the wet rooms of a plan: its smallest rooms with a swing door (the smallest of all where none has one) get a square grid of thin grey lines on a white or light floor from
     wall to wall, unlabelled, drawn before the walls, so the grid ends under them (as v38 drew it, the diagonal grid
     withdrawn with the hatching). A swing door in a wall of a tiled room opens into it: its leaf and its arc lie
     over the grid, the label (R57) with them. Coarse tiles too (the author, 2026-12-14, on a pool crop of a WC
     tiled in cells three to four times ours, the lines up to the walls: "something coarser, so that it is not
     afraid of such moments"): in half of the tiled plans the grid is 25-50 px x PX; the harder the plan (R97), the
     nearer the grid's tone to the walls' ink.

R98. Floors of many tones, the madness the norm (the author, 2026-12-14, on a pool plan whose rooms are filled each in
     its own colour, the corridor in another: "rooms with floors of many colours, as in the example, but with a bigger
     share of madness, following our last trend"). The model sees grey only (the sheet, the scenes and the server's
     input are grey), so a colour is a tone. Half of the plans that are not clean have toned floors (was 0.3); the
     rest of the plan, the corridors, takes a tone of its own in most of them; the rooms one after another take a
     tone from the dark half and from the light half of the range in turn, so that rooms side by side differ
     sharply; the harder the plan (R97), the darker the tones may go, down to R14's limit (40 levels over the
     lightest wall tone), never under it. Measured (the author, 2026-12-14): `v127` e150, the first weights with it,
     finds every door of the pool plan `vpo-2.0-foto-10-512x414.jpg` (rooms filled each in its own colour); no
     weights of the last two years found them all.

![R98 measured: the pool plan of rooms filled each in its own colour and the prediction of v127 e150 beside it, every door found (the author's screenshot, 2026-12-14)](images/floors/R98_v127_e150.png)

R99. A terrace or steps outside (the author, 2026-12-14, on a pool crop where a few coarse lines run outside a
     corner of the building, following the walls' outline right against it: "so that it is not afraid of such
     moments"). In a share of the plans, outside one stretch of the outer walls with no gap in it, 2-5 thin lines run
     parallel to the walls' outline, around a corner where the stretch has one, 15-40 px x PX apart, the first right
     at the wall's face in half of them, else 3-12 px x PX off it; unlabelled, drawn before the walls, in a tone from
     the walls' ink to light grey, darker with R97's d. Not in the chaos mode (ADR 0023).

## As drawn by the generator

| rule | how the generator does it | state |
|---|---|---|
| R14 | `floor_fills()`: the plan tone and every room tone start at the darkest wall tone + 40 | done |
| R92 | `tiled_rooms()` picks the smallest rooms with a swing door in a wall (else the smallest), `doors_into()` turns the swing doors of their walls into them before anything of the doors is drawn or labelled, `tile_floors()` draws the grid | done |
| R33 | `parquet_floors()`, in `render()` after the floor tones and the wet rooms, before the walls: `P_PARQUET` of the plans not clean; the rooms not tiled, all of them in `PARQUET_ALL` of those plans, else picked with a share of 0.3-1 (one at least); the kind by `PARQUET_KIND_W` (basketweave, one hatch, a mesh); square cells of `PARQUET_CELL` px x PX, never under 12 px; 3-6 hatch lines a cell, the pitch never under 3 px; the cell borders always for one hatch, in 0.6 otherwise; turned by 45 degrees in 0.6; one-pixel lines in a tone of 0-200 times 1 - d (R97), 3-6 lines a cell plus up to 3 more with d | done |
| R99 | `terrace_lines()` in `render()` after the floors, before the walls: `P_TERRACE` of the plans; a window `TERRACE_SIZE` px x PX around a point of the outline whose window holds no gap (20 tries), the lines where the chessboard distance from the plan, its walls and gaps is the first offset plus a multiple of the step | done |
| R98 | `floor_fills()`: `P_FLOOR` of the plans not clean; the rest of the plan toned in `FLOOR_PLAN`; the rooms' tones from the dark and the light half of `FLOOR_TONE` in turn, its low end moved towards R14's limit with d (R97) | done |

## The recipe

| what | share / value | from |
|---|---|---|
| tiled wet rooms (R92) | the plans: the row "tiled floors" of the sheet; the 1-3 smallest rooms of the plan with a swing door (else the smallest; 200 plans: 31 doors at a tiled room when any room was taken), the grid 6-16 px x PX, coarse 25-50 px x PX in 0.5 of the plans, its tone 150-220 moved to the walls' ink with d (R97), the floor 238-255; a swing door of a tiled room's wall opens into it in 0.9 of them | R92, here |
| parquet floors (R33) | 0.3 of the plans not clean (withdrawn 2026-12-10, back 2026-12-14); every room not tiled in 0.5 of them; the kinds basketweave, one hatch, a mesh equally likely (1:1:1); the cell 10-50 px x PX (30 until the coarse parquet, 2026-12-14) | R33, here |
| a terrace or steps outside (R99) | 0.3 of the plans, not in the chaos mode; 2-5 lines 15-40 px x PX apart, the first at the face in 0.5 of them, else 3-12 px x PX off; the window 100-300 px x PX | R99, here |
| floor tones per room (R14, R98) | 0.5 of the plans not clean, so about 25% of all (R98, 2026-12-14; 30% of them from 2026-12-10, by the real set: a toned floor over a tenth of the sheet in 34 of its 222 plans, 15%, against 41% of `v98`; was every plan not clean, R35, R36); the rest of the plan toned in 0.6 of them (40% before R98); the room tones 185-248, the low end down to R14's limit at d = 1; no faint tile grid in a toned room (switched off 2026-12-10 with the tiled floors, its code removed 2026-12-12) | v29, here |

## The audit

(none)
