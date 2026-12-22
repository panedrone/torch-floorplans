# 0026. The paper between a window's lines at most three times its thickest line

- Status: accepted, in the generator for `v101.5` (`WIN_GAP_MAX`, `draw_window()`). Not closed: no set drawn with it
  audited, no run trained on it. **2026-12-22, the author: lifted for the three symmetric lines of type 3** -- hair
  lines, the paper between them as wide as the wall leaves (the real window of col2_2 in a wall of about 28 px at the
  network's input: hairs with some 15 px of paper; ours there drawn as heavy black bars, v166 at e050 finding none of
  them); every other window keeps the cap. Not closed: no run trained on it yet.
- Date: 2026-12-15

## Context

The author's screenshot of 2026-12-15: `v101.4` e200 on a real plan with thick walls finds few of its windows (15
windows, many of the window gaps read as wall). The windows the generator draws in thick walls spread thin lines
over the whole thickness -- two or three hair lines with a wide stretch of paper between them, wider in proportion
than the real ones keep. Only the least paper between the lines was ruled (R81, R86: the lines kept apart, so that
they do not run together); how much paper a window may keep was not.

## Decision

The author's (2026-12-15): the paper between two neighbouring lines of a window is at most `WIN_GAP_MAX` 3.0 times
as wide as the thickest of its lines (for example, a line of 3 px keeps at most 9 px of paper beside it; the 3 px
only an example, the author's: no line width is set by this rule). The rule is relative, so
it is measured on the drawing and holds at every scale. The spec: [windows](../specs/simulator/spec_simulator_windows_from_pictures.md),
"How it looks".

How the generator keeps it (mine): where the band and the number of lines leave more paper, the lines of the band are
drawn thicker, a quarter of their step at least; the number of lines, the band and the look stay as drawn, and a line
on a face thickens inward, so the window stays inside its gap. Type 1's bar (R75) keeps its own rule.

## Alternatives rejected

- **More lines in the band** until the paper fits: in a thick wall that is a striped block of hair lines, which no
  real drawing draws, and the lines' own least paper (R86) caps them at the sheet's smaller scales.
- **A narrower band**: moves the lines off the faces, where a window's two edges stand (R82).

Either stays open if the trained run shows the thicker lines read as walls.
