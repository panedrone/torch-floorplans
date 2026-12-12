# The golden stand: sliding

What item of `docs/specs/simulator/spec_simulator_sliding_doors.md` each case of `tools/golden.py` stands for.

- Every subtype of the sliding doors (SLIDE_SUBS): `sub_<subtype>, one a subtype`
- A door on the face in a dense plan of the generator, and the snake it falls back to where no face has room (two hair lines thinned to one in a thin wall): `faces_in_a_dense_plan_n14, _n45, _n386`
- How many and where: as many as windows, a tenth outside, the inner ones first at the small rooms (closets): `as_many_as_windows_n7` (both sides), `as_many_as_windows_n1, _n2` (a place whose clearance is blocked drawn again), `as_many_as_windows_n26` (no inner walls: the outer tenth only); counted against the windows left (the windows of thin walls became wall, the added doors with them): `counted_after_thin_windows_n3`

No case of its own:

- none
