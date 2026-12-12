# The golden stand: plan

What item of `docs/specs/simulator/spec_simulator_plan.md` each case of `tools/golden.py` stands for.

- Rooms, junction piers, doors at a joint and by a pier, closets: `rooms_n3`
- Flush windows, rows of small windows; tight frame: `rooms_flush_rows_n1`
- Jogs (R70), a jog made and a jog given up: `jogs_n1 ... jogs_n4, jogs_n10` (the strip a jog moved takes the floor of its room: `jogs_n4`)
- Garage front, loggias (R56), hall passage: `garage_loggias_hall, hall_dense`
- Dense plans, grand plans (R26): `dense, grand`
- Empty gaps balanced and trimmed (0007), loggia edges as sticks or strokes (R56): `trimmed_empty, trimmed_empty_n1`
- Rows of pillars, inside and outside the outline (R16): `pillar_rows`
- A balcony door by a window (R52); sidelights at the outer doors: `balcony_doors_sidelights`
- The other draws of the streams (a stub wall, a junction pier, a corridor with one door): `dense_n25, dense_n32, dense_n96, hall_dense_n1, hall_dense_n72`

No case of its own:

- none
