# 0045. Every class shown evenly: no class kept rare in the synthetic set

- Status: proposed by the author, 2026-12-17. Nothing in the generator changed. Not closed: how evenly is counted
  (instances, plans that carry the class, or both), what the walls are measured against, the shares of the gaps'
  fill to be reckoned from it, the counts to be measured on a built set before and after; a build to compare.
- Date: 2026-12-17

## Context

The author, 2026-12-17: it is wrong to hold some classes back by showing them rarely; every class should be shown
evenly.

What a set shows today, measured on `data/synth_val_v101.22` (300 plans; the sliding doors and the openings were
not drawn in v101.22, back in v101.23):

| class | instances a plan | plans that carry it |
|---|---|---|
| wall | 45.1 | 300 of 300 |
| door | 11.0 | 290 of 300 |
| window | 3.8 | 299 of 300 |
| door2 | 2.6 | 209 of 300 |
| fireplace | 0.7 | 148 of 300 |
| door-s, opening | 0 | 0 (off in v101.22) |

A door is shown three times as often as a window, the class the most errors are about.

## The objection raised, and the author's answer

Raised against it: a detector learns how often a class comes as well as how it looks; shown as often as a door, a sliding door
would be found where there is none on the real drawings -- the "sliders that kill windows" of
[0031](0031-sliders-cleaned-of-window-looks.md). Proposed instead: a floor, every class on most plans and in enough
instances, no full equality.

The author: exactly how often a class comes is the problem -- the user then asks why the opening he is looking at
right now was not found. A class shown rarely is a class the network learns to miss. The errors against the other
classes are to be settled by how each class is drawn (its spec, its look-alikes), not by keeping it rare.

## Decision (proposed)

Every class is shown evenly: no class is held back by its share. The shares the generator deals to the gaps (the
fill of the gaps, the subtypes, the plans that carry a class) are set so that each labelled class comes about as
often as the others, measured on a built set.

The walls are a case of their own: their number is set by the plan's geometry, not by a share; what is evened is
the classes in the gaps and the fireplaces.

## Consequences

- The shares of `FILL_W` and of the plans with fireplaces, double doors, sliding doors and openings are reckoned
  again from the measure, not from the real galleries' frequencies; the specs that quote a real frequency as the
  reason of a share are amended.
- The audit of every built set reports instances a plan and plans that carry it, per class, as the table above.
- To watch on the real drawings after the build: false sliding doors and openings, against the classes they were
  taken for before.
