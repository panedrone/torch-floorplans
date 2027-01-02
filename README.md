# torch-floorplans

![python](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)
![pytorch](https://img.shields.io/badge/PyTorch-2.4%2B-EE4C2C?logo=pytorch&logoColor=white)
![torchvision](https://img.shields.io/badge/torchvision-0.19%2B-EE4C2C?logo=pytorch&logoColor=white)
[![license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**Give it a floor plan, get the walls, windows and doors back as polygons.** A Mask R-CNN trained without a
single labelled real plan: every training image is drawn by a generator, labels included.

![The viewer: a real plan and what the model finds on it — walls, windows, doors](assets/viewer.jpg)

*In the viewer, left: a German settlement house of 1951. Right: the same sheet after the model — walls blue, windows
magenta, doors yellow. Nobody labelled this drawing, or any drawing like it.*
<sub>"Grundriss Kleinsiedlung 1951", Arbeitsgemeinschaft für zeitgemäßes Bauen e.V., Kiel, CC BY-SA 2.5
([Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Grundriss_Kleinsiedlung_1951.png)); the picture above
is under the same license.</sub>

> **Status: work in progress.** The shipped weights (`weights/r50v2_1024.pt`) are an intermediate checkpoint: good
> on clean drawings, weaker on photographed and unusual ones.

## Contents

1. [Why PyTorch](#why-pytorch)
2. [Try it in two minutes](#1-try-it-in-two-minutes)
3. [What you get back](#2-what-you-get-back)
4. [No labelling: the plans draw themselves](#3-no-labelling-the-plans-draw-themselves)
5. [Train your own](#4-train-your-own)
6. [Mix in your own labelled plans](#5-mix-in-your-own-labelled-plans)
7. [Run it without PyTorch](#6-run-it-without-pytorch-onnx-opencv-onnx-runtime)
8. [Training details](#training-details) · [Layout](#layout) · [Tests](#tests) · [License](#license)

## Why PyTorch

For years the usual road to Mask R-CNN went through TensorFlow: Matterport's `Mask_RCNN`, or the TensorFlow Object
Detection API with its protobuf configs and TFRecords. Both still sit on GitHub with thousands of stars, and both
are frozen in the versions of their time — getting one of them to run on a current GPU and a current Python is a
project of its own.

torchvision turned out to be the short road. `maskrcnn_resnet50_fpn_v2` comes with COCO weights, installs with one
`pip install`, trains with a plain Python loop you can read in an evening, and exports to ONNX. So this project
keeps what was good in the old recipe — the training stages and hyperparameters follow Matterport — and runs it on
a model that is maintained.

## 1. Try it in two minutes

Everything for inference is in the repository: the weights (inference-only, fp16, ~92 MB), the built viewer and a
few freely licensed plans to click on. No COCO download, no Node.js.

Linux / macOS:

```bash
git clone https://github.com/panedrone/torch-floorplans.git && cd torch-floorplans
python -m venv venv && . venv/bin/activate
pip install -r requirements.txt     # CPU only? first: pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
python backend/main.py              # open http://127.0.0.1:9003
```

Windows (PowerShell or cmd):

```bat
git clone https://github.com/panedrone/torch-floorplans.git
cd torch-floorplans
python -m venv venv
venv\Scripts\activate
rem NVIDIA GPU: install a CUDA build of torch first, the command for your CUDA version is on https://pytorch.org
pip install -r requirements.txt
python backend\main.py
```

Or with Docker — the viewer (nginx) and the server (CPU PyTorch) in two containers:

```bash
docker compose up --build           # open http://localhost:8080
```

The viewer shows a plan and, next to it, the same plan with the predicted polygons in the class colours: the score
on hover, the count per class, a gallery on the right. Upload your own image or paste a URL; the ↻ on a gallery card
predicts it again. Without a GPU everything works, only slower (a couple of seconds a plan). The screenshot at the
top is this viewer.

No browser needed either:

```bash
python tools/inference/predict.py weights/r50v2_1024.pt my_plan.png --out preds    # preds/my_plan.json + preds/my_plan.png
```

## 2. What you get back

One COCO file per image — the same format the training labels are in. Every labelling tool, viewer and metric
already reads COCO, so a prediction needs no converter.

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

- `segmentation` is one polygon in the pixels of *your* image, four corners or more — a wall may be tilted or
  stepped, so this, not the `bbox`, is what to draw.
- `score` is the one thing plain COCO labels do not have; it is the usual extension of COCO results.
- `categories` are the ones the generator writes into its labels, ids included.
- `info.description` is the checkpoint that made the prediction.

The server answers with the same file (`GET /api/inference/by-gallery`, `POST /api/inference/by-uploaded`,
`GET /api/inference/by-url`); its schema and the interactive docs are at `http://127.0.0.1:9003/docs`.

| class | what is drawn | colour in the overlay |
|---|---|---|
| `wall` | wall pieces between openings — solid or grey; pillars and stubs | blue |
| `window` | solid lines in a wall gap | magenta |
| `door` | single swing door (leaf + arc, fully or partially open); a double door is two of them | yellow |
| `door-s` | sliding door | dark green |
| `door-f` | folding door | purple |
| `opening` | a double **dashed** line in a wall gap | brown |

One drawing — one class: nothing is ever labelled two ways.

## 3. No labelling: the plans draw themselves

Labelling floor plans by hand is slow, and plans you are allowed to publish are rare. So `tools/training/generator/common/synth_plans.py`
draws them with OpenCV and writes the image together with its exact polygons — as one plain COCO file,
`instances_synth.json`, next to the `images/` folder. Whatever reads COCO reads this set, and the predictions come
back in the same format.

![Six plans straight from the generator](assets/synthetic.jpg)

Every plan gets its own look: the outline (any polygon, chamfers and slanted sides included), the wall style (solid, grey, grey with a frame),
the pixel scale, the dimension chains, tiled or toned floors, furniture — and anywhere from three big
rooms to thirty small ones.

```bash
python tools/training/generator/common/synth_plans.py preview_set --n 24 --preview preview     # image | labels, side by side
```

![A generated plan and its labels](assets/labels.jpg)

Look at what is *not* coloured on the right: the furniture, the dimension lines and the door swings standing in the
middle of the rooms. They are look-alikes, drawn on purpose and left unlabelled.

The generator has no knobs. What is drawn and how often is fixed by its drawing rules; the command line only says
where to write, how many plans and with which seed.

If your drawings have a style of their own, the drawing rules are taught that style from a handful of your sheets,
and the model is trained anew on plans drawn in it — still without a single hand-labelled plan.

## 4. Train your own

On Windows activate the venv with `venv\Scripts\activate`; the rest is the same.

**The whole build in one command** -- the data of the version named in `tools/training/version.py`, its audit, the training:

```bash
python build.py
```

No arguments; started again after a stop, it goes on from where it stopped. The steps below are a smaller build by hand.

**Step 1 — draw the data** (a few minutes, ~480 MB):

```bash
python tools/training/generator/common/synth_plans.py data/train --n 10000 --seed 1
python tools/training/generator/common/synth_plans.py data/val   --n 300   --seed 2     # another seed
```

**Step 2 — look at what the model will really see** after augmentation (rotations, scan noise, grey paper, a camera
in bad light, watermarks):

```bash
python tools/training/augmentation/aug_preview.py data/train 24 --out aug_preview
```

**Step 3 — let the machine introduce itself** (once, about ten minutes, nothing else on the GPU). It finds the batch
and the number of workers that fit and writes them to `hw.json`, which `train.py` then reads by itself:

```bash
python tools/training/torch/bench_hw.py --data data/train --val data/val
```

**Step 4 — train.** COCO start, 200 epochs, about two hours on an RTX 5070 (AMP, ~4 GB of GPU memory at batch 2):

```bash
python tools/training/torch/train.py runs/r50v2_1024 --data data/train --val data/val --amp --ema 0.999
```

<p align="center"><img src="assets/loss.png" width="860" alt="Training loss of the shipped weights over 200 epochs"></p>

The run of the shipped weights: 200 epochs of 1000 scenes drawn on the fly, no plan shown twice, the heads alone for
the first 40, then ResNet stage 4 and up, one learning rate a stage; from epoch 131 on the scenes have stray triangles, diamonds and circles too. The thick line is the sum of the five Mask R-CNN
losses, the thin ones are three of its parts. There is no validation curve: a build is measured at its end, on a
test set drawn by its own code.

Worth knowing:

- `--cache 96 --val-every 10` is faster: a cache of ready scenes, so the GPU never waits for the loader, and
  validation only on the kept checkpoints.
- The COCO weights are downloaded by torchvision on the first run (~180 MB, cached); a local copy in
  `pretrained/maskrcnn_resnet50_fpn_v2_coco-73cbd019.pth` is used if present.

**Step 5 — predict:**

```bash
python tools/inference/predict.py runs/r50v2_1024/e200.pt my_plans/ --out preds
```

## 5. Mix in your own labelled plans

Have real plans with the same class names? COCO JSON is enough — the export every labelling tool has, and the very
format the generator writes, so the two simply add up. Boxes without polygons are fine, and other categories are
ignored. Tell the tools once where the plans are, in `paths.json` at the repository root (git-ignored, template:
`paths.example.json`):

```json
{"FP_REAL": "../my_labelled_real_plans"}
```

A relative path is taken from the repository root; an environment variable `FP_REAL` overrides the file.

```bash
# synthetic plans + your real train plans, each repeated 23 times
python tools/training/generator/common/synth_plans.py data/synth --n 10000 --seed 1
python tools/training/torch/mix_sets.py data/train_mix --synth data/synth \
    --real '${FP_REAL}/annotations/train.json' '${FP_REAL}/train' --repeat 23
python tools/training/torch/train.py runs/mix --data data/train_mix --val data/val --amp --ema 0.999

# bbox AP and polygon AP (the polygon a client draws) on your real test plans, per class
python tools/inference/eval_coco.py '${FP_REAL}/annotations/test.json' '${FP_REAL}/test' e200=runs/mix/e200.pt --merge-f
```

Choose the checkpoint by this evaluation and by eye on real plans, not by the synthetic validation: the synthetic
loss keeps falling long after the real plans have stopped getting better.

## 6. Run it without PyTorch: ONNX, OpenCV, ONNX Runtime

```bash
python tools/inference/export_onnx.py runs/r50v2_1024/e200.pt exported/model.onnx
python tools/inference/predict_onnx.py exported/model.onnx my_plans/ --out preds_onnx          # OpenCV DNN 5.x
python tools/inference/predict_onnx.py exported/model.onnx my_plans/ --out preds_onnx --ort    # ONNX Runtime
```

The export keeps the graph OpenCV-friendly and leaves the weights untouched. PyTorch, OpenCV 5.1 and ONNX Runtime
give the same detections.

The viewer runs without Python too: `goserve/` is its server in Go (Fiber), the model run by ONNX Runtime. It needs
Go with a C compiler, ONNX Runtime 1.31.0 (its shared library: `FP_ORT_LIB` in `paths.json` or the environment) and
the exported file:

```bash
python tools/inference/export_onnx.py weights/r50v2_1024.pt exported/r50v2_1024.onnx
cd goserve && go run ./cmd/viewer_server      # open http://localhost:9004
```

## Training details

- Mask R-CNN ResNet-50 FPN v2 (torchvision), small anchors 16…256, 2000 / 1000 proposals, up to 400 detections,
  input side 1024, BatchNorm frozen. Hyperparameters follow Matterport Mask R-CNN.
- Stages: `heads` for epochs 1–40, then `4+`; EMA of the weights. `--epochs N` scales the stages to another length.
- Augmentation (`tools/training/augmentation/augment.py`, `tools/training/augmentation/augment.json`): a quarter of the scenes each are clean,
  augmented, turned by up to 15 degrees, turned and augmented; the augmentation: a slight shear and perspective, scan
  noise, grey paper and a camera in bad light, watermarks, area badges and dust, grey input. Masks are augmented, boxes are recomputed from them.
- `backend/main.py` (the server, by layers: handlers, services, the model; see its docstring) runs on the CPU by
  default, so the GPU stays with a training; `--gpu` puts it on CUDA. It serves the shipped weights (`weights/r50v2_1024.pt`).
- The viewer's sources are in `web/` (React 18, React-Bootstrap, Vite); `web/dist` is prebuilt. Rebuild only after
  changing it (Node 18+): `cd web && npm install && npm run build`. `npm run dev` serves it on :3001 with hot reload.

## Layout

```
build.py              the whole build in one command
backend/              the viewers' server: handlers/ (routes only), services/ (the logic), engine.py (the model)
tools/common/         what training and inference share: the model, plan_io, paths, the training schedule
tools/training/       the build (build_run.py, version.py) over three parts:
  generator/common/    the plan generator (synth_plans.py) and its shared parts, stands and audits of the whole plan
  generator/walls/     walls; windows/, doors/ (sliding doors and openings too), fireplaces/: each class's part of
                       the generator, its brushes, its stand and audit
  augmentation/        the augmentation and its recipe (augment.json)
  torch/               the training, the scenes fed to it, the weights shipped
tools/inference/      prediction, ONNX, the evaluation on a labelled set (eval_coco)
goserve/              the viewer's server in Go: Fiber, ONNX Runtime; handlers/, services/, engine/ (the model)
web/                  the viewer (React)
tests/                the tests
```

## Tests

```bash
python -m unittest discover -s tests
cd goserve && go test ./...
```

The tests hold the generator to its own rules on a freshly drawn
set: the same seed gives the same set, the COCO file is valid, every label matches a gap that was really drawn, one
drawing has one class, no wall is an empty outline, furniture is never narrower than the rule allows, floors are
lighter than walls; and a prediction is written as a COCO file with the generator's categories. They need numpy and
OpenCV only — no PyTorch, no GPU — and take about half a minute.

## License

Code: MIT, see [LICENSE](LICENSE). The shipped weights were trained on generated plans only, starting from the
torchvision COCO weights (BSD-3). Fonts are not shipped; the generator uses the fonts installed on the system. The
plans in `preds_web_demo/commons` come from Wikimedia Commons, each under its own license —
see [CREDITS.txt](preds_web_demo/commons/CREDITS.txt).
