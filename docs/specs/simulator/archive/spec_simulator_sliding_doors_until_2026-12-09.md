# The sliding doors: the rules as they stood until 2026-12-09

Archived, not maintained; the spec is [../spec_simulator_sliding_doors.md](../spec_simulator_sliding_doors.md).

R58. (Withdrawn by R64, 2026-12-08.) A sliding door is labelled as its leaves (the author, 2026-12-08: "it finds the sliding doors poorly, and yet
     their shape is exactly the important source of information about them. So for them we go the same way as for
     the windows"). The generator labelled a `door-s` as the whole wall gap, face to face; what is drawn is 1-4 thin
     leaves staggered across the thickness, the step between them in the middle (the look that tells it from a
     window, R45), with paper between the leaves and the faces. The label held paper the drawing did not, as the
     windows did before R45.
     - The label is the leaves: the union of the leaf rectangles across the wall (each leaf's thickness plus
       `SLIDE_MARGIN` 1 px a side, never past a face), joined where two leaves overlap along the wall by the band
       between them -- one polygon, a stepped strip from jamb to jamb. The first leaf starts at one jamb and the last
       ends at the other (a pocket door's single leaf was taken to the far jamb; none is drawn since R60).
     - The jamb lines across the wall at the ends (drawn in 0.6) lie on the label's ends; the paper between the
       leaves and the faces, and the wardrobe's label beside it, are background.
     - Not changed: how a sliding door is drawn; the look-alikes of R51 and the strips of R24 stay unlabelled.

*No crops (R58): withdrawn.*

R60. A sliding door is never one bar in the gap (the author, 2026-12-08, same crops: "plain doors are labelled as
     sliding ones"). The pocket door of `draw_sliding()` (a quarter of the sliding doors that are no wardrobe) was one
     outlined leaf along the middle of the gap, 0.85 of it: two parallel lines in a gap, the very picture of a
     window of two lines (R45), and of a closed leaf; no step in the middle (the mark of a sliding door, R45), the leaf
     not running into a pocket in the wall as on a real plan, and its label taken past the drawn leaf to the far jamb.
     - The pocket door is not drawn: a sliding door, its look-alikes of R51 and R24 included, is the snake of R61.
     - A real pocket door (the leaf into a pocket inside the wall) waits for a rule of its own.

![rule 60 crops](../images/rule_60.png)

*R60, crops of the generator: sliding doors: never one bar. Labels: sliding doors blue.*

R61. A sliding door is the snake of its leaves, in every texture the real plans use (the author, 2026-12-08: "the
     synthetic set does not reproduce the real drawings"; then: "it is semantically important to reproduce this
     snake in the synthetic set with different variants of texture, remembering that the snake may be not only
     double but triple and more"). Of the six sliding doors `v72` e200 found and `v75` e200 lost on pool plans (two
     balcony and deck doors of `looking-for-feedback-on-this-floor-plan-v0-x58vmixxeneh1.jpeg`, the deck door of
     `example4.png`, a closet of `2-Bed-1-Bath-Apartment-Lower-796-sq-ft-small.jpg`), the doors to a balcony or a
     deck are hair lines: one line from jamb to jamb with a small box in the middle (the meeting stile) and boxes at
     the jambs, or hair lines a little apart that overlap in the middle. The generator drew a sliding door only as
     leaves 0.25-0.45 of the wall thick on two tracks, outlined (grey-filled in 0.6), while hair lines in a gap were a
     window (2-4 lines run whole, R45) or nothing (the garage line, the stick of R56 at a face): the same picture under
     door-s on the real plans and under window or background in the set (looked at, not measured: `v75` lost them
     after R56 added unlabelled hair lines in the gaps of loggias).
     - The snake: n leaves (no wardrobe: 2, 3 or 4 in `SLIDE_N_W`; a wardrobe slider 2-4 as before), of equal length,
       each overlapping the next by `SLIDE_OVER` of a leaf, the first from one jamb, the last to the other; every leaf
       on a track across the wall, the next leaf on the next track: two tracks (at the two sides of the axis), or in
       `SLIDE_TRACK3` of the doors of 3 leaves or more three (both sides and the axis), the leaves going 0, 1, 2, 1,
       0 ... -- a triple snake. The tracks keep 1 px of paper between them and stay off the faces; where three do
       not fit, two; the leaves are thinned till the tracks stay apart (two hair lines then one), and only on a wall
       too thin even for hair lines do the tracks stand past its faces -- the snake never merges into one bar (R60).
     - The texture of the leaves, one a door, by `SLIDE_TEX_W`: an outline; an outline filled grey (140-215); filled
       with the ink; one hair line (a glazed leaf); two hair lines (glass in a thin frame, no ends drawn). The hair
       lines in the windows' ink, 1 px; the leaves of the first three 0.15-0.45 of the thickness (1.5 px at least);
       two hair lines 2-4 px apart.
     - The stile: `SLIDE_STILE` of the hair-line doors that are no wardrobe are one line from jamb to jamb with an
       outlined box in the middle, `SLIDE_BOX` of the thickness across (3 px at least) and as long.
     - The jambs: ~~in `SLIDE_JAMB_BOX` of the hair-line doors an outlined box at each end, `SLIDE_BOX` across and
       along~~; in `SLIDE_JAMB_BOX` of the sliding doors that are no wardrobe, of any texture, a white square outlined
       in the snake's ink at each end, `SLIDE_JAMB_SIZE` of the thickness a side, the snake running between them
       (the author, 2026-12-08, on `example5`: "at the edges of the snake there may be not the wall at once but such
       white squares"; there both sliders, outlined leaves, stand between squares of about 0.9 of the wall's
       thickness); else, as for every sliding door, the jamb lines across the wall in 0.6. The squares lie in the
       gap ~~and so in the label (R64)~~, outside the label (R67).
     - ~~The frame (the author, 2026-12-08, on the Master Suite door of the same plan, found half as a window: "there
       may also be frames around the snakes; it must be in the synthetic set so that it is not confused with a
       window"): in `SLIDE_FRAME` of the sliding doors both faces are drawn across the gap as lines from jamb to
       jamb, the hair lines' ink, as the faces of a window (R45, `P_WIN_RIMS`), the snake inside; unlabelled, as a
       window's faces are. What tells the two apart inside the same frame: lines whole from jamb to jamb (a window)
       or the snake.~~ Withdrawn the same day (the author, on `v77` e110, the frame not keeping the snakes from
       being read as windows: "there are no snakes in frames, full stop"): a sliding door is never drawn in a frame;
       what stands in a frame is a window (R45). `SLIDE_FRAME` 0.
       The editor's objection, recorded: the faces across the gap belong to the wall and are drawn around real
       glazed sliding doors too (a balcony door); the author's call stands.
     - The pale frame (the author, the same day, on `example5` at `v77` e120, the patio door and a closet door
       found in part: "but in a pale frame, it turns out, they do occur"). On that plan both sliders stand between
       outlined white jamb boxes, the faces drawn across the gap at 197-225 on paper of 255, the leaves' outlines
       at 90-162. So a frame around a snake is drawn again in `SLIDE_FRAME` of the sliding doors, but only pale:
       its lines `SLIDE_FRAME_PALE` levels under the paper of the gap and at least `SLIDE_FRAME_GAP` levels lighter
       than the lightest line of the snake; where the snake is too light for that, no frame. A frame in the
       windows' ink (R45, `P_WIN_RIMS`) stays a window's alone.
     - ~~The label as R58: the leaves (a hair line 1 px), the stile and the jamb boxes, each with `SLIDE_MARGIN` 1 px a
       side across, joined where they overlap along the wall -- one stepped strip from jamb to jamb.~~ The label: ~~the
       gap, face to face, jamb to jamb (R64)~~ the snake's band, from jamb square to jamb square (R67).
     - Not a window: a window is 2-4 lines whole from jamb to jamb (R45); lines broken and overlapping in the
       middle, or one line with a stile, are a sliding door. Not the stick of R56: that lies at a face, with no stile
       and no break.
     - The look-alikes of R24 and R51 are drawn by the same code (their snakes and textures too), unlabelled.

![rule 61 crops](../images/rule_61.png)

*R61, crops of the generator: sliding doors: snakes of leaves. Labels: sliding doors blue.*

R64. A sliding door is labelled as its gap (the author, 2026-12-08, on the crooked green strips the net gives for
     sliding doors: "it seems to me the labelling along the contour of the snake was a mistake. We must tell the
     mask that the object is rectangular (a possible pale frame confirms it), and yet inside it is exactly a snake
     of different types ... the approaches of the windows are not universal"; then: "and it is not just
     rectangular, it sits in the opening, as the window does"). R58 took the way of the windows (R45): a window's
     lines fill its band, the band is the window; a sliding door's leaves do not fill the gap -- the gap is the
     door, the snake only tells how it is closed, as a wall's hatching is not labelled line by line. The label of
     R58 was a stepped strip a few pixels wide along a long gap: the mask head (28 x 28 over the box, about 0.3 px a
     cell across such a box) cannot hold its steps and draws a thin bent line; the paper between the tracks was
     background inside the door. Measured: 49 sliding doors on 110 pool plans with the gap as the label (`v72`), 40
     with the leaves (`v75`).
     - ~~The label of `door-s` is the rectangle of its gap: along the wall from jamb to jamb, across it from face to
       face -- as an opening's (`opening`), the jamb boxes and the pale frame (R61) inside it.~~ Replaced by R67
       (2026-12-08): the rectangle of the snake's band, from jamb square to jamb square.
     - Not changed: how a sliding door is drawn (R60-R63, the snakes, textures, stile, jamb boxes, the pale frame);
       the windows (R45: the band of their lines); the look-alikes of R24 and R51 stay unlabelled.

![rule 64 crops](../images/rule_64.png)

*R64, crops of the generator: sliding doors labelled as their gap. Labels: sliding doors blue.*

R67. A sliding door is labelled as the band of its snake (the author, 2026-12-08, on the three-storey block of the
     viewer's pool at `v82` e140, a sliding door found in a balcony window where there is none: "maybe we should not
     take the whole opening in the synthetic set, but only the rectangle of the slider itself"). There a deep gap
     in the outer wall holds two thin lines at its inner face with a mullion box in the middle, the rest of the gap
     empty, a balcony outlined outside: a window (R45, R48). Since R64 the two gap classes were labelled unlike: a
     window as the band of its lines (R45), a sliding door as the whole gap, face to face. So the shape of the label
     told the classes apart as well as what is drawn: a gap mostly empty with a few lines in it fitted the sliding
     door's label better than the window's band.
     - The label of `door-s`: along the wall from jamb to jamb, between the jamb squares when drawn (R61), across it
       the band the snake takes -- from the outer edge of one outer track to that of the other (the stile's box on a
       one-line door) -- plus `WIN_MARGIN` a side, never past the faces. A rectangle, as R64 wants, not the stepped
       strip of R58.
     - The window and the sliding door are both labelled as the band of what is drawn in the gap; what tells them
       apart is only the drawing: lines whole from jamb to jamb, or the snake. The jamb squares and the pale frame
       (R61) lie in the gap and outside the label, as a window's faces and frame blocks do.
     - Not changed: how a sliding door is drawn (R60-R63); the opening (its gap, R64); the glued sliders of R51 (the
       strip laid against the face, which is the snake's band already); the look-alikes (R24, R65), unlabelled.

![rule 67 crops](../images/rule_67.png)

*R67, crops of the generator: sliding doors labelled as the band of the snake. Labels: sliding doors blue.*


## As drawn by the generator

| rule | how the generator does it | state |
|---|---|---|
| R61 | `draw_sliding()`: style 0 (no wardrobe) or 3 (wardrobe, the label ROBE / LINEN beside it) -- n leaves by `SLIDE_N_W` (2-4 for a wardrobe), the overlap `SLIDE_OVER`, two tracks or three (`SLIDE_TRACK3`, 3 leaves or more, where they fit), the texture by `SLIDE_TEX_W`; a hair-line door that is no wardrobe: `SLIDE_STILE` one line with the stile box, `SLIDE_JAMB_BOX` the jamb boxes; `SLIDE_FRAME` the faces across the gap last, unlabelled; every leaf kept with its own thickness in `wl.slide` for `sliding_label()` (a leaf `(s0, s1, q, lt)`); the look-alikes of R24 and R51 call it with style 0 | done; no data built by it |
| R60 | the choice of style 2 removed from the cuts (`place_openings()`, the closet fronts), `glued_doors()` and the strips of R24: style 0 | done; no data built by it |
| R64 | `annotate()`: a `door-s` labelled as `seg_rect()` of its gap, face to face, jamb to jamb, as an `opening` (`sliding_label()`, `SLIDE_MARGIN` and the leaves kept in `wl.slide` removed) | done; the label replaced by R67 |
| ~~R58~~ | withdrawn by R64; was: `draw_sliding()` keeps its leaves in `wl.slide[(a, b)]` (the leaf thickness and the leaves along and across); `sliding_label()` in `annotate()` rasterises the leaves, each widened by `SLIDE_MARGIN` across, and the bands of their overlaps in the wall's frame at 4 samples a px and takes the outer contour back to the sheet; the whole gap while no leaves are drawn yet (before `render()`) |
| R67 | `draw_sliding()` returns the snake's rectangle (along: between the jamb squares; across: the outer edges of the outer tracks, or the stile's box), `render()` keeps it in `wl.slide[(a, b)]`; `annotate()` labels a `door-s` as it plus `WIN_MARGIN` across, never past the faces (the whole gap while nothing is drawn yet) | done; no data built by it |
