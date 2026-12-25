# 0068. The windows' label: from the first line to the last, the faces among them

- Status: decided by the author, 2026-12-25; the stand approved by him, trained in v199, shipped and pushed the same
  day: the real test, poly AP50, windows 0.75 against v198 0.66 and v101.35 0.72, overall 0.544 (v101.35 0.565, ahead
  by its doors). Closed.
- Date: 2026-12-25

## Context

On the 41 drawings of the real test set (poly AP50 of the windows) v101.35 stands at 0.72, v197 at 0.67, v198 at 0.66.
Drawing by drawing, the windows lost most where a window is drawn as thin pale lines at the faces with white between
them: Reeman-Living-12 1.00 to 0.40, two others 0.87 to 0.44 and 0.80 to 0.39. There the people who labelled the
drawing took the whole gap, face to face; v101.35 the same; v198 a single thin line at the outer face. The author,
watching the viewer: every window tends to shrink to a cluster, a thread, ignoring the sill and the outer wall.

The cause, in the generator since v172 (2026-12-21): across, the label ran from the window's first line to its last --
a rule of the author's that lived in the code alone, never in the spec -- but with the faces drawn across the gap left
out of the window's lines for the cluster and the sunk band, as the spec's items of 2026-12-20 had them ("the faces
drawn across the gap ... stay outside it"). Those windows were labelled as their bunch of lines alone, and the network
learnt a window as such a bunch. v101.35 (2026-12-19) labelled every window face to face.

## Decision

Across, every window is labelled from its first line to its last, and the faces drawn across the gap are lines of the
window. A window with lines on both faces is labelled face to face; a sunk band or a cluster with no faces drawn across
the gap, from its own outer line to its outer line. The drawing of the windows is unchanged. The rule:
spec_simulator_windows_from_pictures.md, "The label".

## Rejected

- **The faces across the gap outside the label of the cluster and the sunk band** (the spec, 2026-12-20): the windows
  of that look labelled as their bunch of lines, the real ones shrunk to a thread.
- **Face to face of the wall whatever the lines** (this ADR's first wording, the same day): the author keeps "from the
  first line to the last"; a window with no lines at its faces is not labelled over the bare paper.
