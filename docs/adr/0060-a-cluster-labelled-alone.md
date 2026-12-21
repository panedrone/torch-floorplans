# 0060. A cluster labelled alone

- Status: accepted in the generator, 2026-12-20; not trained yet. Not closed: no build has trained on the new label
  (v153 runs on the old one); whether the windows of the real test set gain from it is not measured.
- Date: 2026-12-20

## Context

Type 5 of the windows (spec_simulator_windows_from_pictures, "Type 5: a cluster") is two or three lines pressed close
in a gap, with their frame blocks, posts and joints, much thinner than the wall; the faces of the wall run across the
gap as lines, a sill box or a balcony may stand off a face. Earlier the same day its label was set face to face of the
wall, every line of the window inside it, the sill box outside.

The author, 2026-12-20: a cluster is what type 3 is. Type 3 shows the network that lines close, even and plainly one
whole are a window; a type 5 label face to face adds to it the faces of the wall and the paper between them and the
cluster, parts far off and of another meaning, and the sill is no window. Such a label teaches that a window is the
cluster and whatever surrounds it.

The viewer on a /dev/ plan, v153 at e090, trained on the face-to-face label of type 5: every window found (magenta) is
a thin strip on the cluster of lines alone, never the full depth of the wall. The network reaches for the cluster and
leaves the far parts out, against the label it was taught.

![v153 e090 on a /dev/ plan: the windows found as thin strips on their clusters](img/0060-type5-cluster-e090.webp)

## Decision

Type 5 labels its cluster alone, as type 3: along from reveal to reveal, across from the cluster's outer line to its
outer line. The faces drawn across the gap, the paper between them and the cluster, the sill box and a balcony stay
outside the label. One label, no inner sections. The drawing of type 5 is unchanged; type 5 stays a type of its own
(a cluster does not hold five lines nor grow as thick as type 3). In the code the window of type 5 is put in
`wl.bare`, the set type 4 uses to label its band alone (`draw_window`, `_label_span`).

## Rejected

- Face to face of the wall, every line inside (the author's word of the same morning, struck): the faces and the sill
  enter the window's label; see Context.
- Merging type 5 into type 3: a cluster is thinner and holds fewer lines than type 3 can; it stays a type, only its
  label is type 3's.

## Consequences

The stand cases t5_cluster and t5_three relabelled and approved anew (2026-12-20). The rule is in
spec_simulator_windows_from_pictures, "Type 5: a cluster", the old one struck. To close: train a build on it and
compare the windows of the real test set with v153.
