# 0072. A double door whose leaves stand apart is labelled two single doors

- Status: decided by the author, 2026-12-25; in the code (DOOR2_APART_SINGLES, door_labels()). Not closed: the double
  doors' stand approved 2026-12-25 (three cases two labels each, the folding door's two cases apart gone); no build
  has trained on it yet, and the real check will show whether the people who labelled the real drawings called such
  doors one double door.
- Date: 2026-12-25

## Context

Since 2026-12-19 (the author's crops) 0.3 of the double doors are drawn with their leaves apart, 10-50% of the gap of
bare paper between the closed tips, and labelled as one double door over both leaves and the paper between. In
the inference on such doors the author saw both labels at once, a double door and single doors laid over one another.

v201 against v199 on the 181 real drawings labelled by hand (2026-12-25): the double doors found as often (81 against
81 at any confidence, the outlines alike), but more confident double doors where a single door stands (6 against 2
over a score of 0.5). v101.35, whose double doors' leaves always met, took the double doors best of all on the real
test (0.49).

## Decision

A swing double door whose leaves stand apart is labelled two single doors: each from its jamb to the middle of the
gap, round its own leaf as drawn (the gap across the wall, the leaf closed along it, its arc, the leaf back to the
hinge). Its drawing is untouched. A double door whose leaves meet stays one double door label: it is whole by its
sense. The folding door's leaves always meet: there is no single folding door for its halves to be.

## Rejected

- One double door label over the leaves apart (2026-12-19 to 2026-12-25): two leaves with paper between them are two
  single doors to the eye; the network was told otherwise and answered with both labels.
- No double door apart at all (v101.35): the real drawings have them; leaving them out leaves the network nothing to
  say about them.
- The folding door apart as two labels: no class for half a folding door.

## Trained

- v202 (2026-12-25; with it the pair of windows in the formulas' plans too and the step off, ADR 0071): double doors
  on the 181 real drawings 0.55 against v199's 0.457 and v201's 0.42; on the real test set 0.40 against 0.39 (22
  doors). The whole: 181 drawings 0.572 against 0.565, the test set 0.525 against 0.536 in the same run; the
  openings fell on both (0.39 against 0.431 and 0.48).
  The shipped weights v202 (the author, 2026-12-25).
- v204 e160 (2026-12-25, 20K plans), on a plan of the gallery, confidence 0.70: what the decision was for -- 19 single
  doors, each one label, and no double door laid over any of them (the inference the author saw before it: both
  labels over one door).

![v204 e160: the doors of a plan of the gallery](img/0072-doors-v204-e160.webp)
- v204 e170, on a plan of the real drawings, confidence 0.70: both halves of the decision at once -- the front double
  door, its leaves meeting, one double door label, whole; the single doors round it, the two side by side at the store
  among them, each its own single door label; no label laid over another.

![v204 e170: single doors and a double door on a real plan](img/0072-doors-v204-e170.webp)
