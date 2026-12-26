# 0041. Plans whose outer walls are thin get no windows at all

- Status: decided by the author, 2026-12-17, in the code the same day (below); in the build v101.22. Not closed: the
  build to compare; about 1 plan in 60 still has a room no passage reaches.
- Date: 2026-12-17

## Context

The author, 2026-12-17, on the training scene `data/aug_v101.21/images/e003_0133.png`: why are there no windows at
all?

![e003_0133 as the network sees it](img/0041-e003-0133.webp)

## Why (measured: the plan `synth_1_01405` drawn again by its seed)

The plan has 79 walls, 16 doors and 3 double doors, no window. Its look of windows was chosen (type 3, 3 lines), but no
wall had a window to draw by then: none was ever cut.

- Windows are cut only in the outer walls (`make_gaps()`, step 4 of the plan).
- The plan's four outer walls are 6.02 px thick, 5.38 px at the network's input -- under the thin limit 6.0 px
  (`WIN_THIN_T`).
- In a thin wall a window is kept in 0.08 of the cases (`P_WIN_THIN`), after the share of windows among the gaps,
  0.55 (`GAP_WIN`): 0.044 a gap. The four walls had 5 gaps between them: no window in about 80% of such plans.

The rule (spec_simulator_windows, the recipe row "windows by the thickness of their wall"; Where windows stand: "in a
wall under 6 px at the network's input as rarely as on real drawings (7% of the real windows)") took a share counted
over all the real windows -- 7% of them stand in thin walls -- and turned it into a die for every window of a thin
wall. A real drawing whose walls are all thin (a big plan seen small) has its windows like any other; the rule leaves
such a plan bare.

Measured on the first 400 plans of the training set (seed 1):

- 117 plans (29%) have no window at all;
- 118 plans (30%) have every outer wall under the thin limit, and 99 of them (84%) have no window;
- so almost every plan without windows is a plan of thin walls.

A second rule leaves thin walls bare too (spec_simulator_windows, the narrow band): the band plans draw no window in
their thin walls (2026-12-16, "One look a plan").

## Decision (proposed)

The thickness of a wall does not decide whether it has windows. A plan of thin walls gets its windows as any plan
does; the 7% of real windows in thin walls is a share to be kept over the set (how many plans of thin walls there are),
not a die for each window.

## Decided, 2026-12-17

The author: plans without windows are forbidden; a wall may get no gap, but never all at once -- gaps on two outer
walls of a scene at least, and never a plan with no instance in its gaps; nor closed rooms.

Done:

- `WIN_WALLS_MIN` 2 (tools/training/generator/common/order.py): windows on two outer walls at least. The plan's look is thrown again,
  of any type, until that many outer walls hold it (tools/training/generator/common/sheet.py; until then only until one did, and only
  where three flush lines fitted some wall -- a plan of thin walls drew none). `make_gaps()` then gives a window to
  the walls the dice left without one, thin and solid ones too, shorter where the room is short, and as a last
  resort in an empty gap of the wall (a loggia's, a garage bay's); a window counts only if R66 keeps it.
- Two lines at the faces (type 2) in any wall where three flush lines cannot stand apart, not only under 6 px:
  walls of 6-9 px at the input held no look at all.
- Outer walls under `WIN_EDGES_T` (4 px at the input) in every wall of a plan are drawn that thick.
- `open_closed_rooms()`: a part of the inside no passage reaches gets a swing door in an inner wall to its
  neighbour.

Measured: windows on two outer walls at least in 300 plans of 300 (before: 47 of 200 with no window at all);
a room cut off from the rest of the house in 1 plan of 60 left.
