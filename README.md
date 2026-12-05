# torch-floorplans

[![tests](https://github.com/panedrone/torch-floorplans/actions/workflows/tests.yml/badge.svg)](https://github.com/panedrone/torch-floorplans/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)
![pytorch](https://img.shields.io/badge/PyTorch-2.4%2B-EE4C2C?logo=pytorch&logoColor=white)
![torchvision](https://img.shields.io/badge/torchvision-0.19%2B-EE4C2C?logo=pytorch&logoColor=white)
[![license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**Give it a floor plan, get the walls, windows and doors back as polygons.** A Mask R-CNN trained without a
single labelled real plan: every training image is drawn by a generator, labels included.

![A real plan and what the model finds on it: walls, windows, doors](assets/hero.jpg)

*Left: a German settlement house of 1951. Right: the same sheet after the model — walls blue, windows magenta, doors
yellow. Nobody labelled this drawing, or any drawing like it.*
<sub>"Grundriss Kleinsiedlung 1951", Arbeitsgemeinschaft für zeitgemäßes Bauen e.V., Kiel, CC BY-SA 2.5
([Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Grundriss_Kleinsiedlung_1951.png)); the picture above
is under the same license.</sub>

> **Status: work in progress.** The shipped weights (`weights/r50v2_1024.pt`) are an intermediate checkpoint: good
> on clean drawings, still learning the photographed and the unusual ones.

## Contents

1. [Why PyTorch](#why-pytorch)
2. [Try it in two minutes](#1-try-it-in-two-minutes)
3. [What you get back](#2-what-you-get-back)
4. [No labelling: the plans draw themselves](#3-no-labelling-the-plans-draw-themselves)
5. [Teaching what is *not* a wall](#4-teaching-what-is-not-a-wall)
6. [Train your own](#5-train-your-own)
7. [Mix in your own labelled plans](#6-mix-in-your-own-labelled-plans)
8. [Run it without PyTorch](#7-run-it-without-pytorch-onnx-opencv-onnx-runtime)
9. [Training details](#training-details) · [Tests](#tests) · [License](#license)

## Why PyTorch

For years the usual road to Mask R-CNN went through TensorFlow: Matterport's `Mask_RCNN`, or the TensorFlow Object
Detection API with its protobuf configs and TFRecords. Both still sit on GitHub with thousands of stars, and both
are frozen in the versions of their time — getting one of them to run on a current GPU and a current Python is a
project of its own.

torchvision turned out to be the short road. `maskrcnn_resnet50_fpn_v2` comes with COCO weights, installs with one
`pip install`, trains with a plain Python loop you can read in an evening, and exports to ONNX. So this project
keeps what was good in the old recipe — the training stages and hyperparameters follow Matterport — and runs it on
a model that is maintained. Inference is the stock torchvision pipeline with nothing bolted on: no tiling, no
padding, no post-processing.

## 1. Try it in two minutes

Everything for inference is in the repository: the weights (inference-only, fp16, ~92 MB), the built viewer and a
few freely licensed plans to click on. No COCO download, no Node.js.

Linux / macOS:

```bash
git clone https://github.com/panedrone/torch-floorplans.git && cd torch-floorplans
python -m venv venv && . venv/bin/activate
pip install -r requirements.txt     # CPU only? first: pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
python tools/serve.py               # open http://127.0.0.1:8000
```

Windows (PowerShell or cmd):

```bat
git clone https://github.com/panedrone/torch-floorplans.git
cd torch-floorplans
python -m venv venv
venv\Scripts\activate
rem NVIDIA GPU: install a CUDA build of torch first, the command for your CUDA version is on https://pytorch.org
pip install -r requirements.txt
python tools\serve.py
```

Or with Docker — the viewer (nginx) and the server (CPU PyTorch) in two containers:

```bash
docker compose up --build           # open http://localhost:8080
```

The viewer shows a plan and, next to it, the same plan with the predicted polygons in the class colours: the score
on hover, the count per class, a gallery on the right. Upload your own image or paste a URL; the ↻ on a gallery card
predicts it again. Without a GPU everything works, only slower (a couple of seconds a plan).

![The viewer: a plan, the same plan with the predicted polygons, the count per class, the gallery](assets/viewer.jpg)

<sub>In the viewer: "Grundriss Kleinsiedlung 1951" (CC BY-SA 2.5, credited at the top; this picture is under the
same license) and "Belton Plan" (public domain, credited below).</sub>

No browser needed either:

```bash
python tools/predict.py weights/r50v2_1024.pt my_plan.png --out preds    # preds/my_plan.json + preds/my_plan.png
```

![Another real plan with the predicted walls and windows](assets/belton.jpg)

<sub>"Belton Plan", Giano at English Wikipedia, public domain
([Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Belton_Plan.jpg)).</sub>

## 2. What you get back

One COCO file per image — the same format the training labels are in. We like COCO: every labelling tool, viewer and
metric already reads it, so a prediction needs no converter.

```json
{
  "info": {"description": "r50v2_1024.pt"},
  "images": [{"id": 1, "file_name": "Grundriss Kleinsiedlung 1951.png", "width": 1920, "height": 1329}],
  "categories": [{"id": 0, "name": "wall"}, {"id": 1, "name": "window"}, {"id": 2, "name": "door"},
                 {"id": 3, "name": "door2"}, {"id": 4, "name": "opening"}, {"id": 5, "name": "door-s"},
                 {"id": 6, "name": "door-f"}],
  "annotations": [
    {"id": 1, "image_id": 1, "category_id": 0, "score": 0.9998, "bbox": [262.5, 202.5, 185.6, 30.0], "area": 5568.0,
     "segmentation": [[448.1, 232.5, 262.5, 232.5, 262.5, 202.5, 448.1, 202.5]], "iscrowd": 0},
    {"id": 4, "image_id": 1, "category_id": 2, "score": 0.9996, "bbox": [1325.6, 596.2, 95.6, 84.4], "area": 8068.6,
     "segmentation": [[1421.2, 680.6, 1325.6, 680.6, 1325.6, 596.2, 1421.2, 596.2]], "iscrowd": 0}
  ]
}
```

- `segmentation` is one four-corner polygon in the pixels of *your* image — a wall may be tilted, so this, not the
  `bbox`, is what to draw.
- `score` is the one thing plain COCO labels do not have; it is the usual extension of COCO results.
- `categories` are the ones the generator writes into its labels, ids included.
- `info.description` is the checkpoint that made the prediction.

The server answers with the same file (`GET /api/inference/by-gallery`, `POST /api/inference/by-uploaded`,
`GET /api/inference/by-url`); its schema and the interactive docs are at `http://127.0.0.1:8000/docs`.

| class | what is drawn | colour in the overlay |
|---|---|---|
| `wall` | wall pieces between openings — solid, grey, hollow or hatched; pillars and stubs | blue |
| `window` | solid lines in a wall gap | magenta |
| `door` | single swing door (leaf + arc, fully or partially open) | yellow |
| `door2` | double swing door | red |
| `door-s` | sliding / pocket door | dark green |
| `door-f` | folding door | purple |
| `opening` | a single or double **dashed** line in a wall gap | green |

One drawing — one class: nothing is ever labelled two ways.

## 3. No labelling: the plans draw themselves

Labelling floor plans by hand is slow, and plans you are allowed to publish are rare. So `tools/synth_plans.py`
draws them with OpenCV and writes the image together with its exact polygons — as one plain COCO file,
`instances_synth.json`, next to the `images/` folder. Nothing home-made: whatever reads COCO reads this set, and the
predictions come back in the same format.

![Six plans straight from the generator](assets/synthetic.jpg)

Every plan gets its own look: the outline (with chamfers and bays), the wall style (solid, grey, grey with a frame,
hollow, hatched, hollow with filled corners), the pixel scale, the fonts, the dimension chains, tiled or toned
floors, furniture, room names — in Latin or Cyrillic letters — and anywhere from three big rooms to thirty small
ones.

```bash
python tools/synth_plans.py preview_set --n 24 --preview preview     # image | labels, side by side
```

![A generated plan and its labels](assets/labels.jpg)

Look at what is *not* coloured on the right: the furniture, the dimension lines, the text, and the door swings
standing in the middle of the rooms. They are look-alikes, drawn on purpose and left unlabelled.

The generator has no knobs. What is drawn and how often is written down as numbered drawing rules ("a piece of
furniture is a closed outline that no wall cuts", "a floor is lighter than every wall of its plan", …) and the
constants at the top of the file mirror them; the command line only says where to write, how many plans and with
which seed.

One honest footnote: besides its own procedural furniture the generator can paste furniture pieces and background
fragments cut from real drawings (`tools/stamps_furniture.py`, `tools/neg_review.py`) — always as unlabelled
clutter, never as a wall or a door. Their folders are not in the repository; without them the generator says so
and draws the procedural pieces only. The shipped weights were trained with them.

## 4. Teaching what is *not* a wall

A model trained on synthetic data learns the synthetic world's shortcuts. The work is a loop: run the model on real
drawings, find a mistake, ask *who taught it this?* — the answer is always "we did" — and write a new drawing rule.

Four recent ones. Each came from a wall that the model put where no wall was:

![Free pillars in a row, shelves along a wall, a sheet on a table, a blurred picture](assets/not_walls.jpg)

- **Pillars of a carport.** The model drew a wall between two free-standing pillars. In the data, two filled blocks
  on one line were always the two ends of a wall. Now rows of separate pillars are drawn too.
- **Shelves.** An outlined strip pressed to a filled wall was read as a second, hollow wall. Now such strips are
  drawn along walls — empty, with crosses, with a rod — and never labelled.
- **The sheet itself.** On a photograph the edge of the paper, its shadow and the clips holding it are long straight
  strokes. They became walls as long as the frame, because the generator's sheet always was the whole image.
- **Small pictures blown up.** Past the blur the training showed, a window smeared into a grey band and turned into
  a wall two to three times as often. Now a quarter of the plans are drawn soft.

## 5. Train your own

On Windows activate the venv with `venv\Scripts\activate`; the rest is the same.

**Step 1 — draw the data** (about three minutes, ~480 MB):

```bash
python tools/synth_plans.py data/train --n 10000 --seed 1
python tools/synth_plans.py data/val   --n 300   --seed 2     # another seed
```

**Step 2 — look at what the model will really see** after augmentation (rotations, scan noise, grey paper, a camera
in bad light, watermarks):

```bash
python tools/aug_preview.py data/train 24 --out aug_preview
```

**Step 3 — let the machine introduce itself** (once, about ten minutes, nothing else on the GPU). It finds the batch
and the number of workers that fit and writes them to `hw.json`, which `train.py` then reads by itself:

```bash
python tools/bench_hw.py --data data/train --val data/val
```

**Step 4 — train.** COCO start, 200 epochs, about two hours on an RTX 5070 (batch 2, AMP, ~4 GB of GPU memory):

```bash
python tools/train.py runs/r50v2_1024 --data data/train --val data/val --amp --ema 0.999
```

<p align="center"><img src="assets/loss.png" width="860" alt="Training and validation loss over 200 epochs"></p>

This is one of our runs: 200 epochs on 2000 synthetic plans with `--cache 96 --val-every 10`, about half a minute
per epoch. The loss is the sum of the five Mask R-CNN losses; validation is counted every 10 epochs on synthetic
plans the training never saw. It sits under the training curve because the training images are augmented and the
validation images are not. The learning rate is 0.004, a tenth of it from epoch 81 and a hundredth from epoch 170.

Worth knowing:

- `--cache 96 --val-every 10` is faster: a cache of ready scenes, so the GPU never waits for the loader, and
  validation only on the kept checkpoints. The scenes are made by light worker processes (numpy + OpenCV, no torch);
  short of system or GPU memory a worker simply waits a second instead of crashing the run.
- `--say 10` speaks the epoch and the loss through the speakers every ten epochs. Surprisingly pleasant.
- The COCO weights are downloaded by torchvision on the first run (~180 MB, cached); a local copy in
  `pretrained/maskrcnn_resnet50_fpn_v2_coco-73cbd019.pth` is used if present.

**Step 5 — predict:**

```bash
python tools/predict.py runs/r50v2_1024/e200.pt my_plans/ --out preds
```

## 6. Mix in your own labelled plans

Have real plans with the same class names? COCO JSON is enough — the export every labelling tool has, and the very
format the generator writes, so the two simply add up. Boxes without polygons are fine, and other
categories are ignored (furniture labels simply become background). Tell the tools once where they are, in
`paths.json` at the repository root (git-ignored, template: `paths.example.json`):

```json
{"FP_REAL": "../my_labelled_real_plans"}
```

A relative path is taken from the repository root, so the same file works from Linux and Windows when the data sits
on a shared disk. The training sets keep no symlinks: synthetic images are referenced relative to the set, real ones
as `${FP_REAL}/...` (an environment variable `FP_REAL` overrides the file). `FP_RUN` in the same file names the run
folder of the current training: `tools/train.py` without a run folder writes and resumes there.

```bash
# 10 000 synthetic plans, half of them downscaled to 640 (small requests are stretched to the model input in use,
# so training sees the same blur), + your real train plans repeated to 25% of the draws
python tools/synth_plans.py data/synth --n 10000 --seed 1
python tools/mix_sets.py data/train_mix --synth data/synth --small 0.5 --small-side 640 \
    --real '${FP_REAL}/annotations/train.json' '${FP_REAL}/train' --repeat 23
python tools/train.py runs/mix --data data/train_mix --val data/val --amp --ema 0.999

# the ruler: bbox AP and poly AP (the 4-corner polygon a client draws) on your real test plans, per class
python tools/eval_coco.py '${FP_REAL}/annotations/test.json' '${FP_REAL}/test' e200=runs/mix/e200.pt --merge-f
```

Choose the checkpoint by the ruler and by eye on real plans, never by the synthetic validation: the synthetic loss
keeps falling long after the real plans have stopped getting better.

## 7. Run it without PyTorch: ONNX, OpenCV, ONNX Runtime

```bash
python tools/export_onnx.py runs/r50v2_1024/e200.pt exported/model.onnx
python tools/predict_onnx.py exported/model.onnx my_plans/ --out preds_onnx          # OpenCV DNN 5.x
python tools/predict_onnx.py exported/model.onnx my_plans/ --out preds_onnx --ort    # ONNX Runtime
```

Two export-only changes keep the graph OpenCV-friendly (dense multiscale RoIAlign, raw 28×28 masks pasted in numpy);
the weights are untouched. PyTorch, OpenCV 5.1 and ONNX Runtime give the same detections.

## Training details

- Mask R-CNN ResNet-50 FPN v2 (torchvision), small anchors 16…256, 2000 / 1000 proposals, up to 400 detections,
  input side 1024, BatchNorm frozen. Hyperparameters follow Matterport Mask R-CNN.
- Stages `heads` 1–20, `4+` 21–80, `all` 81–200, LR ×0.1 from epoch 170, EMA of the weights. `--epochs 120`
  stretches all of it for a quicker check: 1–12, 13–48, 49–120, drop from 102.
- Images smaller than the input are stretched by INTER_CUBIC before the model, not by torchvision: always in
  inference (`plan_io.prepare`), in training with `--cubic-up`.
- `train.py --augment FILE`: another augmentation JSON instead of `tools/augment.json` (ablation runs).
- Augmentation (`tools/augment.py`, `augment.json`): 40% of the images left as drawn; the rest: all 8 orientations,
  affine (tilt, stretch, any angle), a downscale round trip with a random interpolation (thin dashes alias the way
  they do on real downscaled requests), scan noise, grey paper and a camera in bad light, watermarks (site names and
  logos) and dark area badges with white numbers, grey input. Masks are augmented, boxes are recomputed from them.
- `tools/serve.py` runs on the CPU by default, so the GPU stays with a training; `--gpu` puts it on CUDA. It picks
  the newest `eNNN.pt` of `${FP_RUN}` when there is one and the shipped weights otherwise — handy for watching a run
  grow up, checkpoint by checkpoint. Its predictions of gallery images are kept in `preds_web_demo/cache/`, one file
  per checkpoint, device and image version: a restart answers from there, another checkpoint, the other device or a
  changed image is predicted again.
- `tools/probe_region.py` follows one known error across checkpoints:
  ```bash
  python tools/probe_region.py plan.png 680 585 760 650 e100=runs/r50v2_1024/e100.pt e200=runs/r50v2_1024/e200.pt
  ```
- The viewer's sources are in `web/` (React 18, React-Bootstrap, Vite); `web/dist` is prebuilt. Rebuild only after
  changing it (Node 18+): `cd web && npm install && npm run build`. `npm run dev` serves it on :3001 with hot reload.

## Tests

```bash
python -m unittest discover -s tests
```

The badge at the top is this command on every push. The tests hold the generator to its own rules on a freshly drawn
set: the command line has no rule or recipe parameter, the same seed gives the same set, the COCO file is valid,
every label matches a gap that was really drawn, one drawing has one class, pillars are never hollow, furniture is
never narrower than the rule allows, floors are lighter than walls; and a prediction is written as a COCO file with
the generator's categories. They need numpy and OpenCV only — no PyTorch,
no GPU — and take about twenty seconds. Two known departures from the rules are marked as expected failures rather
than hidden.

## License

Code: MIT, see [LICENSE](LICENSE). The shipped weights were trained on generated plans only, starting from the
torchvision COCO weights (BSD-3). Fonts are not shipped; the generator uses the fonts installed on the system. The
plans in `preds_web_demo/commons` come from Wikimedia Commons, each under its own license —
see [CREDITS.txt](preds_web_demo/commons/CREDITS.txt).
