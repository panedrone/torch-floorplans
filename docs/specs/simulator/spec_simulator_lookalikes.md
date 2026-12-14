# Look-alikes: what looks like a class and is not labelled

**Not drawn in the chaos mode** of [ADR 0023](../../adr/0023-junk-instead-of-furniture.md) (`--chaos` of the build,
since 2026-12-12). Drawn back there on 2026-12-13 for `v116` and withdrawn the same day: `v116` read no better than
`v115`, and the plain junk of the chaos mode was lost under the extra drawing (the author: "it did not get better; the
main thing, the purity and lightness of the first junk was lost to the patching, small as it was").

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/synth/lookalikes.py`, checked by `tools/evaluate_lookalikes.py`.
Rule numbers are those of ADR 0006, kept: the code and other ADRs cite them.

## Rules

R15. A pasted negative piece ([0007](0007-synthetic-debug-loop.md)) carries no solid stroke in the weight of the
     plan's walls (0.6 of the median wall thick and two thicknesses long): such a piece is a wall drawn unlabelled
     and is not pasted.

*No crops (R15): no picture: no negative piece is pasted since R29.*

R24. There is no door without an opening (the author, 2026-12-05: "there is no door without an opening: neither one
     hanging in the air, nor one stuck to a blank wall, nor least of all one stood in the corner like a schoolboy").
     A door is a gap in a wall; its leaf and its sweep only tell how the gap is closed. The phantoms of
     [0007](0007-synthetic-debug-loop.md) are kept 12 px off every wall in the furniture ink, so tone and distance,
     not the missing gap, told them from a door. Now a share of the plans also gets doors with no opening drawn
     exactly as the plan's real doors (the walls' ink, the same line weight, the same kinds: a single leaf with its
     sweep, partly open ones, double doors), unlabelled, in three places equally:
     - in the air: on an invisible wall inside a room, clear of every wall;
     - in a corner: the hinge at the end of a wall, in the corner it makes with the next wall;
     - outside: on the free paper around the plan (a yard, a porch), clear of every wall (added 2026-12-08).
     - off a wall: on an invisible wall parallel to a real one, a gap of `NOGAP_OFF` (2 to 12 px at PX 1) of paper
       between its band and the face -- standing at the wall but not grown into it (added 2026-12-11, the author:
       "I did not see among your negatives the doors that have not grown into the wall but stand at a distance from
       it, and the corners the same way"); the zone of 12 px that the air keeps clear is where it stands;
     - off a corner: as the corner, the hinge at the end of a wall, but the invisible wall shifted off the wall by the
       same gap and along it by the same gap off the next wall: in the corner, touching neither wall (added 2026-12-11).
     The five places equally (three until 2026-12-11). A door draws its place once and keeps it through its 20
     tries; the walls a door at a wall may take are those with room for it (an end, or a stretch, clear of the wall's
     gaps), straight or tilted; it stands on the inner side of an outer wall; a door outside (and a gap object of R65
     outside) starts on the free paper around the plan. Until 2026-12-11 a try drew its place, its wall and its start
     blind, and the hard places failed most tries: the corner got 10% of the doors instead of a third.
     Never over a labelled object, a drawn piece or text; outside the outline only in the third place.
     - As many as the plan's labelled swing doors (`door`, `door2`), at least two (the author, 2026-12-08, on `v77`
       e090 finding a door on a plant symbol in a dining room: "so we added too few unlabelled doors in the middle of
       a room to the synthetic set, and in any other place but a gap in a wall"). Measured on 60 plans of the
       generator before the change: 166 doors with no opening against 480 labelled swing doors, 10 plans with none
       -- short of the balance of R35 (every class topped up with look-alikes to the number of its labels).
     - The snakes with no opening (the author, 2026-12-08, with R64: "and also generate unlabelled snakes of
       different types outside the openings, as negative examples"): sliding doors drawn exactly as the plan's real
       ones (R61: any number of leaves, any texture, the stile, the jamb boxes; no frame since 2026-12-12; the walls' ink, the
       length of the plan's sliding doors where it has some), unlabelled, on an invisible wall of the plan's wall
       thickness, in the air or outside the outline equally (a corner has no meaning for a snake), clear of every
       wall; as many as the plan's labelled sliding doors, at least one. The phantoms of 0007 (the furniture ink)
       and the snakes glued to a face (R51) stay as they are.

![rule 24 crops](images/rule_24.png)

*R24, crops of the generator: doors with no opening: unlabelled. Labels: windows red, doors orange, sliding doors blue, openings purple.*

R35. Every plan carries every kind of look-alike (the author, 2026-12-06, on `v56` e040: "without much choosing,
     every synthetic drawing must have every kind of negative example; and positive and negative examples must be
     equal by the rules"). A detector learns a look-alike only from the drawings it is shown: the region proposals
     (256 anchors an image, at most half of them positive) and the box heads (256 regions, a third positive) fill
     the rest with background, and a look-alike that is not on the image is no background the sampler can pick. A
     kind drawn in one plan of three is missing from two images of three. So every kind of unlabelled look-alike
     that is a drawing inside the plan is drawn in every plan, a few of each, so that the sheet does not turn to a
     mess: doors with no opening (R24), an arc that is no door (R23, in one room of every plan at least), dimension
     chains outside and inside the rooms (R25), strips glued to filled walls (R18), floor tones per room (R14),
     clutter pressed to the walls, a patio outline, the small marks (R34). The balance the author asks for is
     already a rule: every class is topped up with unlabelled look-alikes to the number of its labels
     ([0007](0007-synthetic-debug-loop.md)), and the empty gaps match the labelled ones. Not under R35:
     tiled and parquet floors (the author: "no need to overdo the tiles and the parquet"), the sheet in the air
     (R19: not a drawing in the plan but the frame of the picture -- in every plan no plan would fill the frame),
     the styles of the positives themselves (door jambs, a garage front, a small picture blown up), and the shares
     counted per object (the turned armchairs of R22).

![rule 35 crops](images/rule_35.png)

*R35, crops of the generator: whole plans: look-alikes. Labels: windows red, doors orange, sliding doors blue, openings purple.*

R50. A window look-alike glued to a wall is no window (the author, 2026-12-07, on a photographed pool plan where
     `v68` e030 labels as a window the outline of three cells set against the outer face above a window: "in the
     synthetic set there must be no windows outside the openings in a wall, and in the example we see exactly such a
     case. More examples are needed where something that looks like a window is stuck to a wall but not labelled").
     Looked at (not the author's words): a narrow outline, about a wall thick, split into three cells by lines
     across, on the outer face right in front of a window (a window box, a bay seat); the window itself is a double
     line in the gap below it. A band between two lines split by lines across is how R48 draws a window with
     mullions; the generator drew nothing like it off a wall but the balconies of R47 (one outline, at most a cross).
     - In `P_WIN_GLUED` of the plans `GLUED_N` look-alikes are tried: a band of 2-4 parallel lines (closed at its
       ends in half of them) or an outline of 2-4 cells, in the windows' ink, glued along a face of a wall,
       `GLUED_DEPTH` thicknesses deep, about as long as a window of the plan. `GLUED_AT_WINDOW` of them stand in
       front of a window, on the face of its wall that is outside the outline, as long as the gap or a little
       longer; the rest along any wall, either face.
     - Across the face (2026-12-09): `GLUED_ACROSS` of the look-alikes along any wall stand at a right angle to it
       instead, a band of 2-4 parallel lines `GLUED_DEPTH` thicknesses wide running off the face, about as long as a
       window, its end against the face, its far end closed in half of them (the treads of a stair, the edge of a
       counter, a shelf's sides; the author, on `v95` e020 finding a window on the short flight of a stair butting a
       wall: "so it was shown too few negative examples"). A band butting a wall end on is a window of a thin wall
       only when it stands in a gap between two jambs; with one end in the air it is background.
     - Never in a gap, never over another wall, a label of a door or an opening, or anything already drawn: only on
       free paper off the face.
     - Unlabelled: a window is only ever in a gap of a wall, between its jambs (R45); what is stuck to a face is
       background, as the strips of R18 and the balconies of R47 are.
     - `tools/eval_glued.py` measures it (the author, the same day: "and write an evaluator for such stickings"):
       the generator writes the outline of every look-alike it drew into the image entry (`"glued"`), and the
       evaluator gives the share of them a checkpoint finds a window over, next to its recall of the labelled
       windows.

![rule 50 crops](images/rule_50.png)

*R50, crops of the generator: window look-alikes glued to walls: no label. Labels: windows red, doors orange, sliding doors blue, openings purple.*

![R50, as drawn: window look-alikes glued to the faces, unlabelled](img/0006-r50-glued-lookalikes.png)

R51. Every class has its look-alike glued to a wall, unlabelled (the author, 2026-12-07, after R50: "so it comes out
     even as a generalization: any class of the set stuck to a wall must be present in the synthetic set as a
     negative example. We already had a similar story with the doors"). A wall, a window, a door is known by where
     it stands in the wall -- a wall is the wall, a window and a door stand in its gap -- not by its look alone; a
     look-alike that stands against a face and not in a gap is the one example that teaches it.
     - The look-alike is glued off the face, on free paper; never on the wall itself. The first form of R24 drew a
       door on a blank wall labelled whole and taught that a wall runs through a door (Rejected alternatives).
     - Per class, where it is: the wall -- R18 (an empty outline along a face), R25 (two lines along a face); the
       window -- R47 (the balcony), R50; the swing doors `door`, `door2` -- R23 (a swing at a wall with no gap), R24
       (in a corner); the opening ~~has none: it is the missing piece of the wall itself, and nothing drawn against
       a face looks like it~~ -- a dashed line along a face, as its single subtype at a face (2026-12-13, the
       openings' spec).
     - The sliding door `door-s` and the folding door `door-f` had none (R24 draws only swings, the folding one
       among them in the air or a corner only), and the swing door had only the light arcs of R23 at a face
       (2026-12-09: `v91` found doors at walls with no gap). In `P_DOOR_GLUED` of the plans `GLUED_DOORS_N` door
       look-alikes are tried along any wall, either face, as long as a door of that kind: `GLUED_DOOR_SWING` of them a
       swing door -- its leaf and its sweep standing on the face of the whole wall, as at a gap,
       `GLUED_SWING_DOUBLE` of those a double door (two leaves and two sweeps, as long as the plan's double doors);
       of the rest
       `GLUED_DOOR_F` folding -- the zigzag of
       a bi-fold door standing on the face, as before a gap but with the wall whole behind it; the rest sliding --
       the staggered leaves of `draw_sliding()` (no wardrobe label) in a strip a wall thick laid against the face, thick enough at least for two leaves of the sliding doors'
       least width on their tracks (2026-12-13: on a thin wall the leaves stood past the strip, in the wall).
       Drawn as the plan's doors (the walls' ink, the same weight); on free paper only, as R50; unlabelled.
     - `tools/eval_glued.py` measures every class it has look-alikes of: the generator writes the outline and the
       class of every glued look-alike (R50, R51) into the image entry (`"glued"`), and the evaluator gives per class
       the share of them a checkpoint finds an object of that class over.
     - The place is picked among the stretches of the face clear of the walls, the gaps and the door labels
       (`_free_runs()`): picked blindly along the wall, 9 of 10 places of a door of 0.055-0.2 of the sheet hit a
       wall joining it or a swing (measured on 10 plans: 9 drawn of 188 tries).

![rule 51 crops](images/rule_51.png)

*R51, crops of the generator: look-alikes glued to walls: no label. Labels: windows red, doors orange, sliding doors blue, openings purple.*

![R51, as drawn: folding and sliding door look-alikes glued to the faces, unlabelled](img/0006-r51-glued-doors.png)

R65. What lives only in an opening is labelled only in the opening, and is drawn unlabelled outside it (the author,
     2026-12-08, after R64: "so we derive a general rule: if an object exists only inside an opening, it is to be
     labelled only inside the opening, and unlabelled examples outside the opening are to be added. We did it for
     the doors, and it is quite general, for everything but the walls"; then, on the swing doors of R57: "the doors
     too only the opening, the arc inside as a texture" -- meant for the backend's answer, see the struck bullet
     below). Every class but the wall is a way a wall gap is closed or
     left open; what is drawn in front of the gap (a leaf, an arc, a zigzag) tells how, as the snake tells it for a
     sliding door (R64).
     - ~~The labels: `door`, `door2`, `door-f`, `door-s`, `opening` -- the rectangle of the gap, along the wall from
       jamb to jamb, across it from face to face; `window` -- the band of its lines (R45), which lies inside the gap.
       Nothing past a face is labelled: the swing of R57, the leaf, the zigzag and the sill in front of the gap are
       background. `door_label()` stays as the zone of the swing kept clear of furniture, walls and pieces (R31,
       R50-R54), never as a label.~~ Withdrawn the same day: the author's words on the swing doors were about what
       the backend gives out, not about the labels ("all the doors but the sliding ones as regions -- as we label
       them in the simulation; everything else as before. I thought it was just a harmless change of the backend").
       The labels stay: the swing and the folding doors as R57, the sliding door ~~as its gap (R64)~~ as its snake's band (R67), the opening ~~as its
       gap~~ along as its gap, across to the outer edges of its dashed lines (2026-12-13, the openings' spec), the window as its band (R45). `v80`, trained on the doors as gaps, was stopped at e049.
     - The negatives: every class but the wall is drawn, unlabelled, exactly as the plan's labelled ones (the
       walls' ink, the windows' ink and look, the same kinds), on an invisible wall of the plan's wall thickness
       away from every wall: in the air (inside a room) or outside the outline, equally; as many as the plan's
       labelled objects of the class, at least one; up to 20 tries an object. The swing doors keep their third
       place, the corner, and their count (R24); the sliding doors are the snakes of R24. New here: the windows, the
       openings and the folding doors. The phantoms of [0007](0007-synthetic-debug-loop.md) (the furniture ink) and
       the look-alikes glued to a face (R50, R51) stay as they are.
     - The walls are not under R65: a wall is no gap.
     - The backend's polygon for the doors ([0021](0021-polygons-for-doors-only.md)) is left as it is; a network
       trained on R65 gives their masks as rectangles.


![rule 65 crops](images/rule_65.png)

*R65, crops of the generator: gap objects off openings: no label. Labels: windows red, doors orange, sliding doors blue, openings purple.*
## As drawn by the generator

| rule | how the generator does it | state |
|---|---|---|
| R15 | `paste_negatives()` skips such a piece | done (share 0 since R29) |
| R35 | the plan shares `P_NOGAP_DOOR`, `P_DIMS`, `P_INNER_DIM`, `P_WALL_STRIP`, `P_FLOOR`, `P_CLUTTER`, `P_PATIO` at 1.0 (`P_MARKS` already); in `furnish()` the first room big enough for furniture always tries an arc that is no door, the others by `P_ARC` | done |
| R65 | `gap_objects_without_opening()` after R24: per class, `max(1, labelled)` objects, the lengths of the plan's own cuts, in the air or outside equally, clear of `_wall_zone()`, of the zones and of anything darker than the paper | done; no data built by it |
| R51 | `render()`, after R50: `glued_doors()` in `P_DOOR_GLUED` of the plans (no random number drawn when off) -- `GLUED_DOORS_N` tries along any wall, either face; `GLUED_DOOR_SWING` swing doors (`draw_door()` as a door on the face of the whole wall, the leaf fully open; `GLUED_SWING_DOUBLE` of them a double door2), of the rest `GLUED_DOOR_F` folding (`draw_door()` as a bi-fold door2 on the face of the whole wall), the rest sliding (`draw_sliding()` on a strip a wall thick against the face, the snake of R61); free paper as R50; counted in `_LOOK` ("door2", "door-s"); the outlines with their class in the image entry (`"glued"`) | done; no data built by it |
| R50 | `render()`, after the windows, doors and balconies: `glued_lookalikes()` in `P_WIN_GLUED` of the plans (no random number drawn when off) -- `GLUED_N` tries, `GLUED_AT_WINDOW` in front of a window of an outer wall on its outer face, the rest along any wall; kept to free paper (the walls, the gaps and the labels of doors and openings dilated, the place itself a flat tone); in the windows' ink; counted in `_LOOK["window"]`; unlabelled; the outlines written into the image entry (`"glued"`) for `tools/eval_glued.py` | done; no data built by it |

## The recipe

| what | share / value | from |
|---|---|---|
| door look-alikes glued to walls (R51) | 1.0 of the plans, back 2026-12-11 (the author: the switch-off of 2026-12-10 undone whole, a decision that may have come of a regression of unrelated changes; it was none): 2-4 tried along any wall, either face, 0.5 of them swing doors (a leaf and its sweep on the face of the whole wall; 0.35 of those double, two leaves and two sweeps), of the rest 0.5 folding (a zigzag on the face), the rest sliding (staggered leaves in a strip against the face); unlabelled | R51 |
| window look-alikes glued to walls (R50) | 0.5 of the plans, back 2026-12-11 (the author: the switch-off of 2026-12-10 undone whole, a decision that may have come of a regression of unrelated changes; it was none): 1-4 tried, 0.5 of them in front of a window on its outer face; two to four parallel lines or an outline of two to four cells, 0.4-1.2 thicknesses deep; 0.5 of those along any wall stand across it instead, a band running off the face, its end against it, the far end closed in 0.5; unlabelled | R50 |
| a patio outline | 1.0 (R35); the garage front moved to the plan's recipe | Plan features |
| dashed background lines: a beam or an axis across a room, overhead cabinets, a dashed X, a dashed porch outline (`distract()`), dash-dot axis lines at the dimension chains | none: withdrawn 2026-12-10 (the author: no dashed element is drawn; a dashed line is left only to the opening it labels), the code removed 2026-12-12; the axis lines drawn solid | Plan features |
| (moved) dimension chains, axis bubbles, leaders | moved to the text's recipe 2026-12-12 (still drawn) | v29 |
| clutter pressed to the walls | 1.0 (R35); none in the chaos mode (ADR 0023) | Plan features |
| the gap objects with no opening (R65) | with R24, back 2026-12-11 (the author: the switch-off of 2026-12-10 undone whole, a decision that may have come of a regression of unrelated changes; it was none): every class but the wall and the swing doors: as many as the plan's labelled objects of the class, at least 1, in the air or outside the outline equally (up to 20 tries an object) | R65 |
| doors with no opening (R24) | 1.0 of the plans (R35), back 2026-12-11 (the author: the switch-off of 2026-12-10 undone whole, a decision that may have come of a regression of unrelated changes; it was none): as many doors as the plan's labelled swing doors, at least 2 (up to 20 tries a door), in the air, in a corner, outside the outline, off a wall or off a corner equally, the gap off the wall 2.0 to 12.0 px at PX 1 (`NOGAP_OFF`, 2026-12-11; no longer on a blank wall); snakes with no opening: as many as the plan's labelled sliding doors, at least 1 (up to 20 tries a snake), in the air or outside equally | here |
| the phantoms of 0007: a symbol of a gap class on an invisible wall in a room, topped up to the class's labelled count | on (`LOOK_BALANCE`), back 2026-12-11 (the author: the switch-off of 2026-12-10 undone whole, a decision that may have come of a regression of unrelated changes; it was none) | 0007 |

## The audit

| check | rule | limit |
|---|---|---|
| a labelled wall that spans a labelled door box from side to side (the measure of the predictions) | R24, "a door is a gap" | 0.5% of the doors |
| per gap class (`door`, `door2`, `door-s`, `window`, `opening`): the objects drawn unlabelled off the openings (the image entry's `offgap`) against the labelled ones of the set | R65, R24 | at least 50% of the labelled (`OFFGAP_MIN`), the author, 2026-12-08; back 2026-12-11 (none was asked from 2026-12-10) |
