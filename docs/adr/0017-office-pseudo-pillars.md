# 0017. The office pseudo-pillars: an open problem

- Status: open (2026-12-06). Not solved by seven data versions (`v55`-`v60`, rules R34-R39 of
  [0006](0006-synthetic-set.md)); the outside look is done (the last section): the model decides by the patch alone,
  by the absolute tone and the outline, and the data overlaps there. R41 was accepted by the author, built as data v61 and failed its test at e030 (the
  last section): 12 of 12. Not closed: the cause is still not found; the author's next step is R42 of 0006 (no hollow
  walls, no hatched pillars; [0018](0018-fragile-pillars-not-augmented.md) was its first form), data v62, trained
  to e050: fewer office boxes while only the heads train (3-5 of 12), back to 9-11 from e040 (the last section);
  after it the author gave up hatched walls altogether (0006 R43; data v63, `v62` stopped at e106 for it): `v63` has 0, 0, 1 and 3 of the 12 office boxes at e010, e020,
  e030 and e040 (the last section) -- far fewer than any run before, but growing as the trunk trains; not closed;
  the author's next step: the heads alone to epoch 40 ([0019](0019-heads-to-epoch-40.md)), run `v64` on the data of
  `v63`: 2 of 12 at e110, none at e190 (the last section) -- the first run with no office box at a late epoch; open
  until the next data (v65, 0006 R44) shows the same;
  a proposal waits for the author (marks of the pillar's own size, upright).
- Date: 2026-12-06

## The problem

One plan of the viewer pool, `commercial-building-eletrical-plan_2024-11-15_09_06_19.jpg` (an office: Meeting 1,
Meeting 2, Workspace, Kitchen; 800 x 600 px, so it goes into the model at its own pixels, in the black square of
[0014](0014-small-sheets-as-they-are.md)). In the room Meeting 1 there are twelve small marks of an electrical
layout, two rows of six: light-yellow squares with a thin outline, a light ring inside and short dark strokes on the
corners (a symbol "circle with whiskers"). In grey they are about 11 px, filled 185-210, outlined 140-170 (hardly
darker than the fill), the ring lighter, the corner strokes 110-145. The walls of the plan are solid black.

Every checkpoint of the project puts a wall box (a pillar) on each of them, with a high score. The author's
condition (2026-12-06): "we cannot move on until, in the first epochs already, we see the round yellow pillars
vanish from the picture with the ficuses. And why, by the way, do the same ficuses vanish perfectly and the pillars
do not?"

The twelve marks, in pixels of the 800 x 600 sheet (centre x, y):
`(98,81) (58,82) (146,82) (193,82) (235,82) (276,85) (59,131) (99,131) (146,132) (192,135) (235,135) (277,134)`.
Two more objects of the same plan are used as a check: small squares crossed by two thin diagonals, at `(77,224)`
and about `(263,348)`.

![The office plan; v60 e010; v60 e030; the shipped weights (v41d2 e200). Walls ochre, windows blue, doors orange.](img/0017-office-predictions.png)

## What was tried

Every step is a rule of [0006](0006-synthetic-set.md), a new data version built by it (4000 + 300 synthetic plans,
nothing real: R29), and a run from the COCO weights, grey, 200 epochs of 318 scenes, the schedule of
[0015](0015-no-all-stage.md) (the heads only up to epoch 20, then stage `4+` of the backbone with them). What the author saw:

| data / run | the change | the office marks |
|---|---|---|
| `v54` e060 | (the black square of 0014, no marks yet) | a pillar box on each of the 12 |
| `v55` e030 | R34: small marks, unlabelled -- round, triangular, six-sided marks, and squares / rectangles / diamonds with a light fill (170 or lighter, 40 over every wall tone), in grids, rows or scattered, in 0.4 of the plans | the same |
| `v56` e040 | R34 amended: a soft outline (10-60 darker than the fill) in half the groups, a ring and corner ticks among the inner details, marks in 0.6 of the plans | the same |
| `v57` | R34: marks in every plan, the first group always light-filled squares (never trained) | -- |
| `v58` e030-e070 | R35: every kind of look-alike in every plan; R36: half the plans clean white | the same |
| `v59` e010-e060 | R37: as many marks as labelled pillars in every plan, checked by the audit (`pillar_balance`), the training refuses a set that fails it; R38: every piece of wall in its group's look, no hollow pillars; R34: grey circles and ovals of 60-245, ovals | the same (12 of 12, 0.91-0.99) |
| `v60` e010-e030 | R39: a texture inside is background -- a texture in 0.8 of the mark groups of every shape (thin crosses weighted most), ink-filled squares crossed in white | the crossed squares: 0.52 at e010, gone from e020; the 12 marks: the same (12 of 12, 0.79-0.99 at e030) |
| shipped `v41d2` e200 | trained before all of the above | 11 of 12 |
| the models of the real set of 2024 | trained on real plans, labelled loosely (the set was dropped from training by R29) | never a box on them (the author: "and the most annoying, you know what? On the crookedly labelled 2024 set these 12 stools never were") |

On the way a fault of the inference path was found and fixed ([0014](0014-small-sheets-as-they-are.md),
Amendments): torchvision's ROI poolers kept a wrong scale after a small first image, and the viewer's server had
run the padded checkpoints stretched. With the fixed path the boxes are the same.

Rejected on the way, by the author:
- a filter after the prediction (drop small square walls): it would delete the real square pillars, which "on the
  contrary, matter"; and a finding of the debug loop ends as a rule of the generator, not a patch in Python;
- darker pillars than their walls (a first version of R37): "No, same as walls" -- a pillar is a wall in every rule;
- hollow pillars (R38): "we do not put hollow pillars".

## What was measured

**Ablation.** The 12 marks are replaced in the image (a 15 x 15 patch around each) and the plan is predicted again;
the number of the 12 places covered by a wall at a score of 0.5 or more:

| variant | v59 e010 | v59 e030 | v60 e030 |
|---|---|---|---|
| the original | 12 | 12 | 12 |
| a flat light square (every pixel under 245 set to 200: no outline, no ring, no strokes) | 12 | 12 | 12 |
| the corner strokes lifted to the outline tone | 12 | 12 | 12 |
| dark (every pixel under 245 set to 40) | 11 | 12 | 12 |
| one mark left, the other eleven white | 1 of 1 | 1 of 1 | 1 of 1 |
| the fill white (only the outline and the strokes) | 0 | 1 | 1 |
| a soft grey circle (fill 200, outline 150) | 0 | 0 | 0 |
| a grey circle with a dark outline | 0 | 0 | 0 |
| a square outline only (dark, 1 px) | 0 | 0 | 0 |
| blank | 0 | 0 | 0 |

![Row 1: original, fill white, flat light, no strokes, blank. Row 2: dark, one left, soft circle, dark-edged circle, square outline.](img/0017-ablation-variants.png)

So what makes a pillar for the model is **a small filled square, of any tone**. The inner details do not matter
(at 11 px the ring is a pixel or two of a slightly lighter grey), the neighbours do not matter (one alone is found),
the shape does (a circle is never found), the fill does (an empty outline is never found).

**The labelled twins.** The interior tone of the labelled pillars of data v59 (800 plans, 2101 pillars, the median
of the middle 40% of the box): 0-60: 560, 60-110: 56, 110-150: 501, 150-170: 277, 170-200: 408, 200-230: 136,
230-255: 163 (the last mostly hatched pillars, white between the strokes). A third of the labelled pillars are
lighter than 170 inside: the pillars of a grey wall group (`grey`, `grey-framed`, fill 110-190) and of a hatched
one. Their size: median 20 px, 10th percentile 9 px. Small light-grey squares with a thin outline, alone in a room,
labelled as walls:

![Left column: the office mark (x2). The rest: labelled pillars of data v59, interior 170-230, at most 18 px.](img/0017-light-pillars-vs-office.png)

**The marks of v60** next to the pillars of the same plans (the generator re-run with the same seeds; the crops of
plans 0 and 3 may be shifted by the sheet's own transform):

![Per plan: labelled pillars (green) and the unlabelled marks (red), at the sheet's pixels.](img/0017-v60-pillars-and-marks.jpg)

## Why it did not work

1. **The office mark has a labelled twin, the ficus has none.** In the synthetic set a small, flat, light-filled
   square with a thin outline is a pillar of a grey wall group about as often as it is a mark: R37 makes the
   counts equal on purpose. The box head sees a 7 x 7 pooled patch of a region of about 11 x 11 px; for that
   patch the two are the same picture.
2. **What tells them apart is the plan, not the patch.** By R38 a pillar has its walls' look: in a plan with black
   walls a pillar is black, a light square is a mark. The marks of R34 are lighter than every wall of their plan by
   40 levels. But that difference is relative to walls that may be a room away, and the augmentation (grey paper,
   camera light, [0008](0008-augmentation-recipe.md)) moves every tone of a sheet, so the absolute tone of the patch
   says little. A Mask R-CNN box head has no view of the plan's walls; the FPN features of an 11 px region carry
   some context, evidently not enough.
3. **R39's textures do not reach this mark.** They work where the texture is visible (the crossed squares went from
   0.52 to 0 by e020); the office mark's ring and strokes vanish at 11 px, and the ablation shows the model ignores
   them. R39 also made the untextured light squares among the marks rarer (0.8 of the groups now carry a texture).
4. **The same with the old weights.** `v41d2` (shipped, trained with no marks at all) finds 11 of 12: the error is not
   new, the marks never moved it.
5. **Real plans did not have it.** The models trained on the real set of 2024 never boxed these marks, though that
   set was labelled loosely. So the architecture and the input can tell the mark from a pillar; what teaches the
   error is the synthetic set -- most likely its light-filled pillars (point 1), which real plans have far more
   rarely than our grey wall groups give them, or the absence of the real clutter of electrical layouts around them.

## What is left

- **Grey walls 110-150** (proposed, waits for the author): the grey wall groups get a fill of 110-150 instead of
  110-190, and the marks keep 170 or lighter, so a flat square lighter than about 160 is never a pillar. Cost: real
  light-grey walls (150-190) might be lost; the ablation says a dark flat square stays a pillar, which is right for
  a black-wall plan.
- **Context into the box head**: a feature of the plan (e.g. the tone of its long walls) next to the pooled patch,
  or a larger context window for small regions.
- **Inference at a larger scale** for small sheets (the marks at 22 px instead of 11): the ring and strokes might
  then count; it conflicts with the black square of 0014, which shows a small sheet as it is.
- **Real negatives**: real plans are out of training since R29; a few labelled electrical layouts would be a
  departure from that, the author's call. Point 5 above says real data did not teach this error.
- **How often a light-filled pillar is real**: measure on the real plans of the viewer pool how many pillars are
  light-grey filled squares; if far fewer than the third of our set, the share of the grey wall groups among plans
  with pillars (or of light pillars) is the thing to change in 0006.

## The prompt for an outside look

```
You are looking at a Mask R-CNN floor-plan detector (torchvision maskrcnn_resnet50_fpn_v2, grey input, a small sheet
shown at its own pixels in a 1024 black square), trained on synthetic plans only, in the repository you are in.
Read first: docs/adr/0017-office-pseudo-pillars.md (the problem, everything tried, the measurements), then
docs/adr/0006-synthetic-set.md (the generator's rules; R16, R34-R39 are about pillars and marks), 0008 (the
augmentation), 0014 (the black square), 0015 (the schedule), and the code tools/synth_plans.py (small_marks(),
draw_wall_style(), _pick_wall_look()), tools/audit_synth.py, tools/augment.py, tools/train.py, tools/model.py.

The problem: on one 800 x 600 office plan twelve small light marks (11 px squares, fill 185-210, thin outline, solid
black walls elsewhere) are detected as pillars (class wall) at 0.8-0.99 by every checkpoint, after seven data
versions that added unlabelled look-alikes. An ablation shows that any small filled square of any tone is a pillar
for the model, a circle or an empty outline is not; a third of the labelled pillars in the data are light-grey
filled squares (grey wall groups). The older models trained on a loosely labelled real set never made this error,
so it is taught by the synthetic data, not forced by the architecture.

The rules of the project you must keep: the generator is described by ADR 0006 and only reproduces it (a change of
the generator is first a change of the ADR); no filter after the prediction that drops small square walls (real
square pillars matter); a pillar has its walls' look (no darker pillars, no hollow ones); as many unlabelled marks as
labelled pillars per plan; training on synthetic data only; Python only, no shell scripts; English in the project.

What I want from you: (1) your diagnosis -- do you agree with "Why it did not work" in ADR 0017, what did we miss;
(2) a ranked list of fixes with, for each, what it costs and how to test it in one run (the office marks are
checked at e030; the walls of the other plans must not get worse); (3) for the best one, the exact change: the ADR
text and the code. Do not start a training or a data build; propose. Measure what you can without a training (the
checkpoints in runs/, tools/probe_region.py, a re-run of the generator with a fixed seed).
```

## The outside look (2026-12-06)

Measured on the checkpoints of `v60` (e050, e060), on the processor, with one-off scripts (not kept in the
repository); no training and no data build.

### What was measured

**1. The model uses no context at all.** The 12 office marks, cut out with 15 x 15 px each and pasted elsewhere
(`v60` e060, walls at 0.5 or more):

| host | found as pillars |
|---|---|
| the office plan itself | 11 of 12 |
| an empty white sheet, no wall on it | 12 of 12 (mean score 0.99) |
| an empty sheet with a black frame / a grey 150 frame / a grey 200 frame | 11 / 12 / 12 |
| three synthetic validation sheets with dark walls (solid, hatched) | 12, 12, 12 |
| three synthetic sheets with grey-framed walls (156, 169, 174) | 3, 12, 12 |

The same on the model's own sheets: an unlabelled light square without a texture is called a wall as often in a
plan with dark walls (20.4% of 49) as in one with grey walls (22.2% of 45). "Lighter than every wall of its plan by
40 levels" (R34) and "a pillar has its walls' look" (R38) are true of the data and invisible to the model.

**2. What it decides by: the tone and the outline of the patch.** The 12 marks replaced by an 11 px square, the fill
swept (`v60` e060, of 12):

| fill | soft outline (fill - 40) | no outline | ink outline (30) |
|---|---|---|---|
| 110-180 | 12 | 12 | 12 |
| 190 | 12 | 12 | 9 |
| 200 | 12 | 12 | 6 |
| 210 | 12 | 12 | 3 |
| 220 | 10 | 12 | 2 |
| 230 | 5 | 12 | 0 |
| 245 | 0 | 8 | 0 |

With an ink outline the border is at 200, where R34 and the grey walls (110-190) put it. With a soft outline it is
at 225. **Without an outline a square is a pillar at any tone**: a mark is always drawn with an outline, so a flat
square with none exists in the data only as a pillar of a `grey` group. The office mark's outline is 15-70 levels
darker than its fill and one pixel wide; after its JPEG it is hardly an outline. A cross inside: 0 of 12 (R39 works
where the texture is seen); a square drawn the generator's way with a soft outline and nothing inside: 12 of 12.

**3. The model cannot tell them apart on its own sheets either.** 300 validation sheets of data v60 (as generated,
the generator re-run with a log of every mark: 761 marks; `v60` e050):

| unlabelled mark | n | called a wall |
|---|---|---|
| light square, nothing inside, soft outline, fill 170-229 | 32 | 50% |
| light square, nothing inside, soft outline, fill 230-245 | 19 | 0% |
| light square, nothing inside, dark outline, fill 170-229 | 30 | 13% |
| light square with a texture | 446 | 11% |
| ink square with a white texture (R39) | 37 | 41% |
| round, any fill | 85 | 0% |

| labelled free-standing pillar | n | found |
|---|---|---|
| solid | 114 | 99% |
| grey-framed | 108 | 88% |
| grey | 115 | 83% |
| hatched | 135 | 64% |
| (attached to a wall, any style) | 289 | 92-100% |

Half of the office's twins are called walls in the model's own domain, and one free grey pillar in six is lost: a
coin in the zone where the two populations overlap, not a failure to carry the lesson over to a real plan.

**4. The counts behind the coin.** The wall style is drawn equally from five, and a group with a pillar is never
hollow (R38), so half of the plans with pillars have grey walls: of 472 free pillars 223 (47%) are grey or
grey-framed, 114 (24%) solid. The office's twin -- a light square with a soft outline and nothing inside -- is 51
of 761 marks (7%): R39 put a texture into 0.8 of the groups. Four labelled look-alikes to one unlabelled, in tones
that overlap (pillars 110-190, marks from 170).

### The diagnosis

"Why it did not work" stands in its points 1, 3, 4 and 5; point 2 is too mild and two things were missed.

- Point 2 says the context is "evidently not enough". It is none (measurement 1). Every rule that separates a
  pillar from a mark by the plan (R34's 40 levels over the plan's walls, R38, the balance of R37 a plan) gives the
  box head nothing to learn from. A rule works only when the difference is inside the patch: R39's cross did (gone
  by e020), a circle did, an empty outline did.
- Missed: **the two ranges overlap by design**. Grey pillars go up to 190, marks start at 170; in between the
  patch is the same picture with two labels, and the prior there is the pillar's, four to one.
- Missed: **a mark is never drawn without an outline**, so the ablation's "flat light square: 12 of 12" was read as
  "any filled square is a pillar", while it also said "a square with no outline is in the data only as a pillar".
  The office mark, after JPEG, is the nearest thing to that.
- R39 made this case rarer among the negatives (plain light squares from most of the square groups to 0.2 of
  them), and probably costs the free hatched pillars (64% found): a hatch of a few strokes in a 10-20 px square is a
  texture like the marks' own. R40's pitch helps there; to be measured after the next run.
- Why the real set of 2024 did not teach it: real plans hardly have free-standing pillars in a light flat grey
  with no outline, and are full of small light symbols. The prior was the other way round.

### The fixes, ranked

1. **R41 (below): the gap in the patch, not in the plan.** A wall group that holds a free-standing pillar is never
   lighter than 150 (the group's look is limited, as R38 limits it to non-hollow; the pillar keeps its walls'
   look); marks stay at 170 and lighter; a share of the light squares has no outline; the first group of marks has
   nothing inside in half of the plans. Cost: a real free-standing pillar in a flat grey lighter than about 160 will
   not be found (its walls will: long walls are not small squares; attached pillars and light-grey walls of plans
   without free pillars stay in the data). One data version and one run.
2. **Grey walls 110-150 everywhere** (the proposal already waiting for the author): the same gap by a simpler rule;
   costs more -- light-grey walls (150-190) leave the training set altogether. The fallback if 1 leaks.
3. **The styles of the plans with free pillars** (solid more often than one in four): moves the prior, leaves the
   overlap; alone it turns 0.9 into a coin, not into 0. Worth doing only with 1 or 2, as a separate change.
4. **Context into the box head** (a descriptor of the plan's walls next to the pooled patch, or a second pooling of
   a much larger window): the only way to make "a pillar has its walls' look" learnable. Not torchvision's model
   any more, several runs to find out; the measurement says the present model carries nothing to start from.
5. Not proposed: a filter after the prediction (the author's rule); a larger scale at inference (against 0014); real
   negatives (against R29).

**The test of 1 in one run** (data v61 = R40 + R41, the usual run, looked at e030): the 12 office marks (expected:
none at 0.5); the sweep of measurement 2 (the border of the soft and of the no-outline columns under 165); the
tables of measurement 3 on the new validation set (light squares with nothing inside under 5%, free grey pillars
found more often than 83-88%, not less; solid and attached unchanged); the other plans of the viewer by eye, the
thin walls of 0014 first.

### R41 as proposed (accepted the same day: now R41 of 0006, in the generator)

The text for [0006](0006-synthetic-set.md), after R40:

> R41. A pillar and a mark differ inside their own outline (the author's office plan, [0017](0017-office-pseudo-pillars.md):
> the model decides by the patch -- the office marks are pillars to it on an empty sheet too -- so a difference
> that lives in the plan, "lighter than its walls by 40 levels", teaches it nothing). Three things, all seen in an
> 11 px patch:
> - a wall group that holds a free-standing pillar (R16, the single pillars), when drawn grey or grey-framed, takes
>   its tone from 110-150 (`GREY_FREE_PILLAR_MAX`); the pillar keeps its walls' look (R38), it is the group that is
>   not drawn lighter, as it is not drawn hollow. The other grey groups keep 110-190. A light fill (170 and lighter,
>   R34) is then never a free pillar's;
> - `MARK_NO_OUTLINE` of the light-filled square groups are drawn with no outline: a flat light square, which so
>   far existed only as a pillar of a grey group;
> - in `MARK_PLAIN_FIRST` of the plans the first group of marks (the light squares, R34) has nothing inside: R39's
>   textures stay in the other groups, but the plain light square is what the office has.

The recipe rows: `GREY_FREE_PILLAR_MAX` 150, `MARK_NO_OUTLINE` 0.3, `MARK_PLAIN_FIRST` 0.5 (and the same three in
`ROWS` of `tests/test_synth_invariants.py`).

The code, `tools/synth_plans.py`:

```diff
 MARK_INK_SQUARE = 0.25  # R39: share of the square groups after the first filled with the ink, textured in white
+GREY_FREE_PILLAR_MAX = 150  # R41: the lightest grey of a wall group that holds a free-standing pillar (else 190)
+MARK_NO_OUTLINE = 0.3  # R41: share of the light-filled square groups drawn with no outline at all
+MARK_PLAIN_FIRST = 0.5  # R41: share of the plans whose first group of marks (light squares) has no texture inside
@@ render()
-    tones = [rnd.randint(110, 190) if st in ("grey", "grey-framed") else None for _, st in parts]
+    def grey_max(k):  # R41: a group with a free-standing pillar is never lighter than GREY_FREE_PILLAR_MAX
+        outer = None if len(parts) == 1 else k == 0
+        free = any(w.pillar and w.blocked != [(-1e9, 1e9)] and (outer is None or w.outer == outer) for w in walls)
+        return GREY_FREE_PILLAR_MAX if free else 190
+
+    tones = [rnd.randint(110, grey_max(k)) if st in ("grey", "grey-framed") else None
+             for k, (_, st) in enumerate(parts)]
@@ small_marks()
+    plain_first = rnd.random() < MARK_PLAIN_FIRST  # R41: the light squares of the first group with nothing inside
     for group in range(40):  # three groups, then single marks where a group no longer fits (R37: all n placed)
@@
                   if ink_square or rnd.random() < MARK_TEXTURE else None)  # R39: a texture inside is background
+        if group == 0 and plain_first:
+            detail = None  # R41
+        no_outline = square and fill is not None and rnd.random() < MARK_NO_OUTLINE  # R41: a flat light square
@@
-                cv2.polylines(img, [q], True, ink if filled else line_ink, 1, cv2.LINE_AA)
+                if not no_outline:
+                    cv2.polylines(img, [q], True, ink if filled else line_ink, 1, cv2.LINE_AA)
```

(`blocked == [(-1e9, 1e9)]` is how the generator already marks a pier piece, a pillar attached to its wall.)

Checked on a copy of the generator, outside the repository: 300 plans pass the audit (`pillar_balance` 0); in 150
plans the 27 grey groups with a free pillar have tones up to 150, the 67 others up to 190; of 390 marks the light
squares with nothing inside are 47%, those with no outline 23%. What it does to the model is a prediction from
measurement 2 (the border follows the data), not a result: no run was made.

## After R41: run `v61` (2026-12-06)

Data v61 (R40 + R41), run `r50v2_1024_v61`, checked at e010, e020 and e030 with the same one-off scripts.

- **The 12 office marks: 12 of 12** at every one of the three (scores 0.91-0.98 at e030). The test is failed. The
  crossed squares are gone by e030.
- **The sweep** (of 12, e030; in brackets `v60` e060):

  | fill | soft outline | no outline | ink outline |
  |---|---|---|---|
  | 190 | 10 (12) | 12 (12) | 4 (9) |
  | 200 | 6 (12) | 12 (12) | 4 (6) |
  | 210 | 4 (12) | 12 (12) | 2 (3) |
  | 220 | 1 (10) | 11 (12) | 1 (2) |
  | 230 | 0 (5) | 5 (12) | 1 (0) |
  | 245 | 0 (0) | 0 (8) | 0 (0) |

  The border moved (soft outline from about 225 to 200; no outline from "a pillar at any tone" to about 230), far
  from the 165 that R41 was to give.
- **Not the row.** One mark alone on an empty white sheet is a pillar (0.97-0.99); twelve scattered at random: 12.
- **Its own validation sheets** (120 of data v61, e030). Free pillars found: solid 100% (60), grey-framed 90% (40),
  grey 83% (36), hatched 73% of the light ones (37) and 27% of the mid-tone ones (11). Marks called a wall: light
  squares with nothing inside 10-14% with an outline (68), 20% without (46); the three upright ones of a pillar's
  size without an outline and under 200 are all called walls (0.5-0.85), the diamonds never.

What the count behind R41 missed:

- **The office mark is not a flat square.** Its pixels are an 11 px blob, 175-225 inside and uneven, with darker
  specks (125-160) at the corners and no clean outline. Its twin among the labels is as much a hatched pillar as a
  grey one: a hatched piece of a pillar's size is light as drawn (a mean tone of 170 and more in 79% at the model's
  size), and the pass takes its strokes away ([0018](0018-fragile-pillars-not-augmented.md): next to the paper's
  tone 22% -> 29%).
- **The exact twin is rare among the marks.** "47% of the marks are light squares with nothing inside" counted
  every size and turn. A mark is 0.6-2.2 of a wall's thickness (a median of 22 px on the validation sheets against
  the office's 11), a third of the square groups are diamonds, half of the fills are lighter than 210. Upright, of
  a pillar's size, 180-215: a handful in 120 sheets -- about as many as the pale labelled pieces the pass makes.

The author on these numbers: "For the pillars the augmentation is not desirable at all. There is a risk that we
drift into the area of noise and label it" -- first the pass rule of 0018, then, the same day, instead of it:
hatched pillars and hollow walls are not drawn at all (0006 R42). Waiting for the author: the first group of
marks in the pillar's own size and upright, so that the exact twin is common (a rule of 0006, not written).

## After R42: run `v62` (2026-12-06)

Data v62 (R42: no hollow walls, no hatched pillars, no tilted hatched walls), run `r50v2_1024_v62`, the office plan
in the author's viewer, the marks boxed as walls of the 12:

| e010 | e020 | e030 | e040 | e050 |
|---|---|---|---|---|
| 5 | 3 | 5 | 11 | 9 |

The first version where the count is under 11 at all (`v61`: 12 at e010, e020 and e030), so R42 took part of the
teaching away. But the low counts are those of the stage where only the heads train (to e020); as the trunk trains
(from e021) the boxes come back. More epochs on the same data do not remove them: what still teaches them is in
the data.

## After R43: run `v63` (2026-12-06)

Data v63 (R43: no hatched walls on top of R42), run `r50v2_1024_v63`, the office plan in the author's viewer on the
CPU, the marks of the meeting room boxed as walls, of the 12, next to the two runs before:

| run | e010 | e020 | e030 | e040 | e050 |
|---|---|---|---|---|---|
| `v61` (R41) | 12 | 12 | 12 | | |
| `v62` (R42) | 5 | 3 | 5 | 11 | 9 |
| `v63` (R42 + R43) | 0 | 0 | 1 | 3 | |

At e030 the one box left is the last mark of the upper row. One more small wall box stands at the left outer wall at e010 and e020 (a socket mark, not one of
the twelve), gone at e030.

At e040 three marks of the upper row are boxed (the second, the third and the last), and two small wall boxes
stand on furniture in the lower right room, not among the twelve.

Not closed: `v62` was at its lowest in the same epochs and brought the boxes back at e040, twenty epochs after
the trunk began to train (0015). `v63` at e040 has 3 where `v62` had 11, but its count grows the same way -- 0, 0,
1, 3 -- so what teaches the boxes is weaker, not gone.

## The heads to epoch 40: run `v64` (2026-12-06)

The data and the pass of `v63`, the schedule of [0019](0019-heads-to-epoch-40.md) (the heads alone to e040, the
trunk from e041, the LR x0.1 from e170), run `r50v2_1024_v64`, trained to e190. The office plan in the author's
viewer on the CPU, the marks of the meeting room boxed as walls, of the 12:

| e110 | e190 |
|---|---|
| 2 | 0 |

At e110 the two are the second and the third mark of the upper row; at e190 no wall box stands anywhere inside the
rooms of the plan. The author: "Here everything is as we guessed. It is the further training that cleans it."

What this corrects: the conclusion written above after `v62` ("more epochs on the same data do not remove them")
does not hold for this run -- here the count fell with the epochs.

Not separated: what did it -- the longer stage of the heads, or simply training to the end with the LR drop of
e170. No earlier run was looked at so late on this plan (`v62` was stopped at e106, `v63` at e060), and the epochs
of `v64` between e040 and e110 and between e110 and e190 are not recorded here.

## The road in pictures (2026-12-06)

The meeting room of the office plan (its twelve small light marks) and what the model made of it, run by run; the
screenshots are the author's, from his viewer on the CPU. Walls ochre, windows blue, doors yellow.

![The meeting room: the plan; v54 e060 and v61 e010, 12 of 12; v62 e020, 3; v62 e040, 11; v63 e040, 3; v64 e110, 2; v64 e190, 0.](img/0017-office-marks-v54-to-v64.png)

| run | what was new in it | the marks boxed as walls, of 12 |
|---|---|---|
| `v54` | the first sighting (the schedule of 0015) | 12 at e060 |
| `v55`-`v60` | R34-R39 of 0006: marks drawn and left unlabelled, more of them, textures inside | the same |
| `v61` | R41: a tone gap between free pillars and marks | 12 at e010, e020, e030 |
| `v62` | R42: no hollow walls, no hatched pillars, no tilted hatched walls | 5, 3, 5 to e030; 11, 9 at e040, e050 |
| `v63` | R43: no hatched walls at all | 0, 0, 1, 3 at e010-e040 |
| `v64` | the data of `v63`, the heads alone to e040 (0019), trained to e190 | 2 at e110, 0 at e190 |

The whole plan, the first of the last four runs and the last:

![The office plan; v61 e010: a wall box on each of the twelve marks; v64 e190: none, the walls, windows and doors found.](img/0017-office-v61-and-v64-e190.png)
