# 0005. How the training data evolved (v13 → v23)

- Status: living document, updated with every data version
- Date: 2026-12-02

One page for every data version: what changed, why, and what the ruler said. The details stay in the ADRs that
introduced each step (0002 schedule, 0003 stamps, 0004 ruler, label stamps and v16–v24). Inference stays standard
(0006): scale problems are fixed here, in the data.

**The ruler** (0004): `tools/eval_coco.py` on 36 Latin-only hand-labelled real test plans (640 px), `--merge-f`;
poly AP is the main number. The checkpoint is chosen by the ruler and by eye on real plans, never by synthetic
validation.

## The path

| version | data | start | why | ruler: poly AP / AP50 | what it taught us |
|---|---|---|---|---|---|
| reference | the hand-labelled real set only (an earlier internal project) | COCO | first models | **0.409 / 0.761** | real labels work; long fine-tunes break door classes (0002) |
| up to v14 | synthetic only (`synth_plans.py`), 10 000 plans; the real plans left training at v13 | COCO | a model whose weights can be published | v14 e040: 0.287 / 0.544 | windows on thick black walls missed; long walls lost (seen only at v18) |
| v15 | + stamps: real door / window symbols found by a checkpoint, pasted into synthetic gaps (0003) | COCO | symbols the generator cannot draw | e132: 0.330 / 0.605 | stamps help, but are few (533) and biased to what the model already finds |
| v16 | + stamps cut by the hand labels (2 217), `--p-stamp 0.5` | v15 e132 | more, unbiased symbols | e160: 0.347 / 0.643 | windows 0.52 → 0.70 AP50; door-s weak |
| v17 | furniture flush against walls and windows (`P_FLUSH`); stamps with their surroundings | v15 e132 | real plans have clutter right next to the gaps | e140: 0.332 / 0.619 | no clear gain |
| v18 | door-s 3× more often, thicker staggered leaves, wardrobe sliders | v15 e132 | sliding doors were called windows | e160: 0.336 / 0.655 | door-s 0.31 → 0.40 AP50 |
| v19 | plans fill the whole frame (`P_TIGHT`) | COCO | long walls came out cut short: synthetic plans never filled the frame | e170: 0.341 / 0.660 | long walls back; **synthetic data stops at ~0.34** |
| **v20** | the real train plans themselves (142 × 23 = 25% of the draws) + synthetic without the label stamps, half of it downscaled to 640 (`tools/mix_sets.py`) | COCO | synthetic data had hit a ceiling; train in the conditions of use (small requests are upscaled by torchvision) | e100: 0.414 / 0.745; e172: 0.428 / 0.768 | **above the real-only reference**: real clutter is background now; e030 already better than any earlier model by eye |
| v20 e173+ | + light-grey watermarks (`p_watermark` 0.25) | resume | a site logo produced a window and a door | e200: 0.432 / 0.771 | no harm, but at LR 2e-5 the logo was not learnt |
| v21 | same, watermarks from e101 | v20 e100 | learn the marks at a higher LR | stopped at e142 | — |
| v22 | + dark watermarks, dark badges with white numbers (`p_badge` 0.2) | v20 e100 | real plans carry dark area badges | stopped at e113 | logo still cuts the wall into window pieces |
| v23 | + white, nearly transparent watermarks (35% of the marks) | COCO | the real logo is white at ~10%: paper stays 255, black walls go 0 → 24 | stopped at e94 | logo better; thick black wall still cut |
| v24 | + thick outer walls (`P_THICK` 0.2, up to 0.04 of the side) | COCO | synthetic walls never exceeded 0.020 of the side; real ones reach 0.035, and thick long walls did not exist at all | e130: **0.433 / 0.783**; e200: 0.424 / 0.777 | thick black walls no longer cut into windows; e130 shipped; training on to e200 gave nothing (2026-12-02) |
| v25 | outline chamfers 0.15 per corner, none forced (was 0.45 + at least one per plan: 19% of the walls / windows tilted, now 10%); arbitrary-angle rotation in ~5% of the images (was ~28%), `rot_any_share` 0.06 | v24 e130, fine-tune 131–180 | the right-angle corner was drawn poorly (author, by eye): real plans are drawn along the axes | e150: 0.428 / 0.782; e180: 0.416 / 0.779 | by eye better on a chamfered plan; on the ruler no gain (wall AP 0.368 = e130), window AP75 worse (0.365 → 0.33); the ruler has almost no chamfered plans, so it cannot see that case; on an ordinary plan the wall ends ran further past the corners (35 px against 14); cures the thick wall cut into pieces under the Avito logo (1 piece against 3-6): **the base** |
| v26 | v25 + plan margins as on the real plans (`P_TIGHT` 0.6: tight 0.01-0.025 of the side, otherwise 0.06-0.16) | COCO | wall ends ran past the corners; our margins were wider than the real ones (real 33/27/32/8% by margin bucket, v25 16/27/36/21) | e100: 0.419 / 0.766 | 2-Bed right wall +9 / +13 px (v24 e100: +10 / +36); stopped at e101 by the author for v27 |
| v27 | synthetic only: furniture stamps cut by the 2024 labels (`--furniture`), half at 640 the export's way (`--export-like`), no real plans (0007, 1d) | COCO | drop the 2024 set; keep its background and resize dirt | e100: 0.352 / 0.610 | the synthetic ceiling again: window AP50 0.84 → 0.53; windows found on the thick wall under the logo (the door / window stamp pool, 0003); stopped at e100 |
| v27s | v27 data, five wall subclasses by fill (`--wall-styles`, 0007) | COCO | one class for very different drawings | e100: 0.348 / 0.612; e200: 0.349 / 0.618 | = v27; duplicates after the merge 0.8-1.0%, almost all with the grey ones |
| v27s3 | v27 data, three subclasses (solid / hollow / hatched) | COCO | tone is not a class: the augmentation turns black into grey | e010: 0.221 / 0.466 (v27 0.243, v27s 0.181) | stopped at e010 for v28s3 |
| v28s3 | three subclasses; v27 recipe without the door / window stamp pool, every door and window procedural | COCO | the pool was found by an older checkpoint and carried its mistakes (grey strips as windows) | e100: 0.324 / 0.579; e180: 0.328 / 0.582; e200: 0.329 / 0.592 | 2-Bed wall ends +3 / +3 px from e170 (author by eye at e180: no longer past the corners), logo wall 1 piece on avito4 / avito1; windows 0.45 AP50 (v27 0.53): the synthetic ceiling stays |
| v29 | v28 + technical-drawing dimensions (`--p-dims 0.6`) + empty passages between door swings (`--p-hall 0.35`) + floor tones changing in the door gaps (`--p-floor 0.4`) | COCO | dimension chains and leaders found as walls (from v26 on), a door in a doorless passage (avito4), windows at toned thresholds (plan9_, v28s3) | v29s3 stopped at e060 by the author for v30s3 (never measured) | — |
| v30 | v29 + filled pillars (`--pillars-filled`), filled furniture (`--p-furn-opaque 0.6`), 288 negative pieces cut from the viewer pool (`--negatives`, `--p-neg 0.5`), as many empty unlabelled gaps as labelled ones (`--gap-balance`), every class topped up with look-alikes (`--look-balance`); 2 000 plans, not 10 000 (0008) | COCO | the synthetic set debugged on itself: one drawing, one label; look-alikes as many as objects | v30s3 stopped at e020 by the author for v31s3 (never measured) | — |
| v31 | v30 + slanted text (`--p-slant 0.35`) and Cyrillic text (`--p-cyr 0.3`) (0008); 2 000 plans | COCO | v30s3 e010 outlined slanted Cyrillic notes as walls (`___41`) | v31s3 (batch 2) stopped at e080 by the author; e050 on `___41`: no text outlined as walls; ~~v31s3b4 (batch 4, scene cache, 0009) training~~ stopped by the author's class change (0010: `door-f` is `door2`); v31s3m -- the same data, six classes, batch 4 -- training | — |
| v32 | v31 + garage fronts: wide unlabelled bays with a door line (`--p-garage 0.15`) (0012); six classes (0010) | COCO | v31s3m e050 found windows on a real garage front (`2.jpeg`) | v31s3m stopped at e057 by the author for it; v32s3 stopped at e024 by the author for v33 (never measured) | — |
| v33 | the v32 recipe, two faults of the generator fixed: dimension annotation inside the outer walls (seen in the gaps as a line -- a window), pasted pieces 4 px from walls (0008, second pass) | COCO | v31s3m e050 on its own labels: windows and walls made up there | v33s3 stopped at e064 by the author for v34; e050 still marks the real garage fronts as windows (0012) | — |
| v34 | v33 + the corrected garage fronts (bays of window size in thick walls, the door line also in some empty outer gaps, `--p-garage 0.35`, 0012) + thin solid patio outlines (`--p-patio 0.3`, 0013) | COCO | v33s3: the generator's garage bays were twice as wide as the real ones; a faint patio outline next to a door leaf found as a hollow wall | v34s3 stopped at e143 by the author for the v35 test; e110 by eye (the author): the garages and the patio are cured, the thin partitions are gone | — |
| v35 | the v34 recipe without the negative pieces a checkpoint took for walls (`--neg-skip wall`) | COCO | a test (0008): thin partitions are lost since v30 -- 30-32 thin walls found on a real plan by v28s3 / v29s3, 15-17 by v31s3m ... v34s3; the suspect is those pieces, pairs of thin lines pasted unlabelled up to 40 a plan | v35s3 (three subclasses) stopped at e014 by the author; v35w2 -- the same data, two wall classes, `wall` and `h-wall` (0014) -- training. The test of the pieces is no longer clean: v35w2 differs from v34s3 in two things | — |
| v35 (run v35w2) | the same data, the two wall classes of 0014 (`--wall-styles`) | COCO | stopped at epoch 156: on scans one wall partly hatched, partly plain, holes between (0015) |
| v35 (run v35w1) | the same data, one wall class again, grey paper in the augmentation (`p_paper` 0.25) (0015) | COCO | stopped at epoch 140; e060: the thick walls of a grey scan filled again, thin walls 24 against 27 of v35w2 |
| v36 | the v35 recipe + dense plans: 8-30 small rooms, walls of 2.5-9 px, everything else smaller with them (`--p-dense 0.4`, 0016); run v36w1: one wall class, grey paper | COCO | v35w1 on a whole-floor drawing: the walls of the small rooms not found; the old layout has up to 4 rooms and 8% of its walls under 5 px. Training, nothing measured |

## Lessons

1. **Long training does not fix data.** Every real gain came from a data change, never from more epochs (0002).
2. **Synthetic data alone has a ceiling.** v16–v19 changed a lot of the generator and all landed at 0.33–0.35.
   Real plans and synthetic plans together (v20) beat either alone (0.43 against 0.41 and 0.34).
3. **Measure the real distribution before guessing.** Long walls (v19) and thick walls (v24) were both missing
   from the generator; one statistic over the hand labels showed each at once.
4. **Look at the pixels before inventing an augmentation.** The watermark took three tries (light grey, dark grey,
   white) because the first two were guessed; one pixel profile of the real plan showed the third at once.
5. **Train in the conditions of use.** Whatever a request goes through (upscaling of small images, scanner light,
   watermarks) the training images have to go through too.
6. **Compare data versions from a fixed start** (short fine-tunes from v15 e132), and **train the final model from
   COCO** once the data is settled.
7. **Labels stay unambiguous** (0001): pasted context may not hold unlabelled walls or doors; badges are placed
   away from the labelled objects; real furniture categories are dropped, so furniture is background.
8. **A model does not label the data of its successor.** Stamps that a checkpoint found (0003) carry its mistakes
   into the next model as "true" examples, a review by eye notwithstanding; while hand-labelled plans were in
   training they hid it, without them it showed (v27: windows on a wall washed out by a logo).

## Data and runs

| data | content |
|---|---|
| `data/train_v15` … `train_v19` | synthetic, 10 000 plans each, seed 1 (val: 300, seed 2) |
| `data/synth_v20` | synthetic for v20+ (pool stamps only) |
| `data/synth_v24` | synthetic for v24+ (thick outer walls) |
| `data/synth_v25` | synthetic for v25 (fewer chamfers); generated on Windows, so the TrueType fonts of the text differ from v24 |
| `data/train_v20`, `val_v20`; `train_v24`, `val_v24`; `train_v25`, `val_v25` | `mix_sets.py`: synth_v20 (half at 640) + real train × 23 / real val × 1 |
| `data/synth_v27`, `train_v27`, `val_v27` | synthetic only, door / window stamps + furniture stamps, half `--export-like`; wall labels carry `"style"` |
| `data/synth_v28`, `train_v28`, `val_v28` | as v27 without the door / window stamps |
| `data/synth_v29` ... `val_v29`; `synth_v30` ... `val_v30`; `synth_v31` ... `val_v31`; `synth_v32` ... `val_v32`; `synth_v33` ... `val_v33`; `synth_v34` ... `val_v34`; `synth_v35` ... `val_v35` | v28 + the generator options of 0007 / 0008 (see the rows above) |

Runs: `runs/r50v2_1024_v<N>` (from COCO or v20 e100), `runs/r50v2_1024_v<N>_ft` (fine-tunes from v15 e132).
Saved ruler predictions: `runs/eval_real_test/*.json`.

The real set, its stamps and its file lists are internal and git-ignored (`real_internal/`, `stamps_*_internal/`);
`data/` is git-ignored as a whole.
