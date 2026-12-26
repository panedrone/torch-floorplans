# 0007. Debugging the synthetic data on synthetic data

- Status: accepted, implemented (`tools/training/torch/synth_errors.py`; the rules it leads to in `docs/specs/simulator/`).
- Date: 2026-12-04

## Context

The training data is synthetic: `tools/training/generator/common/synth_plans.py` and its parts in `tools/training/generator/` draw the plans, and what they
draw and how often is described by [the specs of the simulator](../specs/simulator/spec_simulator_principles.md),
one spec a class; the generator reproduces those rules and decides none of its own. Every habit of the generator,
good or bad, is multiplied by thousands of plans. A glitch found by eye on a real plan shows one fault per look, and
real plans are few ([0005](0005-judging-checkpoints.md)).

## Decision

Debug the synthetic data on synthetic data.

- A checkpoint predicts a synthetic validation set drawn by the same generator, whose truth is known. Every label
  and every prediction are matched (`tools/training/torch/synth_errors.py`: mask IoU within the class, greedy by score): misses,
  made-up objects ("fantasy"), confusions, split or merged shapes, with sheets of crops to look at.
- Every glitch is looked at and decided one by one: either the generator labels it (a label was missing or
  inconsistent), or it draws unlabelled look-alikes of it, or it was a bug of the generator and is fixed.
- A contradiction of the drawing's syntax -- the same drawing labelled one way here and left unlabelled there -- ends
  as a new or changed rule in a spec, never as a patch in the Python alone.
- The aim is labels and predictions in full agreement on a small, dense set: quality, not quantity.

What the loop cannot see is anything the generator never draws (it is absent from the validation set too). That is
still found on real plans by eye; the question is then "who taught it this", answered by probing the drawing and
counting the same shape in the training set, and the answer becomes a rule of a spec as well. An example of such a
rule: filled furniture in the tone of the plan's own walls taught grey walls to be dropped and furniture to be taken
for walls, so the furniture's fill is rare and lighter than every wall tone (R2, R11 of the
[furniture spec](../specs/simulator/spec_simulator_furniture.md), R14 of the
[floors spec](../specs/simulator/spec_simulator_floors.md)).

## Alternatives rejected

- **Hunting on real plans only** (the viewer pool): one glitch per look, and it mixes in the factors of the real
  plans the synthetic data is meant to replace.
- **"The shape tells furniture from a wall, not the tone"** (furniture filled in any tone from white to wall-dark):
  probing real plans with one-tone grey walls showed it is the tone -- repainting the walls black brought the lost
  walls back, shrinking the plan did not.
- **A large set for the loop**: quality over quantity; a few thousand plans and a validation set of a few hundred
  show the glitches, a bigger set only multiplies them.
