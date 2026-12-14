# 0007. Walls: several classes by drawing, one "wall" for the user

- Status: replaced by [0014](0014-wall-and-h-wall.md) (2026-12-03): two wall classes, `wall` and `h-wall`, instead of
  the three subclasses. Before that: ~~accepted by the author (2026-12-02): option 2 by fill; five, then three subclasses (2026-12-03). v28s3 measured   (2026-12-03): the 2-Bed wall ends no longer run past the corners (+3 / +3 px from e170 on), the logo wall is one   piece on avito4 / avito1. Not closed: classic4 still 4 pieces; without the real plans poly AP is 0.33 (v26 0.42)   and window AP50 0.45 (v26 0.84), no replacement yet; false walls on dimension chains and leaders, v29 generator ready (`--p-dims`, `--p-hall`, `--p-floor`), not generated~~
- Date: 2026-12-02

## Context

`wall` (0001) covers very different drawings: solid black, grey, hollow (two thin lines), hatched, solid with an
outline; and very different purposes: outer walls, inner partitions, piers between windows, short stubs, free
pillars. One class asks the network to learn that a dog can also be a cat and a mouse: one output for drawings that
share nothing but their meaning.

0001 forbids the opposite case (one drawing, two classes); it says nothing against one class for many drawings, and
that is normal in detection (one "dog" for every breed). Whether the split helps is therefore a hypothesis, to be
measured, not a rule. What argues for it here:
- the generator draws every style and knows it for every wall at labelling time (`synth_plans.py`: style per plan,
  in `MIX_STYLES` 0.4 of the plans the inner walls in their own style; `Wall.outer`, `Wall.pillar`, stubs), so
  synthetic labels by style cost nothing and are exact;
- the problems of the day are style-specific: the thick black wall cut into pieces under a logo (v22-v25), hollow
  walls whose labels run over white paper between the two lines (0004, "Wall ends"), wall ends past the corners;
  a class per style may learn its own cue for where that kind of wall ends;
- the 2024 class list already had `h-wall` (hatched walls) beside `wall`, ~~but the split never reached the labels:
  every copy of the hand-labelled set we have holds 0 `h-wall` labels~~ (2026-12-03, wrong: the original export,
  `real_internal/src/<split>/_annotations.coco.json`, holds 369 / 53 / 18 `h-wall` labels in train / val / test, in
  20 of the 307 train images; it is our `annotations/instances_*.json` that have them all as `wall`). Looked at 18
  of them: all hatched. So the 2024 split was hatched against everything else -- solid and hollow walls were one
  class there;
- the user never sees the split: every wall subclass is merged into `wall` at the output, drawn as one colour
  (olive hatch in the .NET viewer, blue in `web/`). Precedent: `door-f` is split from `door2` in training and merged
  for the ruler (`eval_coco.py --merge-f`).

## Options

1. **Keep one `wall`** (status quo).
2. **Split by drawing**: `wall-solid`, `wall-grey`, `wall-hollow`, `wall-hatched` (and `wall-framed`, solid with an
   outline, if the generator gets that style). Visible locally, so the network can tell them apart from the pixels.
3. **Split by purpose**: outer / inner / pier / stub / pillar. Often not visible locally (an inner and an outer wall
   of the same style look the same up close; a pier is a short wall), so it may add new confusions instead of removing
   them; real labels carry no purpose at all.
4. **Both** (2 x 3): many small classes, few examples each.

## Open questions (to close before implementing)

- **Real walls** (25% of the draws since v20, the strongest lever so far) are labelled only `wall`. Ways:
  a) give each real wall a subclass from its pixels (fill ratio, grey level, inner lines, hatching period) and check
     the result by eye on numbered contact sheets, as the script filter was checked (0004);
  b) a parent class whose loss does not care which subclass -- a custom loss, away from the standard torchvision
     model (0006);
  c) drop the real plans -- rejected in advance: synthetic data alone stops at ~0.34 (0005).
- **Duplicates after the merge**: torchvision runs NMS per class, so one wall may come out twice, as `wall-solid` and
  as `wall-hatched`; merged, that is a duplicate wall. A class-agnostic NMS over the wall subclasses is extra
  post-processing that 0006 forbids. Measure how often it happens before deciding.
- **The ruler** stays on the merged `wall` (as `--merge-f`), plus the wall ends (0004) and the plan checks
  (2-Bed-1-Bath right wall, wall pieces under the Avito logo).

## Decision

Author, 2026-12-02: **option 2, by the fill only**, five classes: `wall-solid` (black fill), `wall-grey` (grey fill,
no outline), `wall-grey-framed` (grey fill with a dark outline), `wall-hollow` (outline only), `wall-hatched` (hatching
inside an outline). The generator's style `grey` today is the framed one (`draw_wall_style`: grey fill, then the edge
in ink); a grey style without the outline is new and has to be added. The generator picks the style of a plan (and of
its inner walls in `MIX_STYLES` of the plans) uniformly, so with five styles each gets a fifth, and it knows the style
of every wall when it labels it, so the subclass is assigned there; piers, stubs and pillars get
the subclass of their wall group, as they get its style. Purpose (outer / inner / pier) is left out for now.
At the output every subclass is `wall` again (viewer, `web/`, the ruler), as `door-f` is merged into `door2`.

Still open before the implementation: the hand-labelled real plans (142 x 23 = 25% of the draws since v20) carry only
`wall`; their walls need a subclass (1a: from the pixels, checked by eye) or those plans leave training (1c, which
cost 0.09 poly AP before v20).

The author (2026-12-02): that set (the 2024 hand-labelled one) is kept in training for one reason only -- we cannot
draw furniture and the other background clutter; its walls are not what we need from it. That gives a third way:
- **1d, furniture stamps**: its labels also box the furniture -- in the 142 training plans about 1 640 pieces (bed /
  bed2 300, vanity 249, toilet 242, sofas 362, bathtub 148, sink 142, stove 103, shower 63, stair 32). Cut them by those
  boxes into a stamp pool, as the door / window stamps (0003), and let the generator paste them into the rooms,
  unlabelled, as background. The real plans then leave training, every wall in training is synthetic and gets its
  subclass from the generator; the set stays the ruler (its 36 test plans).
- Risk: the v20 jump (0.34 -> 0.43) may come not only from the real background but also from the real way of drawing
  walls and windows, scans and compression. One comparison settles it: synthetic + furniture stamps without the real
  plans against v26, on the ruler.

The author chose 1d (2026-12-02). Implemented first, before the subclasses, so that its effect is measured alone (v27):
- `tools/stamps_furniture.py` cuts every non-class box of the 142 Latin training plans (test and val stay out); what
  the labels mark as a wall / window / door / opening inside the box is whitened; a dark row / column left at the box
  edge (a wall piece the labels missed) is trimmed off; empty pieces are dropped: 1 342 stamps
  (`stamps_furniture_internal/`, git-ignored). Left over: thin 1-2 px lines at some edges -- an outline of the piece
  or a thin wall, the pixels cannot tell.
- `synth_plans.py --furniture DIR`: `P_FURN_STAMP` 0.5 of the furniture pieces are a real stamp (any of the 8
  orientations, scaled x1.2..1.9 for the 1024 canvas) placed by the same rules as the procedural ones (against a wall,
  never in a gap, a swing or on a label). Without `--furniture` the output is byte-identical (checked on synth_v26).
- The set was kept for one more thing (author): its resize dirt. All its 142 training images are 640 x 640 JPEG --
  the 2024 export squeezed every sheet, whatever its shape, into a square and compressed it; we then stretch it to
  1024. Our downscaled half was only INTER_AREA, aspect kept, PNG. `mix_sets.py --export-like` now sends that half
  the export's way: in 0.6 of it a non-square window around the plan is stretched to 640 x 640 (one axis x1..1.8),
  the downscale interpolation is random (AREA / LINEAR / CUBIC / NEAREST), the result is JPEG 60..95; labels follow
  (checked by eye on overlays). Without the flag the old recipes are reproduced as they were.
- Data `data/train_v27` / `val_v27`: synthetic only (v26 generator + furniture stamps), half of it at 640 through
  `--export-like`, no real plans.

The author then (2026-12-02): dropping the 2024 set is the goal for later; the priority is the theory of different
walls. Implemented so that the theory is tested alone -- the same images, two labellings:
- `synth_plans.py`: five styles (`WALL_STYLES`; the new `grey` has no outline, the old `grey` is `grey-framed`), every
  wall label carries its `"style"` (the outer walls the plan's style, the inner ones -- stubs and pillars too -- their
  own in `MIX_STYLES` of the plans); `mix_sets.py` keeps it. The style list changed the random sequence: v26 and older
  synthetic sets are not reproduced byte-identically by this code any more.
- `train.py --wall-styles`: `wall` becomes `wall-<style>` (`data.WALL_STYLE_CLASSES`, 11 classes); every checkpoint
  stores its `"classes"`, `model.load` gives them as `net.class_names` (older checkpoints: `CLASSES`),
  `plan_io.out_class` merges `wall-*` into `wall` for `predict.py`, both servers and the ruler. `export_onnx.py`
  refuses a subclass checkpoint for now.
- Runs, both from COCO on `data/train_v27`: `runs/r50v2_1024_v27s` (`--wall-styles`) first, then
  `runs/r50v2_1024_v27` (one `wall`, the control). v27 against v26 tells what dropping the real plans costs; v27s
  against v27 is the answer to the theory. Trained from COCO, compared with v26 on the ruler, the wall ends and the plan checks. Measured against v26 on the ruler, the wall ends and the plan checks.

## Results (2026-12-03)

On the ruler, at e100, against v26 e100 (synthetic + real plans):

| run | poly AP | AP50 | window AP50 | long walls over / under | 2-Bed right wall px | logo pieces |
|---|---|---|---|---|---|---|
| v26 e100 | 0.419 | 0.766 | 0.84 | 4.7% / 6.9% | +9 / +13 | 4 6 4 |
| v27 e100 (one wall) | 0.352 | 0.610 | 0.53 | 5.3% / 6.2% | +9 / +4 | 7 7 1 |
| v27s e100 (5 subclasses) | 0.348 | 0.612 | 0.52 | 6.3% / 7.9% | -3 / +3 | 5 6 4 |
| v27s e200 | 0.349 | 0.618 | 0.53 | 5.1% / 8.3% | +1 / -16 | 3 3 1 |
| v28s3 e100 (3 subclasses, no stamp pool) | 0.324 | 0.579 | 0.44 | 5.2% / 8.5% | +1 / +10 | 3 6 1 |
| v28s3 e180 | 0.328 | 0.582 | 0.45 | 5.8% / 8.8% | +3 / +3 | 1 4 1 |
| v28s3 e200 | 0.329 | 0.592 | 0.46 | 4.9% / 9.0% | +3 / +3 | 1 4 1 |
| v24 e130 (shipped) | 0.433 | 0.783 | -- | -- | -7 / +14 | 3 5 3 |

- Dropping the real plans costs ~0.07 poly AP (v27 vs v26), mostly windows: the furniture stamps and `--export-like`
  do not replace them; that is the ~0.34 synthetic ceiling of 0005 again. 1d is not enough on its own.
- Five subclasses against one wall (v27s vs v27): the same AP. Duplicates after the merge 0.5-1.0%, almost all with
  `grey-framed`.
- The author (2026-12-03): grey and grey-framed are bad classes. The augmentation (sharpness, shading) turns black
  into grey anyway, so tone is not a class. Three subclasses are left: `wall-solid` (black, grey, grey-framed),
  `wall-hollow`, `wall-hatched` (`data.WALL_SUBCLASS`; the generator keeps its five drawing styles). Run
  `runs/r50v2_1024_v27s3`, the same data, from COCO; v27 stopped at e100.

## Windows on a thick wall (2026-12-03)

v27 e100 marks pieces of the thick black wall under the Avito logo (avito4) as windows. The procedural windows are
thin lines only (`draw_window`); the cause is the door / window stamp pool (0003, `stamps_internal`): its symbols
were FOUND by an older checkpoint (score >= 0.9), and among the windows are grey filled strips, scan mush, a piece of
hatching -- exactly what a wall washed out by a logo looks like. While the real plans were in training their true
windows outweighed it; in v27 the stamps are the only "real" windows left (window AP50 0.84 -> 0.53).
- 43 such windows marked `"ok": false` on the sheets (302 of 359 left; the index before:
  `stamps_internal/index.before_0007.json`).
- The author then (2026-12-03): no stamp pool at all -- a model trained on what its own predecessor found keeps its
  mistakes in a loop. Data v28 (`data/train_v28` / `val_v28`): the v27 recipe (seeds 1 / 2, furniture stamps,
  `--export-like`) without `--stamps`; every door and window is procedural. The furniture stamps (cut by the 2024
  labels, not by a model) stay.
- v28s3 (2026-12-03, table above): no windows on the logo wall any more, the over-corner ends gone from e170 on
  (author, by eye: "stopped running past" at e180). The price: window AP50 0.53 -> 0.45 and poly AP 0.35 -> 0.33
  against v27 -- the pool did carry some true windows; door AP50 0.87, door-s 0.39, door2 0.62 are the best without
  the real plans. Duplicates after the merge 0.3% (all hollow + solid).

## Hallucinated walls on drawings (2026-12-03)

The author: v28s3 draws walls where there are none, "the hollow ones as a class hallucinate in full". Checked on the
three plans of the viewer pool (`540cb850...`, `ufdzerwesd...`, `___41.jpg`), raw masks of v24 e130, v26 e100, v27
e100 (one wall), v27s e200, v28s3 e200:
- the subclasses are not the cause: v27 (one `wall`, the same data) makes the same false walls; the subclasses only
  mix up the fill (thin double walls as hatched, hatching half hollow), which the merge hides;
- the dimension chains of `___41` (two parallel thin lines with ticks, under axis A and left of axis 1) are walls
  from v26 on, v24 is clean; the leader line to a note is a wall in v27 and v28s3;
- without the real plans (v27 on) the bay and the fireplace of `ufdzerwesd...` are lost.

The generator drew one plain dimension line on the top and the right only (half of the plans, and only where the
margin let it in: 79% of the plans since the v26 margins, 88% before). Real drawings carry chains in 2-3 tiers on any
side, extension lines, axis lines with bubbles and leader lines to notes -- and a two-tier chain is exactly a hollow
wall. `synth_plans.py --p-dims` (v29: 0.6) draws all of that as unlabelled background (`dimensions()`); 0 keeps the
old line. With it `--p-hall` (v29: 0.35): a short corridor ending in an empty passage between two door swings
(avito4: a door found in a doorless passage; 0 of 1 511 empty passages in 2 000 plans had two swings at the jambs,
with it 7.3%). Not closed: data v29 not generated, not trained.

## Windows at door thresholds (2026-12-03)

The author: v28s3 sees windows wherever the tone changes on a threshold (plan9_: grey hall floor, blue bathroom).
On plan9_ v24 e130, v26 e100 and v27 e100 find the same 13 windows / door-s; v28s3 e200 adds 4 windows, all in inner
door gaps between differently toned floors (score 0.50-0.93). The generator never filled a floor, so an edge along a
gap existed only as the "one line" window look; v27 still had the stamp pool, whose real windows and doors came with
their real surroundings. `synth_plans.py --p-floor` (v29: 0.4, `floor_fills()`): rooms in their own light tones (the
rooms run along the wall axes, so the tone changes on the axis inside the door gaps), sometimes a faint tile grid,
sometimes a threshold line along the door gap. Not annotated; the door label covers its gap anyway. Not closed: data
v29 not generated, not trained.

See also [0001](0001-classes.md), [0004](0004-real-ruler-and-label-stamps.md), [0005](0005-dataset-evolution.md),
[0006](0006-no-inference-workarounds.md).
