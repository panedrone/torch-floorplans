# Principles: how the simulator is specified, labelled and checked

Part of the specification of the simulator, the generator of the synthetic set (`tools/training/generator/common/synth_plans.py`
and its parts in `tools/training/generator/`). Split from ADR 0006 on 2026-12-09 (the author: "time to move from the
monolith of the simulator to separate specs by classes, and decorate the specs with our crops").

The specs by class:

- [The sheet: its size, scale, resolution, colour and hair lines](spec_simulator_sheet.md)
- [Text on the plans](spec_simulator_text.md)
- [The plan: its layout, junctions, passages and features](spec_simulator_plan.md)
- [Walls and pillars](spec_simulator_walls.md)
- [Windows](spec_simulator_windows_from_pictures.md)
- [Doors: swing doors and entrances](spec_simulator_doors.md)
- [Double doors](spec_simulator_double_doors.md)
- [Sliding doors](spec_simulator_sliding_doors.md)
- [Openings](spec_simulator_openings.md)
- [Look-alikes: what looks like a class and is not labelled](spec_simulator_lookalikes.md)
- [Harmful: what the generator must never draw](spec_simulator_harmful.md)
- [Furniture](spec_simulator_furniture.md)
- [Floors and textures](spec_simulator_floors.md)
- [The change log](spec_simulator_changelog.md)

## Drawing the unreal is never harmless (the author, 2026-12-23)

The first principle, above every other rule of these specs. Whatever the generator draws and labels as a class, it
states to the network: "this is what that class looks like". A labelled object no real drawing has is not extra
variety nor robustness for free; it does harm twice:

1. **The network learns to see the class where no real drawing has it.** At inference it finds the class in what
   happens to look like the unreal drawing -- a watermark, letters, hatching, a frame of a title block (2026-12-23:
   three far lines inside a watermark found as a window on a sheet of 1200 px, because windows with lines that far
   apart had been drawn on sheets of that size).
2. **It blurs the features of the real objects.** A feature tells a class only while the class keeps it: when the
   unreal objects share the feature with something else, the network stops leaning on it, and the real objects of the
   class are found worse, not only the false ones are found more.

Hence: every labelled object is drawn within what the real drawings of its kind and of its size of picture show,
measured at the network's input (Every rule from its real drawings, below); a variant not seen on real drawings is
not drawn until it is; where it is unsure what is real, nothing is drawn. More scenes do not outvote a fault of the
drawing -- they teach it more often ([ADR 0022](../../adr/0022-one-fresh-plan-a-scene.md), 2026-12-23). The same
holds for what is labelled at all: a piece of an object cut at an edge, or a label over an empty place, is an unreal
object too ([ADR 0061](../../adr/0061-the-input-picture-as-inference-sees-it.md); the sliding doors' spec, "Never at
the sheet's edge").

## The specs are the generator's only source (the author, 2026-12-10)

"We need to get rid of the ADRs that act on the synthetic generator, simply forget them, and generate the code of
the synthetic set strictly by the specs." The generator reads nothing but these specs: every rule it reproduces is
written in a spec of its class or here; an ADR is history (why a rule is what it is), never a source of a rule. A
rule the code has and no spec states is a defect of the code: it is written into a spec, or it goes.

### The classes

One drawing, one class; a class is defined by what is drawn, and the generator labels by these definitions only.
Seven classes (six drawn so far), every label a polygon:

1. `wall` -- a piece of wall between gaps, pillars, stubs and piers too (the walls' spec); the label keeps the style
   the wall was drawn with (`"style"`), one class all the same.
2. `window` -- the windows' spec (its four types).
3. `door` -- one swing leaf from a jamb (the doors' spec).
4. `door-s` -- a sliding door (the sliding doors' spec).
5. `door2` -- two swing leaves from both jambs, and every folding door (the double doors' spec); `door-f` is never
   written.
6. `opening` -- a doorless passage in a wall gap, a single or double dashed line across it (the openings' spec).
7. `fireplace` -- a breast at a wall with its splayed firebox, the hearth in front (the fireplaces' spec; since
   2026-12-15, not drawn yet).

Not labelled, drawn as noise: an empty gap (the wall just stops), dashed lines anywhere else, text, furniture and
fixtures, stairs, dimension lines, titles, scale bars, look-alikes (the look-alikes' spec). An ambiguous drawing is not
drawn until its rule is decided.

### The network's input

"At the network's input" in every spec: the sheet as the model gets it -- a sheet whose long side is over 1024 px
shrunk to 1024 keeping its aspect, a smaller one as it is (never blown up), the margins of the square black. The
tones and sizes of the specs are as seen there, the generator draws deep and wide enough to keep them.

## Status

- Status (as ADR 0006 kept it until the split): accepted by the author; LIVING documents -- the synthetic set is
  generated by them, `tools/training/generator/common/synth_plans.py` only reproduces them, and they are amended in place with a dated line in
  the change log. Since the split: R86 and the window audit closed in the generator, data v87 building and training
  as `v87` (2026-12-09); R85 (the jamb at a window and a door) not written yet. The empty gaps of 0007 and the solid strokes of R1, departures the tests marked from 2026-12-04, are in the generator since 2026-12-10, data v97 building by them (2026-12-10). Next (the author, 2026-12-10): the audit limits set above the spread of 3-5 seeds of the unchanged generator, not from one set (window_paper: 7.1% at seed 9, 10.6% at seed 10, limit 9% from v91 alone); ~~the windows brought to their two kinds and one list of what goes where as a negative, the cases that do not fit put to the author~~ (2026-12-10: the windows spec rewritten on the author's types from real originals (five, the fifth merged into the third the same day: four), the generator brought to it, pairs real / generator under each type; not closed: the type shares provisional (39 sorted gallery windows, not a random sample), the window audit over its limits -- window_to_wall 12%, window_paper 26% -- the paper floor of R86 against the real to be decided; no data built by it). Not closed: R5 (open fixtures
  in corners and niches) and R13 (a room name across a bed) are not implemented -- every piece is drawn closed;
  R68 (the mark of an entrance at an empty outer gap) is in the generator for data v84, trained as `v84` to e200 and shipped (2026-12-09); R69 (the wall between two windows, a line along the outer face) is in the generator, no data built by it; R70 (a wall with a jog), R71 (a door as its leaf alone), R72 (bay windows) and R73 (plants on walls) are in the generator for data v85, which trains as `v85`; R74 (pale letters across walls), R75 (a window as one thick line between face lines) and R77 (a window is mostly its paper) is measured by the evaluator and the audit; R78-R84, R86 (window lines never darker than their wall, a window two thicknesses long, mullions that leave the paper, the paper wider than a line as seen, a window always with its two edges, its background paper and the lines 80 levels under it, its length by the real, small windows in thin walls and rows of them (R86)), its causes, are in the generator, no data built by them; R76 (long windows) are in the generator for v86 -- its first version (hollow letters drawn solid) most likely reached `synth_val_v85`, drawn at 05:11 while it went in, so the val loss of `v85` is taken on a set with R74 and the training set without it; R30
  (colour) is withdrawn, written but drawn in no plan; the checker of predictions (the loop below) does not exist;
  data v47, the first set by R25 with `unglue()` and R31, trained as `v47p` (0012, stopped at e193 by a power cut),
  not measured; data v48 (R32, lone piers at junctions): `v48p` (`v47p` e160 continued to e200 on it) did not move
  the predictions by the author's eye, neither did `v48` from scratch up to e55; data v49 (R32 amended: the thick
  pier and the L, asymmetric) trained as `v49` up to e056: every pier but the L showed early (the author), stopped
  for data v50 (R32 more often, the L above all), trained as `v50` up to e067: wall boxes on the cells of a
  parquet floor (the author), stopped at e067 for data v51 (R33, parquet floors), which trains from scratch as `v51`:
  at e200 worse on long walls, openings lost (the author); data v52 (R28 floor 640) failed
  its audit and was dropped; data v51 trains again from scratch as `v53` with the black square and the barely
  scaling augmentation of [0014](0014-small-sheets-as-they-are.md), stopped at e103 for `v54`
  (the same with the schedule of [0015](0015-no-all-stage.md)): at e060 pillar boxes on the small marks of an office
  plan (the author); data v55 (R34, small marks) trained as `v55`: at e030 the same boxes (the author), stopped
  for data v56 (R34 amended: soft outlines), trained as `v56`: at e040 the same boxes (the author), stopped for data
  v57 (R34: marks in every plan, light squares first), never trained: its build was stopped for data v58 (R35, every
  kind of look-alike in every plan) and R36 (half of the plans clean white), trained as `v58`: at e030-e070 the
  boxes on the office marks, the same (the author), stopped for data v59 (R37: as many irregular pillars as regular
  ones; R38: one look for every piece of wall), trained as `v59`: at e030 and e040 the office boxes the same, and one
  more on a square with a thin cross (the author), to be stopped for data v60 (R39: a texture inside is background),
  which trains as `v60` (`tools/training/build_run.py v60 --train`), at e010-e030 the office boxes the same, the crossed squares gone from e020 -- the office marks are an open
  problem of their own: the model decides by the patch alone; R40
  (hatching kept at 3 px) and R41 (the tone gap between free pillars and marks, marks without an outline) are in
  the generator, trained as `v61`: at e010-e030 the office boxes the same, 12 of 12 (R41 failed its test);
  R42 (no hollow walls, no hatched pillars, no tilted hatched walls) is in the generator for data v62
  (`tools/training/build_run.py v62 --train`), trained as `v62` to e050: the office boxes 3-5 of 12 to e030, 9-11 from e040
  (0017), at e080 and e090 faint sliding doors found on two pool plans (the author; under R42); R43 (no hatched walls: the 2.8% of the wall labels that R42 left hatched are given up, R40 withdrawn
  with them): `v62` stopped at e106 for data v63 (`tools/training/build_run.py v63 --train`), built, the audit passed (no
  hatched wall in 4000 plans), trains as `v63`: 0, 0, 1 and 3 of the 12 office boxes at e010, e020, e030 and e040 (0017), fewer than ever and
  growing; the same data with the heads alone to e040 ([0019](0019-heads-to-epoch-40.md)), run `v64`: 2 of 12 at
  e110, none at e190; R44 (a faint pattern inside a solid wall) is in the generator for data v65
  (`tools/training/build_run.py v65 --train`; there is no data v64), trained as `v65` to e200 and shipped; R45 (a window is
  the band of its parallel lines) and R46 (sills in door gaps) are in the generator for data v66, trained as `v66` to
  e200: windows split by mullions found in part or as sliding doors on pool plans (the author); R47 (balconies,
  unlabelled) and R48 (mullions, inside the window's label) are in the generator for data v67, trained as `v67`:
  at e010 all 12 windows of the pool plan where `v66` e200 split them at the mullions and found two as sliding doors
  are found whole, none as a sliding door (the author), the inner walls still broken (heads alone to e040);
  trained to e200 and shipped; R45 amended (the band pressed to a face more often and thinner: a sill without an
  outer reveal; a wide band with the faces drawn across the gap) and R49 (framed outer walls, labelled wall) are in
  the generator for data v68, which trains as `v68`; R50 (window look-alikes glued to walls, unlabelled) and R51
  (sliding and folding door look-alikes glued to walls) and R52 (windows flush with a joint, a balcony door by a
  window) are in the generator for data v69, which trains as `v69`; R53 (anything right against a window) and R54
  (passages kept clear) are in the generator for data v70, trained as `v70` up to e110 (stopped for v71); R55 (figured gaps) is in the
  generator for data v71, trained as `v71` up to e114 (stopped for v72); R53 amended (a toilet at a window of
  any size) is in the generator for data v72, trained as `v72` to e200 and shipped; R56 (thin lines at the edge
  of a gap are no window: the stick unlabelled, the solid stroke a wall; loggias; no one-line window; a band at a
  face 5 px and 0.2 of the wall at least) is in the generator for data v73, trained as `v73` to e200 and shipped,
  not looked at on the pool; no evaluator measures R56; R57 (a door is labelled as drawn: the swing, not its box)
  is in the generator for data v74, trained as `v74` (resumed after a power cut at e173); R58 (a sliding door is
  labelled as its leaves) is in the generator for data v75, trained as `v75` to e200 and shipped: 49 -> 40 sliding
  doors on 110 pool plans, 8 false ones gone, 4 real glazed ones lost, 5 new false ones (looked at by the editor);
  R59 (no smear: R20 withdrawn), R60 (no one-bar pocket door) and R61 (the snake of 2-4 leaves on two or three
  tracks, five textures, the glazed door with a stile) are in the generator for data v76, which trains as `v76`:
  at e010 12 sliding doors on 7 pool plans, the two glazed ones of looking-for-feedback lost by `v75` found again
  (looked at by the editor); R61 amended (a frame around the snake) and R62 (lines at least 60 levels under their paper) are in the generator
  for data v77, which trains as `v77`; `v76` stopped after e040 for them; R63 (a hair line drawn round(1 / f) px
  wide when the sheet shrinks) and R24 amended (as many doors with no opening as labelled swing doors, a third place
  outside the outline) and R61 with the pale frame only (no snake in a dark frame) are in the generator for data v78,
  which trains as `v78`; R64 (a sliding door labelled as its gap, R58 withdrawn), R24 amended (snakes with no opening) and R65 (every
  class but the wall labelled as its opening, every one drawn unlabelled off the openings; R57 withdrawn for the
  labels, taken back the same day) are in the generator for data v81, trained as `v81` (at e140 the deck door of
  `example4` found, its two sunk windows not); R66 (a window sunk into the wall) and R48 amended (the mullion box filled) are in the generator for data v82,
  which trains as `v82`; R63 amended (the dashes of an opening survive the shrink) and R67 (a sliding door labelled
  as the band of its snake) are in the generator for data v83, which trains as `v83`, stopped by the author after e069 (`last.pt` kept, to be resumed; `v82` stopped after e140) (`v78` stopped after e010: 7
  sliding doors on 6 pool plans; `v80`, the doors labelled as gaps, stopped at e049: at e010 19 sliding doors on 12
  pool plans);
  whether dropping the door on a blank wall (R24) helped is to be measured; the open questions under Consequences
  wait for the author.

## How the specs are used (the author, 2026-12-04, for ADR 0006; the same since the split)

"Synthetic data is henceforth generated by the ADR. The Python file has no such parameters: Python simply reproduces
the rules of the ADR, and the ADR itself has the right to mutate."

- What is drawn and how often is decided by these specs: the rules R1... and the recipe, each in the spec of its
  class (`spec_simulator_<class>.md`, one per part of the generator), what holds for every class here. To change
  the set, the spec is changed first, then the generator (`tools/training/generator/common/synth_plans.py` and its parts in `tools/training/generator/`) is
  brought to it, in the same change, and a dated line goes into the change log
  ([spec_simulator_changelog.md](spec_simulator_changelog.md)). The specs are living documents, amended in place;
  a new rule takes the next free number (R85 is reserved for the jamb at a window and a door), a withdrawn one keeps
  its number, struck through.
- What the generator draws is shown by the stand of its class: every look the spec keeps, drawn by the generator's
  own function in a fixed place, approved by the author, and held to that picture by a test that every build runs
  first (`tools/training/generator/common/stand.py CLASS`, one module `tools/stand_<class>.py` a class, its sheet under "The stand" of its spec,
  its references in `tests/stand/<class>/`; so far the sliding doors, the windows, the doors, the double doors and the fireplaces). The automatic crops under
  every rule (`images/rule_NN.png`, from 2026-12-09) are withdrawn 2026-12-15: drawn by older generators and never
  redrawn, 54 of 57 showed what is no longer drawn. Crops of real drawings (the originals) stay.
- The generator's command line says only where to write, how many plans and with which seed
  (`python tools/training/generator/common/synth_plans.py OUT --n N --seed S [--preview DIR --preview-n K]`). No switch turns a rule or a share
  on or off; every share is a constant in the part of its class (`tools/training/generator/<class>.py`), a mirror of the recipe
  table. The old sets are not reproducible
  by switches (the generator that drew v39 lies next to its set: `data/synth_v39/synth_plans_v39.py`; from v87 the entry with
  its parts, `data/synth_v87/generator_v87/`).
- The generator is in parts, one file per class of drawn objects (the author, 2026-12-09: "the synthesis is one
  file; it should be split by the classes of synthesized objects at least, and for each class a file of its own at
  once, evaluate_<class>.py"): `tools/training/generator/` geom, text, plan, walls, windows, doors, lookalikes, furniture, floors,
  sheet, run by `tools/training/generator/common/synth_plans.py` in that order in one namespace (as the single file was: a test may patch a
  name and every part sees it). Each class has `tools/evaluate_<class>.py` with its checks of a built set (LIMITS);
  the audit below runs them all. The split moved code only: 60 plans of seed 5 came out the same byte for byte,
  images and labels, in one process and in a pool.
- A finding of the loop below (a prediction that contradicts the syntax of a drawing) ends as a changed or a new rule
  in a spec, never as a patch in the Python alone.
- `tests/test_synth_invariants.py` reads the recipe tables of every spec and checks every share against its
  constant.

## The form of a class spec (2026-12-09)

The windows' spec first, then the doors', the double doors' and the sliding doors', were pressed from numbered rules
into paragraphs, the paragraphs confirmed by the author the same day; the other specs follow when they are next
amended. A class spec reads:

- three paragraphs: what the object is, how it is told from its neighbours, how it is labelled; crops under them;
- "What may cover it": what may lie over the object or right against it, for this class alone (no doors are covered,
  only text over and next to them; windows may be covered by anything from both sides, in half of the plans);
- "Details": every small case the paragraphs do not name, one line each with its rule number;
- the map of the rule numbers to the paragraphs, the recipe table, the audit rows.

The rule numbers stay the references (`R45` is R45 for ever); the rules as they stood before the pressing are kept
whole in `archive/` (`spec_simulator_<class>_until_2026-12-09.md`). ~~A new case is a line of "Details", not a new
paragraph.~~ (2026-12-10: a case lives inside its rule; "Every rule from its real drawings" below.)

## Every rule from its real drawings (the author, 2026-12-10)

The rules may be right and still be read wrong into the Python: with nothing to check the generator by but its own
crops, the windows of data v85-v94 drifted from what real windows are, took over other classes (a window found as a
wall or a sliding door three times as often as with `v84`, the window ruler) and taught the network that thin
framed strips are windows. From now on, starting with the windows (the other classes went wrong only through them):

- Every rule names the real drawings it came from. Before a rule is written or rewritten into the generator the
  editor asks the author for them ("show") and draws strictly after them: slight deviations, never beyond what the
  analogous objects of real plans do.
- Its crops come in pairs: the simulation next to its real analogue.
- The variety inside a class is held tight. A new variant is added one at a time, and only when it is badly needed.

## One manner a drawing: every difference is a meaning (the author, 2026-12-18)

An unexpected understanding, reached on a wrong prediction. The network takes every difference it sees as a sign:
it has nothing else to learn from. A drawing in one manner leaves it only the differences that real drawings carry
(a wall, a window, a door); a drawing whose lines differ in weight or tone with no reason in the object hands it a
difference with no meaning, and it learns one anyway -- a meaning nobody put in and nobody expects.

How it was found. The network insisted on a window over a single line beside a paler one, where no window stands,
and no window look of the spec is one line. The generator had taught it: a balcony outline (R47), drawn in the full
ink, laid its side along a pale window's outer face, inside the window's label -- one black stick by the pale lines.
Each part was by its spec; their meeting was not in any. The network read "a dark stick by a pale one is a window".

The rule, for every class and every part of the drawing:

- A plan is drawn in one manner, thrown once: the walls' style, the thin lines' tone and weight (the windows, their
  sills, the balconies, the furniture; `thin_ink()`), the elaborateness. Crisp walls take crisp windows and plain
  furniture; mush windows come with textured walls (the windows' spec).
- The lines inside a label are of one kind -- the same weight and tone -- unless they form a cluster that makes a
  mush (the windows' spec).
- No extreme cases: a mix of manners real drawings do not show is not drawn "for variety". Variety lives between
  plans, never inside one.
- Whatever else is drawn near a labelled object (a balcony, a dimension, furniture, a look-alike) never lays a line
  of another manner on the object's own lines or inside its label.

Two parts can each keep their spec and still meet in a picture no spec allowed. The review of crops looks for such
meetings too, not only for each part alone.

## A negative example from life frees the neighbouring class (the author, 2026-12-18)

An old splinter pulled out unexpectedly. For many builds the sliding doors were the weakest class on the real test
(door-s poly AP50 0.20-0.23 at v101.26-v101.27) and the network kept putting windows on single lines. The two were
one fault: in the synthetic set a single thin line across a gap meant only one thing, a window, so half of a sliding
door -- a single line at the face -- was a window too.

The author's idea: a fourth fill of a gap, from real drawings -- the garage gate, one thin line along a face,
unlabelled, falling by the coin among the doors and sliders of the outer walls ("in a row with the other instances";
spec_simulator_plan, Garage gate). It teaches that one line in a gap is not a window by itself. Nobody else stands in
the way of the sliders since: at e010 of `v101.32` the network finds them, and half a slider is no longer a window
-- the author: "now half a slider is the garage gate it unlearnt".

![v101.32 e010 on a real plan (left: the drawing, right: the predictions): the garage's gate on the left -- a gap
with one thin line -- left empty, no window; the wide gaps to the backyard found as sliding doors (green); the
windows of the left wall found as windows.](images/principles/garage-gate-v101.32-e010.webp)

The rule behind it: a look of the drawing that means two things on real plans must have both of them in the
synthetic set. Taught as one class alone, it pulls every look-alike of the other into that class; the negative case
taken from life (not invented, not an extreme) frees the neighbouring class. To be checked at e200 on the real test.

## Subtypes and the table of the originals (the author, 2026-12-10)

Every class is told apart into subtypes the way the windows are (`spec_simulator_windows_from_pictures.md`): a few
kinds, each defined by what tells it from the others, the generator drawing each and the label following it. Under
the subtypes the spec keeps a section **The originals**: every real object the subtypes stand on, one row each --
its crop with the label (`images/<class>/<key>.png`), the same fields for every row (what the generator draws by),
and why it is that subtype. The table is the reference, not a review page aside: the crops of the text are the
pairs real/generator alone. The rows say what exists, not how often, unless the sample was drawn at random.

Every crop of an original is a pair (the author, 2026-12-10): the original without a label on the left, the same
crop with its label on the right. A label drawn over the drawing hides the lines under it, and a window or a door is
sorted by exactly those lines -- the edge lines at the faces were hidden under the red frames of type 4 when its
windows were moved to type 3, and half of them went there without ground. The crop is cut from the source image
twice, the left one never repainted; a crop whose source is not at hand says so under its table.

| class | subtypes and the table of the originals |
|---|---|
| windows | done 2026-12-10 (59 originals) |
| sliding doors | the subtypes and their originals 2026-12-10; all drawn but the long multi-panel front (a window with joints) |
| openings | done 2026-12-13 (five originals, two subtypes: single and double) |
| fireplaces | 2026-12-15: three originals, two subtypes; not drawn yet |
| doors | the main line's four subtypes and 32 originals, 2026-12-15 |
| double doors | not yet |
| walls (thin walls first: the author's worry) | not yet |
| text, floors, sheet, plan | not yet |
- A case of a rule lives inside its rule, not in a paragraph or list of its own.
- No hatching is drawn anywhere (the author, 2026-12-10, "first of all"): not in walls, not on floors, not in
  marks or furniture. A network reads a hatch, even one the eye does not see in a scanned grey wall, as a hatched
  wall. Withdrawn: the hint of hatching of R44, the parquet of R33, the diagonal tile grid, the crosshatch of R39.
- No dashed background either (the author, the same day): the beams, the cabinets overhead, the dashed X, the dashed
  porch outline and the dash-dot axis lines are not drawn. A dashed line appears only as the labelled opening.
- No tiles and no parquet on the floors (the author, the same day: "by its very definition it is a floor plan, not
  a drawing of the tiling and the parquet"): the floors keep only their flat tones.
- Windows that look like framed walls are drawn with the greatest care: the eye that tells them apart must find the
  same difference in the pair.
- A share is a measured share of the real plans, not a guess: the labelled real set and the galleries of both
  viewers (all from the internet, taken as real).

Measured 2026-12-10, the tone between the sill and the outer reveal without the window's own lines, posts and frames
(the median across the wall of each window, then the tone of what is not a line), against the paper of its sheet:

| set | as the paper (< 15 darker) | 15-35 | 35-60 | 60 and more | the wall by it within 25 of that tone (straight windows) |
|---|---|---|---|---|---|
| real, labelled (2792 windows) | 72.0% | 16.6% | 8.2% | 3.3% | 1.4% |
| galleries, the windows `v84` found (637) | 65.0% | 18.8% | 9.6% | 6.6% | 5.0% |
| synthetic `v98` (1836) | 70.8% | 20.9% | 5.8% | 2.6% | 2.8% |

Read (the editor): a grey between the lines is real (a quarter to a third of the windows), but next to a wall far
darker than it; `v98` keeps that. The galleries' grey is mostly the paper of photographed sheets, hence the measure
against the sheet's own paper; the 15-35 band holds the blur of thin gaps at 640 px. What does not match: 30% of
the synthetic windows are tilted (bays R72, slanted and round walls), while at most 9-12% of the real window boxes
are not elongated (tilted windows and small square ones together).

The classes that fight over one place (the author: an invented class takes a place from another, and when none is
sure there, nothing is drawn). Measured 2026-12-10 on the labelled real set at a score threshold of 0.05: per
labelled object, the best score of every class covering 0.3 of its box; found -- its own class 0.5 or more; wrong
-- another class 0.5 or more; split -- no class 0.5, two classes 0.15 or more (nothing drawn); weak -- one class
0.15-0.5.

| labelled | checkpoint | found | wrong | split | weak | nothing | wrong as |
|---|---|---|---|---|---|---|---|
| window (2795) | `v84` | 85.6% | 4.9% | 1.3% | 3.4% | 4.9% | wall 62, door-s 50, opening 19 |
| | `v98` | 76.4% | 11.5% | 2.6% | 4.4% | 5.1% | wall 133, door-s 129, opening 48 |
| door-s (290) | `v84` | 41.7% | 28.6% | 2.1% | 6.9% | 20.7% | window 54, wall 14, door 12 |
| | `v98` | 42.8% | 23.1% | 4.5% | 5.9% | 23.8% | window 43, door 11, wall 10 |
| opening (258) | `v84` | 62.4% | 4.7% | 0.8% | 5.8% | 26.4% | door 8, window 4 |
| | `v98` | 60.9% | 5.8% | 0.4% | 5.0% | 27.9% | door 10, window 4 |
| door (1858) | `v84` | 84.4% | 0.6% | 0.4% | 3.4% | 11.1% | |
| | `v98` | 86.1% | 0.5% | 0.2% | 3.4% | 9.8% | |

Read (the editor): the windows lost since `v84` went mostly to a confident wrong class (wall, sliding door, opening),
the split that leaves the place empty doubled but stays small (1.3 -> 2.6%); window and sliding door take each
other's places both ways, the sliding doors already badly in `v84`; the openings are missed a quarter of the time
since `v84` and did not move; the swing doors are untouched.

## Context

v39d1 got worse with every epoch on the clean small plans of the viewer pool ([0007](0007-synthetic-debug-loop.md)):
furniture added as walls, real walls dropped, a closet first. On example4 the oval basin against the outer wall
became a door: nothing at e010, 0.36 at e060, 0.66 at e090. Repainting the grey walls black took all of it away.

The author: "Someone teaches it this, and it is ourselves." The furniture of the generator was drawn like small
closets. Real furniture is to be drawn by understanding how a drawing tells a closet from a sofa, not by cutting
pieces out blindly. Sofas and tables never have the form of open frames or brackets; furniture never makes one whole
with the walls, even standing flush; closets never hang free and never merely abut -- they are joined with the
walls. The logic of generation is written down first, then the ugly predictions are parsed to see where the rules
are incomplete or lie: "There is no other way to generate decent synthetic data."

Where the generator broke that syntax up to v39: in 60% of the plans every piece with inner lines was filled, in any
tone from white to black; furniture was drawn before the walls and knew neither their tone nor their thickness; a
piece set flush stood 0-2 px from the wall AXIS, so the wall painted over its back left a three-sided bracket grown
into the wall -- the drawing of a small closet; whatever reached into a door or window zone was whitened, opening
the outline; pasted real pieces turned one-pixel lines into two or three grey ones; a sofa, bed, bath or toilet
always had its back on a wall; pieces were as narrow as walls.

## Rules of every class

R29. Nothing cut from labelled real plans goes into the synthetic set (the author, 2026-12-05: those images "are
     mutilated by devilish laws": 640 x 640 JPEG exports, every sheet stretched to a square whatever its aspect).
     Three things came from them: the real furniture pieces (cut from labelled boxes), the negative pieces (cut from
     the plans) and the export emulation of the mixes. Their shares are 0; the furniture is drawn (R1-R13), the
     look-alikes of [0007](0007-synthetic-debug-loop.md) are drawn as phantoms only, the resolution comes from R28.
     The folders stay on disk, unused.

*No crops (R29): no picture: nothing real is used.*

R59. No smear in a training picture (the author, 2026-12-08, on crops of the synthetic sliding doors: "this smear
     is not admissible in the training pictures at all ... we gave up resizing small pictures"). R20 blurred a quarter
     of the plans (a Gaussian of 1-2.5 px, or a shrink to 0.3-0.5 with JPEG 40-75 and back up) to show a small
     picture blown up; since [0014](0014-small-sheets-as-they-are.md) a small sheet goes into the model at its own
     pixels, so the picture R20 imitated no longer reaches the net, and on thin lines the blur left a grey haze the
     labels still called a door or a window.
     - R20 is withdrawn (`P_SOFT` held at 0).
     - Kept: the light blur of 3 x 3 px, sigma 0.3-0.8, in half of the plans (an edge softened, no line lost), and
       the resample of R28.

R62. A labelled line is never lost in its paper (the editor, 2026-12-08, on the synthetic sliding doors of R61: on a
     grey floor the hair lines of a glazed door, in a light windows' ink, were barely to be seen, labelled all the
     same; the windows of R45 the same). The windows' ink is 110-190 in 0.3 of the plans, the floor tone (R14) only
     40 levels over the walls' tone: a light line on a grey floor came out a few levels apart. By the principle of
     R28 (a picture that loses a labelled object while its label stays teaches the net to invent it):
     - Amended 2026-12-09 (R78): the windows take the darkest of their wall, never darker; where the paper is
       not INK_CONTRAST over it, the paper of the gap is lifted, the lines not darkened.
     - Amended 2026-12-09: the windows are drawn in the walls' ink; the light windows' ink (110-190 in 0.3 of the
       plans, in the generator before this ADR, never a rule of its own) is withdrawn. Checked on the real plans
       (the labelled real plans, 121 window labels): the lines of a window are thin and crisp and as dark as the wall or
       darker, also in a grey wall; the light ink in a grey wall of R42 drew a grey band, lighter than the wall
       and no lighter than its own lines (the author: "a grey mush that makes the windows walls"). The sliding
       doors of R61 keep it (not checked).
     - The lines of a window (R45-R48) and the hair lines, the stile and the jamb boxes of a sliding door (R61) are
       at least `INK_CONTRAST` 60 levels darker than the median of the paper under the gap; a lighter ink is
       darkened to that, a darker one is kept.


## The loop: the rules checked on predictions

A diagnostic, not post-processing ([0014](../../adr/0014-small-sheets-as-they-are.md): the output of the net is not touched);
the method is [0007](0007-synthetic-debug-loop.md). It parses the predictions on the pool plans and lists what
contradicts the syntax of a drawing:

- a door, window or opening that does not lie in a gap of a wall line (the basin-door: a wall runs behind it whole);
- a wall joined with nothing at either end (a free-hanging stroke: furniture, a note);
- a wall that is a short block with a drawing inside (the fridge);
- on plans whose walls are one solid tone: wall ink left uncovered.

Every finding is looked at next to the training set: either the generator draws the same thing unlabelled (a rule
above is broken or missing) or it never draws it (a rule is incomplete). So far it is done by hand; R16-R26 came
from it.

The windows have a ruler of their own on the labelled real plans (the author, 2026-12-09, after windows found over
walls and in rooms on `3.jpg`, `1_png`, `2_png` with `v84` e200: "some evaluator has to be written as well"; then:
"the evaluators check the generated synthetic set for keeping the rules; what checks the predictions takes another
name"): `tools/training/generator/windows/ruler_windows.py`, per checkpoint on `${FP_REAL}` val and test -- the false windows per plan (found, score 0.5,
touching no labelled window), split into those half on a labelled wall and those on paper; the share of the labelled
windows found, overall and by the window's length against the plan's longest side (under 1.5%, 1.5-3%, 3-6%, 6% and
more); what the labelled windows not found became: a wall (found walls over half the window), a wall and a window
on one heap, another class (mostly a sliding door); the share of the labelled piers found (a wall piece up to 2.5
thicknesses long next to a gap). A diagnostic like the rest of the loop: no threshold, no gate.

Measured 2026-12-09 (63 plans of val and test on disk, 870 labelled windows, 331 piers), e200 of each run:

| checkpoint | false / plan | on wall | on paper | found | 1.5-3% (44) | 3-6% (180) | 6% and more (340) | piers |
|---|---|---|---|---|---|---|---|---|
| `v75` (shipped before) | 1.59 | 0.49 | 1.10 | 84.7% | 77.3% | 86.1% | 86.5% | 94.0% |
| `v81` | 1.49 | 0.56 | 0.94 | 82.6% | 75.0% | 84.4% | 83.8% | 95.2% |
| `v84` (shipped) | 1.35 | 0.60 | 0.75 | 81.9% | 72.7% | 82.2% | 84.1% | 94.9% |

Read (the editor): the false windows on paper fall from version to version, those on walls grow -- what the author saw
on the pool; the labelled windows are found a little less each time, in every size. The real set has only 6 windows
under 1.5% of the plan: the small windows and piers of the large sheets the author points at (`trehetajnyj...`,
`2.jpeg`) are hardly in it, so this set cannot settle that question.

Measured 2026-12-10 (the author: windows missing where they are, a wall drawn there, or a window and a wall on one
heap), on all of `${FP_REAL}` (`--sets train val test`, 222 plans, 1950 labelled windows; none of it is in the
training, R29), e200 of each run:

| checkpoint | found | as wall | both | as other |
|---|---|---|---|---|
| `v84` (shipped) | 85.7% | 1.6% | 1.6% | 1.8% |
| `v94` | 78.5% | 5.3% | 2.1% | 4.9% |
| `v98` | 77.8% | 4.6% | 1.7% | 5.4% |

Read (the editor): the windows lost since `v84` went to walls and to sliding doors, three times as many each; the
loss came with the window rules of data v85-v94 (R69-R90), `v98`'s window paper (R83 amended) did not change it.

## The audit of a built set

The author, 2026-12-05: the rules are drawn with probabilities and factors no one foresaw, so a built set is checked
whole, not only the 30 plans of `tests/test_synth_invariants.py`. `tools/training/generator/common/audit_synth.py <set>` reads the labels and
the images of every plan (the checks of each class in its `tools/evaluate_<class>.py`, the audit runs them all), writes `audit.json` next to them (per check: the plans and objects that break it, the
first examples with their places) and exits with 1 when a check is over its limit; the build scripts run it after
the generator and before the mixes, so a broken set never reaches training; `tools/training/torch/train.py` runs it again on every
synthetic set behind its data when that set's `audit.json` is missing, older than the set or the audit, or lacks a
check, and does not start when one has failed (R37). The drawing's pixels are
`max(width, height) / 1024` of the sheet's (R27).

What it cannot see: the unlabelled things beyond the `offgap` the generator writes (R65 and the doors of R24 are
counted from it; the furniture of R1-R13; the floors of R14)
-- the unit tests check those on the plans they draw. The limits are the editor's defaults. Its first run failed on
data v46 (glued walls 0.53% of the plans, a wall through a door 0.77% of the doors, 3 slivers); the fixes are
`unglue()` (R25), R31 and the sliver clause of R28. On 1000 plans of the fixed generator: glued walls 0, a wall
through a door 2 of 7500 doors, slivers 0.
The window checks (the author, 2026-12-09: "are the evaluators not an inseparable part of build plus train?")
read every window of the image entry's `wins` -- the sets drawn before R75 have none and pass them -- except the
tilted ones and those of figured gaps (R55), whose profile across is no straight band; their limits were set the
same day a little over data v86 (4000 plans: no paper 1.1%, merged 10.8%, a line too many 2.3%, a thick-line
window failed 19.7%; the 300 of validation: 0.6%, 11.4%, 2.0%, 19.4%),
so that a set worse than v86 stops the build.

## Rejected

- A switch that keeps the fill 40 levels away from the walls' tone (2026-12-04). The author: not a switch -- the
  furniture itself was drawn as closets; it treats the tone only and leaves the brackets grown into walls, the cut
  outlines and the thick pasted lines.
- Cutting more real furniture pieces. The author: not to cut it out blindly but to understand how it is drawn. The
  pieces in hand already carried what the rules forbid (solid bars, thick lines after scaling); since R29 none is used.
- Leaving it to the shape ("the shape tells furniture from a wall, not the tone", [0007](0007-synthetic-debug-loop.md)).
  Measured on the synthetic set: with black walls a plan said "a black fill is a wall" 44 times against 1, with grey
  walls 44 against 15, and the net dropped the grey walls of a small closet.
- A door on a blank wall (R24, its first form). The door stood on a wall labelled whole, so it taught that a wall may
  run through a door: `v45d2` e020 drew a wall through a real door of example5. Removed on the author's call; the
  measure on the viewer pool (a predicted wall across a door box: 15.2% of the doors without R24, 12.9% with it from
  e180) did not show a harm, the removal stands on the reasoning.
- Colour plans (R30). Withdrawn on the author's word, "it does not find doors".
- A garage bay told from a window by its width (bays >= 0.18 of the side). The real bays are 0.09-0.12 of the side,
  window size, and v33s3 still marked them as windows; the width now tells nothing, the line does.
- A garage door class of its own, or labelling a garage front `door-s` / `opening`: the client has no use for the
  class, and nothing is known to slide or be open there ([0001](0001-classes.md)).
- Cutting the real garage front or the patio out as a negative piece: a pasted piece is kept clear of the walls and
  loses the wall the feature sits in.
- Raising the detection threshold or dropping faint walls at the output against the patio: no inference workarounds
  ([0014](../../adr/0014-small-sheets-as-they-are.md)); weaker contrast augmentation: it is what finds walls on photographed
  plans.
- Dense look by a smaller scale of the old layout: the walls get thinner, the rooms do not get more. Thin walls in the
  old layout only: a thin wall around a wide hall is not the drawing that failed. A bigger canvas downscaled: the
  lines would thin out to grey, while a real dense drawing keeps 1-px lines.
- A wall class of its own for hollow walls with piers: [0001](0001-classes.md) keeps one wall class.

## Measured

The generator by the rules against v39 (2026-12-04, 300 plans): unlabelled solid shapes that read as a wall (as thick
as 0.6 of the plan's median wall, two thicknesses long), a plan:

| | v39 | by the rules |
|---|---|---|
| all | 28.46 | 15.50 |
| in the walls' tone | 4.37 | 3.56 |
| in the walls' tone and touching a wall | 0.89 | 0.62 |
| plans with grey walls: in the walls' tone / touching | 8.7 / 1.8 | 4.5 / 0.6 |
| from the furniture: all / in tone / touching | 7.14 / 0.90 / 0.24 | 1.57 / 0.45 / 0.12 |

Furniture line thickness at the 90th percentile 14.3 px (v39) -> 1.7 px; filled 28% -> 4%; pieces a plan 12.2 ->
7.6 (R3, R10 and R12 refuse a place and nothing is tried again).

## Consequences

- The set changes only through this document; the generator simply changes, and a set's generator is kept next to
  it when needed.
- 7.6 pieces of furniture a plan on average; whether that is fewer than on real plans is not looked into.
- Open questions to the author; until answered the generator draws by what stands after "now":
  1. R2: filled furniture as measured (one piece in ten, light, outlined), or none? Now: as measured, rarer (4%).
  2. R5: open fixtures in corners and niches, or every piece closed? R5 is the one rule that contradicts "never an
     open frame". Now: every piece closed.
  3. The floors in the walls' tone are not furniture: under this document or apart? Now: here, R14.
  4. The phantoms of [0007](0007-synthetic-debug-loop.md) (in the walls' tone, none touching a wall): left as they
     are? Now: as they are; the negative pieces are gone (R29).

## The recipe

The shares the generator draws by; each is a constant in the part of its class (`tools/training/generator/<class>.py`) and nowhere
else.

Each spec has the rows of its class; the rows of no single class:

| what | share / value | from |
|---|---|---|
| chamfered corners of the outline | 0.15 of the corners | v25 |
| a corridor ending in an empty passage | 0.35 | v29 |
| look-alikes | every class topped up with unlabelled look-alikes to its number of labels (`LOOK_BALANCE`; off since 2026-12-10, the look-alikes' spec) | 0007 |
| negative pieces | `negatives_internal/pool_v28s3/pieces` in 0.0 of the plans (none since R29), those seen as a wall left out, R15 | 0007, R29 |

Every plan has its own random stream seeded by (seed, plan number) and a big set is drawn by a pool of processes;
a small set (the tests) in one process, the same files byte for byte.

## As drawn: rows of no single class

| rule | how the generator does it | state |
|---|---|---|
| R62 | `seen_ink()`: the median of the gap's pixels; `draw_window()` and `draw_sliding()` take their line ink through it | done; no data built by it |
| R59 | `P_SOFT` 0: `render()` still draws the number, the light blur (3 x 3, sigma 0.3-0.8) in half of the plans | done; no data built by it |
