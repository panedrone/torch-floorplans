# 0018. A sheet with a hatched or a hollow pillar is not augmented

- Status: superseded the same day (2026-12-06) by R42 of [0006](0006-synthetic-set.md): the author does not take
  these pieces out of the augmentation, he stops drawing them (no hollow walls, no hatched pillars). The pass rule
  described below was written, checked on a trial pass and removed before any run; `tools/augment_set.py` has
  nothing of it. Kept for its measurement and for the variant it was.
- Date: 2026-12-06
- The steps and the recipe of the augmentation: [0008](0008-augmentation-recipe.md) (S0, the clean image). The
  problem it was found on: [0017](0017-office-pseudo-pillars.md).

## Context

The office plan of 0017: twelve light squares with nothing inside are pillars to the model, and R41 of
[0006](0006-synthetic-set.md) did not change that (`v61` e030: 12 of 12). The author, looking at it: "For the
pillars the augmentation is not desirable at all. There is a risk that we drift into the area of noise and label
it."

Measured on data v61 (2000 sheets as drawn, at the model's size as the pass loads them -- 2414 of the 4000 sheets
are larger than 1024 px and are shrunk, 0014; 4000 scenes of its pass): the wall pieces of a pillar's size (sides
7-26 px, the longer at most 1.5 of the shorter), by the style of their wall; the tone is the mean inside the label,
the paper is taken around it.

| style | pieces: as drawn, after | under 40 levels from the paper: as drawn -> after the pass |
|---|---|---|
| solid | 1055, 1956 | 1.2% -> 2.4% |
| grey | 927, 1887 | 2.0% -> 6.2% |
| grey-framed | 924, 1826 | 1.3% -> 4.9% |
| hatched | 975, 1851 | 21.5% -> 29.4% |
| hollow | 9, 23 | 0 of 9 -> 4 of 23 |

A solid or a grey pillar stays far from the paper. A hatched one is light already as drawn -- a few thin strokes on
the paper: at the model's size 79% have a mean tone of 170 and more, and one in five is within 40 levels of the
paper -- and the pass pushes more of them there: almost a third. (The share that is light and flat, no hatch left,
is 1.8% as drawn and 4.8% after the pass, but it jumps between samples -- 1.5% to 3.5% as drawn -- and proves
nothing alone.) Such a piece keeps its label, so the pass labels a pale blob -- the picture of the office mark --
as a wall. A hollow piece is an outline only; the few there are point the same way.

## Decision

The author: "So the hatched pillars are taken out of the augmentation." -- "And the hollow ones too."

A sheet that holds a wall piece of a pillar's size in the hatched or the hollow style goes through the pass as
drawn: S0 of 0008 with a share of 1 for that sheet, every other step skipped.

- "Of a pillar's size": the smallest rectangle around the label has both sides at most `FRAGILE_SIDE` 26 px on the
  scene and the longer at most `FRAGILE_ASPECT` 1.5 of the shorter -- the pieces that were measured. Not the
  generator's pillar flag: pillars are never hollow (0006 R38), so the hollow pieces are short stubs of a wall, and a
  stub and a pillar are the same picture to the model.
- The styles: `FRAGILE_STYLES` hatched, hollow. Hollow-piers is not among them: its small pieces are the filled
  piers (3% light, none next to the paper).
- It is a rule of the pass, not a share of the recipe: no key in `augment.json`, the constants are in
  `tools/augment_set.py` and `pass.json` records them (`"fragile"`). `train.py` without `--pre` (scenes made during
  the training, not used since 0012) is not brought to it.

## Rejected

- **Only the pixel steps skipped, the turn and the mirror kept.** Which step takes the hatch away was not measured;
  the turn resamples the sheet and smears a 3 px hatch too. The clean image is a step that exists already.
- **The label dropped where the piece went pale.** It would teach that a hatched pillar is background; the author's
  call is the opposite: the pillar stays a pillar, it is the damage that is not made.
- **The piece pasted back as drawn onto the spoiled sheet.** A crisp square on a darkened, noisy sheet is a picture
  no real plan has, and a cue of its own.
- **Left as it is, counting on R41.** R41 was the run before; it failed its test (0017).

## Consequences

- Of the 4000 sheets of data v61, 1075 (27%) are always as drawn; with `p_clean` 0.4 on the rest the share of
  scenes as drawn goes from 0.40 to 0.56.
- Hatched walls are spoiled far more rarely: 975 of the 1259 sheets with a hatched wall hold such a piece, so only
  284 of them still meet bad light, grey paper and the turn. A photographed plan with hatched walls is the case to
  look at by eye after the run. Hollow walls: 122 of 278 sheets are left as drawn.
- Checked on a trial pass with the rule (8 epochs, 2544 scenes, outside the repository): all 665 scenes with such
  a piece are their sheets at the model's size, to the pixel; 56% of the scenes are as drawn; the hatched pieces
  within 40 levels of the paper are 22.6%, as drawn (21.5%). `tests/test_augment_fragile.py`: which sheets count.
- What the rule does not touch: a hatched pillar is pale as drawn in one case of five, and shrinking a large sheet
  to the model's size makes it paler (a mean tone of 170 and more: 58% at the sheet's size, 79% at the model's).
  That is the drawing and 0014, not the augmentation.
