# 0059. A hollow wall read as a wall

- Status: open, 2026-12-20. Recorded on the author's word; nothing decided yet. Not closed: whether the real hollow
  walls are read as walls on more than one plan (no count over the real test set), and whether hollow walls come
  back into the generator (R42 keeps them out). The walls themselves were never gone through picture by picture as
  the windows were (spec_simulator_windows_from_pictures).
- Date: 2026-12-20

## Context

A hollow wall is a wall drawn as an empty outline: two thin lines, the paper between them. Since R42 (2026-12-06,
spec_simulator_walls) the generator draws no wall so (`WALL_STYLES`: solid, grey, grey-framed). R17, which drew them
thin, was withdrawn by R42: in data v40 hollow walls ran up to 36 px thick, two thin lines 36 px apart were labelled
as one wall, and the network invented thick hollow walls between thin partitions.

Build v153 (the windows rewritten from pictures) at e030, on a real plan of the viewer's `/dev/` gallery (a small
settlement house, the attic half of its plan drawn in hollow walls): the hollow walls of that half are read as walls,
at the confidence of 0.6 -- though no hollow wall was in its training. Run v101.35 (the shipped weights) was not
compared on that plan yet.

## The fork

- **Leave it to the network.** A wall the network reads from what is drawn round it (its ends, the doors and windows
  in it, the rooms it closes) needs no hollow walls in the data; R42 stays, and the risk of R17 (thin partitions
  read as thick hollow walls) stays out.
- **Bring hollow walls back** into the generator under rules taken from real drawings, with the limits R17 lacked
  (their thickness, never between thin partitions).

Neither is chosen. What would settle it: the hollow walls of the real test set counted, read as walls or not, by
v153 against v101.35.
