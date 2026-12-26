# 0029. The labels of everything in a gap take a piece of the wall at each end

- Status: **struck 2026-12-21** (the author, on v157 e150, whose sliders stood on the empty D1 gaps of a real plan:
  "take the crutch of grabbing the wall out"): a gap's label is the gap alone, every class (`GAP_GRIP` 0;
  spec_simulator_plan R102 struck; the micro-scene tests in `tests/test_r102_gap_labels.py` now check the gap alone;
  the stands approved again the same day). Not closed: no build trained on it yet. ~~On trial without the windows
  since 2026-12-17~~ (v101.20, the author: the windows' labels off the
  walls, the windows alone; `WIN_GROWN` off, the other classes as decided; not closed: v101.20 not compared yet).
  Before that: accepted, implemented (spec_simulator_plan R102, `gap_run()`; micro-scene tests
  `tests/test_r102_gap_labels.py`; the stands of windows, doors, double doors and sliding doors approved again by the
  author on 2026-12-16). Not closed: no build trained on it; the real sets not relabelled to match; openings have no
  stand. Next: the striped walls of the base repo (spec_simulator_walls R95 there).
- Date: 2026-12-16

## Context

The network still mixes windows and walls in the edge cases: a window in a narrow grey wall, or a dark wall with a
frame, read as a window. The sliding doors went away build by build (poly AP50 on the real test set: v101.2 0.23,
v101.4 0.14, v101.13 0.12).

The author's reading of the sliding doors: the label takes only the "zip" of the leaves, and what is at its ends does
not count; the rest of the labels tell the network that the same zip can be put together from pieces of wall. Two
answers for one picture, and the network settles on neither: the sliding door ends in nothing. A window in a grey
wall is the same case: inside its label it looks like a piece of that wall.

The finding (the author, 2026-12-16), on a public set of floor plans on Roboflow Universe,
<https://universe.roboflow.com/base-x2ehk/mimar-floor-plan-detection-jjlmt>: its walls are labelled whole, straight
through the windows and the sliding doors, and the window and the sliding door lie on top of the wall. A window
there is a wall and a window at once; the network is never told that the place of a window is not a wall, so it has
nothing to choose between.

![The public set: the walls (magenta) run through the gaps unbroken; windows (violet) and sliding doors (orange) lie over them](img/0029-public-set-walls-through-gaps.png)

## Decision

Proposed, the author's:

- The label of a window, a sliding door and an opening runs past the gap into the wall at each end, so the network
  judges it by what it holds -- the wall ending, something else starting -- and not by its surroundings alone.
- ~~Each end runs into the wall by the label's own thickness, the short side of its rectangle (the author,
  2026-12-16: "by the thickness of the zip's own rectangle, so as not to depend on the walls' thickness").~~ Each end
  runs 3 px into the wall at the network's input, for every class (the author, the same day, on the stand: "such
  captures of the wall are very deep, questions will surely come" -- then "three pixels"; 1-2 px rejected: under one
  cell of a mask's 28 along a window of 100 px). All the classes in a gap, the doors, double and folding doors
  included (the author: "all that lives in the gaps; full uniformity through reuse").
- The wall's label under that piece stays: the labels overlap, as the walls and the gaps of the public set do.
- At inference the prediction comes out with those pieces of wall; the author expects the network to bring it back
  to the window (to be seen on the gallery, the real sets labelled to the gap until they are relabelled).

## Alternatives rejected

- **A wider look in the network itself** (a wrapper in `tools/common/model.py` that widens the region the box head reads,
  the labels left alone): the author, 2026-12-16 -- a crutch, unmaintainable however commented; the value of
  torchvision is that it is taken out of the box.
- **The labels as they are, only the striped walls:** the stripes teach that a wall is not always smooth, not where a
  gap ends; they come as well, after these labels.

## Consequences

- The real test and validation sets are labelled to the gap: until they are relabelled the same way, poly AP of the
  gaps falls even if the network gets better; the gallery is the measure meanwhile.
- The overlap of a gap's label with the walls' labels has to be let through the audit's checks of overlapping labels.
