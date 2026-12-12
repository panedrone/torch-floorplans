# The golden stand: junk

What item of `docs/specs/simulator/spec_simulator_junk.md` each case of `tools/golden.py` stands for.

- What it is, how it is drawn (a glyph of a font of `JUNK_FONTS`, any size, angle and ink): `on_the_stand`
- Where and how many, at random over the sheet, in the rooms and outside: `in_a_plan_n1 ... in_a_plan_n3`
- The photograph under the plan, its zoom, turn, crop and the lines' intensity: `over_a_photo_n1 ... _n4`
- What it may cover: nothing labelled, a piece that finds no free place left out: `crowded`

No case of its own:

- A font of `JUNK_FONTS` missing on the machine: the stand is drawn where the fonts are; a machine with none draws no junk.
