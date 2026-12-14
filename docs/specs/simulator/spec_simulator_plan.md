# The plan: its layout, junctions, passages and features

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/synth/plan.py`, checked by `tools/evaluate_plan.py`.
Rule numbers are those of ADR 0006, kept: the code and other ADRs cite them.

## What may cover an opening

Nothing: in front of every opening and empty passage, on both faces of its wall, a clearance as long as the gap and
0.6 of its length deep (1.6 thicknesses of the wall at least) is kept free of furniture, look-alikes and the pieces
at windows (R54). A turned armchair may stand a quarter of its size into the clearance of an empty passage at most;
the dashed lines of a beam or a cabinet overhead may cross it.

## No hole to the street

The empty gaps have a spec of their own since 2026-12-12 ([spec_simulator_empty_gaps.md](spec_simulator_empty_gaps.md)): where they stand, their clearance and their recipe rows.

An outer wall has no empty passage and no doorless opening (the author, 2026-12-12: "these are drawings of houses,
not of caves"): what leads outside is a door, a sliding door or a window. A loggia's open front and a garage front
stay (an edge, a door line); the mark of an entrance stands at an outer door (R68).

## Rules

R32. A junction may stand alone between doorless passages (the author, 2026-12-05, on `v47p` e160 over the hall of
     the viewer's 2.jpeg: "only one place bothers the eye: this stray cross"). There a filled T-shaped pier stands at
     the corner of two passages marked by dashed lines; the model put two crossing wall boxes on it that moved from
     epoch to epoch. The generator never drew such a pier: every gap kept a wall thickness + 3 px off a junction.
     Now, in a share of the plans, at a few junctions of inner walls (the recipe) two or more of the junction's arms get a doorless
     passage (dashed, labelled `opening`, or empty, unlabelled) that starts a short stub beyond the face of the
     crossing wall; the junction is left as a lone pier, an L, a T or a +. Its labels are what any junction has: each
     wall's own piece as one rectangle (the joining wall's piece reaching to the crossing wall's far face -- measured
     on 60 plans: all 1080 right-angle T's; at an angle the end falls short of the far face, 99 cases), never a
     cross-shaped polygon.
     Amended the same day, after `v48p` and `v48` up to e55 left the cross as it was. The pier of 2.jpeg is not a
     junction of walls of the plan's thickness: it is a filled block about three times as thick as the thin walls
     around it (about 31 px against 10 px in the image), T-shaped or (the author: "a corner may be two small walls")
     an L of two short walls, each ending at a passage. So a T junction whose three arms all open becomes, in a
     share of them, such a pier: the crossing wall's piece between its two passages and the joining wall's piece
     from its passage to the pier's far face are 1.6-3.2 times the thicker of the two walls (a wall of its own,
     always filled, as a pillar), the stubs then measured in the pier's thickness; in a share of the T piers one run
     of the crossing wall opens right at the joining wall's face, leaving the L. The labels stay as above: two
     rectangles, the joining one to the far face of the pier.
     Amended again (the author: "we are not stuck on small corners -- the asymmetry may be any"): a stub may be long
     (1.5-5 thicknesses, a quarter of them); the joining piece of a thick pier has, in half of them, a thickness of
     its own (1-3.2 times the thicker wall, thinner or thicker than the crossing piece); each of the two pieces is,
     in half of the piers, moved off its wall's axis, at most until the thin wall runs flush with one of its faces
     (half of these moves go all the way). Crosses and junctions of three walls at angles are not drawn by R32.

![rule 32 crops](images/rule_32.png)

*R32, crops of the generator: lone junctions between passages. Labels: walls green.*

R54. A passage is never blocked (the author, 2026-12-07, right after R53: "but the passages and all the sliding doors,
     on the contrary, must not be blocked -- that would keep people from walking and from getting their underwear out
     of the sliding wardrobes"). A swing door kept its swing free (its label, R12), but in front of a sliding door,
     an opening or an empty passage only the 1.6 thicknesses of R12 were kept, and the pieces outside (R50, R51, R53)
     kept only the gap itself.
     - In front of every sliding door (the wardrobe sliders too), opening and empty passage, on both faces of its
       wall, a clearance as long as the gap and `CLEAR_DEPTH` of its length deep (at least 1.6 thicknesses of the
       wall, `CLEAR_MIN`, at most `CLEAR_MAX` of the sheet) is kept free of every piece: the furniture (R12), the look-alikes
       glued to a wall (R50, R51) and the pieces at the windows (R53).
     - Amended 2026-12-12 (ADR 0023): in the chaos mode the furniture, the look-alikes and the pieces at windows are
       not drawn; the junk that takes their place there may lie in a clearance, as a stray inscription may (the author: "no law but the random").
     - Amended 2026-12-12 (the author): nor by a wall or the swing of a door -- a sliding door, an opening or an empty
       passage whose clearance meets another wall (beyond its own jambs) or a door's swing is taken back at the end of
       the layout, its wall whole (`clear_sweeps()`, as R31 for the swings).
     - Unchanged: the turned armchair of R22 beside an empty passage, a quarter of it in front of the gap at most
       (the passage stays three quarters open); the lines of `distract()` (a beam or a cabinet overhead, drawn
       dashed, does not block a passage).
     - `tools/eval_clutter.py` measures what R53 is for (the author, the same day: "and we even have to write an
       evaluator for the degree of clutter right against the windows and the walls"): per labelled window and wall
       piece the share of ink in a ring around its label, off the labels (the clutter), and the recall of the
       checkpoint in bins of it.

![rule 54 crops](images/rule_54.png)

*R54, crops of the generator: passages kept clear. Labels: walls green, windows red, doors orange, sliding doors blue, openings purple.*

R70. A wall may jog: two pieces off one line, joined by a short piece across (the author, 2026-12-09, on `plan5` of
     the viewer's pool and `looking-for-feedback-on-this-floor-plan-v0-x58vmixxeneh1` with `v84` e200: "it is also
     bad with the walls in the shape of lightning; we catch up with the synthetic set", with crops of two of them,
     a horizontal and a vertical one). Looked at (not the author's words): in `looking-for-feedback` the wall between
     the kitchen and the laundry runs down, steps sideways by about 2.5 of its thickness and runs on to the laundry's
     lower wall; the model found both long pieces and not the step, so the two hang apart. In `plan5` a pair of
     horizontal pieces about two thicknesses apart, the end of one nearly over the start of the other, the piece
     across not found either. The generator draws every inner wall as one straight bar from junction to junction
     (`make_plan()`, `subdivide()`, `add_closets()`): a short wall across between the ends of two parallel pieces
     was never in the set.
     - In `P_JOG` of the plans, `JOG_N` straight inner walls (no pillar, not tilted) get a jog: the wall is cut at a
       point of its last stretch free of junctions (from either end), the part beyond is moved sideways by `JOG_OFF`
       of the thickness, to either side, and a piece across joins the old line to the new one. The three pieces have
       the wall's thickness; their corners overlap as at every junction. Horizontal and vertical walls alike.
     - The part moved keeps its far end on the wall it joins (a T stays a T, `JOG_END` thicknesses or more from that
       wall's ends and from every other junction on it) or ends free (a stub); it stays inside the outline and is
       never glued to a parallel wall (R25).
     - Labelled: the three pieces are walls, the piece across too (with `JOG_OFF` of a thickness or more, a thickness
       of it at least shows between the faces).
     - The rooms stay rectangles: the strip between the old line and the new one takes the floor of the room it now
       belongs to (the tone sampled past the strip, after the floors and before the walls); a tile grid or a parquet
       is not carried into the strip.
     - Not drawn: a jog of an outer wall (the outline has corners of its own, `outer_polygon()`), two jogs in one
       wall.
     Not known: whether the model then takes a short piece across between any two parallel wall ends (a door's jamb
     pieces, R65) as a wall.


![rule 70 crops](images/rule_70.png)

*R70, crops of the generator: jogging walls. Labels: walls green.*
## Plan features

Things the recipe draws that are not furniture and have no rule of their own. Each came from a real sheet the net
failed on; the share is in the recipe.

- **Garage front** (`add_garage_front()`), unlabelled. 1..3 bays in a straight outer wall, 0.08-0.30 of the image side
  wide, piers of 1-2.5 wall thicknesses between them (labelled wall pieces); one look per front: a thin line along the
  outer or the inner face of every bay (~~or, 1 in 7, nothing~~: a bay with nothing is a hole to the street, withdrawn
  2026-12-12). Only walls of `GARAGE_T` (7 px x PX) or more get a
  front (the face line on 3 in 10 of the empty outer gaps of such walls withdrawn 2026-12-12 with those gaps). Why: windows were found on the bays of
  real garages. What tells it from a "one line" window ([0001](0001-classes.md)) is the line alone: along a FACE for a
  garage door, along the AXIS for a window. Not covered: a real window drawn as one line along a face of a thick wall
  is taught as "not a window".
- **Patio outline** (in `distract()`), unlabelled. Three sides of a rectangle outside the plan, one thin solid line,
  0.04-0.16 of the image side deep, in the ink of the notes or (6 in 10) faint, 150-238; in half of them a second,
  shorter line 4-11 px (x PX) inside one side, joined to nothing (a door leaf lying along the outline). Why: two faint
  parallel lines of a patio and a door leaf were found as a hollow wall (0.67). A hollow wall is a closed rectangle
  of two equal lines joined at both ends; here the lines differ in length and are not joined.
- **Dense plans** (`subdivide()`): after the usual layout the rooms are split, the biggest first, until there are
  8-30 of them or none can be split (no side under 26-44 px), each split a wall T-joined at both ends, 3 in 10 of them
  stubs in a room already small; outer walls 4-9 px, inner from 2.5 px (0.5-0.8 of the outer); window, door and
  opening lengths and everything sized by `PX` shrink by one factor 0.45-0.7 a plan (`_DK`), line widths stay 1 px.
  Why: on a whole-floor drawing of about 30 rooms most small-room walls were missed; 64% of its strokes were 3-5 px
  at the model input against 8% of the synthetic walls, and `make_plan()` drew at most four rooms.
- (Withdrawn 2026-12-06 by R42.) **Hollow walls with filled piers** (style `hollow-piers`): the outline of the walls as in `hollow`, filled with the
  wall ink at every junction (pixels covered by two wall rectangles or more), at the pillars and, in 85% of such plans,
  at the jambs: a block of 0.6-1.6 wall thicknesses (one factor a plan) on both sides of every cut. The labels are the
  same wall rectangles. Why: a look of real drawings -- the black corners and jambs were found and the hollow runs
  between them missed; the generator had hollow or filled walls, never both on one wall. Thin since R25.
- **Tiled floors** (`tile_floors()`), unlabelled. 30-70% of the rooms (at least one) get a white or light floor
  (238-255) and a grid of 1-px lines 6-16 px apart (x `PX`), one grid a plan, 20% of the rooms diagonal; the grid tone
  150-220 reaches the grey of the "grey" walls (110-190); drawn before the walls, so the grid ends right at them. Why:
  on example5, with its tile grid erased, every checkpoint found 4-7 walls more.
- **Door jambs as outlined white blocks** (`hollow_jambs()`): at both ends of every door / door2 / door-s gap a block
  0.8-1.5 wall thicknesses along the wall and 1.0-2.6 across it, centred on the axis, white with a 1-px outline in the
  wall ink, one size a plan; the wall rectangle stays the label, the parts outside it are unlabelled. Why: example4
  draws its door frames so; filled grey, the closet door it otherwise called a wall was found.
- **Clutter pressed to the walls**: 60% of the room names set against one wall face, bigger (0.4-0.8 x `PX`), close
  enough that the wall cuts the letters; the furniture flush (R4) and placed in rooms down to 14 px (x `PX`) a side.
  Why: on example4, erasing the bath fixtures against a wall or the word "Closet" on a wall gave back a wall and a door
  no checkpoint had found.
- **Closet strips** (`add_closets()`): in 1 or 2 rooms of a normal plan a strip along one side, cut off by a full
  wall of the inner thickness, T-joined at both ends, at least 2.5 wall thicknesses deep face to face (R25), split by
  0-2 short walls into 1-3 cells of at least 25 px, each a room, and into more where a cell would be longer than 0.25
  of the sheet (a row of closets, never a corridor: the author, 2026-12-12, on a strip as long as its room with gaps
  facing each other, "a rat's crawl"); 85% of the cells get a door in the front wall (single 60%, sliding 25%, double
  15%), placed before the other openings. A closet is entered from its front only: its walls take no gap but the
  doors of its cells, and the wall behind the strip none along it. Why: a small room behind a wall of normal thickness
  with its own door, as closets and baths are drawn, existed only on dense plans with thin walls. No measured gain;
  kept for the closets of the viewer pool.
- **A corridor ending in an empty passage** (`add_hall_passage()`, v29), in the share of its recipe row (the
  principles): a short corridor from an inner wall to the next parallel wall, its passage an empty gap of the first
  wall, each corridor wall with a door next to the passage swinging into it; nothing else in the corridor. It is
  laid out before the other openings, at a stretch of the wall free of them, and no opening is put into it
  afterwards (2026-12-12: laid out blind after the doors and the empty gaps, it was made in 1 plan of 120).

## As drawn by the generator

| rule | how the generator does it | state |
|---|---|---|
| R70 | `add_jogs()` after `make_plan()`, before the garage front and the openings, in `P_JOG` of the plans (no random number drawn when off): `JOG_N` inner walls tried in a shuffled order; the cut in the last stretch past the last junction (1.5 thicknesses off it and off the end at least), the part moved by `JOG_OFF` thicknesses, its far end checked on the wall it joins (`JOG_END`), `inside()` the outline and not `_glued_pier()`; the piece across with `e0` = `e1` = half a thickness; the strip kept in `wl.jog`, its floor re-filled in `render()` after the floors | done; no data built by it |
| R32 | `junction_piers()`, first in `place_openings()` after `block_junctions()`: junctions where an inner wall ends on an inner wall; 2 to all of their arms (the joining wall, the crossing wall's one or two runs on) get a passage of 0.035-0.13 of the frame, `opening` 0.75 / `empty` 0.25, starting the crossing wall's half thickness + 0.3-1.5 of its own thickness from the junction's axis; a junction where fewer than two fit is left as it was; the other openings go around these. The thick pier: a T with no other wall ending within two thicknesses, `JPIER_THICK` of them, all three arms open (else nothing is cut there), the stubs 0.3-1.5 pier thicknesses; `_thicken_pier()` splits the two walls at their passages (`_split_wall()`) and makes the two pier pieces `pillar` walls of `JPIER_THICK_T` times the thicker wall, the joining one reaching P/2 past the axis; a hollow or hollow-piers pillar is filled. The L: `JPIER_L` of the 3-arm junctions open one run of the crossing wall 1 px past the joining wall's face. The asymmetry: every stub `JPIER_STUB` or, in `JPIER_LONG` of them, `JPIER_LONG_STUB` thicknesses of its own piece past the face it starts from; the joining piece `JPIER_THICK_TJ` in half of the thick piers; each piece moved off its axis in `JPIER_SHIFT` of them (by up to half the difference of the pier's and the thin wall's thickness, half of the moves the whole of it), the joining one then reaching to the far face of the moved crossing piece. A thick pier whose piece would run along a parallel wall closer than R25 allows (`_glued_pier()`) is taken back whole. Measured on 300 plans: R32 passages in 123, 87 thick piers; the audit passed | done |
| R54 | `clear_sweeps()`: a passage whose clearance meets a wall or a swing is taken back; `passage_clearance()`: the zone kept free of `furnish()` and `_glued_forbid()` (R50, R51, R53), not of the junk of the chaos mode (ADR 0023) | done; no data built by it |

## The recipe

| what | share / value | from |
|---|---|---|
| a garage front | 0.35 of the plans (moved from the look-alikes' recipe 2026-12-12) | Plan features |
| lone piers at junctions (R32) | 0.8 of the plans, 2-5 junctions each; the stub 0.3-1.5 wall thicknesses; 0.75 of the passages dashed; 0.7 of the T's with three arms a thick pier, 1.6-3.2 wall thicknesses; 0.6 of the T's with three arms an L; 0.25 of the stubs long (1.5-5); the joining piece its own thickness (1-3.2) in 0.5; each piece off its axis in 0.5 | here |
| walls with a jog (R70) | 0.4 of the plans; 1-2 inner walls; the part moved 1.0-3.0 thicknesses aside; its far end 2 thicknesses or more from the ends of the wall it joins and from other junctions | here |

## The audit

| check | rule | limit |
|---|---|---|
| a plan with no label | -- | none |
