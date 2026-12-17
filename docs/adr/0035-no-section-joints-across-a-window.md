# 0035. No joint across a window: a window is one run of lines from jamb to jamb

- Status: decided by the author, 2026-12-17, in the code the same day: the joints of R48, R80 and their constants
  gone, the stand cases `t3_joints_lines`, `t3_joints_box`, `t3_band_joints` gone (spec_simulator_windows struck).
  Not closed: the build v101.23 (20K, with the openings and the sliding doors drawn again) to compare; how many real
  windows carry a joint across, not counted.
- Date: 2026-12-17

## Context

The author, 2026-12-17: we disorient the network by showing it windows made of clear sections. In one place we
show it that a little barrier across the lines is the start of a wall -- a post between two windows, two labels
apart (windows through posts). In another place we show it the same barrier inside one window label, as if nothing
were there -- a joint of R48 (two close lines, or a small outlined box, across the band).

A section's divider is anything that runs across the window over the whole area of its label. The filled box across
the whole wall was withdrawn already on 2026-12-15 (spec_simulator_windows: it became the subtype "windows through
posts", a window either side of a post). That took away the posts. The other dividers stayed.

The real drawing and the checkpoint's answer: a window of sections, and where the network puts the window.

![a real window of sections and the window the network found (red)](img/0035-sections-real-and-predicted.png)

The stand of the windows today: type 3 with joints, two close lines and an outlined box across, each labelled as one
window over all its sections.

![the stand: type 3 with joints across, labelled whole](img/0035-sections-stand.png)

## Decision (proposed)

No break across a window. A window is drawn as one run of its lines from jamb to jamb; nothing crosses it over the
whole of its label -- neither two close lines nor an outlined box nor anything else. What divides a window across is
a wall, and the windows either side of it are two windows (windows through posts).

What stays: what crosses only part of the window (the knots on the middle line of type 1, the frame blocks at the
ends of a band, the lines across the ends of a band).

## Consequences

- R48 and R80 in spec_simulator_windows (joints and the length of their sections), the recipe's row "windows with
  mullions" and its constants go; the stand cases `t3_joints_lines`, `t3_joints_box` and the like go, the stand
  approved again.
- The mush windows' rule "one strip: no joint across the whole gap" becomes the rule of every window.
- Not checked: how many real windows of the galleries carry a joint across, against how many are two windows at a
  post.
