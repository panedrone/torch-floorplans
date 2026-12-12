# The golden stand: text

What item of `docs/specs/simulator/spec_simulator_text.md` each case of `tools/golden.py` stands for.

- Dimensions and inner dimensions, Hershey and TrueType; dash-dot lines: `dimensions_hershey, dimensions_ttf`
- Cyrillic, slanted; eastern scripts (R21): `cyrillic_slanted, eastern`
- Room labels over door swings, one at every swing door inside the outline: `door_labels`
- Dimension chains by plan (inside the rooms, at the walls): `dimensions_hershey_n1, _n12, _n18, _n21, _n23` (room names at the walls withdrawn 2026-12-12 with the clutter, ADR 0023)

No case of its own:

- A room name across a bed or a sofa (R13): not implemented (the spec says so).
