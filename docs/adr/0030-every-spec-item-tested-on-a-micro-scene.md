# 0030. Every item of the simulator's spec is tested on a micro-scene

- Status: accepted (the author, 2026-12-16). Not closed: the first item through it is R102 (`tests/micro.py`,
  `tests/test_r102_gap_labels.py`); the coverage test and its list of exceptions are not built; the items written
  before it are not covered.
- Date: 2026-12-16

## Context

What the generator must do is written in the specs (`docs/specs/simulator/`) as numbered items (R..). What checks it
today:

- the stand ([tools/training/generator/common/stand.py](../../tools/training/generator/common/stand.py), `tests/stand/`): whole looks drawn by the generator's own
  functions and approved by the author pixel for pixel; only for windows, doors, double doors, sliding doors and
  fireplaces. It fails on any change of the drawing, the right one included, and every such change costs a new
  approval;
- the invariants (`tests/test_synth_invariants.py`): a few properties of whole generated sets (sizes, labels inside
  the frame, the recipe's numbers);
- the subtype sheets ([0027](0027-subtypes-approved-one-example-at-a-time.md), `tools/training/generator/common/subtype_sheet.py`): small scenes
  of one object, for the author's eye only.

Most items are checked by none of them: an item can stop holding and nothing fails. The author, 2026-12-16, before
the labels of 0029 change every class that lives in a gap: "the time has come for tests on micro-scenes for
absolutely everything, and a rule about it".

## Decision

The author's:

- **A micro-scene:** a small piece of a plan with one object, drawn by the generator's own functions (as the subtype
  sheets draw), its settings fixed by the test.
- **The test checks the item's statement, not pixels:** what the item says, measured on the scene -- where a label
  runs, what it covers, what is drawn where, a tone in its range. A statement holds as long as the rule holds; a
  change of the drawing that keeps the rule keeps the test.
- **Every numbered item of the specs has at least one such test**, the item's number in the test's name
  (`test_r101_...`). A new or changed item comes with its test in the same commit.
- **A coverage test** reads the item numbers from the specs and fails naming every item with no test. The items
  written before this ADR stand in one list of exceptions, which only shrinks; they are covered class by class.
- The stand stays as it is: the author's eye on whole looks. The micro-scenes do not replace it.

## Alternatives rejected

- **Pixel references for every item (the stand widened):** every change of the drawing breaks them, the right ones
  included, and each costs a new approval; they say that the picture changed, not which rule broke.
- **Checks on whole generated sets only:** an object is one of hundreds there, its case rare; a failure says little
  about which item broke.
- **All the old items covered before anything else:** about a hundred items would hold up the work in hand; the list
  of exceptions covers them step by step instead.

## Consequences

- Each item becomes a statement that can be measured; an item that cannot be written so has to be rewritten until it
  can, or it is not a rule.
- The tests run with the rest (`tests/`) and before every build, as the stand's do.
