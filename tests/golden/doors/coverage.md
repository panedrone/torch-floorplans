# The golden stand: doors

What item of `docs/specs/simulator/spec_simulator_doors.md, spec_simulator_double_doors.md` each case of `tools/golden.py` stands for.

- Single doors open, by side and hinge; partly open: `single_open, single_partial`
- Double doors, open and partly open; bifold: `double, bifold`
- Door sills: `sills`
- Entrance marks (R68): at an empty outer gap, at an outer door: `entrance_marks, entrance_mark_at_door`
- A balcony door by a window (R52); sidelights at the outer doors: `balcony_doors_sidelights` of the plan's stand
- Entrance marks, the other draws of the stream (a step, an arrow, both): `entrance_marks_n7, entrance_marks_n9`

No case of its own:

- A single door with the whole sweep up to the leaf or a chord (subtype 2, R57): not drawn by the generator, its recipe gives them to the double doors alone (`double`); open, 2026-12-12.
- The arc alone (subtype 4): not drawn by the generator yet (the spec says so).
- A fully open leaf with no arc (R71): withdrawn, its code removed 2026-12-12.
