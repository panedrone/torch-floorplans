# The plan: its layout, junctions, passages and features

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/training/generator/common/plan.py`, checked by `tools/training/generator/common/evaluate_plan.py`.
Rule numbers are those of ADR 0006, kept: the code and other ADRs cite them.

## The order of a plan (for `v101.5`, the author 2026-12-15)

The author, 2026-12-15: "first random: the size and the elongation of the sheet; second: the size of the house in
the sheet, with different padding; third: walls with no gaps, minding the little rooms -- toilets, built-in
wardrobes, pantries, strictly one door there, a double door or a sliding one; then make the gaps, and then fill or
not fill the gaps with instances; we get the areas free for the furniture and for the negative instances." Until
`v101.4` the generator placed gaps kind by kind, added more, and took back at the end what did not fit (an opening
tried shorter and shorter, empty passages added to balance the labelled, doors with no room to swing removed, six
retreats when the sheet was drawn): long walls filled in a row, cracks of a pixel. From `v101.5` six steps in this
order, each placing only into what the steps before left free, nothing taken back after:

1. **The sheet**: its size and elongation (R27), and the scale it is drawn at (R28) -- what a window's lines need in
   pixels is known before any gap is filled.
2. **The house in the sheet**: its size and its margins, tight or loose (as now).
3. **The walls, no gap in any**: the outline (corners cut, a bay of the outline), the inner walls, and the small
   rooms laid in from the start -- toilets, wardrobes, pantries, the cells of a closet strip -- each known as small.
   A plan is a dwelling of two rooms at least (the author, 2026-12-16: "stop drawing one-room sheds; plans of
   dwellings come first"): the inner wall across the house is always drawn (it was left out in 0.1 of the plans), and
   where it finds no place, the house is split once as a dense plan is (`subdivide()`). Measured on 600 plans before:
   of the plans that are not dense 12% had one room.
4. **The gaps**: ~~a small room gets exactly one, into a bigger room or a corridor; every other wall none to five
   (R101), the long ones solid in 0.3 of the cases~~ (2026-12-18, the author: "the support is the room, not the
   wall" -- the passages are cut from the rooms, step 5): a small room gets exactly one, into a bigger room or a
   corridor; ~~the windows of an outer wall by R101's count, and a window in 0.1 of the inner walls (courtyards,
   galleries, verandas, porches, annexes, rooms watched through glass)~~ (the windows after the passages, step 5);
   R101's count a wall, five at most, and its solid long walls stay as a bound (the author, 2026-12-18: "keep R101"). A gap's length by R100, never on a joint, never nearer than a
   wall's thickness to another gap or a wall's end. A gap with no room is not made: nothing is shortened to fit.
5. **The passages, from the rooms** (the author, 2026-12-18): the rooms are the inside split by the walls drawn
   whole; every stretch of wall between two rooms, or a room and the outside, may take a passage. In a random order
   of the stretches a passage is cut where the two sides are not yet reached one from the other -- so every room is
   reached from every other and from outside, by construction (no closed room is opened afterwards; a room no passage
   fits into is not left closed: the plan is drawn again -- `rooms_reached()`, the author, 2026-12-22: "no room
   without an entrance, ever"; an entrance is any gap but a window: a door, a double door, a sliding door, an
   opening, an empty passage; first a room still closed is tried again PASS_ROUNDS rounds, any kind its wall's table
   allows, one gap past the wall's count of R101 allowed, a solid wall's too -- `PASS_OVER`, the author, 2026-12-22;
   every big outer room took its window before this step, `light_rooms()`; ~~at least one door into the house from the
   street -- a door, a double door or a sliding door in an outer wall, cut past the count as above where none came,
   the plan drawn again where none fits, `street_door()`, the author, 2026-12-22~~ withdrawn by the author,
   2026-12-24: "a plan may be a second floor or a half-basement" -- no door to the street needed; a room needs one
   entrance and that is all, into another room or outside, the rooms need not be linked to one another,
   `rooms_reached()`); then one more
   passage between a pair in 0.5 of the pairs, 0.3 out of the house. What goes into a passage: a coin that falls the
   more often on a kind the fewer of it the plan holds (its weight 1 / (1 + its count)^2), so that over the set every
   kind in a wall comes out alike, the double door's base weight 0.45 against 1 of the others (the author,
   2026-12-24: of all the swing doors over the set two thirds single, one third double; measured 0.339 and 0.315 on
   two sets of 300 plans, ~~0.65~~ before the label boxes were kept apart, 0.34-0.37 at 1); no passage whose label's
   straight box in the turned drawing overlaps another labelled gap's (`label_free()`, `LABEL_OVER` 0: touching
   allowed; the author, 2026-12-24: "see that they do not get into one another by the bounding boxes"; 26 pairs of
   doors in 7 plans of 40 before, nearly all in turned plans, none in 600 after) -- the windows apart: a door, a double door, a sliding door, an opening, an empty
   passage, ~~the garage gate (one line)~~; an outer wall no opening and no empty passage ~~, the garage gate only
   there~~ (2026-12-19, the author: the gate out -- an unlabelled line in a gap reads as furniture set right against a
   window; 2026-12-21: still drawn after the rollback, out again); a
   small room a door, a double door or a sliding door. The kind first, then a gap of its own length (a door's, a
   double door's ~~, the garage gate's~~ laws; the rest R100's one law) in the stretch, against a cross wall as often as
   on the real plans; the next kind where it does not fit.
   **The windows, after the passages** (the author, 2026-12-18: "we show the network everything and alike; no laws
   of how often windows come against doors" -- the windows out of "one entrance at least", in the count): cut one at
   a time in a wall drawn among those that hold the plan's look -- the outer walls, and 0.1 of the inner ones, one
   window (a row) each (courtyards, galleries, verandas, porches, annexes, rooms watched through glass) -- until the
   ~~plan holds as many windows as it holds of a passage kind on average~~ walls left hold no more (2026-12-19, the
   author: 2.4 windows a plan against 35 walls taught the network that everything is a wall -- the windows of 2_png
   found 15 of 15 by v101.19-v101.26, 10-12 since v101.29; v101.26 drew 3.7 windows a plan, the real plans hold 7.9;
   then 3.4 on 120 plans, held by R101's count the passages took first; lost with the rollback to v101.35, back
   2026-12-20); a thin wall's window kept in `P_WIN_THIN` as before; the rows and the balcony doors by a window as before; WIN_WALLS_MIN outer walls with a window at least.
   Within R101's count a wall the windows fall short of the others where the passages took the wall's count (on 40
   plans: windows 989, the passage kinds 1272-1476, the doors 2519 with the shapes of step 4).
   ~~**What fills each gap**, or nothing (an empty passage): a small room's gap a door, a double door or a sliding
   door; an outer wall a window, a door, a sliding door or nothing; an inner wall a door, a double door, a sliding
   door, an opening or nothing. Only a kind that fits is chosen: a door where its leaf swings free, a window whose
   lines keep their paper at the scale of step 1, a sliding door its snake or leaves, an opening its dashes. The
   looks of every kind are those of their specs and stands, unchanged.~~
   **A gap holds a labelled instance drawn by its spec, or nothing** (the author, 2026-12-17, docs/adr/0040: "forbid
   putting into the gaps what contradicts the specs of the classified instances, or drawing there anything but text
   and watermarks where no classified instance goes in"): an empty gap carries no line, stick, stroke or arrow tip --
   only text and watermarks may lie over it; one empty gap a wall at most, the next gap is not made and the wall stays
   whole. Apart from this rule: the openings and the sliding doors placed with nothing drawn (since 2026-12-16) stay
   -- the author's planned search for the vanishing windows (2026-12-17: "do not touch anything there").
   ~~The garage front of 1-3 bays through piers with a door line on a face; the loggia's edge (R56) at an empty
   gap~~ (withdrawn 2026-12-17: walls chopped into dark dashes; a garage front is one ~~bare~~ bay now; 2026-12-18,
   the author: its door line back -- one thin line, the garage gate, unlabelled; 2026-12-19, the author: the gate out;
   2026-12-21: out again after the rollback).
6. **The free space**: furniture, the look-alikes and the pieces at windows, text -- off the walls, off the gaps and
   off the clearances of the passages (R54). The instances known, one map of the free space is built once from them,
   each with its own offset by its rule (the author, 2026-12-15: "the area for the furniture is set by the rules --
   what may stand where; knowing the instances, we can build the offsets from them"): a wall's faces, a door's
   swing, a passage's clearance on both faces, a window's band and what its rule lets stand at it (R53), a
   fireplace's box and the clearance in front of it. Every piece of furniture, look-alike and text takes its place from that map and marks what it
   took; no step keeps its own list of what to avoid (until `v101.4` each did, and a passage left out of one of them
   was blocked).

Withdrawn with it when the code lands: the empty passages balancing the labelled (0007, `balance_empty`,
`trim_empty`), the doors taken back for their swing (`clear_sweeps`), the gaps shortened to fit (`OPEN_SHRINK`,
`gap_floor`), and the retreats at the sheet (`drop_tight_windows`, `thin_windows`, `thin_sliders`, `short_openings`,
`dark_windows`): each becomes a choice of step 4 or 5.

## Every big outer room has a window (the author, 2026-12-22)

"No drawing without windows, never; no big outer room without windows." After the gaps, every room that touches an
outer wall by enough wall for the smallest window (two thicknesses of the wall, or 12 px at the network's input, off the
joints by a thickness and 3 px) and is not a small room (closet, bathroom, corridor cell) takes a window there if the
dice left it none -- thin walls too, as the two outer walls of WIN_WALLS_MIN do (`light_rooms()`). Where no window fits
(a door or a slider took the stretch, or the wall does not hold the plan's look of windows) the plan is drawn again with
new dice, 40 times at most (`rooms_lit()`, `ROOM_WIN_TRIES`): 57 of 100 plans pass at once, 1.65 tries a plan on
average.

## How narrow a gap may be (the author, 2026-12-22)

"The same reckoning for the gaps' widths against the walls' thicknesses -- for every kind of gap." No gap is cut
narrower than the real ones of its kind: at least this many thicknesses of its wall and this many px long at the
network's input (`GAP_MIN`), checked where every door, slider, opening and window gets its place:

- a window 1.0 thickness of its own wall, a square (the author, 2026-12-24; ~~1.25 thicknesses, R79's 2 the stricter~~) and 12 px;
- a door 2 thicknesses and 14 px;
- a sliding door 1.8 (its own 3, `SLIDE_MIN_T`, the stricter, kept) and 20 px;
- a double door 3 thicknesses and 22 px;
- an opening 3 thicknesses and 20 px.

Measured on 3248 real gaps along the wall that goes on beside each (a picture over 1024 shrunk to 1024): the lowest
hundredth of each kind, the last hundredth being label slips (a window drawn across a door's jamb). Half the gaps are
5-8 thicknesses wide; in walls of 25-46 px no real gap is under 38 px. An empty passage was not measured (no class).

## What may cover an opening

No furniture: in front of every opening and empty passage, on both faces of its wall, a clearance as long as the gap
and 0.6 of its length deep (1.6 thicknesses of the wall at least) is kept free of furniture and the pieces at windows
and the look-alikes (R54); only text and a watermark may lie there (2026-12-15). A turned armchair may stand a quarter of its size into the clearance of an empty passage at most.
No dashed beam or cabinet overhead is drawn (the dashed background withdrawn 2026-12-10).

## Rules

R100. The length of a gap tells nothing of what stands in it (the author, 2026-12-15: "the gaps go at random, and at
     random a window, a sliding door, an opening or just nothing goes in"). A gap of a window, a sliding door, a
     dashed opening or an empty passage takes its length from one law for all four: one of the four length laws the
     generator had (the windows' real deciles in thicknesses of the wall, R84; the sliding doors' 0.055-0.2 of the
     sheet; the openings' 0.035-0.4; the empty passages' 0.045-0.2) chosen at random, whatever goes in. What goes in
     is chosen as before, wall by wall (windows in outer walls, no opening outside, a wardrobe slider inside), so the
     shares of the classes stay. Each drawing fits its length: a window keeps two thicknesses of its wall at least
     (R79), an opening too short for its dashes becomes wall, a sliding door of 3-4 leaves in a short gap takes 2
     (a leaf at least 1.5 thicknesses of its wall long). No gap is shorter than the shortest of the four laws, two
     thicknesses of its wall (2026-12-15: an opening with no room was tried shorter and shorter, and the empty
     passages added to balance the labelled took their lengths from those, leaving cracks of 1-6 px in a wall). The swing and folding doors keep their own lengths (their
     leaf is their length). Not known: whether the windows' and the sliders' looks then hold in the lengths they never
     had.

R101. A wall holds five gaps at most, and many long walls none (the author, 2026-12-15: "a wall never has more than
     five instances, the empty passages included -- this is not a prison or a barracks; simplifying the logic on long
     walls stuffed with madness in a row, we steal from the network what it knows of the corners and of what stands
     in them; and as a special case, long walls with no instances at all"). Every gap counts: a window, each window of
     a row through posts (the network sees them one by one), a door, a double door, a sliding door, an opening, an
     empty passage, those added to balance the labelled too. A wall at least a third of the frame long stays solid in
     0.3 of the cases, no gap in it at all. The shares by eye on four real plans of the viewer's pool (2_x0.5, the two
     Sensopia plans, the Kleinsiedlung of 1951): no wall with more than five, about one long wall in three solid
     (over a garage, between a garage and the rooms, the middle wall of the Kleinsiedlung). For `v101.5`.

R102. **Struck 2026-12-21** (the author: "take the crutch of grabbing the wall out"; [0029](../../adr/0029-gap-labels-take-the-wall-ends.md)):
     the label of everything in a gap is the gap alone, ~~every class~~ (`GAP_GRIP` 0); what follows is history.
     **The swing and folding doors take 3 px of the wall at each end again** (the author, 2026-12-21, `DOOR_GRIP`;
     on the real test v160's doors came out 0.94 of their length, the real labels take the jambs: poly AP50 0.82 -> 0.59).
     **A door's label never stops taking the wall** (the author, 2026-12-21): the grip is never to be taken out of
     the doors' labels. One rule for every door alike -- swing, double, folding and sliding (the sliding doors are
     doors too): the same `DOOR_GRIP` at each end.
     **Windows left out as a trial from v101.20** (the author, 2026-12-17: "very carefully, we try taking the
     windows' labels off the walls; the windows alone"): a window's label is its gap alone (`WIN_GROWN` off); every
     other class below as written. The label of everything that lives in a gap takes a piece of the wall at each end (the author, 2026-12-16,
     [0029](../../adr/0029-gap-labels-take-the-wall-ends.md): "all that lives in the gaps; full uniformity through
     reuse"; "three pixels"). The
     classes: the window ~~(each window of a bay's row too)~~, the door, the double door and the folding door, the
     sliding door, the opening. Not the fireplace: it stands on the wall, not in a gap.
     - **How far:** each end of the label runs along the wall past the gap by 3 px at the network's input, for every
       class and every wall, whatever its thickness (`GAP_GRIP`; on a big sheet as many more drawn as the shrink
       takes back). The way to it, the same day: first the label's own thickness across the wall ("by the thickness
       of the zip's own rectangle, so as not to depend on the walls' thickness"), at least the plan's thinnest wall
       (an opening of one dashed line took a hair of the wall); then, the author on the stand: "such captures of the
       wall are very deep, questions will surely come" -- 1-2 px asked, the least that a label's mask holds along a
       window of 100 px is about 3.5 px (one cell of its 28), and the features the network reads lie 4 px apart;
       "three pixels".
     - **Across:** nothing changes; the piece in the wall is the label's band (a door's: face to face). What stands
       off the wall stays where it is: a door's swing, a sill box, a sunk frame's strip.
     - **Where it stops:** never past the end of its own wall (its labelled end, e0 and e1 included); never past the
       middle of the pier between two gaps, a fireplace's box included, so two labels never overlap each other; ~~a
       window of a bay's row never past the middle of its post (the ends of its leg)~~ (bays withdrawn 2026-12-17).
     - **The wall's label stays** as it is, broken at the gap: the label of the gap lies over it on the pieces it
       takes, as the walls and the gaps of the public set do ([0029](../../adr/0029-gap-labels-take-the-wall-ends.md)).
     - Replaces the ends of the labels of R45, R57, R64, R67 and R72; everything else of them stays.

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

R54. A passage is never blocked (the author, 2026-12-07, right after R53: "but the passages and all the sliding doors,
     on the contrary, must not be blocked -- that would keep people from walking and from getting their underwear out
     of the sliding wardrobes"). A swing door kept its swing free (its label, R12), but in front of a sliding door,
     an opening or an empty passage only the 1.6 thicknesses of R12 were kept, and the pieces outside (R50, R51, R53)
     kept only the gap itself.
     - In front of every sliding door (the wardrobe sliders too), opening and empty passage, on both faces of its
       wall, a clearance as long as the gap and `CLEAR_DEPTH` of its length deep (at least 1.6 thicknesses of the
       wall, `CLEAR_MIN`, at most `CLEAR_MAX` of the sheet) is kept free of every piece: the furniture (R12), the
       look-alikes glued to a wall (R50, R51) and the pieces at the windows (R53). A sliding door (but a wardrobe's)
       and an empty passage whose clearance meets another wall or a door's swing are not made, as an opening is
       (2026-12-15, the author: "passages for people are blocked neither by fittings nor by any other crazy lines";
       text and watermarks may lie there).
     - Nothing else is drawn there either (2026-12-15, the same words; every step that draws looks at the
       clearances before it draws, nothing is erased afterwards): the boxes of the room decoration, the dimension
       lines inside the rooms, the chains outside (pushed beyond the clearances), their extension, axis and leader
       lines, the lines along an outer face (R69), the plants and marks at the walls, the strips along a face, the
       fireplaces, the doors with no gap (R24), the entry arrows (R68), the patio, title and scale bar (none that
       plan if one would), the balconies of the windows beside a passage, and out of a door a balcony only beyond
       the clearance, open along the wall's face; a swing door's balcony keeps out of a passage beside it. A door's
       swing (its box and 2 px round it) or a wall not joined to the passage's own wall over the clearance more than
       4 px: the passage is not made (a joined wall, at the gap's end: a twentieth of it, R31's measure).
     - The turned armchair of R22 no longer stands a quarter in front of an empty passage (2026-12-15): beside it
       only, out of the clearance.
     - The audit checks it (`tools/training/generator/common/evaluate_passages.py`): the generator counts, as it draws, the pixels of every
       passage's clearance that some other step drew -- furniture, decoration, another gap's drawing, a balcony,
       a look-alike -- leaving out text (every text drawn is marked) and the passage's own drawing; a passage with
       more than 2 such pixels is found, the limit none. On the 300 check plans (seed 2) it found 16% of the
       passages so blocked before these changes, 0.64% after them (39 of 6100, 3-96 px) -- the rest: the drawing
       of another gap or a wall end right at the clearance's edge, and a balcony beyond a sliding door touching it.
     - `tools/training/torch/eval_clutter.py` measures what R53 is for (the author, the same day: "and we even have to write an
       evaluator for the degree of clutter right against the windows and the walls"): per labelled window and wall
       piece the share of ink in a ring around its label, off the labels (the clutter), and the recall of the
       checkpoint in bins of it.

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
       belongs to (the tone sampled past the strip, after the floors and before the walls).
     - Not drawn: a jog of an outer wall (the outline has corners of its own, `outer_polygon()`), two jogs in one
       wall.
     Not known: whether the model then takes a short piece across between any two parallel wall ends (a door's jamb
     pieces, R65) as a wall.


## Plan features

Things the recipe draws that are not furniture and have no rule of their own. Each came from a real sheet the net
failed on; the share is in the recipe.

- ~~**Garage gate**~~ (withdrawn 2026-12-19 by the author, again 2026-12-21: no gate is drawn; the text below
  struck in meaning) (2026-12-18, the author: "the fourth fill of a gap -- a gap with one line, unlabelled, for the
  negative learning, like garage gates; out of the old place, in a row with the other instances, falling by the
  coin"). A fill of an outer gap in `fill_gaps()` beside the door, the double door and the sliding door: weight
  `GARAGE_W` 0.15 against their 0.28, 0.15, 0.57, only in a gap of `GARAGE_LEN` 0.08-0.15 of the sheet (the real
  bays 0.09-0.12; never a whole wall) in a wall of `GARAGE_T` (7 px x PX) or more, on a wall with no empty gap yet. One hair line along
  the outer or the inner face from jamb to jamb, in the plan's thin lines' tone (`thin_ink()`); unlabelled (an empty
  cut). What tells it from a window is its single line on a face. ~~The garage front of 1..3 bays through piers in
  0.35 of the plans, `add_garage_front()`, a step of its own~~ (removed 2026-12-18; under `GAP_BARE` it had been one
  bay with nothing drawn since 2026-12-17). The old text:
  ~~- **Garage front** (`add_garage_front()`), unlabelled. 1..3 bays in a straight outer wall, 0.08-0.30 of the image side   wide, piers of 1-2.5 wall thicknesses between them (labelled wall pieces); one look per front: a thin line along the   outer or the inner face of every bay, or (1 in 7) nothing. (2026-12-18, the author: "the fourth fill of a gap -- a gap   with one line, unlabelled, for the negative learning, like garage gates", so that one line in a gap is not taken   for a window; with `GAP_BARE` the front is one bay and always has its line, on the outer or the inner face, one hair   wide, in the plan's thin lines' tone (`thin_ink()`). The other empty gaps stay bare.) Only walls of `GARAGE_T` (7 px x PX) or more get a   front; 3 in 10 of the empty outer gaps on such walls carry the face line too. Why: windows were found on the bays of   real garages. What tells it from a "one line" window ([0001](0001-classes.md)) is the line alone: along a FACE for a   garage door, along the AXIS for a window. Not covered: a real window drawn as one line along a face of a thick wall   is taught as "not a window".~~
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
- ~~**Tiled floors**~~ (withdrawn 2026-12-10, `P_TILES` 0: a floor plan, not a tiling drawing). Was: unlabelled, 30-70% of the rooms (at least one) get a white or light floor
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
  0-2 short walls into 1-3 cells of at least 25 px, each a room; 85% of the cells get a door in the front wall (single
  60%, sliding 25%, double 15%), placed before the other openings. Why: a small room behind a wall of normal thickness
  with its own door, as closets and baths are drawn, existed only on dense plans with thin walls. No measured gain;
  kept for the closets of the viewer pool.

## As drawn by the generator

| rule | how the generator does it | state |
|---|---|---|
| R102 | **struck 2026-12-21: the gap alone, every class (`GAP_GRIP` 0); the swing and folding doors 3 px of the wall at each end again the same day (`DOOR_GRIP`, `door_label()`).** ~~One function for every class in a gap (`gap_run()`): the gap's run [a, b] grown at each end by `GAP_GRIP` px at the network's input (over `_TSCALE` in the drawing), clipped by the wall's ends and the middles of the piers next to it; every label built on the grown run (`window_label()`, `slide_label()`, `opening_label()`, `door_label()`, the bay's windows in `annotate()`); each label also writes its gap with no wall (`gap`), what the audits measure in (`label_gap()`)~~ | done; micro-scene tests `tests/test_r102_gap_labels.py`; no data built by it |
| R70 | `add_jogs()` after `make_plan()`, before the garage front and the openings, in `P_JOG` of the plans (no random number drawn when off): `JOG_N` inner walls tried in a shuffled order; the cut in the last stretch past the last junction (1.5 thicknesses off it and off the end at least), the part moved by `JOG_OFF` thicknesses, its far end checked on the wall it joins (`JOG_END`), `inside()` the outline and not `_glued_pier()`; the piece across with `e0` = `e1` = half a thickness; the strip kept in `wl.jog`, its floor re-filled in `render()` after the floors | done; no data built by it |
| R32 | `junction_piers()`, first in `place_openings()` after `block_junctions()`: junctions where an inner wall ends on an inner wall; 2 to all of their arms (the joining wall, the crossing wall's one or two runs on) get a passage of 0.035-0.13 of the frame, `opening` 0.75 / `empty` 0.25, starting the crossing wall's half thickness + 0.3-1.5 of its own thickness from the junction's axis; a junction where fewer than two fit is left as it was; the other openings go around these. The thick pier: a T with no other wall ending within two thicknesses, `JPIER_THICK` of them, all three arms open (else nothing is cut there), the stubs 0.3-1.5 pier thicknesses; `_thicken_pier()` splits the two walls at their passages (`_split_wall()`) and makes the two pier pieces `pillar` walls of `JPIER_THICK_T` times the thicker wall, the joining one reaching P/2 past the axis; a hollow or hollow-piers pillar is filled. The L: `JPIER_L` of the 3-arm junctions open one run of the crossing wall 1 px past the joining wall's face. The asymmetry: every stub `JPIER_STUB` or, in `JPIER_LONG` of them, `JPIER_LONG_STUB` thicknesses of its own piece past the face it starts from; the joining piece `JPIER_THICK_TJ` in half of the thick piers; each piece moved off its axis in `JPIER_SHIFT` of them (by up to half the difference of the pier's and the thin wall's thickness, half of the moves the whole of it), the joining one then reaching to the far face of the moved crossing piece. A thick pier whose piece would run along a parallel wall closer than R25 allows (`_glued_pier()`) is taken back whole. Measured on 300 plans: R32 passages in 123, 87 thick piers; the audit passed | done |
| R54 | `passage_clearance()`: the clearance of every `door-s`, `opening` and `empty` cut, both faces; added to the zone of `furnish()` and to `_glued_forbid()` (R50, R51, R53); since 2026-12-14 an opening whose clearance meets another wall or a door's swing is taken back (`clear_sweeps()`, `clearance_free()`) | done; no data built by it |

## The recipe

| what | share / value | from |
|---|---|---|
| passages kept clear (R54) | in front of a sliding door, an opening, an empty passage, both faces: 0.6 of the gap deep (at least 1.6 wall thicknesses, at most 0.05 of the sheet) | R54 |
| lone piers at junctions (R32) | 0.8 of the plans, 2-5 junctions each; the stub 0.3-1.5 wall thicknesses; 0.75 of the passages dashed; 0.7 of the T's with three arms a thick pier, 1.6-3.2 wall thicknesses; 0.6 of the T's with three arms an L; 0.25 of the stubs long (1.5-5); the joining piece its own thickness (1-3.2) in 0.5; each piece off its axis in 0.5 | here |
| the gaps of a wall (R101) | five at most, every window of a row one; walls a third of the frame long or longer solid in 0.3 of the cases | R101 |
| the length of a window, a sliding door, an opening, an empty passage (R100) | one of the four laws at random, in 0.25, 0.25, 0.25, 0.25: the windows' deciles (R84), 0.055-0.2, 0.035-0.4, 0.045-0.2 of the sheet | R100 |
| walls with a jog (R70) | 0.4 of the plans; 1-2 inner walls; the part moved 1.0-3.0 thicknesses aside; its far end 2 thicknesses or more from the ends of the wall it joins and from other junctions | here |

## The audit

| check | rule | limit |
|---|---|---|
| a plan with no label | -- | none |
