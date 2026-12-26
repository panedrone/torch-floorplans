# 0073. The training is not cut to save time

- Status: decided by the author, 2026-12-26, on v206 e100-e140. Not closed: v206 not finished, its real check and test
  set numbers to come; whether the gain is from the scenes seen (200 000 against 63 600) or from the plans (120 000
  against 20 000) not measured -- a build of 20 000 plans with 1000 scenes an epoch would part them.
- Date: 2026-12-26

## Context

Since v101.35 (2026-12-18) the builds have run 200 epochs of 318 scenes: 63 600 scenes in all, about 1:20 of
training, the plans 10 000-60 000 ([0022](0022-one-fresh-plan-a-scene.md)). The short training was what made the
generator's fixes fast to try: a fix drawn, a build, its numbers the same evening.

On v205 the author asked for 120 000 plans. The number of plans alone does not lengthen the training: above 63 600 the
plans past it are never seen. v206 was built with 120 000 plans and 1000 scenes an epoch, 200 000 scenes, about 4.5
hours.

## What v206 showed

On e100-e140, on the author's own drawings in the viewer, v206 finds what the builds of 63 600 scenes did not: the
posts of a garage as pieces of wall, bay windows round their arc in walls and windows, a closet's sliding door. The
network does not take in every kind the generator draws within a short training: a kind seen a few hundred times in
63 600 scenes is learnt late or not at all.

On v206 e150, confidence 0.70, a plan of the gallery: the walls closed round the rooms, the bay of the den drawn as
the wall's bend, the sliding doors along the backyard wall, the doors of the small rooms each one label; among them
the door of the half bathroom, a small room whose floor is tiles and lettering -- a door the builds before v206 never
found (the author).

![v206 e150: a plan of the gallery](img/0073-v206-e150.webp)

## Decision

The training is not shortened to make a build faster: no fewer scenes, fewer epochs or fewer plans to get the numbers
sooner. A build that tries a fix runs as long as the build it is weighed against.

The fixes of the generator keep their worth, and it is a different one: they are what holds on a short training --
a fix that shows on a small number of scenes is real -- and the invalid renders they remove (a label over nothing of
its kind, a kind drawn against the rules of the real drawings) are what drives the network into a stall and makes it
answer with random boxes. More scenes do not outvote such a render: drawn more often, it is taught more often
([0022](0022-one-fresh-plan-a-scene.md), 2026-12-23).

## Rejected

- Short builds (63 600 scenes) to try each fix quickly, with a long one now and then: the short build hides the kinds
  it has no time to learn, so a fix for such a kind reads as no change.
