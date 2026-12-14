# 0024. Room names and furniture pressed to the walls

- Status: accepted by the author (2026-12-03), implemented (`synth_plans.py --p-clutter`). Not closed: v38c1 stopped at e050
  (the author: the small closets are the problem, 0025); kept in the v39 recipe, nothing measured on its own
- Date: 2026-12-03

## Context

The author: the model does not like furniture and letters pressed to a wall. Checked on `example4` of the viewer
pool by erasing them (CPU, score 0.5):
- the bath fixtures (shower, toilet, basin) against the 8-px wall between the bath and the entry closet erased:
  v36w1 e030 finds that wall -- the wall no checkpoint found in any earlier variant (0019);
- the words "Bath" / "Closet" erased: v37c1 e120 finds the closet door again (7 doors instead of 6) and the bottom
  wall of the closet, where the word "Closet" sits right on it.

The generator: room names at the room centre +-20 px (`decorate`), so never at a wall in a room of normal size;
furniture flush to the walls in 60% of the plans (`P_FLUSH`, v17), but only in rooms of 30 px (x `PX`) or more a side
-- closets and small baths, where the fixtures and the names touch the walls on real drawings, got none.

## Decision

`--p-clutter` (`P_CLUTTER`, 0 by default: no random draw then -- checked, 5 plans of the v37 recipe byte-identical
to `data/synth_v37`); in that share of the plans:
- 60% of the room names are set against one wall face, bigger (0.4-0.8 x `PX` instead of 0.3-0.55), 0.3-1.0 of the
  outer half-thickness + 0-2 px from the wall axis -- the wall drawn later cuts the letters where they reach into it;
  no area line under them;
- the furniture is flush (as `P_FLUSH`) and goes into rooms down to 14 px (x `PX`) a side.

Not labelled, as all text and furniture. 4 plans with `--p-clutter 1.0` looked at: names on the walls, bath and
sofa flush.

## Run

v38c1 (`runs/queue_v38c1.ps1`, restarted with it while its data were being built): v37 recipe + `--p-tiles 0.3`
(0022) + `--p-jambs 0.3` (0023) + `--p-clutter 0.3`, 120 epochs, `--cubic-up`, `p_clean` 0.4.

See also [0019](0019-clean-images-in-augmentation.md), [0023](0023-hollow-door-jambs.md).
