# 0034. Windows against openings: their nearest rival, in equal numbers on one drawing?

- Status: proposed by the author, 2026-12-17. Nothing decided, nothing in the generator or the spec changed. Not
  closed: whether the window with a dashed middle (type 1) stays among the windows (the supposition below); whether a plan carries windows and openings in equal numbers; how the two are counted (a plan, a wall, a
  length); the measure that would settle it. Openings are neither drawn nor labelled since v101.18
  (`OPEN_DRAWN` off, spec_simulator_openings), so the question waits for their return.
- Date: 2026-12-17

## Context

The author, 2026-12-17, looking at a checkpoint of v101.20 (e020) on a real plan: of all the classes the nearest
rival of the window is the opening. Both are a gap of the wall with the paper showing through and a few thin lines
across or along it; what tells them apart is small -- the number of lines, their place against the faces, what stands
at the jambs. A network that has seen one of the two far more often than the other on its drawings leans to the
frequent one wherever the picture is poor: a photo, a scan, a thin wall.

The same pair came up on 2026-12-16 from the other side: a window of type 1 with a dashed middle reads as an
opening, and the openings were switched off with the sliding doors to find what makes windows vanish (v101.18).

![v101.20 e020 on a photographed real plan: the gaps of its walls between windows and the rival classes](img/0034-windows-against-openings.webp)

The screenshot: the drawing on the left, the checkpoint's answer on the right. Not checked: which class each box of
the rival colour is -- the drawing is not in this repository, and in v101.20 the generator labels no openings, so
the network had none to learn.

## The supposition: the dashed middle of type 1 is the opening's look

The author, 2026-12-17, on the same checkpoint: the red windows lay where the drawing has striped openings. The
supposition: the network took them for windows because the generator itself draws such a window -- type 1 with a
dashed line between the faces (spec_simulator_windows, type 1, `WIN_DASH`; half of the plans of type 1, 0.04 of all
plans) -- and labels it `window`. A dashed line along a gap is how a draughtsman marks an opening: a beam, an arch,
a passage under a soffit. It is worth thinking in earnest of taking this look out of the windows.

![a window of type 1 with a dashed middle, as the stand draws and labels it](img/0034-window-dashed-middle.png)

Not checked: how often the real windows of the galleries carry a dashed middle (its original in the spec is G14,
one window), and how many of the real openings do.

## The question

Whether one drawing should carry windows and openings in equal numbers, so that neither is the answer by habit.

Today the two are thrown apart from each other: of the gaps of an outer wall that holds a window 0.55 are windows
(`GAP_WIN`); what the rest are (a door, a sliding door, an opening, an empty passage) follows the balance of the
other classes (spec_simulator_plan, step 4 and 5), and inner walls get no windows at all. Nothing ties the number of
openings of a plan to the number of its windows.

## Options

1. As it is: each class by its own share, no tie between the two.
2. Equal numbers a plan: as many openings as windows, whatever the walls.
3. Equal numbers where they meet: in the walls that can hold both (the outer ones), a gap is a window or an opening
   with the same chance; the inner walls keep their openings as they are.

Apart from the numbers, for the supposition: the dashed middle out of the windows (type 1 keeps its knotted line), or
left as it is.

No option is chosen. None is to be coded before the author says which, and before the openings are drawn again.

## What would settle it

Two builds that differ in this alone, compared on the real plans where windows and openings stand side by side:
the windows found, the openings found, and how many of each are taken for the other.
