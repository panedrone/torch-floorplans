# 0013. A patio outline is not a hollow wall

- Status: accepted by the author (2026-12-03), implemented in the generator (`synth_plans.py --p-patio`). Not
  closed: in data v34 (`--p-patio 0.3`), v34s3 training, not measured
- Date: 2026-12-03

## Context

v33s3 e040 on a real plan (`2-Bed-1-Bath-Apartment-Lower...` of the viewer pool): a wall drawn "through the void",
left of the plan, at the bottom of the patio. It is not a void: two faint thin lines (220-245 on white 255) run
there side by side, 8 px apart -- the outline of the patio and, above it, the leaf of the outer door that ends its
swing arc. Two thin parallel lines are how a hollow wall is drawn, and the network answered `wall-hollow`, 0.67, its
box exactly on the pair.

Why the network takes it: the augmentation (light, contrast, blur, rescaling) teaches it to find walls on bad
scans, so a contrast of 10-30 levels is a wall to it; and the generator had no counter-example -- its only outline
outside the plan is the dashed porch, and two loose parallel lines appear nowhere.

## Decision

A patio / porch / terrace outline is drawn and **not labelled** (`distract()`, in `--p-patio` of the plans, v34:
0.3):
- three sides of a rectangle outside the plan, one thin SOLID line, 0.04-0.16 of the image side deep, in the ink of
  the plan's notes or (6 in 10) faint, 150-238;
- in half of them a second, shorter line 4-11 px (x PX) inside one of the sides, joined to nothing -- the door leaf
  lying along the outline;
- placed on a side where the frame leaves room (up to 8 tries); erased in and around the wall gaps like every other
  line of `distract()`.

What tells it from a hollow wall is the shape, as 0001 demands: a hollow wall is a closed rectangle -- two lines of
the same length joined at both ends; here the lines differ in length, belong to different things and are not joined.

## Rejected

- Raising the detection threshold or dropping faint walls at the output: no inference workarounds (0006), and real
  hollow walls on pale scans would go with them.
- Weaker contrast augmentation: it is what finds walls on photographed plans.
- Cutting this very patio out as a negative piece (0008): a pasted piece is kept clear of the walls, and the case is
  an outline attached to one.

## Not covered

- Whether the network can learn "closed at the ends" from this is not known until a model is trained on it.
- Faint lines of other kinds (paving, decks drawn as hatching, garden borders).

See also [0001](0001-classes.md), [0012](0012-garage-front.md).
