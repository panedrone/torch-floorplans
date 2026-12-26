# 0069. Windows drawn by profiles of real windows besides the formulas (~~not by formulas~~, 2026-12-25)

- Status: decided by the author, 2026-12-25; in the code (WIN_COLUMNS, P_WIN_BRUSH); v200 trained on the profiles alone
  (worse than v199, below), v201 half and half (windows better, the whole worse than v199, below). Not closed: why the doubles and the openings
  fell; the windows'
  stand approved with the pair (2026-12-25); the 19 profiles with a dark frame round grey to be weighed by how flat their inside is; the build and the real test after it. The
  formulas' sill box, sunk frame and box wider than a thin wall are not drawn with the brush.
- Date: 2026-12-25

## Context

A window's lines were reckoned by formulas: types, line counts, steps, tones, glass, pale and mush rules, each with its
constants. The author found such windows drawn as a thin wall: the cluster of type 1, three or four lines a pixel apart
with grey glass between, read at the network's input as one dark band. Measured on the real drawings labelled by hand
(train, val and test, 1947 windows, at the network's input): a band inside the window as dark as a black wall, 3 px wide
or more, in 0.2% of them; a dark grey band of glass in 2.8%, always far lighter than the wall. In the generator of v199
the cluster gave a dark grey band in 20% of its windows, type 1's bar a black one in 34%.

On the author's two drawings shrunk to 1024 px (2026-12-25) a window is a few grey lines on white paper, or a light grey
glass with one darker line; thin lines turn grey by their own thinness. What reads is the step of grey on white, not a
number of pixels.

## Decision

A window is drawn by a profile of pixels across a real window, stretched along its gap from jamb to jamb (the author:
"a matrix of pixel values ... and then this ruler is just stretched over the whole gap, as in Paint.NET").

- The profiles (tools/training/generator/windows/window_columns.json): one across the middle half of every window of the real train and val
  drawings labelled by hand (the test set left out), at the network's input, the label's rows face to face; and the
  windows of the author's two drawings of 2026-12-25 (found by v199, cut across their wall's rows). One list a drawing,
  no names.
- Left out: a profile whose middle is darker than its own wall's fill (22); a profile of grey fill with lines at the faces
  only, or no line at all -- a wall in a frame from the other side (the author, 2026-12-25: "on the two-line variants
  with a grey fill we turn into walls"; 319). Kept: 1054 windows of 166 drawings.
- The ends and the joints (the author, 2026-12-25: "and we will not forget the frames' squares"): cut from the same
  windows, as pixels -- an end at a jamb where the window differs from its middle, never longer than the wall is thick
  nor a fifth of the window; a joint inside, never longer than the wall is thick, three at most; a patch with more than
  4 px darker than 80 (a pier, a block, a mark) and one darker than its wall's fill left out. 214 ends, 134 windows
  with joints.
- A plan takes one drawing (one look a plan); each window takes a window of that drawing of the nearest thickness at
  the input -- of another drawing when the plan's has none within a quarter of the thickness (1 px at least): a profile
  squeezed far fades its lines to paper, stretched far it swells them; its rows made as many by the area of each row,
  its ends and joints scaled alike, drawn cell by cell along the wall at any angle, either face to the street; the
  middle stretched between them.
- No slits (the author: "careful with them, you once made tank slits instead of windows"): the two ends no more than
  0.4 of the gap, every stretch of the middle between ends and joints one thickness long at least; else the joints go,
  then the ends.
- A window with no row darker than 200 left out (28): drawn, it showed nothing.
- A pair end to end (the author's crop of 2026-12-25: "not one window but two"): of the windows ~~drawn by the brush~~
  of either kind of plan, the profiles' and the formulas' (the author, 2026-12-25; ADR 0071), the door sill aside,
  0.15 two windows end to end in one gap, meeting at 0.35-0.65 of it, in a wall 6 px thick at the input at least and 4
  thicknesses long: each three lines one px at the input, the middle one 0.28 of the thickness off a face -- off one face
  in the one, off the other in the other, which by a coin --, a black square at each end of each from its middle line to
  that face, as long as the wall is thick (a quarter of the window at most), inside the window; each window its own
  label, parted where they meet (as one window the two are skew across and pass for a sliding door).
- The author's window by a door of 2026-12-25 (his crop: black faces, thin lines close inside, no fill), a drawing of
  its own in the profiles: 25, 117, 149, 103, 138, 123, 22.
- Profiles or formulas by a coin, half the plans each (P_WIN_BRUSH 0.5; the author, 2026-12-25: "for the walls we kept
  the formulas, 50 to 50; for the windows the same"; ~~every window by the profiles, the formulas off~~, the same
  day): the formulas' windows drawn and tested as before.
- A door's sill (R46) is no window: it keeps its drawing as a window of type 2; the sidelights of a double door are
  windows and take the brush.
- The label: the gap from reveal to reveal, face to face.
- The formulas' looks still decide where a window stands and whether a wall holds one; their drawing is kept in the
  code behind the switch, off.

## Rejected

- Formulas with constants for each look, tuned against measurements: what they give at the input is a matter of chance
  pixels, the extremes that read as a wall among them.
- Keeping the cluster and asking only for white between its lines (2 px at the input): the author, "I would not rely on
  two pixels or one or three".

## Trained

- v200 (2026-12-25), every window by the profiles, the formulas off: worse than v199 on both checks -- the real test
  set poly AP50 0.517 against 0.544 (windows 0.73 against 0.75, double doors 0.25 against 0.39, openings 0.45 against
  0.52), the real check of 181 drawings 0.543 against 0.565 (windows 0.82 against 0.84). The profiles alone drop the
  kinds the formulas drew (the lines close together by a door the author showed among them); hence the coin, half the
  plans each.
- v201 (2026-12-25), profiles and formulas half and half, the pair end to end, the author's window by a door: at its
  50th epoch every window of the showcase plan found (17), which the builds before found late or in part. At e200 the windows
  better and the whole worse: the real test set poly AP50 0.510 against v199's 0.536 in the same run (windows 0.79
  against 0.75, doors 0.75 against 0.73, double doors 0.26 against 0.39, openings 0.40 against 0.48), the real check
  of 181 drawings 0.544 against 0.565 (windows 0.85 against 0.84, walls 0.74 against 0.72, openings 0.35 against
  0.43). The shipped weights stay v199.

