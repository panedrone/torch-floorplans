# 0039. False posts: small marks and white squares found as pieces of wall

- Status: proposed by the author, 2026-12-17. Nothing in the generator, the spec or the stands changed yet. Not
  closed: the suspects below not measured; the rule to be written into the specs of the walls and the sliding doors;
  a build to compare.
- Date: 2026-12-17

## Context

Two real plans, v101.21 at e200. On each the network finds posts -- small pieces of wall standing alone -- where the
drawing has none.

1. A plan with a deck and a balcony: between the deck and the living room, and between the living room and the
   balcony, a hair line with small dark ticks on it and short dark pieces between -- the glass of what may be sliding
   doors. The network finds every tick as a tiny post (blue), the short dark pieces as walls, nothing between them.
2. `2_png`: the white square at the corner of the front veranda, outlined, empty inside. Found as a post, a piece of
   wall, with the window of ADR 0038 leaning on it.

![the plan with a deck: the drawing and what e200 found](img/0039-posts-in-sliding-doors.webp)

![2_png: the drawing and what e200 found](img/0039-white-square-as-post.webp)

![the ticks on the line between the deck and the living room, close](img/0039-posts-zoom-1.png)

![the white square of the veranda, close](img/0039-posts-zoom-2.png)

## Decision (proposed)

A post is a piece of wall: filled in the wall's ink, and as thick as a wall. A tick on a hair line is no post; an empty
outlined square standing alone is no post.

## Suspects, not looked into yet

- The jamb squares of the sliding doors (spec_simulator_sliding_doors, R61): white, outlined in the snake's ink, 0.6-1.0
  of the wall's thickness a side, lying outside the door's label -- so, inside the wall's label. The network learns that
  a white outlined square is wall.
- The pillars (spec_simulator_walls, R16): filled squares standing on one line with nothing drawn between them, each a
  wall of its own size. With a thin line through them they look like the ticks of the first plan.
- No hair line with small ticks on it in the data left unlabelled, so that ticks have nothing else to be.
