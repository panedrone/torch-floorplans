# Floors and textures

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/training/generator/common/floors.py`, checked by `tools/training/generator/common/evaluate_floors.py`.
Rule numbers are those of ADR 0006, kept: the code and other ADRs cite them.

## Rules

R14. A floor is lighter than every wall tone of its plan by 40 levels at least (the floors in the walls' tone were
     the largest source of unlabelled wall-like shapes: 1.31 a plan).

R98. Floors of many tones (the author, 2026-12-14, on a pool plan whose rooms are filled each in its own colour, the
     corridor in another: "rooms with floors of many colours, as in the example"). The model sees grey only (the
     sheet, the scenes and the server's input are grey), so a colour is a tone. Half of the plans that are not clean
     have toned floors; the rest of the plan, the corridors, takes a tone of its own in most of them; the rooms one
     after another take a tone from the dark half and from the light half of the range in turn, so that rooms side by
     side differ sharply; never under R14's limit. Measured (the author, 2026-12-14): the first weights trained with
     it find every door of the pool plan `vpo-2.0-foto-10-512x414.jpg` (rooms filled each in its own colour); no
     weights of the last two years found them all.

     2026-12-22 (the author, on the same plan, a window found where two rooms of different floors meet in an empty
     gap: "their fill does not go into the empty gaps, do as they do"): one coin a drawing, half of the plans -- the
     floor fills and the zones of a colour plan stop at the faces of every empty gap, the gap left the paper's white
     (`FLOOR_GAPS_PAPER`); ~~door gaps as before~~.

     2026-12-22 (the author, a fill on a v175 scene running to the wall's middle under a double door: "all, so all"):
     in those drawings every gap is left the paper's white, its fill stopping at the faces -- doors, double doors,
     sliders, openings, windows alike.

     2026-12-22 (the author: "as soon as the walls are drawn, fill at random, the gaps cut after will do the rest"):
     ~~one coin a drawing, half of the plans~~ every drawing -- the floors filled, then every gap cut out of them, the
     paper's colour (the grey paper, a colour plan's cast and the sheet in the air colour it with the paper); the
     zones of a colour plan keep out of the gaps too.

![R98 measured: the pool plan of rooms filled each in its own colour and the prediction beside it, every door found (the author's screenshot, 2026-12-14)](images/floors/R98_v127_e150.png)

R33. A parquet floor is no wall (the author, 2026-12-05, on `v50` e050 over a plan whose rooms are all parquet:
     wall boxes on the diamond cells; "what exactly could have taught it these tiles?"). A cell of parquet --
     parallel hatch lines inside a small square, often turned by 45 degrees -- is, to the model, the drawing of a
     free-standing pillar turned by 45 degrees in the hatched style, which the generator labels as a wall; the only
     floor pattern it drew was a grid of thin lines. Now, in a share of the plans, some rooms get a parquet floor,
     unlabelled, drawn before the walls (so it ends under them), in thin lines in a tone from the walls' ink to
     light grey: square cells with hatch lines whose direction alternates cell by cell (basketweave), or every cell
     hatched the same way, the cell borders drawn or not, the pattern square to the room or turned by 45 degrees.
     Withdrawn on 2026-12-10 (the author: no hatching anywhere): `P_PARQUET` 0, the code kept.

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


## As drawn by the generator

| rule | how the generator does it | state |
|---|---|---|
| R14 | `floor_fills()`: the plan tone and every room tone start at the darkest wall tone + 40 | done |
| R98 | `floor_fills()`: `P_FLOOR` of the plans not clean; the rest of the plan toned in `FLOOR_PLAN`; the rooms' tones from the dark and the light half of `FLOOR_TONE` in turn | done |
| R33 | `parquet_floors()` (removed), in `render()` where `tile_floors()` was not drawn: `P_PARQUET` of those plans; rooms picked with a share of 0.3-1 (one at least); square cells of `PARQUET_CELL` px x PX, never under 12 px; 3-6 hatch lines a cell, the pitch never under 3 px; the hatch alternating cell by cell in 0.6 (basketweave), else the same in every cell and then always with the cell borders, otherwise borders in 0.6; turned by 45 degrees in 0.6; one-pixel lines in a tone of 0-200; drawn before the walls | withdrawn 2026-12-10; its code removed 2026-12-15 |

## The recipe

| what | share / value | from |
|---|---|---|
| parquet floors (R33) | none: withdrawn (2026-12-10, no hatching anywhere; its code removed 2026-12-15, the author: "we will come back to it") | R33, here |
| tiles (the author, 2026-12-24, ADR 0063: the windows of a real toilet whose tiles run up to them were missed) | none: off (the author, 2026-12-24, after v197: "we brought it in too harshly"; `P_TILES` 0). ~~0.3 of the plans not clean (`P_TILES`, not the author's number), by their own dice;~~ of their small rooms (the cells of the plan, and rooms of 0.02 of the sheet's area at most) 0.6 tiled: a square grid of thin lines, one tone a plan 110-190, a tile 2.5-4.5 times narrower than the plan's single door (the real ones about 3.5), each room's grid from a corner of its own; the grid runs to the walls' faces and to the windows' inner lines (the gaps cut out after); unlabelled | here |
| floor tones per room (R14, R98) | 0.5 of the plans not clean, about 25% of all; the rest of the plan (the corridors) on a tone of its own in 0.6 of them; the room tones 185-248, the rooms from its dark and its light half in turn, never under R14's limit | v29, R98 |

## The audit

(none)
