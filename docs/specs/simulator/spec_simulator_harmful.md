# Harmful: what the generator must never draw

Part of the specification of the simulator ([principles](spec_simulator_principles.md)). Here are the looks that
teach the network harm. Each was drawn once and showed the damage on real plans. None of them comes back, whatever
the share, the wall or the reason; a look is written here only on the author's word, with the picture that showed
the damage.

## A type 5 cluster of two lines (the author, 2026-12-20)

Two lines pressed close in a window gap are no cluster: a cluster has its outline and the glass inside it, three
lines and more (spec_simulator_windows_from_pictures, "Type 1, its middle a cluster"). Data v154 drew type 5 as two lines in
0.7 of its plans (`WIN5_LINES_W` 0.7, 0.3), each labelled as the cluster alone (ADR 0060). The network learnt that
two close lines are a narrow window and the paper beside them is not.

The damage, v154 at e200 on a real plan: the outer walls carry windows drawn as two thin lines at the faces with dark
posts between the windows. The network finds none of them whole: two thin strips at one face (magenta), the rest left
empty, the posts read as bits of wall.

![v154 e200: windows of two thin lines found as strips at a face or not at all](images/principles/harmful-t5-two-lines-v154-e200.webp)

Out since 2026-12-20: `WIN5_LINES_W` gives two lines no share.
