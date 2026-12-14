# 0022. One fresh plan a scene: as many synthetic plans as the run takes scenes, each augmented once

- Status: accepted by the author (2026-12-10), implemented (`tools/build_run.py` `PLANS`, `tools/draw_scenes.py`:
  drawn and augmented in one pass; the orientations off in the recipe until 2026-12-14, back with ten scenes a plan (eight since the last amendment of 2026-12-14), [0008](0008-augmentation-recipe.md) S2). Amended 2026-12-11:
  the set cut to 21 200 plans, each about three times in the pass (the author). Amended 2026-12-12: one pass at
  21 200 plans too, a worker draws a plan and makes its three scenes at once (the author). Not closed: whether
  21 200 plans lose against 63 600 is not measured (`v104s` against `v104` on the real test set not compared);
  `v109` is the first set built by the one pass of 2026-12-12 (its audits passed), its run is not looked at yet.
  Amended 2026-12-13: every plan once, 21 200 plans, 106 scenes an epoch (the author); `v120` against `v118` not compared.
  Amended 2026-12-13 again: 1000 scenes an epoch, the same 21 200 plans, each about nine times (the author); `v122`
  is its first run, not looked at yet. Amended 2026-12-13: `build_run.py --plans-from VER` takes the drawn plans of
  a former build instead of drawing them again (the author). Amended 2026-12-14, after `v127`: 21 200 plans, a pair of
  scenes a plan, one as drawn and one spoiled, 212 an epoch (the author); `v128` is its first run, not measured.
- Date: 2026-12-10

## Context

A run takes 318 scenes an epoch for 200 epochs, 63 600 scenes. They were drawn from a set of 4000 plans: every plan
came back about 16 times, each time turned, mirrored and spoiled anew by the augmentation. The variety of what is
drawn (the layouts, the walls, the gaps and what stands in them) was that of 4000 plans; the augmentation only
moved and spoiled them.

The author, 2026-12-10: "the count of synthetic plans by the count of augmentations: we generate a picture and at
once augment it once. That gives us a variety of shapes that manual and even semi-automatic labelling of ready
pictures never dreamt of. Yes, longer, but we simply bury the networks in our abundance." And: "the augmentation
gets simpler too, at least the flips are no longer needed" -- no flips and no turns by 90, 180, 270.

## Decision

- The training set has as many plans as the run takes scenes (`EPOCHS` x `STEPS`, 63 600), seed 1; scene `j` of the
  pass is plan `j`, augmented once (`augment_set.py --once`). The validation set stays 300 plans, seed 2.
- The augmentation draws no orientation (no turn by 90, 180, 270, no mirror): every plan is fresh, and the generator
  already draws its gaps, doors and pieces in every orientation; a mirror also wrote mirrored text, which no drawing
  has, and a turn by 90 laid the whole sheet with its titles on its side.
- The augmentation each pass was made with is copied next to it (`data/aug_VER/augment.py`), as the generator is
  next to its set.

Costs measured on data v100: 200 plans drawn in 14.5 s on 18 cores, so 63 600 in about 77 minutes, before the
training (never next to it); 4000 plans take 363 MB, 63 600 about 5.8 GB; the pass is the same 63 600 scenes as
before (8.5 GB).

## Rejected

- **4000 plans, each seen about 16 times** (the way up to v100): the variety of 4000 layouts, the rest is the
  augmentation's.
- **Drawing the plans in the loaders during the training**: the generator takes the cores the loaders and the pass
  need; a training that waits on its data, as v61 died of side jobs, is worse than 77 minutes before it.

## Consequences

- A build draws 63 600 plans and audits them all; a stopped generation starts over (`build_run.py`).
- The generator's own orientations are the only ones the network sees: anything the generator always draws one way
  round is seen one way round.

## Amendments

- 2026-12-10. Drawn and augmented in one pass: `tools/augment_set.py --draw 1` draws plan j in a worker and augments
  it there as scene j, on the processor (`--cpu`); `build_run.py` makes the training set this way, no
  `data/train_VER`. The two passes before it took the machine's memory at 63600 plans: each of the 18 workers of
  the augmentation parsed the set's labels (1.5 GB of JSON) and loaded a CUDA context. The scenes are the same bytes
  as the two passes make (checked on 60 plans: plans, scenes and labels equal). The clean plans and their labels are
  still written, for the audit. A pass stopped half way is made again from its beginning.
- 2026-12-10. A set drawn whole before its pass stopped is augmented from its files (`--once`): a process of its own
  splits the set's labels into one file a plan and ends, giving its memory back, before the workers start; each
  worker reads its plan's file. Parsed next to the 18 workers, the labels left no memory free.
- 2026-12-11. The measurement opened (the author: "these 60K pictures could boldly be cut by three"): after `v104`,
  `v104s` on the same generator with 21 200 plans, each about three times in the pass (`build_run.py --plans`),
  against `v104` on the real test set. If the difference is within the noise, the set is cut.
- 2026-12-11. The set cut by three (the author: the decision of the same day, "cut to 20K"): `PLANS` 21 200
  plans (seed 1), the run's 63 600 scenes taken from them, each plan about three times in the pass, augmented anew
  each time (`build_run.py --plans`, now the default); `--plans 63600` still draws one fresh plan a scene. Taken
  without the `v104s` against `v104` comparison closed: the pass of `v108` (63 600 plans, the look-alikes of the classes
  back) was going at 0.2 s a plan on 18 cores, about 3.5 hours, against 42 minutes for `v107`; the cost was the
  tries of R24 / R65 (canvas-sized arrays a try) and the niches of R55 (points made per wall), made 3.8 times faster
  the same evening with the same plans byte for byte (0.05 s a plan on 18 cores). From `v108`.
- 2026-12-12. One pass at 21 200 plans too (the author, on the build of `v109`: generation and augmentation go in
  one pass, with nothing done to the set afterwards; the step of its own loads the files it has just written). The
  cut of 2026-12-11 had brought the two steps back: the set drawn and audited, then a pass that read a plan's image
  and labels from the disk for every scene, 63 600 times, the plan picked by the scene's dice (by that dice a
  twentieth of the plans is never taken and others come six times and more). Now `tools/draw_scenes.py --plans N`:
  a worker draws plan j and at once makes every scene of the run that is its own, the scenes s with
  s mod N = j (three a plan at 21 200, 66-67 epochs apart, never two in one epoch), from the sheet it holds in
  memory; no plan is read back and no labels are split (the scenes are the same bytes as made from the set's
  files: checked on 4 plans, 12 scenes). Every plan is seen the same number of times. The clean
  plans and their labels are still written, for the audit, which comes after the pass (`build_run.py`; a failed
  audit stops the build, and `train.py` does not start on a set whose audit failed). The generator is copied next
  to the set before the pass starts. `--plans 63600` is one fresh plan a scene, as on 2026-12-10. A pass stopped
  half way is made again from its beginning.
- 2026-12-12. `tools/augment_set.py` removed (the author, the same day: out of sight, so that no later change is
  tempted to make a pass from a set's files again): its ways to make a pass from files (the scenes with repeats,
  `--once`) are gone with it, and the one pass lives in `tools/draw_scenes.py`, which can do nothing else. How the
  two steps came back on 2026-12-11: the session that carried out the cut to 21 200 plans switched the build to
  the old branch instead of making three scenes in the one pass; that was not the author's decision (`v108`,
  `v109` as first built).
- 2026-12-12. The scenes made during a training are removed as well (the author): the pass is the only source of
  training scenes, `train.py` takes nothing but `--pre` ([0011](0011-machine-and-memory.md), Amendments).
- 2026-12-13. As many scenes as plans, every plan once (the author: "each plan is used once"; "scenes by the number
  of plans"): 21 200 plans, 200 epochs of 106 scenes (318 until then). Before it the author was shown that the
  epoch of the reference Mask R-CNN (matterport) is 1000 steps of 2 images, 2000 an epoch, and that the validation
  loss of `v119` still fell to e180 (0.685 at e100, 0.639 at e140, 0.584 at e180). The author's first word was 200
  scenes an epoch; 13 334 or 21 200 plans at it, three or two scenes a plan, were my readings, not the author's. `v120` is the first run of it,
  its result against `v118` (the same chaos mode, 63 600 scenes) not looked at yet.
- 2026-12-13, later. 1000 scenes an epoch, the plans kept at 21 200 (the author, after `v121`: "let us try, keeping the
  synthetic data, to raise the number of images in an epoch", as the reference trains longer; then "set 1000 steps").
  200 epochs of 1000 scenes, 200 000 scenes, each plan about nine times, augmented anew each time, never twice in one
  epoch. The plans are not drawn one a scene: that would take the pass about ten hours instead of one. The risk
  named to the author: a plan seen nine times may be learnt by heart; the validation loss shows it. `v122` is the
  first run of it. Note: the 106 of the amendment before are images an epoch (`train.py --steps`), 26 batches of 4,
  not 106 steps of 2 as I told the author when proposing this; the 1000 here are images too, about ten times as many.
- 2026-12-13, later. The plans of a former build taken again (the author, on `v122` drawing the very 21 200 plans that
  lay on the disk as `data/synth_v121`, the generator unchanged: "my decisions are not the law of nature; the drawing
  now is superfluous; add a key so that the pictures of the previous build are used"). `build_run.py --plans-from VER`:
  no golden stand, no generation, no audit of the sets (they were audited in their build); `draw_scenes.py --drawn`
  reads plan j from the set's images and `instances_synth.json` (the sheet as `_one_plan()` wrote it, PNG, the same
  pixels it held in memory) and makes its scenes; the run validates on `data/synth_val_VER`. Without the key the one
  pass of 2026-12-12 holds, as before. This reverses the removal of the 2026-12-12 amendment for this one case,
  on the author's word: the set is read, never changed.
- 2026-12-14. 200 scenes an epoch (the author: "stop it and run at 200"), 40 000 scenes, each of the 21 200 plans
  about twice; `v122` at 1000 an epoch stopped in its pass, the 1000 never trained. The run of the plans of `v121`
  gets the faint stripes of R95 (spec_simulator_walls) laid over its sheets by the pass. The pass reads the former
  build's labels once and hands each worker its plan: the first try loaded the 536 MB file in every one of 18
  workers and made 3.5 s a plan.
- 2026-12-14, later. 600 scenes an epoch (the author, with R95 amended: "and we raise from 200 to 600 an epoch"),
  120 000 scenes, each of the 21 200 plans about six times; `v123` is its first run, on the plans of `v121`.
- 2026-12-14, later still. The 600 taken back before any run (the author: "we keep 200 for now, and we generate not
  21K plans but 10K; if it solves the windows, we build up later"): `v123` is 10 000 fresh plans (`--plans 10000`),
  200 scenes an epoch, each plan four times, on the generator with every window blocked (R53, 2026-12-14).
- 2026-12-14, at night. One fresh plan a scene again, at 500 scenes an epoch (the author, shown that 600 an epoch for
  200 epochs takes 120 000 scenes, about six hours of drawing: "so we make 500, 200, 100000"): `PLANS` 100 000,
  200 epochs of 500 scenes, every plan once; `v124` is its first run, with every window blocked (R53) and the
  whole-gap rule of the windows (2026-12-14).
- 2026-12-14, later. Ten scenes a plan (the author, the drawing of `v124`'s 100 000 plans taking five hours: "ten
  augmentations on 10 000 pictures"; "real datasets are a thousand, not 50 000"): `PLANS` 10 000, 200 epochs of 500
  scenes, each plan ten times, every scene in its own orientation (0008 S2, back the same day, so that the ten
  scenes of a plan do not stand alike); `v125` is its first run.
- 2026-12-14, later still. 600 scenes an epoch (the author: the lines of an epoch in the log then end even, 200, 400,
  600), 200 epochs, 120 000 scenes, `PLANS` 10 000 kept: twelve scenes a plan. `v125` runs it, with the stripes
  drawn by the generator (R95) and the walls lined on both sides (R96).
- 2026-12-14, the last. 400 scenes an epoch (the author, on `v125` at e060 at 600: "these 600 give nothing, we go down
  to 400"), 200 epochs, 80 000 scenes, `PLANS` 10 000 kept: eight scenes a plan. From `v126` on; `v125` ends at 600.
- 2026-12-14, after `v127`. Back to the plans of `v113` and a pair of scenes a plan (the author: "the childish hope
  that nearer to COCO is better did not come true"; "I want every synthetic picture to have a version as it is and a
  version with augmentation. We worked, we wrote specs, and then we hammer it all with augmentation one to one"):
  `PLANS` 21 200, each plan two scenes -- one as the generator drew it (S0 of [0008](0008-augmentation-recipe.md)),
  one spoiled -- 42 400 scenes, 200 epochs of 212 (the author chose the even pair over keeping 318 an epoch with one
  clean and two spoiled, or 31 800 plans). Which of the two is clean alternates from plan to plan, so every epoch
  holds about as many of each; no turns (the recipe of `v101`, `runs/augment_v128.json`). Before it a scene was
  clean by chance, in 0.4 of them (`p_clean`), and a plan could go into the run with no clean scene at all. `v128` is
  its first run; not measured against `v113` or `v127`.
