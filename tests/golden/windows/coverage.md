# The golden stand: windows

What item of `docs/specs/simulator/spec_simulator_windows.md` each case of `tools/golden.py` stands for.

- Type 1, its middle: a bar, a knotted line, a dashed line: `t1_bar_framed, t1_knots, t1_dash_grey`
- Type 2 in a thin wall; never in a thicker one (Details): `t2_thin; t2_in_thick_wall_never (drawn as type 3)`
- Type 3 of 3, 4, 5 lines; lines across the ends: `t3_three, t3_four_framed, t3_five, t3_ends`
- Joints across the lines, as lines, boxes, filled boxes (R48, R80): `t3_joints_long, t3_joint_boxes, t3_joint_boxes_filled`
- The band as thick as the gap: type 4 pressed to a drawn face, type 3: `t3_full_band`
- A type 4 band between drawn faces with near-equal gaps is type 3 (Details): `t4_equal_gaps_t3`
- Type 4: a band of 2 or 3 lines, with and without the faces, in solid, grey and framed walls: `t4_band, t4_band_framed, t4_band_grey, t4_three_lines, t4_no_faces`
- Type 4 frame blocks, solid and outlined boxes (Details): `t4_blocks, t4_blocks_hollow`
- Type 4 sill box; sunk into the wall ends (R66); figured gap (R55): `t4_sill_box, t4_sunk, t4_figured`
- Type 4 never in a thin wall (Details): `t4_in_thin_wall_never`
- Type 5: a cluster of 2 or 3 lines, frame blocks, a sill, no faces; in thick inner walls: `t5_two, t5_three_blocks, t5_sill, t5_no_faces, t5_thick_inner`
- Pale windows in grey-framed, grey, solid walls; of type 2: `pale_framed, pale_grey, pale_thin_solid, pale_t2`
- Merged lines (one-pixel lines at the scales where they still merge: a framed wall at 0.75, a grey wall of 18 px at 0.55): drawn again pale in grey and grey-framed walls, `mush_grey, mush_framed`; in a solid wall a mush is lighter than the fill and stays as drawn, `mush_solid`
- Dense windows of thin walls; few windows in walls thin at the input (R86): `dense_thin, thin_at_input_few`
- Rows of small windows through piers (R69, R86): `rows_through_piers`
- One end flush to a corner (R52): `flush_to_corner`
- A balcony (R47): `balcony`
- A loggia and a line along the outer face: no window (R56, R69): `loggia_and_face_line_no_window`
- Type 1 with a bar in a solid wall, knots on its faces; in a wall with no room for the widest middle: `t1_bar_solid_knots, t1_tight_wall`
- A cluster never in a thin wall; a band with no room for its paper drawn as type 3 (Details): `t5_in_thin_wall_never, t4_no_room_t3`
- Filled joint boxes of a band, a second plan of the stream: `t4_joint_boxes_filled_n2`
- A balcony at a window next to doors (R47, R52): `balcony_at_doors`

No case of its own:

- A long window assembled of sections at the sheet's scale: covered by the joints cases at one scale only.
- A window's lines on the pixels of the network's input: every case checks it pixel for pixel, no case of its own.
- A balcony door by a window (R52): `balcony_doors_sidelights` of the plan's stand.
- The ink of a window's lines against its wall (R78): a tone drawn by the plan's dice, every case carries one; the audit of the set measures it, no case of its own.
