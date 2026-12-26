# Fireplaces

**Switched off 2026-12-17** (the author, [0049](../../adr/0049-stairs-and-tables-read-as-fireplaces.md)): no
fireplace placed, drawn or labelled, none as a piece of furniture either; the class left out of training and not
given out by the server (`OFF_CLASSES`). The rules below stand for when they come back.

Part of the [specification of the simulator](spec_simulator_principles.md). A class of its own since 2026-12-15
([0001](../../adr/0001-classes.md), amended): labelled `fireplace`. Drawn by `tools/training/generator/fireplaces/fireplaces.py`
(`add_fireplaces()` places them, `draw_fireplace()` draws, `fire_label()` labels), shown by the stand
`tools/training/generator/common/stand.py fireplaces`; in the generator from `v101.4` (with the posts and the new doors in one build, the author:
"run the build at 21K"). Checked by `tools/training/generator/fireplaces/evaluate_fireplaces.py` in the audit of every set.

Why a class (the author, 2026-12-15, on `v101.3` e060 over `nu5trxj9el3b1`: the fireplace of the den found as a
double door; "fireplaces will be a class of their own"): a fireplace stands at a wall, splays its sides like the
sweeps of a pair of leaves and often carries a hearth in front, so the network that never saw one reads it as a door.
Drawn unlabelled, it would only be kept out of the doors; labelled, it is also found.

## The rules

**What a fireplace is.** A mass of masonry at a wall -- the breast -- with the firebox cut into it from the room: an
opening whose sides splay out towards the room, a trapezoid, its narrow side at the back. In front of it, on the
room's side, the hearth may be drawn: an outlined rectangle as wide as the breast or wider, or a row of tiles. A
flame symbol or the letters "F.P." may stand in the firebox or by it. The breast stands against the inner face of a
wall, astride a wall (the chimney out on the other side) or in the wall's place between two wall ends, standing out
of the face.

**How it is told from its neighbours.** From a double door: a door has a gap in the wall and its leaves end at the
jambs; a fireplace closes its trapezoid with a back, a door never does, and its splayed sides are masonry (filled or
a thick outline), not a hair leaf with an arc. From a bay window: a bay is windows of lines round an empty gap; the
sides of a fireplace are solid and the inside is the firebox, not floor. From a pillar or a pier: a pier is a plain
filled block; a fireplace has the trapezoid notch on one side. From a stove, a sink or a cabinet: those stand free of
the wall's masonry and have no firebox.

**How it is labelled.** By its silhouette, as a window is: one polygon round what is drawn -- the breast with its
firebox (the box: its outline with the lines' width, the corners cut as the lines meet) and the hearth in front when
it is drawn; the paper beside a narrower breast and outside the box's splayed sides stays out of it. ~~One rectangle
along the wall it stands at~~ (2026-12-16: the rectangle laid the label on bare paper by the breast and past the
box's sides; the author: "fireplaces, as windows, labelled by the silhouette"). The wall is labelled where it is drawn: behind a breast against the face or through a breast
astride it, the wall goes on and keeps its label (the two labels overlap); where the breast stands in the wall's
place, the wall ends at it. The text "F.P." and the flame are inside the label when they lie in it, nothing of their
own.

**What may cover it.** Nothing stands on the hearth or in the firebox but the flame and the letters; furniture keeps
off the hearth as off a door's swing, and off a clearance in front of it as a passage's (R54): as wide as the
fireplace, 0.6 of its width deep, 1.6 thicknesses of its wall at least (the author, 2026-12-15: "a fireplace walled
in by furniture is a fire hazard"). Room text may lie by it, not over the firebox.

**Details.**

- The breast filled (the walls' ink or a grey of its own) or a thick outline of the walls' weight; the firebox a white
  trapezoid, its splay 20-45 degrees.
- The hearth: none, an outlined rectangle (the hair of the plan), or a band of square tiles in one or two rows.
- The breast against the face, astride the wall, or in the wall's place standing out of the far face (the den of
  `nu5trxj9el3b1`).
- In a corner (a breast set across the corner of two walls) and the free-standing round stove: no original yet, not
  drawn.

## The subtypes

1. **The block.** A filled breast with the trapezoid notch, the hearth an outlined rectangle; against the inner face
   or astride the wall (F01, F02).
2. **The outlined box.** A thick outline of the splayed box standing out of the wall in its place, the flame inside,
   the hearth a band of tiles on the room's side (F03).

## The originals

Every crop a pair: the original bare on the left, the same crop with its label (blue) on the right. The label is the
proposal of this spec, not a hand label of a set: no labelled set has a fireplace.

| crop | wall | breast | firebox | hearth | details | label | why |
|---|---|---|---|---|---|---|---|
| ![F01](images/fireplaces/F01.png) | grey, a photographed plan | filled grey, astride the wall | trapezoid to the room | outlined rectangle | "F.P.", the living room of `2_x0.5` | 63 x 63 px | the block, astride |
| ![F02](images/fireplaces/F02.png) | grey double outline | filled grey, against the inner face | trapezoid to the room | outlined rectangle | "F.P.", the family room of `2_x0.5` | 34 x 59 px | the block, against the face |
| ![F03](images/fireplaces/F03.png) | solid black | a thick black outline, in the wall's place, out into the garage | the whole splayed box | a band of tiles, one row of squares on two lines | a flame, the den of `nu5trxj9el3b1` | 140 x 94 px | the outlined box |

**Where it stands** (`add_fireplaces()`). On a straight wall that is no pillar, in a run of it off its ends, its
gaps, its junctions and its other fireplaces by a thickness and 3 px; the block against the face of either room of
an inner wall or the inner face of an outer one, the block astride an outer wall only (its chimney out of the plan),
the box in an inner wall's place only (it stands out into the next room). Never over another wall, and 3 px off a door's sweep
(either side, its label wherever its wall is) and off another fireplace, the room's side inside the plan, inside the frame; nothing is drawn on it later (its silhouette kept as
a gap is). 20 tries a fireplace.

## The stand: what is drawn

`tools/training/generator/common/stand.py fireplaces`, approved by the author 2026-12-15 (all 13), drawn again with the silhouette labels
2026-12-16 and approved again (all 13): every look of the paragraphs above drawn by
`fire_look()`, `draw_fireplace()` and `fire_label()` at a fixed place of a fixed wall, bare on the left, the label as
a pale fill on the right; `tests/test_stand_fireplaces.py` holds them to it, and a build does not start when one is
not drawn as approved.

![the stand of the fireplaces](images/fireplaces/stand.png)

## The recipe

| what | share / value | from |
|---|---|---|
| fireplaces | ~~0.5~~ 0.0 of the plans (off 2026-12-17, ADR 0049); 1-2 tried a plan; the block against the face, astride, the box in the wall's place 0.4 / 0.3 / 0.3 | here, 2026-12-15 |
| fireplace sizes | the breast 0.045-0.08 of the side along its wall; the block 0.35-0.7 of it deep, astride 0.3-0.8 of that out of the far face; the box 0.35-0.6 of its length deep, its back 0.15-0.3 of the length shorter at each end, its outline 0.35-0.6 thicknesses wide | F01-F03 |
| fireplace firebox | the mouth 0.45-0.65 of the breast, the back 0.45-0.75 of the block's depth in, the sides splayed 20-45 degrees | F01, F02 |
| fireplace hearth | none, outlined, tiles 0.3 / 0.4 / 0.3; 0.2-0.4 of the length deep, 0.0-0.15 past each end; tiles in one or two rows | F01-F03 |
| fireplace fill and marks | the blocks grey of their own (100-170) in 0.5, else the walls' ink; a flame in 0.5, else the letters F.P. in 0.3 | F01-F03 |

## The audit

`tools/training/generator/fireplaces/evaluate_fireplaces.py`, run by `tools/training/generator/common/audit_synth.py` on every set (2026-12-15). Measured on seeds 11-13, 300
plans each: 35-39% of the plans with a fireplace, none off a wall, none over a gap.

| check | rule | limit |
|---|---|---|
| a fireplace whose label touches no wall label (2 px round it): standing free in a room | where it stands | none |
| a fireplace whose label meets a door, window or opening label | where it stands: off the gaps | none |
| the plans with a fireplace, of all plans | the recipe: 0.5 of the plans tried, some of them with no room | at least 30% |
