# Walls and pillars

Part of the [specification of the simulator](spec_simulator_principles.md). Drawn by `tools/synth/walls.py`, checked by `tools/evaluate_walls.py`.
Rule numbers are those of ADR 0006, kept: the code and other ADRs cite them.

## What may cover it

Furniture stands at a wall's face, 0-4 px off it, never over the wall. A plant may stand on a wall, its leaves over
the wall's ink (R73, 0.4 of the plans); pale words may run across walls (R74, 0.3 of the plans), and a black wall may
carry a faint pattern inside (R44); none of it makes the wall anything else. A room name never lies on a wall.

## Rules

R6. What is joined with the walls in the walls' weight is a wall and is labelled; what is not labelled is never
    joined with the walls in their weight. (The closet strips of "Plan features" are T-joined and labelled already.)

![rule 6 crops](images/rule_06.png)

*R6, crops of the generator: closet strips joined with walls, labelled walls. Labels: walls green.*

R7. The walls' look (style, tone, thickness) is chosen before the furniture, so that the rules can refer to it.

![rule 7 crops](images/rule_07.png)

*R7, crops of the generator: whole plans: one look of walls per plan.*

R16. Filled squares standing on one line with nothing drawn between them are pillars, each a wall of its own size;
     they are never the two ends of one wall. A wall between two filled blocks exists only where its faces are
     drawn (the hollow-piers style, "Plan features"). Such rows stand inside a room and outside the outline (a
     porch, a carport).
     From the loop (2026-12-04): `v40d2` put a wall (0.56) into the clean paper between two carport pillars of a
     photographed plan and moved it with the pillar; in data v40 32% of the hollow-piers walls were two filled blocks
     with under 20% of ink between them, and no two free pillars ever stood on one line.

![rule 16 crops](images/rule_16.png)

*R16, crops of the generator: pillars in a line, each a wall. Labels: walls green.*

R17. (Withdrawn 2026-12-06 by R42: no wall is drawn as an empty outline.) ~~A wall drawn as an empty outline
     ("hollow") is thin.~~ The author, 2026-12-04: nobody who has thick long walls
     picks the empty-outline style -- shown to a client, such a drawing is sent back at best. A group of walls
     (the outer ones, the inner ones, or all when they share a style) with a wall over 8 px on the canvas is filled,
     grey, grey-framed or hatched, never hollow. Hollow-piers is limited the same way since R25.
     From the loop: in data v40 hollow walls ran up to 36 px thick (14% of them from 8 px), so two thin lines 36 px
     apart were labelled as one wall, and the net invented thick hollow walls between thin partitions.

*No crops (R17): withdrawn.*

R18. An empty outline glued along the face of a filled wall is never a wall (the author, 2026-12-04: "a hollow wall
     never runs stuck to a filled one"). It is a shelf, a counter, a closet rod. Such a strip may be as narrow as a
     wall -- the one exception to R10.
     From the loop: on example5 (shelves drawn as outlined strips with crosses) `v40d2` found a second, hollow wall
     beside a filled one; by R10 such a strip had never been shown as "not a wall".

![rule 18 crops](images/rule_18.png)

*R18, crops of the generator: outlines along filled walls. Labels: walls green.*

R25. Two walls never run glued to each other, and two lines along a wall's face are no wall (the author, 2026-12-05,
     after `v43` e210 put a wall into the strip between a wall's face and a dimension chain inside the room).
     Measured on data v43: 182 pairs of labelled parallel walls 2-13 px apart face to face in 75 of 2000 plans, all of
     them closet strips (their depth was taken between the wall AXES); 4970 hollow-piers walls thicker than 8 px.
     - A closet strip is at least 2.5 thicknesses of the thicker of its two walls deep, face to face: no two
       labelled parallel walls are closer than that. The walls of the corridor ending in an empty passage keep the
       same distance from every wall outside the corridor.
     - What the drawing still glues is taken apart at the end of the layout (`unglue()`): of two labelled parallel
       walls closer than that face to face along more than two thicknesses -- not on the two sides of a crossing
       wall, not two walls of other thicknesses joined end to end off one axis -- the shorter one that is not an outer
       wall is left out with its openings; two outer walls stay (the audit counts them).
     - No room and no corridor is narrower than a person walks (the author, 2026-12-12, on a strip of 26-44 px between
       two inner walls with gaps facing each other: "a rat's crawl"): two labelled parallel walls face to face are at
       least `CORRIDOR_MIN` (0.07 of the sheet, the longest door's width) apart, but the walls of a closet strip and
       its cells (closets, a small toilet), which keep the 2.5 thicknesses above. `unglue()` leaves the shorter inner
       one out as above.
     - ~~Hollow-piers obeys the limit of R17: an outline with filled piers only where no wall of the group is over
       `HOLLOW_T_MAX`; otherwise one of the filled styles.~~ (Withdrawn 2026-12-06 by R42.)
     - A dimension chain may run inside a room along a wall's face, 0.5-2 thicknesses off it: one thin line with its
       ticks (slashes, dots, bars or arrows) at the inner faces of the walls across, a number by it; unlabelled, never
       over a labelled object. The chains of `dimensions()` stay outside the plan as before.

![rule 25 crops](images/rule_25.png)

*R25, crops of the generator: walls kept apart. Labels: walls green.*

R34. A small mark is no pillar (the author, 2026-12-06, on `v54` e060 over an office plan: a pillar box on each of
     (Not drawn in the chaos mode of ADR 0023: no small marks there; the junk takes their place.)
     the twelve small light-yellow squares of an electrical layout, two rows of six in a meeting room; "it must be
     weaned off pillars that are not squares and not rectangles"). A pillar is drawn in the walls' own fill (R16,
     R32, the free pillars): the ink or a grey wall tone (the hatching of its group too, until R43). Everything else small and
     alone in a room is a mark of something else -- a socket, a lamp, a sprinkler, a seat -- and is not labelled:
     - a round, a triangular or a six-sided mark, filled with the ink or not: a pillar is never anything but a
       square or a rectangle;
     - a square, a rectangle or a diamond with a light fill (170 or lighter, and lighter than every wall tone by 40
       levels, as R14 says of floors) or with none, outlined, sometimes with a cross, a dot or a short line inside.
     The marks stand in a grid (rows and columns at an even pitch), in a single row, or scattered in a room, in the
     sizes of the pillars (so that only the drawing tells them apart), never on a wall, a gap or a door swing.
     Amended (the author, 2026-12-06, on `v55` e030 over the same plan: "the pseudo-pillars survive"): in grey the
     office squares are 11 px, filled 185-210, with an outline of 150-170 -- hardly darker than the fill -- a light
     ring inside and dark ticks on the corners (110-145). R34 drew every outline dark (0-120), so a soft grey
     square with a light edge still existed in the data only as a pillar of a grey wall style. Now half the groups
     have a soft outline, 10-60 levels darker than their fill, and the inner details include a ring and ticks on
     the corners; marks in a larger share of the plans.
     Amended again (the author, 2026-12-06, on `v56` e040, the boxes still there: "no tendency of the round pillars
     to vanish; it hints at the lack of unlabelled synthetic data of what we are trying to get rid of for the third
     time. Shouldn't we add these negative examples to every drawing indiscriminately?"): the light squares came in
     about one plan of five (marks in 0.6, a square shape in half of the groups, a light fill in 0.6 of those, a
     soft edge in half again), while the labelled rows of pillars (R16) stand in 0.35 of the plans. Now every plan
     has marks, and its first group is always of light-filled squares, rectangles or diamonds.
     Amended a third time (the author, 2026-12-06, on `v59` e020: "do we have grey circles of different tones?" --
     none: a circle was filled with the walls' ink or left empty; "and of different sizes too? and maybe ovals?"):
     ovals join the shapes (an ellipse of 1:1.2-2, either way, in the sizes of the other marks), and
     `MARK_GREY_CIRCLE` of the circle and oval groups not filled with the ink get a grey fill of any tone, 60-245;
     the soft outline of the filled marks applies to them. The sizes vary already: 0.6-2.2 of the thickest wall a
     group, of the median wall a single mark.

![rule 34 crops](images/rule_34.png)

*R34, crops of the generator: small marks, unlabelled. Labels: walls green.*

R37. As many irregular pillars as regular ones (the author, 2026-12-06, on `v58` e030-e070, the boxes on the office
     (Not read in a set of the chaos mode, ADR 0023.)
     marks still there: "why do the ficuses vanish perfectly and the pillars do not? ... We are not getting rid of
     the square and the rectangular ones -- those, on the contrary, matter. Any irregularity of a pillar is the
     signal not to label it. And the regular and the irregular must be equal on the drawings, and the evaluator
     must check that too." And: "pillars are walls, every rule of the walls holds for them as before").
     The ficus has no twin among the labelled objects; the office mark has one. In grey it is an 11 px square,
     filled 185-210, outlined 140-170, with dark ticks on its corners; the labelled pillars of data v58 were lighter
     than 170 inside in a third of the cases -- the pillars of a hatched group (an outline with one to three hatch
     strokes, the pitch being 4-7 px) and of a grey group (110-190, framed or not). A box head sees the patch, not
     the plan; what tells the two apart is the plan: a pillar has the fill of its plan's walls (R7), a mark is
     lighter than every wall of its plan by 40 levels (R34). So:
     - a pillar stays a wall in every rule (its group's style, R16, R25, R32); the square and rectangular ones in
       the walls' fill are labelled;
     - every irregular one (round, triangular, six-sided, a diamond, light-filled, a soft outline) is a mark, not
       labelled;
     - every plan has as many marks as labelled pillars (none when it has none): up to three groups, then single
       marks at the size of a pillar of the median wall, until all are placed; they keep off what stands on the
       floor, not off a tiled or parquet floor's own pattern.
     Withdrawn the same day, on the author's word ("No, same as walls"): the darker pillars of a first version of
     R37 (a hatched group's pillar filled with the ink, a grey one at most 150) and the audit's `light_pillar`.
     The generator flags every pillar label (`"pillar": true`) and writes the marks drawn (`"marks"` of the image);
     the audit checks that every plan has as many marks as pillars, and the training refuses a set whose audit has
     not passed.

![rule 37 crops](images/rule_37.png)

*R37, crops of the generator: labelled pillars, then marks. Labels: walls green.*

R38. One look for every piece of wall of a drawing (the author, 2026-12-06: "on one drawing the style of the walls
     and of the pillars must be identical, just as of the short stubs of the L. We do not generate the 'special'
     cases of walls by an independent generator within one scene, we only take into account the possible shapes,
     sizes and neighbours"). A pillar, a pier, a stub of an L, a free pillar of R16 are pieces of the plan's walls:
     they are drawn in the style, the tone and the ink of their group (the outer or the inner walls, R7), nothing of
     their own; they differ from the long walls only in shape, size and neighbours. Two consequences:
     - the hollow pillars filled with the ink (v30, [0007](0007-synthetic-debug-loop.md); the thick piers of R32)
       are gone: a pillar in a hollow group would have to be an empty outline, the twin of a furniture box and of
       the marks of R34, so (the author: "we do not put hollow pillars") a group with a pillar is never drawn
       hollow or hollow-piers -- the choice of the style skips them, as R17 skips them for thick walls (since
       R42 no group is hollow at all, and since R43 none is hatched);
     - the outer and the inner walls keep their own styles in `MIX_STYLES` of the plans: two groups, each one look.

![rule 38 crops](images/rule_38.png)

*R38, crops of the generator: whole plans: one look of walls each.*

R40. (Withdrawn 2026-12-06 by R43: no wall is hatched.) ~~The hatching of a wall stays hatching on the
     sheet~~ (the author, 2026-12-06, on the pillars of data v60: yes to a
     rule for a hatching too fine to survive). A hatched pillar of data v60 (plan 8, 928 x 1504) came out a
     checkerboard: the hatch pitch was `max(2, 4..7 x PX)`, and PX of a dense plan is 0.45-0.7, so the pitch fell
     to 2 px -- a diagonal hatch at 2 px is a checkerboard, a mesh, which R39 calls background; a sheet shrunk by
     R28 brings a pitch of 3-4 px down to the same. So the pitch of a hatched wall is never under `HATCH_MIN_PX`
     (3 px) when drawn, and the resample of R28 keeps it at 3 px at least: the scale factor is cut from below at
     `HATCH_MIN_PX` / the plan's finest wall hatch pitch, as by `OBJ_PX` (where the limits leave nothing, the
     detail wins, as there). The parquet already keeps 3 px when drawn (R33); it is unlabelled and not under R40.

*No crops (R40): withdrawn.*

R41. A pillar and a mark differ inside their own outline (the author, 2026-12-06, "Yes, apply R41", on the outside
     look of [0017](0017-office-pseudo-pillars.md)). Measured there on `v60`: the model decides by the patch alone --
     the twelve office marks are pillars to it on an empty white sheet too, and a light square with nothing inside
     is called a wall as often in a plan with dark walls as in one with grey walls. So a difference that lives in
     the plan ("lighter than every wall of its plan by 40 levels", R34; "a pillar has its walls' look", R38) teaches
     it nothing; and inside the patch the two overlapped: grey pillars went up to 190, marks start at 170, a flat
     square with no outline existed only as a pillar of a grey group, and the plain light square was 7% of the
     marks against four times as many free grey pillars. Three things, each seen in an 11 px patch:
     - a wall group that holds a free-standing pillar (the single pillars and the rows of R16), when drawn grey or
       grey-framed, takes its tone from 110-150 (`GREY_FREE_PILLAR_MAX`). The pillar keeps its walls' look (R38): it
       is the group that is not drawn lighter, as it is not drawn hollow. The other grey groups keep 110-190 (a
       pillar attached to its wall, a pier piece, touches a wall of its own tone and does not count). A light fill
       (170 and lighter, R34) is then never a free pillar's;
     - `MARK_NO_OUTLINE` of the light-filled square groups are drawn with no outline at all: a flat light square;
     - in `MARK_PLAIN_FIRST` of the plans the first group of marks (the light squares of R34) has nothing inside.
       R39's textures stay in the other groups; the plain light square is what the office plan has.
     The cost, taken knowingly: a real free-standing pillar in a flat grey lighter than about 160 will not be found.
     The balance of R37 is unchanged.

![rule 41 crops](images/rule_41.png)

*R41, crops of the generator: marks against pillars. Labels: walls green.*

R42. No hollow walls, no hatched pillars, no tilted hatched walls (the author, 2026-12-06, after `v61` failed the
     office test of [0017](0017-office-pseudo-pillars.md) and the pale pieces were counted in
     [0018](0018-fragile-pillars-not-augmented.md): "We do not even take them out of the augmentation: we stop
     putting hatched pillars into the synthetic set. If a drawing turns up with skewed hatched pillars, or even just
     walls, an idiot drew it. And the drawings with hollow walls I propose to give up altogether. We synthesize no
     empty walls any more, and that is all". And, shown a prediction drawn hatched along a tilted wall: "And we
     have no skewed hatched walls in the synthetic set any more. For the named reasons about the idiot. Look how it
     would look, and where the client would send him").
     - No wall is drawn as an empty outline: the styles hollow and hollow-piers leave the generator (R17, the
       hollow-piers of R25 and of "Plan features" are withdrawn with them). The styles are solid, grey, grey-framed
       and hatched; the inner walls of a `MIX_STYLES` plan take another of the four.
     - A group of walls that holds a pillar (free-standing or at a wall, R16, R32) is never hatched: solid, grey or
       grey-framed. The pillar keeps its walls' look (R38); it is the group that is not drawn hatched, as R38 did
       not draw it hollow.
     - A group that holds a tilted wall (a chamfer of the outline, a 45-degree inner wall) is never hatched either:
       nobody hatches a skewed wall. Hatched walls stay where every wall of the group is upright and none is a
       pillar. (A sheet turned as a whole -- R19, the augmentation -- is another matter: the drawing is upright
       on its sheet.)
     The author on the hollow walls, the same day, with a real hollow-wall plan whose prediction is scraps of
     walls and no doors: "Hollow walls are an error of nature. They cannot be made a class of their own; even the
     eye does not take them in, let alone a network. We simply give them up" (a project of their own some day,
     not this one).
     The reason for the pillars, as 0017 and 0018 measured it (not the author's words): the model decides by the
     patch alone, and these were the two pieces where a light inside carried a wall label -- paper between two thin
     lines, and a
     small square with a few strokes on paper (a mean tone of 170 and more in four of five at the model's size).
     Without them a pillar is always ink or a grey of at most 190 (150 when free-standing, R41), and a light small
     square is always background. What is left of the kind: the short pieces of a hatched wall between two openings.
     The cost, taken knowingly: a real drawing with walls as two thin lines is not learnt at all, and a real hatched
     pillar will not be found. A cost that follows and was not asked for: hatched walls become rare. In 300 plans
     215 hold a pillar and most of the rest a tilted wall, so the hatched style is left in 25 plans (8%) and on 462
     of 16549 wall labels (2.8%; a quarter of the groups before). Whether that is enough to keep hatched walls
     found is not measured. (Closed the same day by R43: no wall is hatched; the second and the third point above
     have nothing left to forbid.)
     From the loop (the author, 2026-12-06, `v62` e080 on the CPU, the pool plan
     `2-Bed-1-Bath-Apartment-Lower-796-sq-ft-small_2024-10-23_16_10_47.jpg`, 800 x 774): "The first results of
     removing the hollow walls. It recognised very faint sliding doors." Two `door-s` among the 53 objects, both
     closet doors drawn in thin pale lines: the upright one of the closet between the bedrooms and the level one of
     the closet by the hall. The same at e090 on the pool plan `example5_2024-12-04_14_50_30.png` (909 x 790, 66
     objects): two `door-s` again -- the wide door between the living room and the patio, and the door of the
     closet of the upper right bedroom, both thin lines in a gap of a grey wall. A likely reason (not the author's words, not measured): a sliding door is a few thin
     lines in a gap, a hollow wall was two thin lines, and the wall label no longer competes for that picture.
     Not separated: which of the three points of R42 did it; no earlier version was run on these plans (the
     checkpoints of `v61` are gone).

![rule 42 crops](images/rule_42.png)

*R42, crops of the generator: whole plans: no hollow walls, no hatched pillars.*

R43. No hatched walls (the author, 2026-12-06, after `v62` to e050: "And what if we take the hollow walls' road
     for the hatching? Put it off till retirement? It is already what we have to prop up with crutches"; and, the
     cost named: "Yes, we remove it").
     - No wall is drawn hatched: the style hatched leaves the generator. The styles are solid, grey and
       grey-framed; the inner walls of a `MIX_STYLES` plan take another of the three. A wall, a pillar included,
       has inside only the ink or one grey tone.
     - R40 (the pitch of a wall's hatching) is withdrawn with it: there is no wall hatching to keep. The two
       conditions of R42 on a hatched group (no pillar, no tilted wall) have nothing left to forbid.
     - Nothing new is drawn hatched as background by this rule. What the generator already draws in hatch lines
       and does not label stays as it is: the parquet (R33), the marks hatched both ways (R39).
     The reasons, as measured (not the author's words): after R42 the hatched style was left in 8% of the plans and
     on 2.8% of the wall labels -- too little to be learnt for certain, and still asking for rules of its own (R40,
     the two conditions of R42, the pass rule of [0018](0018-fragile-pillars-not-augmented.md) that was written and
     removed); and a hatched piece is the lightest wall there was: at the model's size 79% of the pillar-sized ones
     have a mean tone of 170 and more (0018).
     The cost, taken knowingly: a real drawing with hatched walls is not learnt at all, and hatched walls are
     common on real drawings; since hatch lines are still drawn in things that are not walls, a real hatched wall
     is background to the model rather than a wall half found. A project of its own some day, as the hollow walls.
     Not expected from it alone: the office plan of [0017](0017-office-pseudo-pillars.md) -- `v62` had the hatching
     on 2.8% of the labels already and its boxes came back.

![rule 43 crops](images/rule_43.png)

*R43, crops of the generator: whole plans: no hatched walls.*

R44. A black wall with a faint pattern inside is a black wall (the author, 2026-12-06, on `v64` e090 over a pool plan
     whose dark wall is lost where the letters of a pale watermark cross it: "It is not taught that light rubbish is
     allowed inside a wall"; and, with two more plans: "It may be not only a watermark there, but such faint hints
     of hatching, or a light natural pattern altogether. Yet looking at the drawings anybody will say with
     confidence that the walls are black. The network will not, for it is tuned to the ideal").
     Measured on that screenshot: the wall is 43, under the letters 50-78 -- lighter by 10-35 levels -- and its piece
     from the door to the end of the letters is not found. In the set every solid wall is one flat tone; the only
     thing that lightens a wall is the watermark of the augmentation, over the walls in about 3% of the scenes of
     the run's recipe ([0008](0008-augmentation-recipe.md)).
     - In `P_FAINT_FILL` of the wall groups drawn solid the ink fill carries a faint pattern, one per group -- its
       pillars, piers and stubs too (R38): ~~a hint of hatching (lines one way at 45 degrees, 1 px, 3-6 px apart, the
       outline left in the ink),~~ a grain (every pixel its own) or a mottle (soft blotches of 4-24 px), the two
       equally. (2026-12-10: no hatching is drawn anywhere, the principles; the hint of hatching withdrawn.)
     - Faint: the pattern only lightens the ink, by at most `FAINT_DEPTH` 10-40 levels (one depth per group). The ink
       is 0-60, so the wall stays darker than 100: under every grey wall (110 and more) and far under the fill of a
       mark (170 and more, R34). (Since R97, 2026-12-14, the ink of a difficult plan goes up to 120, so a faint wall
       up to 160: still under the fill of a mark; it may then match a grey wall of the plan.)
     - The label does not change: the style is solid; the label says the kind (`"faint"`).
     - It is not the hatched style withdrawn by R43 (paper between thin strokes, a mean tone of 170 and more) and
       not the white cross on an ink square of R39 (the paper's tone inside: a mark). Those are light inside; this
       is a dark wall.
     - The margins against the walls (R14: a furniture fill and a mark lighter than every wall of the plan by 40
       levels) are counted from the lightest tone of the fill, the ink plus the depth.
     Grey walls are left flat: a grey lightened further comes to the tones of the marks (R41). The watermark stays
     the augmentation's, and its share in the run's recipe is not changed by this rule. Not known: whether a pattern
     of 1 px comes through the resample of R28 as a pattern or as a wall a little lighter and uneven -- real
     drawings have both.

![rule 44 crops](images/rule_44.png)

*R44, crops of the generator: black walls with a faint pattern. Labels: walls green.*

![R44, the finding: the wall between the bedroom and the living room ends where the watermark crosses it (v64 e090).](img/0006-r44-wall-under-watermark.png)

![R44, as drawn (x3): a hint of hatching, a grain, a mottle in the ink of a solid wall.](img/0006-r44-faint-fills.png)

R49 (switched off 2026-12-11: a paper strip along a wall is the picture of a window). A framed outer wall is a wall to its whole thickness (the author, 2026-12-07, on the 1951 plan of the viewer's
     gallery with `v67` e200, where the lower wall of a room is not found: "it also seems not taken into account that
     walls may not always be straight lines").
     Looked at (not the author's words): that wall is as thick as the solid walls next to it, about 30 px, but only a
     third of it, on the room side, is ink; the rest up to the outer line is paper, crossed every metre or so by a
     pair of thin ribs (the posts of a frame). The model labelled nothing of it but a stub at its end. The generator
     drew every wall as a bar of one look (R38), and an empty outline is no wall since R42: nothing it drew looked
     like this, and a paper strip with pairs of lines across it along a face is what a window with mullions pressed
     to a face looks like (R45, R48).
     - In `P_FRAMED_WALL` of the plans, `FRAMED_WALLS` of the outer walls `FRAMED_T_MIN` px thick or more, drawn solid
       (one tone over the whole thickness, whatever the tone; never a grey wall, with its outline or without), are drawn
       framed (2026-12-09: on a grey wall with its outline the strip made outline, paper, outline -- the look of the
       windows of that wall, and `v94` drew walls through the windows of such a plan): along the outer face a paper strip `FRAMED_STRIP_W` of the thickness, the face line kept (1 px of the
       wall's ink), crossed by pairs of ribs (two lines 1.5-3 px apart) every `FRAMED_RIB_STEP` thicknesses; the rest
       of the thickness, on the room side, keeps the wall's look.
     - Only on the runs of solid wall `FRAMED_RUN_MIN` thicknesses long or more, and 2 thicknesses off every gap, every
       junction and the wall's ends: the corners, the jambs of the windows and doors and the joints stay solid. A
       window is a band between two jambs; a framed run is longer than any window and runs into solid wall at both
       ends, never into a jamb of its own.
     - The label does not change: the wall to its whole thickness, the strip and the ribs in it.
     - What stands off the outer face is background (the author, the same day: "the clutter on the outer side must
       not get in our way, for it may well be parts of the landscape or of the structure, on old houses especially,
       of 1951 and 52, which is very important"): the eaves, the posts and the dashed outlines under that wall are
       not the wall; the wall ends at its outer face line, as the balconies of R47 and the outlines of the patio and
       the garage front stay unlabelled.
     Not known: whether a short framed run (4 thicknesses) is still told from a window pressed to a face with
     mullions; the conflict R42 removed (the same picture under two answers) is what this rule risks, held off by the
     length and the solid ends.

![rule 49 crops](images/rule_49.png)

*R49, crops of the generator: framed outer walls, labelled to the whole thickness. Labels: walls green.*

R55. A gap may be figured: narrower where the window or the door stands, wider on one side (the author, 2026-12-07,
     on a page of Moderne Bauformen (1906) of the commons pool: "an interesting example from the old days: a figured
     opening, where the sill is wider than the window. Shall we add it?"; the same minute: "and it applies to the
     doors too, and this is not from the old days but at my home", with a Portuguese plan of today where the window
     reveals of the thick outer walls are splayed, and `v70` e010 finds the windows but breaks the wall at every one of
     them). Every gap was cut straight through the wall, as wide at one face as at the other, and every wall piece was
     a rectangle.
     - In `P_FIG` of the plans, `FIG_GAPS` of the gaps of the walls `FIG_T_MIN` px thick or more (x PX; no pillar, no
       garage bay) are figured: across `FIG_NARROW` of the thickness from one face the gap is as long as its cut (the
       narrow part, where the frame stands); the rest of the thickness, up to the other face, is a niche wider by
       `FIG_WIDEN` thicknesses on each side. One look a plan: stepped (the niche a rectangle, the step a right angle)
       or, in `FIG_SPLAY` of the plans, splayed (the reveal one straight line from the narrow part to the face).
     - The niche is on the inside of a window (the side of the plan's outline), on the side away from the swing of a
       door (a swing door and a folding door keep their geometry and their label), on either side of a sliding
       door, an opening and an empty passage.
     - The niche keeps `FIG_KEEP` of the thickness (2 px at least) of solid wall from the next gap, a joint of
       `wl.blocked` and the wall's end; a side that has less room is widened less, one with under 1.5 px not at all;
       a niche that would run into another wall is not drawn on that side.
     - The window's band (R45) stands in the narrow part, its label too; where the plan's windows have the faces
       drawn across the gap (R45 rims), the line of the niche's face runs the niche's whole width (the wide sill).
       A figured door has no sill of R46 and no frame of the door frames (v38).
     - The labels: the window, the door, the gap as before (the narrow part's length); the wall pieces at the gap
       lose the niche -- a wall piece is then a polygon of 5 to 8 corners (the step, the splay), not a rectangle.
       The niche is paper: nothing is put in it (it is part of the gap's mask).

![rule 55 crops](images/rule_55.png)

*R55, crops of the generator: figured gaps. Labels: windows red, doors orange, sliding doors blue, openings purple.*

![R55, as drawn (every gap of the walls 8 px thick or more figured, for the picture; seed 55): pairs of the drawing and its labels -- stepped and splayed niches at doors, openings and windows, the wall pieces less the niche](img/0006-r55-figured-gaps.png)

![R49, as drawn (every outer wall of 8 px or more framed, for the picture; right after the walls, before the windows): the paper strip along the outer face, the ribs, the corners and joints solid.](img/0006-r49-framed-walls.png)


![The generator of v87 (300 plans, seed 2): figured gaps (rows 1-2), windows inset in the gap, labelled without the sill and the outer face (rows 3-4), sunk into the wall ends with their boxes (row 3, crops 1, 2, 8)](images/windows_v87s_fig_inset.png)

*The generator of v87 (300 plans, seed 2): figured gaps (rows 1-2), windows inset in the gap, labelled without the sill and the outer face (rows 3-4), sunk into the wall ends with their boxes (row 3, crops 1, 2, 8).*
R95. Stripes in the grey walls, a subtype of the wall, not a class (the author, 2026-12-13, on a real plan whose
     grey-framed walls carry lengthwise stripes, seen when it is enlarged, and were taken for windows: "the network
     now sees striping as a property of windows" since R43 took the hatched walls away; 2026-12-14, on `v122` e100:
     "striping has to come back, not as a class but as a subtype: we must simply tell the network that a wall is not
     always solid"). Of the plans, a third keep their grey walls smooth, a third get stripes strictly along the wall,
     a third stripes at 45 degrees to it, "as it was" with the hatched walls. The two kinds are drawn the same way,
     only the stripes' way differs (the author: "the contrast and the intensity of the hatching simulated the same in
     the lengthwise one and the 45 one"): the pitch of the old hatching, 3-7 px on the sheet; dark and light stripes of
     equal width; the dark ones 6-40 levels under the fill, one depth a plan, so that one plan has them barely seen and
     another as dark as a window's lines. On the fill only, never on the frame of a grey-framed wall, never on a solid
     wall. The 45-degree stripes keep the old limits of the hatched walls (R42): never on a pillar, never on a tilted
     wall (one off the plan's own axes); the lengthwise ones go on both. The labels do not change: a striped wall is a
     wall. Drawn by the generator, right after the walls are filled, so the windows' measure of the light part
     (spec_simulator_windows) sees the stripes; the kind, the pitch and the depth by dice of their own, the plan's
     stream untouched (2026-12-14, the author: "move it into the generator"; until then laid by the pass of the
     scenes over the drawn sheets).

R97. Madness is the norm: the difficulty of a plan (the author, 2026-12-14, on `2_png_jpg.rf...` of the pool with
     `v124` e120, a plan of thin double-lined walls with a light grey middle whose windows and walls are the same
     from two metres away: "ideality must be a share, as the mad paleness is, something like a normal
     distribution"; then: "we take madness as the norm, the extreme cases, giving what is closer to the ideal the
     more rarely the closer it is to it; as we block walls and windows with junk, telling the network there will be
     no ideal, so we make it learn on the extreme cases, so that its feature is what the difference between a window
     and a wall is, not a wall is something dark and solid and a window something dark and striped"). Every plan
     has one difficulty d from 0 (the ideal) to 1 (the mad), the nearer the ideal the rarer: three plans in four
     above the middle, one in sixteen in the easiest quarter (d the square root of an even draw, by dice of its own,
     the plan's stream untouched). It moves the plan's tones together, from where they are drawn now (at d = 0) to
     the pale and the dark: the walls' ink (solid walls, frames, pillars) from its 0-60 towards 120; the fill of a
     grey group from its 110-190 towards 175 (a group with a free pillar keeps its 150, R41; 195 until 2026-12-14, when a
     window of a thin wall at 195 could not be 40 levels lighter than its wall, its lines never paler than 135, R83); the windows' lines from
     their ink towards black (the windows' spec); the furniture lighter than the walls the less often (furniture, R11).
     The limits keep the margins of the other rules: a mark and a furniture fill 40 levels over every wall tone
     (R14, R34), the lighter furniture 40 over the ink. What tells a window from a wall stays in the pixels whatever
     d is: the light part of an opening, the paper between its lines and the whole opening lighter than the wall
     (the windows' spec) pale the windows of a pale wall as of any other.

## As drawn by the generator

| rule | how the generator does it | state |
|---|---|---|
| R6 | nothing unlabelled is drawn in the walls' weight by `furnish()`; the closet strips are labelled walls | done for furniture |
| R7 | the walls' style, ink, grey tones and thicknesses are chosen before the floors and the furniture | done |
| R16 | `add_small_walls()`: a row of 2-5 equal filled squares on a horizontal or a vertical line, 5 to 20 of their sizes apart, the strip between them free of walls and openings, all of them inside the outline or all outside; each is labelled as a wall | done; furniture and text may still cross the row |
| R17 | withdrawn (R42); was: `_pick_wall_look()`: "hollow" or "hollow-piers" drawn for a group with a wall over `HOLLOW_T_MAX` = 8 px is replaced by one of the filled styles | done |
| R18 | `wall_strips()`: 1-4 unlabelled outlined strips a plan, each on one face of a filled (not hollow, not hollow-piers) wall, 0.8-2 wall thicknesses deep and 3-12 depths long; empty, a cross in every cell, or a line along the middle; never over a gap, a door swing, another wall or a drawn thing | done; not drawn on tiled floors |
| R34 | `small_marks()`, in `render()` after the furniture, before the walls: `P_MARKS` of the plans, 1-3 groups, the first always a square, rectangle or diamond group with a light fill; a group is a grid of 1-3 rows and 2-8 columns at a pitch of 3-8 sizes, a row of 2-8, or 3-12 scattered in a room; the size that of a free pillar (max(5 px x PX, 0.6 of the thickest wall) .. max(8 px x PX, 2.2 of it)); one shape a group: circle, oval (1:1.2-2), triangle or hexagon (filled with the ink in half of them, else outlined; a circle or oval then with a grey fill of 60-245 in `MARK_GREY_CIRCLE` of them), or square, rectangle (sides 1:1.2-2) or diamond, outlined, with a light fill (from the larger of 170 and every wall tone + 40, up to 245) in `MARK_LIGHT` of them, with a cross, a dot, a line, a ring or ticks on the corners inside in 0.4; one-pixel outline in the walls' ink or up to 120 lighter; a texture inside (R39) in `MARK_TEXTURE` of the groups of every shape: a thin x (`cross`, `diag` corner to corner, weighted 3), a plus (2), a dot, three dots, a line, a ring, a circle, corner ticks, a mesh, hatching both ways, a zigzag, random strokes, one half filled (1 each); a square group after the first filled with the ink in `MARK_INK_SQUARE` of them, always textured, the texture in white; or (`MARK_SOFT` of the filled groups) 10-60 levels darker than the fill, the details then as dark as the walls' ink up to 150; a mark closer to a wall than half the median wall thickness (3 px at least), on a gap, a door swing, another mark or a floor that is not flat (25 levels) is not drawn; unlabelled; 1000 plans: the audit passed | done |
| R37 | `small_marks(..., n)` with n the plan's pillars, three groups, then single marks (by the median wall) until n are drawn, the last group cut to fit, the busy mask everything drawn after the floors, its count in `_LOOK["pillar"]` and the image's `"marks"`; `annotate()` flags the pillar labels; the audit's `pillar_balance`; `tools/train.py` audits every synthetic set behind its training and validation data before it starts | done |
| R55 | `figure_gaps()` in `render()` after the windows' bands, before the masks: `wl.fig[(a, b)]` = (side, the narrow part's inner edge, widening before, widening after, splayed); the niche into the gap mask (`fig_poly()`); the window band moved into the narrow part, its label clamped to it; `annotate()` cuts the niches out of the wall pieces (`wall_piece()`); `hollow_jambs()`, R46 sills and `framed_runs()` keep off a figured gap | done; no data built by it |
| R49 | `render()`, after the walls' look is drawn and before the windows: `framed_walls()` in `P_FRAMED_WALL` of the plans (no random number drawn when off) -- every outer wall of `FRAMED_T_MIN` px or more in `FRAMED_WALLS`, its outer face the one whose point 3 px off it is outside the outline; `framed_runs()` the runs between the gaps, the junctions and the ends, 2 thicknesses off them, `FRAMED_RUN_MIN` thicknesses long or more; the paper strip and the ribs drawn in the wall's ink; the labels unchanged | done; no data built by it |
| R44 | `render()`: `faint` -- for a solid group, in `P_FAINT_FILL` of them, a kind of `FAINT_KINDS` and a depth from `FAINT_DEPTH`, chosen with the walls' look (the tones of `_WLOOK` hold the ink plus the depth); `faint_fill()` after `draw_wall_style()`; the wall labels carry `"faint"`; 300 plans: the audit passed | done |
| R95 | `stripe_walls()` in `render()` right after `draw_wall_style()`, by its own dice (`random.Random` of the plan's seed and number, `_STRIPES`): the kind one a plan (`STRIPE_KINDS`, `STRIPE_KIND_W`), the pitch (`STRIPE_PITCH` at the network's input, over `_TSCALE` in the drawing) and the depth (`STRIPE_DARK`) one a plan; every wall of a grey or grey-framed group on its own rectangle, the stripes along its axis or at 45 degrees to it, only on the pixels of the group's tone (the frame left alone), a pixel of two walls striped once; the 45-degree kind skips pillars and walls more than `STRIPE_TILT` degrees off the drawing's axes | done; golden cases `walls/stripes_along`, `walls/stripes_diagonal` |
| R97 | `_DIFF`, the plan's difficulty, set by `_one_plan()` from `DIFF_RANGE` and dice of its own (`random.Random` of the plan's seed and number): the low end plus the span x the square root of an even draw; `_pick_wall_look()` moves the ink r (0-60, as before) to r + (`DIFF_INK` - r) x d; `render()` moves a grey group's tone t to t + (`DIFF_GREY` - t) x d (a group with a free pillar to its `GREY_FREE_PILLAR_MAX`), the windows' ink w to w x (1 - d); the furniture is lighter in `FURN_LIGHT` x (1 - d) of the plans (R11); every formula the old draw at d = 0, the random stream of the plan the same | done 2026-12-14; golden cases `walls/mad_solid`, `walls/mad_grey`, `walls/mad_framed` |
| R43 | `WALL_STYLES` solid, grey, grey-framed; `_pick_wall_look()`: one of the three, the inner walls of a mixed plan another one (`styles()` of R42 removed); the hatched branch of `draw_wall_style()`, `HATCH_MIN_PX`, `_HATCH_STEP` and the hatch floor of `sheet_scale()` removed; 300 plans: the audit passed, no hatched wall | done |
| R42 | (the hatched part replaced by R43) `WALL_STYLES` without hollow; `_pick_wall_look()`: `styles()` leaves hatched out for a group that holds a pillar or a tilted wall (`is_tilted()`), the inner walls of a mixed plan take another of the group's styles; `pier_mask()`, `HOLLOW_T_MAX`, `P_PIERS` and the hollow branches of `draw_wall_style()` removed; 300 plans: the audit passed, no hollow wall, no hatched pillar, no tilted hatched wall | done |
| R41 | `render()`: `grey_max()` -- the tone of a grey / grey-framed group from 110 to `GREY_FREE_PILLAR_MAX` when the group holds a pillar that is no pier piece, else to 190; `small_marks()`: `plain_first` (the first group without a texture), `no_outline` (a light-filled square group without its outline); 300 plans: the audit passed, the grey groups with a free pillar at most 150 | done |
| R40 | withdrawn by R43, its code removed; was: `draw_wall_style()`: hatch pitch max(`HATCH_MIN_PX`, 4..7 x PX), the finest of a plan kept in `_HATCH_STEP`; `sheet_scale()`: the factor at least `HATCH_MIN_PX` / `_HATCH_STEP` | withdrawn |
| R38 | since R43 nothing to refuse (no hollow and no hatched style left); R42: `styles()` (no hatched group with a pillar); was: `_pick_wall_look()`: `hollow_ok()` refuses hollow and hollow-piers for a group that holds a pillar (as for a wall over `HOLLOW_T_MAX`); the filling of hollow pillars after the wall styles (`PILLARS_FILLED`) removed | done |

## The recipe

| what | share / value | from |
|---|---|---|
| plans over the whole frame; thick outer walls | 0.6; 0.2, and every plan of window type 4 (spec_simulator_windows, 2026-12-10) | v19 / v26; v24 |
| inner walls in their own style | 0.4 | |
| wall styles | solid, grey, grey-framed in 0.68, 0.16, 0.16 of the plans (equally until 2026-12-10); no hatched wall (R43), no hollow and no hollow-piers wall (R42) | 0001, R42, R43; the 372 real plans of the labelled set: 68% solid walls, 32% grey |
| figured gaps (R55) | 0.3 of the plans: 0.6 of the gaps of the walls 8 px thick or more (x PX); the narrow part 0.25-0.6 of the thickness, the niche 0.3-1.2 thicknesses wider a side, 0.5 of the thickness of solid wall kept around it; splayed in 0.5 of those plans, else stepped; a window's gap only in the plans whose windows are of type 4 (windows spec, 2026-12-10) | R55 |
| framed outer walls (R49) | none: switched off 2026-12-11 (the author: a paper strip along a wall, labelled wall, is the picture of a window, and real pale windows were called wall), its code removed the same day (no drawing outside the specs) | here |
| a faint pattern in solid walls | 0.4 of the wall groups drawn solid: a grain or a mottle equally (the hint of hatching withdrawn 2026-12-10), lighter than the ink by 10-40 levels at most | R44 |
| the difficulty of a plan (R97) | every plan; d from 0.0 to 1.0, the square root of an even draw (the nearer the ideal the rarer); at d = 1 the walls' ink 120, a grey fill 175 (195 until 2026-12-14), the windows' lines black, no furniture lighter than the walls | R97 |
| stripes in the grey walls (R95) | a third of the plans none, a third along the wall, a third at 45 degrees (not on pillars and tilted walls); the pitch 3-7 px, the dark stripes 6-40 levels under the fill, one depth a plan | R95 |
| pillars | drawn in their group's style (R38): solid, grey or grey-framed (no group is hatched, R43, or hollow, R42); a grey or grey-framed group with a free-standing pillar at most 150, the other grey groups up to 190 (R41) | 0007, R38, R41, R42, R43 |
| pillar rows (R16) | 0.35 of the plans | here |
| small marks (R34) | 1.0 of the plans with pillars, as many marks as labelled pillars (R37), the first group light-filled squares; light fill in 0.6 of the other square groups; a soft outline in 0.5 of the filled ones; a grey fill (60-245) in 0.6 of the circle and oval groups not filled with the ink; a texture inside (never a crosshatch since 2026-12-10) in 0.8 of the groups of every shape (R39); a square group after the first filled with the ink and textured in white in 0.25; no outline in 0.3 of the light-filled square groups; nothing inside the first group in 0.5 of the plans (R41); none in the chaos mode (ADR 0023) | here |
| strips glued to filled walls (R18) | tried in 1.0 of the plans (R35); drawn where a filled wall has free room for one (26 of 120 plans measured) | here |
| dense plans (8-30 small rooms, thin walls) | 0.4 of all the plans, all among those not of window type 4 (2026-12-10) | Plan features |
| closet strips in the normal plans | 0.5; at least 2.5 wall thicknesses deep, face to face (R25); a cell 0.25 of the sheet long at most | Plan features, R25 |
| rooms and corridors at least this wide face to face (R25) | 0.07 of the sheet (x the dense plan's factor); closet strips and their cells aside | the author, 2026-12-12 |
| dimension chains inside rooms along a wall (R25) | 1.0 of the plans (R35); 1-4 rooms each | here |

## The audit

| check | rule | limit |
|---|---|---|
| two labelled parallel walls closer than `CLOSET_CLEAR` thicknesses of the thicker, face to face (touching or overlapping too), along more than two thicknesses | R25 | 0.5% of the plans |
| a wall whose style is not solid, grey or grey-framed (hollow, hollow-piers, hatched), or a faint pattern on a wall that is not solid | R42, R43, R44 | none |
| a plan whose marks differ from its pillar labels by more than max(1, a tenth) | R37 | 0.5% of the plans (not read in a set of the chaos mode, ADR 0023) |
