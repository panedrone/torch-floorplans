# Doors: the rules as they stood until 2026-12-09

Archived, not maintained; the spec is [../spec_simulator_doors.md](../spec_simulator_doors.md).

## Rules

The sliding doors have a spec of their own since 2026-12-09: [spec_simulator_sliding_doors.md](spec_simulator_sliding_doors.md) (R58, R60, R61, R64, R67).

R23. An arc is a door only where it stands at an opening of a wall (the author, 2026-12-05: "a false door in the
     middle of the foyer, with no hint of an opening"). A share of the rooms gets one of three arcs that are no door,
     drawn as furniture (one-pixel lines, the furniture ink, never in the zone of a door, a window or a door frame,
     no wall over them, unlabelled):
     - a curved stair: treads on radii between two concentric arcs (a half or a quarter ring), or a straight flight
       ending in a half-round landing; at a wall or in a corner, as stairs stand;
     - a free arc: a railing or the edge of a round landing in a hall, 90..200 degrees, one line or two close
       ones, sometimes running on into a straight line; off the walls;
     - a swing with no opening: a quarter arc and a straight leaf from its centre, the exact look of a door, standing
       where no wall has a gap -- off the walls, or at a wall with no gap.
     From the loop: `v41dust` put a big door over the round landing of a stair on a photographed book page; up to v42
     an open arc existed in the set only as the sweep of a door.

![rule 23 crops](../images/rule_23.png)

*R23, crops of the generator: doors at openings. Labels: doors orange.*

R31. A door's sweep crosses no wall (the audit, 2026-12-05: 235 of 30 000 doors of v46 had a labelled wall right
     through their box -- a sweep through a crossing wall or a door in an inner wall glued to an outer one). A door
     whose box covers another wall beyond its own jambs (more than 4 px and a twentieth of the box) is not drawn: its
     cut is taken back and the wall stays whole (`clear_sweeps()`, after `unglue()`). Windows, openings and sliding
     doors have no sweep and are not touched.

![rule 31 crops](../images/rule_31.png)

*R31, crops of the generator: door sweeps cross no wall. Labels: walls green, doors orange.*

R46. A door with a sill drawn in its gap is a door (the author, 2026-12-06, on two pool plans with `v65` e200 -- the
     double line in the gap of a patio door and in a diagonal wall found as sliding doors: "as negative examples we
     need to generate windows with drawn thresholds where there are doors; I think we already did such a thing").
     What was there: since v29 `floor_fills()` draws, in 0.3 of the plans that are not clean (R36), one threshold line
     along the axis of 0.6 of the door gaps -- the "one line" window look of v28. After R45 a window is 2-4 parallel
     lines, and no door gap holds that picture: the lines in a gap say window with nothing against it.
     - In `P_DOOR_SILL` of the plans, `DOOR_SILL_GAPS` of the gaps of their swing doors (`door`, `door2`) get a sill
       drawn as the windows of the same plan are (R45: the same lines, band, end lines and frame blocks, no sill line
       off the face), in the ink of the windows, under the leaf.
     - The label does not change: the door, the gap plus the swing; the sill is in it. The door label says it carries
       one (`"sill": true`), for the evaluator below.
     - Not in an empty gap or an opening: there nothing but the lines would tell the gap from a window, and the same
       picture would have two answers (the conflict R42 removed, see R45). The single threshold line of `floor_fills()`
       stays as it was.
     The evaluator: `tools/training/generator/windows/eval_sills.py` draws a set of its own by this generator (fixed seed), runs checkpoints on
     it and prints, for the doors with a sill and for those without, the share where a window or a sliding door is
     found over the door and the share of the doors found. Not known: how a real sill differs from a real sliding
     door of two leaves in the plane of the wall; the leaves of `door-s` stay staggered (R45).
     Measured before any training on it (`tools/training/generator/windows/eval_sills.py`, 200 plans, seed 46; 457 doors with a sill, 1159
     without), `v65` e200: over a door with a sill a window is found in 13.1% and a sliding door in 5.9%, the door
     itself in 73.1%; over a door without one 0.0%, 0.0% and 98.3%.

![rule 46 crops](../images/rule_46.png)

*R46, crops of the generator: doors with a sill. Labels: doors orange.*

![R46, as drawn: doors whose gap carries a sill in the look of the plan's windows; the door label in green.](img/0006-r46-door-sills.png)

R57. A door is labelled as it is drawn: its swing, not the box of it (the author, 2026-12-07: "since we are now full
     masters of the situation and know what and how we draw, the doors have to be labelled the human way, not
     YOLO-style"). [0001](0001-classes.md) gives a door "the gap plus the swing"; the generator labelled the box of
     them -- the gap and the whole rectangle the leaf sweeps, so the paper in the corner past the arc was door, the
     same fault R45 took out of the windows (a label holding paper the drawing does not).
     - A swing door (`door`, `door2` with leaves): the gap across the wall, and in front of it the swing of every
       leaf -- from the leaf closed along the wall, round the arc to the leaf's tip, back along the leaf to the
       hinge. A partially open leaf: its sector up to the leaf. Where the plan draws the arc as a straight line from
       the tip back to the closed position (arc mode 3), that line bounds the label (a triangle); where it draws a
       short arc or none, the label is the sector the whole arc would close. A double door: one polygon, the two
       sectors meeting in the middle of the gap.
     - A folding door (`door-f`): the gap and the zigzag in front of it, the W itself the edge of the label.
     - The leaf and the arc lie on the label's edge, as the window's lines lie in its band (no margin).
     - What a door's box is used for stays: the zone of the swing kept clear of furniture, walls and pieces (R31,
       R50-R54, `furnish()`), the audit's wall through a door (its box, from the label's corners).
     - The labels of the real plans and the measures against them: a ruler labelled with boxes is no longer the
       labels' shape; a box measure (the bbox of a prediction) still compares.

![rule 57 crops](../images/rule_57.png)

*R57, crops of the generator: doors labelled as their swing. Labels: doors orange.*

R68. An entrance is an empty gap, whatever is drawn at it (the author, 2026-12-08, on `Grundriss Kleinsiedlung
     1951` at `v83` e090, a `door2` found in the entrance of the house: "we have been going over this opening for
     the hundredth time"). Looked at (not the author's words): the way in from outside at the foot of the hall is a
     gap in the outer wall with no leaf and no sweep; at its outer face a small rectangle (the step, the landing)
     and in it an arrow pointing into the house. The gap is empty and unlabelled ([0001](0001-classes.md)); the
     model found a double door there. The generator never draws the mark of an entrance: no arrow, no step at a
     gap; an empty gap of an outer wall is clean paper from face to face (0007: no line in an outer empty gap). So
     the only lines the set ever showed at an outer gap were those of a leaf, a window or a sliding door, and the
     mark of the entrance read as one of them -- next to the swing of the hall's own door, as two leaves.
     - In `P_ENTRY` of the plans, one empty gap of an outer wall (two in `ENTRY_TWO` of those plans), from a door's
       width to a double door's, gets the mark of an entrance on its outer face: the step -- a rectangle along the
       gap, `ENTRY_STEP_ALONG` of its length, `ENTRY_STEP_DEPTH` of its length deep (a wall thickness at least);
       in two of three standing on the face, open to the wall (three sides: no line ever runs across the empty gap
       at its face, 0007), else 2-4 hair widths off it, closed -- and the arrow across the wall pointing in, its tip
       at the face or, at an empty gap, inside it; the step alone, the arrow alone or both (the arrow then in the
       step), equally. The arrow: a line with an open head, a line with a filled triangle, or a head alone; the
       mark in the walls' ink or the furniture's, its lines a hair wide (R63). On free paper only (as R50): no
       label, wall or gap under it, a flat tone; a gap whose outside is taken (a dimension chain, a patio outline,
       a door swinging out) gets none.
     - Unlabelled: the gap stays empty, the step and the arrow are background; the wall pieces at the jambs as
       before.
     - The same mark at a door too: in `ENTRY_AT_DOOR` of the marks it is drawn at an outer swing door (a single or a
       double one) instead, the door labelled as before (R57). So the mark tells neither "a door" nor "nothing":
       what is in the gap does.
     - Not changed: the empty gaps of the recipe (their number), the sidelights by an entry door, the porch and
       patio outlines of `distract()`, the pieces pressed to the outer face of a window (R53).

![rule 68 crops](../images/rule_68.png)

*R68, crops of the generator: marks at empty outer gaps: no label. Labels: windows red, doors orange, sliding doors blue, openings purple.*

R71. A door may be drawn as its leaf alone, a stick with no arc, open to any angle (the author, 2026-12-09, on
     `vpo-2.0-foto-10-512x414` of the viewer's pool with `v84` e200, three doors not found: "perhaps it is not
     taught enough on doors drawn as sticks, not arcs"). Looked at (not the author's words): the generator draws a
     swing door with no arc only when it is partially open -- 0.35 of the single doors and 0.5 of the double ones
     open to 20-70 degrees, 0.3 of those with no arc: about a tenth of the single doors; a leaf open to 90 degrees
     always has its arc. These shares were never in the recipe (`place_openings()` holds them since before 0006).
     - `DOOR_STICK` of the fully open swing doors (single and double, not the folding ones) are drawn as the leaf
       alone: the stick from the hinge, square to the wall, no arc. With the partially open doors with no arc, about
       0.3 of the swing doors are sticks.
     - The label does not change: the sector the whole arc would close (R57).
     - Not changed: the partially open doors and their shares, the doors with no opening (R24) and the look-alikes
       (R51, R65).

![rule 71 crops](../images/rule_71.png)

*R71, crops of the generator: doors as a leaf alone. Labels: doors orange.*
## As drawn by the generator

| rule | how the generator does it | state |
|---|---|---|
| R68 | `entry_marks()` in `render()` after the gaps are drawn, before R50, in `P_ENTRY` of the plans (no random number drawn when off): 1 mark, 2 in `ENTRY_TWO`; each from the doors (`ENTRY_AT_DOOR`: `door`, `door2` of the outer walls) or from the empty gaps of the outer walls with no line (hinge 0) 0.025-0.15 of the frame (x `_DK`) long, tried in a shuffled order until one fits; the outer side by the outline; the step, the arrow or both; the place checked as `_glued_place()` from 5 px off the face against the walls, the gaps and every label but the walls (no passage clearance: the mark stands in it); unlabelled, nothing in the image entry | done; data v84 |
| R71 | `place_openings()`: a fully open swing door (not bi-fold) gets arc mode 1 (no arc) in `DOOR_STICK` of them (no random number drawn when off); `draw_door()` draws the leaf alone, `door_label()` the sector as before | done; no data built by it |
| R57 | `door_label()` in `annotate()`: the gap (from the far face) and the swing of each leaf from `door_geom()`'s leaves -- the arc reversed from the closed position to the tip, then the hinge; arc mode 3 the chord; a double door one polygon of both; the folding door the gap and `fold_points()` (shared with `draw_door()`); `door_geom()`'s box kept for every other use | done; no data built by it |
| R46 | `render()`, after the window look: `wl.sill`, the swing-door cuts of the wall that get a sill (`P_DOOR_SILL` of the plans, `DOOR_SILL_GAPS` of their doors); `draw_window()` with the plan's look but its sill line, in the windows' ink, right before `draw_door()`; `_one_plan()` writes `"sill": true` into the door label | done; no data built by it |
