# 0046. Anti-sliders: the sliding doors found where there are none, collected

- Status: proposed by the author, 2026-12-17. 2026-12-18: the leaves on a face withdrawn from the generator (below);
  not in a build yet. Not closed: suspects 1-5 not measured on a built set; which of them to cut not decided; the
  negatives of the hair line (below) not placed. Every sliding door found where there is none goes into this
  collection.
  2026-12-20: case 1 on all four D1 gaps of its plan on v156 e090 (below).
- Date: 2026-12-17

## The collection

**1. An empty gap with a letter.** v101.23 e050 on a pool plan (a three-bedroom single-floor plan, 1200 x 1091): the gap in the wall between the two
bedrooms holds nothing but its door mark, the letter `D1`, in the middle of the gap -- no leaf, no line, no swing.
The network puts a sliding door (`door-s`) there. The other `D1` gaps of the same plan, with their swings drawn, are
found as doors or not at all; none of them is a sliding door.

![v101.23 e050 on the three-bedroom plan: the gap with D1 between the bedrooms found as a sliding door (green)](img/0046-d1-gap-2_png-v101.23-e050.webp)

An empty gap with a letter is no rarity in the generator: since 2026-12-17 an empty gap holds only text and
watermarks ([0040](0040-dark-dashes-are-walls-chopped-by-empty-passages.md)), unlabelled. So the network sees both
an empty gap with text labelled as nothing and, by its answer, something labelled `door-s` that looks to it the same.

**2. A window of an outer wall.** v101.23 e080 on the pool plan of a three-storey house of flats (1755 x 1202, grey
walls, windows of two pale lines in the outer walls). One window of the right outer wall, beside a living room, is
taken for a sliding door; the network finds 8 windows and that one `door-s`, in a place where no sliding door
stands -- an outer wall between a room and the street. The plan's other windows of the same look are found as
windows or not at all.

![v101.23 e080 on the house of flats: a window of the right outer wall found as a sliding door (green)](img/0046-outer-window-flats-v101.23-e080.webp)

**3. A garage door.** v101.23 e130 on the pool plan `2_x0.5.jpg` (a photographed ground floor, 968 x 968): the front of
the three-car garage -- a single thin line across the wide opening between the garage's piers -- found as a sliding
door. A garage door is no sliding door of the classes here.

![v101.23 e130 on 2_x0.5.jpg: the garage front found as a sliding door (green, lower right)](img/0048-openings-everywhere-2_x0.5-v101.23-e130.webp)

The author: someone teaches it that a sliding door may have no lines; and the sliding doors go where they have no
place. Perhaps fewer pale doors should be drawn, ones the augmentation turns into nothing.

**4. In the middle of the plan.** v101.23 e140 on the plan of case 1 (`2_png`, 640 x 640): a sliding door found at
the end of a short piece of wall standing free in the middle of the plan, where the drawing has none.

![v101.23 e140 on 2_png: a sliding door (green) at the end of a free piece of wall in the middle of the plan](img/0046-slider-mid-plan-2_png-v101.23-e140.webp)

What the four have in common: a gap, or a stretch of a wall, holding a single thin line or nothing at all -- a
letter, two pale lines, one hair line -- read as a sliding door.

## Suspects (to be measured, none yet)

1. **Pale leaves washed out by the augmentation.** The leaves of a sliding door are drawn as an outline in grey in
   0.41 of the doors (`SLIDE_TEX_W`), the thin leaf slid open (subtype `slid`, 0.15 of the plans) in a grey of
   120-200 (`SLIDE_SLID_GREY`). The augmentation (darkening, blur, contrast, dust, the sheet's scale) can bring such a
   leaf near the paper; the label stays over a gap that holds nothing to be seen.
2. **Open stretches under the label.** The pocket (`SLIDE_POCKET_OUT`: its leaf over 0.5-0.85 of the gap) and the
   thin leaf slid open (`SLIDE_SLID_RUN`: over 0.5-0.85) leave 15-50% of the gap as bare paper, all of it inside the
   `door-s` label.
3. **Text over a sliding door.** If room names and door marks may stand in a slider's gap, the label teaches a letter
   in a gap as part of a sliding door.
4. **Sliders in outer walls -- the most of them.** `FILL_W` (tools/training/generator/common/order.py, step 5 of the plan) fills a gap of
   an outer wall that is no window with a sliding door in 0.57 of the cases (a door 0.28, a double door 0.15), an
   inner one in 0.26. So the outer walls carry more sliders than doors, and a gap of pale lines in an outer wall is,
   to the network, as likely a slider as a window. On the real plans a sliding door in an outer wall is a balcony or
   terrace door, and rare. Where the generator's sliders stand (outer or inner walls) is to be counted on a built
   set.
5. **Pale leaves like a pale window.** A grey outline leaf (suspect 1), washed paler by the augmentation, is two
   pale parallel lines across the gap -- the window of that plan. The same picture under two labels.

## The leaves on a face withdrawn, 2026-12-18

Case 1 again on v101.26 e200, on two gaps of the plan now: the two `D1` gaps between the bedrooms and the living room,
both empty but for their mark, both found as sliding doors.

![v101.26 e200 on the three-bedroom plan: two empty D1 gaps found as sliding doors (green)](img/0046-d1-gaps-v101.26-e200.webp)

The table of the slider brushes (`tools/training/generator/doors/slide_brushes.py`) drawn and looked through brush by brush, wall by wall, at
the palest and the darkest fill: no brush against the spec. But one brush is this picture by its own rule: the leaves
on a face. Its gap is empty -- the leaves hang beside the wall, along a face -- and it was the only sliding door of a
thin wall (under 7 px at the network's input), so every slider of a thin partition taught "an empty gap with
something thin beside it is a sliding door"; the plan's empty gap with `D1` beside it is that. The author: withdraw
it. A thin wall under 7 px takes no sliding door now; from 7 px the pocket, whose leaf stands in the gap.

## Case 1 on every D1 gap, 2026-12-20

v156 e090, on the same three-bedroom plan (the build of the windows from pictures, after the rollback to v101.35):
every one of its four empty `D1` gaps -- the three between the bedrooms, the kitchen and the living room, and the one
of the master bedroom -- is found as a sliding door (green). Before, two of them (v101.26 e200). The windows of the
plan are found on every outer wall, so the sliders are no window read wrong: the empty gap with its letter alone.

![v156 e090 on the three-bedroom plan: all four empty D1 gaps found as sliding doors (green)](img/0046-d1-gaps-v156-e090.webp)

## Decision (proposed)

Nothing changed before the measure. On a built set, for every `door-s` label: whether its wall is outer or inner;
the ink of its gap in the scene as the
network sees it (after the augmentation) against the paper, and the share of the gap that is bare paper. A slider
whose gap reads as empty is the culprit's evidence; the rule then cuts what produces it -- fewer pale leaves, a
least contrast checked after the augmentation, or the label kept to the leaves' run.

The pool plans themselves are not copied into this repository (third parties' drawings); they are named in the viewer's pool.

## The author's direction, 2026-12-17: no slider near a hair line in a gap

Nothing labelled may be close to a single hair line across a gap (a garage front, a threshold, the thin line of a
doorway): none of these is a sliding door (nor an opening, [0048](0048-openings-and-sliders-back-made-it-worse.md)).
Most likely by many negatives: hair lines and the like across gaps, unlabelled. To settle before the code: where the
negatives stand, since an empty gap holds nothing but text since
[0040](0040-dark-dashes-are-walls-chopped-by-empty-passages.md); and the sliders' leaves kept far from a hair line at
the network's input, after the augmentation (suspects 1 and 5).
