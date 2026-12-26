# 0040. The "dark windows" of a training scene are walls chopped into dashes by empty passages

- Status: decided by the author, 2026-12-17, in the code the same day: a gap holds a drawn labelled instance or
  nothing, one empty gap a wall (below); one clean scene a plan (below). Not closed: the doors' stand `entry_empty`
  awaits the author's approval; none of it in a build yet.
- Date: 2026-12-17

## Context

The author, 2026-12-17, on the training scene `data/aug_v101.21/images/e003_0115.png` (plan `synth_1_01387`, seed
1): "an example that makes the hair stand on end -- how could such dark windows happen at all, and by which spec".

![e003_0115 as the network sees it](img/0040-e003-0115.png)

## What it is (measured: the plan drawn again by its seed)

They are not windows, and no spec of the windows draws them. The plan's three windows are where its labels are
(magenta: two on the left outer wall, one on the right); the sliding door is green. The dark dashes in the inner walls --
between the master bedroom and the laundry, between the laundry and the hall, the two diagonal ones -- carry no window
label. They are pieces of wall, labelled `wall`, between empty passages: gaps with nothing in them and no label.

![the labels of the windows (magenta) and the sliding door (green)](img/0040-e003-0115-labels.png)

The plan's inner walls, 4.3 px thick (dark ink, `ink` 0), each took two or three empty passages besides its doors:

- 648 px long: an opening, 2 empty passages (45, 34 px), 2 doors;
- 278 px: 3 doors, 2 empty passages (38, 13 px);
- 306 px: 3 empty passages (48, 33, 16 px), 2 doors;
- 372 px: a door, 3 empty passages (69, 122, 28 px);
- the two diagonal walls, 119 and 89 px: 2 empty passages of 15-18 px each -- a wall of three dashes.

What allows it (spec_simulator_plan, the gaps of a wall, R100-R101): up to five instances a wall, the empty passages
included; each gap's length from one of four laws drawn at random whatever goes in, the empty passages' law 0.045-0.2
of the sheet (`GAP_EMPTY_LEN`); the four laws in equal shares (`GAP_LAW_W` 0.25 each). Nothing limits the number of
empty passages in an inner wall (the outer walls: a tenth of their gaps at most, `OUTER_EMPTY_MAX`, 2026-12-16), nor
the length of the wall left between two of them. A row of short dark stubs in a line is what the network sees in a
dashed window, a dashed opening or a window of sections (ADR 0035).

**The balance the spec withdrew is still in the code** (looked into 2026-12-17). `fill_gaps()` (tools/training/generator/common/order.py)
leaves a gap of an inner wall empty while the inner walls have fewer empty passages than labelled gaps: "as many
empty passages as labelled gaps". spec_simulator_plan lists that very balance as withdrawn ("the empty passages
balancing the labelled (0007, `balance_empty`, `trim_empty`)"); its step 5 says only "or nothing", with no share. The
recipe of spec_simulator_walls kept it, though (the row "empty gaps": "in the inner walls as many unlabelled empty
gaps as labelled ones", 0007), and a test checked it: the two specs said opposite things, and the code followed the
walls'. So about half of the gaps of the inner walls were empty passages.

**Why nothing caught it.** The audit of the sets is off since 2026-12-16 (`build_run.AUDIT`), and the plan's own
evaluator has no check yet (`tools/training/generator/common/evaluate_plan.py`: "No check of its own yet"); the windows' audit looks at the
windows' labels, and these are walls. The tests check the spec's items on micro-scenes and the recipe's numbers against
the code's constants (ADR 0030); a rule that lives in the code as a condition (`e < n`), with no item in the spec, has
neither a micro-scene nor a recipe row to be checked against. (Corrected the same day: the balance had a recipe row
in the walls' spec and a test; what nothing checked was the walls the balance left -- how many empty passages one
wall takes and the dashes between them.)

**Decided 2026-12-17 (the author: such marks are not on real drawings and are not drawn).** One empty
passage a wall at most (`EMPTY_A_WALL` 1): `fill_gaps()` makes no second one -- the gap is not made, the wall stays
whole -- and the junction piers of R32 cut no second one either. The balance withdrawn from the walls' recipe too.
Measured on 200 plans: no inner wall with two empty passages (before: up to three); the outer walls with two or three
are garage fronts and loggias, openings between posts, left as they are. Test: `test_one_empty_passage_a_wall`.

## Decision (proposed)

A wall is drawn as a wall: an empty passage is a passage, rare, one to a wall; the pieces of wall between gaps never
shorter than the wall can stand as (a pier, not a dash). No wall becomes a dashed line.

## Found on the way: a quarter of the scenes are copies

`e066_0047.png` is the same image as `e003_0115.png`, byte for byte, with the same labels. Looked into the same day:

- The recipe leaves 0.4 of the scenes clean (`p_clean`, runs/augment_v101.json; ADR 0008): the plan as drawn, grey,
  every step of the augmentation skipped. The scene's own seed ("seed:e:k", `augment_set.py`) only decides whether it
  is clean; a clean scene has nothing else for the seed to change.
- Each plan of v101.21 gives 6 or 7 scenes over the 200 epochs (20 000 plans, 127 200 scenes). With 0.4 clean, a plan
  has two or three clean scenes on average, and every one after the first is a copy.
- Measured on 500 plans picked at random: 3 192 scenes, 780 of them (24%) exact copies of another scene of the same
  plan; 391 plans (78%) have at least one copy.

So the network sees about three quarters as many different scenes as the build counts.

**Decided 2026-12-17 (the author): one clean scene a plan.** The pass (`augment_set._draw()`) makes a plan's scenes
one after another; after its first clean scene the rest of that plan's scenes are augmented (`p_clean` 0 for them,
`Augment.clean` tells the pass which scene came out clean). The share of clean scenes falls from 0.4 to about one in
six or seven (one a plan of 6-7 scenes, where the dice give one). Rejected: lowering `p_clean` -- copies stay
wherever a plan gets two clean scenes. Test: `tests/test_one_clean_scene_a_plan.py`.

## The simpler ban, 2026-12-17

The author, the same day, after the cap of one empty passage a wall: the dark dashes stay whether they are labelled or
not -- they are on the drawing and puzzle the network. His rule: "forbid putting into the gaps what contradicts the
specs of the classified instances, or drawing there anything but text and watermarks where no classified instance goes
in".

What it found: empty gaps drew lines of their own: a
garage bay's door line on a face, R56's sticks and strokes at a loggia's edge, the entrance arrow's tip in the gap.

Done (`GAP_BARE`, tools/training/generator/common/plan.py): an empty gap draws nothing; a garage front is one bay; a loggia only on a
wall with no empty gap yet. Measured on 200 plans: no wall with two empty gaps, no line in an empty gap. Test:
`test_one_empty_passage_a_wall`.

Not touched: the openings and the sliding doors placed with nothing drawn since 2026-12-16 (`OPEN_DRAWN`,
`SLIDE_DRAWN`) -- bare holes too, about half the gaps of the inner walls by the fill's shares. They are the author's
planned search for the vanishing windows (2026-12-17: "do not touch anything there"); an attempt to stop placing them
was put back the same day. So the walls with two or more bare holes remain, from them.
