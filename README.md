# torch-floorplans

Walls, windows, doors and openings on floor-plan drawings with **Mask R-CNN trained on synthetic plans** — alone, or
mixed with your own labelled real plans.

The model starts from the torchvision COCO weights. The core of the training data is a procedural generator with exact
polygon labels; no labelling is needed for it. If you have hand-labelled real plans (COCO JSON), `tools/mix_sets.py`
mixes them in, and `tools/eval_coco.py` measures checkpoints on them. The trained model runs in PyTorch, or exported
to ONNX — in OpenCV DNN or ONNX Runtime, without PyTorch. Inference is the standard torchvision pipeline, nothing
added: no tiling, no padding.

> Status: work in progress. `weights/r50v2_1024.pt` is an intermediate checkpoint (see its `source`/`epoch`).

## Viewer

![The viewer: a plan and the same plan with the predicted walls, windows and doors](assets/viewer.png)

*"54 Queen Street floor plans", Historic American Buildings Survey, public domain ([Wikimedia Commons](https://commons.wikimedia.org/wiki/File:54_Queen_Street_floor_plans.jpg)).*

`tools/serve.py` (FastAPI) loads a checkpoint once and predicts on request (the newest `eNNN.pt` of `${FP_RUN}` when
there is one, otherwise the shipped weights); `web/` (React 18, React-Bootstrap, Vite)
shows the plan and the same plan with the predicted polygons in the class colours, the score on hover, the object
count per class and the checkpoint. Plans of the gallery folders are listed on the right; an image can also be
uploaded or given by URL, and saved into the gallery (the first folder of `GALLERY` in `serve.py`, never overwriting). The view buttons switch between fit-to-window and full size, one image or both.

To run it, see the quick start right below: `web/dist` is prebuilt, so Node.js is not needed. API docs are at
`http://127.0.0.1:8000/docs`. The same server answers the API of a .NET (WinForms) viewer on :9003
(`/api/shared`, `/api/dnn/...`; a hot reload there changes the model for both). Rebuild the UI only after changing it (Node 18+):

```bash
cd web && npm install && npm run build
```

The answers are the JSON of `predict.py`. For work on the UI, `npm run dev` in `web/` serves it on :3001 with hot
reload and passes `/api` to the server (`FP_API`, default `http://127.0.0.1:8000`).

## Quick start: inference

The repository has everything for inference: the weights (`weights/r50v2_1024.pt`, inference-only, fp16, ~92 MB),
the built viewer (`web/dist`) and a small gallery of public-domain / CC plans (`preds_web_demo/commons`, credits inside).
Neither the COCO weights nor Node.js are needed for it.

Linux / macOS:

```bash
python -m venv venv && . venv/bin/activate
pip install -r requirements.txt          # CPU only: pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu first
python tools/serve.py                    # open http://127.0.0.1:8000
python tools/predict.py weights/r50v2_1024.pt my_plan.png --out preds          # or without the viewer: JSON + overlay
```

Windows (PowerShell or cmd):

```bat
python -m venv venv
venv\Scripts\activate
rem NVIDIA GPU: install a CUDA build of torch first, the command for your CUDA version is on https://pytorch.org
pip install -r requirements.txt
python tools\serve.py
python tools\predict.py weights\r50v2_1024.pt my_plan.png --out preds
```

Without a CUDA build of torch everything runs on the CPU, only slower.

Docker: the viewer (nginx) and the server (CPU build of PyTorch) in two containers, the gallery folder mounted, so
saved images stay on the host:

```bash
docker compose up --build                # open http://localhost:8080
```

## Classes

| class | what is drawn |
|---|---|
| `wall` | wall pieces between openings — solid, grey, hollow or hatched; pillars and stubs |
| `window` | solid lines in a wall gap |
| `door` | single swing door (leaf + arc, fully or partially open) |
| `door2` | double swing door |
| `door-s` | sliding / pocket door |
| `door-f` | folding door |
| `opening` | a single or double **dashed** line in a wall gap |

One drawing — one class: a drawing is never labelled two ways. Everything else (empty passages,
dashed ceiling lines, text, furniture, dimensions) is deliberately drawn into the synthetic plans **unlabelled**, so
that the model learns what is *not* a wall or a door.

## The generator

`tools/synth_plans.py` draws a plan with OpenCV and writes the image and its COCO polygons:

- outlines with 45° and 30/60° chamfers and bays, straight and 45° inner walls;
- wall styles: solid, grey, hollow (two thin lines), hatched; inner walls sometimes in their own style;
- windows of any size, piers between windows, sidelights next to doors; several window looks, sometimes lighter
  than the walls;
- single, double, sliding and folding doors, fully or partially open, with different arcs; dashed openings; empty
  passages (unlabelled);
- noise: room names and areas, notes and dimensions, real fonts (one per plan, found on the system) or OpenCV
  Hershey, labels lying over door swings, dashed look-alikes, furniture and fixtures (bath, kitchen, beds, sofas,
  stairs, plants, TV, lamps, appliances…), titles and scale bars;
- per-plan pixel scale: from a finely detailed drawing to a coarse plan blown up;
- plans that fill the whole frame, thick outer walls (the real distributions, measured on hand labels);
- technical-drawing dimensions (chains in tiers, extension lines, axis bubbles, leader lines to notes), a short
  corridor ending in an empty passage between two door swings, floor tones per room changing in the door gaps,
  tiled floors up to the walls, threshold lines;
- pillars always filled (a square outline is furniture); hollow walls with filled junctions and jambs; door jambs as
  small outlined white blocks across the wall;
- as many empty unlabelled gaps as labelled ones; every class topped up with unlabelled look-alikes to its number
  of labels; garage fronts; a thin patio outline outside the plan;
- slanted and Cyrillic text; room names pressed to the walls;
- dense plans (8 to 30 small rooms, walls of 2.5-9 px, small openings) and closet strips in the normal plans (a
  strip 18-45 px deep behind an inner wall, 1-3 cells, a door in most cells);
- furniture by the rules of real drawings (v40): one-pixel lines at any scale, a closed outline that no wall and no
  door zone cuts, at a wall it stands at the wall's face and never grows into it, where it stands follows its kind
  (a sofa mostly free, a bed with its head on a wall, a bath in a corner), never narrower than two wall
  thicknesses, a fill is rare, light and outlined; floors are lighter than the walls;
- real furniture pieces (`tools/stamps_furniture.py`) and negative pieces cut from real plans
  (`tools/neg_review.py`) as unlabelled background, when their folders (`stamps_furniture_internal`,
  `negatives_internal/pool_v28s3/pieces` -- not in the repository) are there; without them the generator says so
  and draws the procedural pieces only.

The generator takes no rule or recipe parameter: what is drawn and how often is written down in the project's
decision record of the drawing rules, and the constants at the top of `tools/synth_plans.py` mirror it. The command
line says only where to write, how many plans and with which seed.

Preview (image | labels):

```bash
python tools/synth_plans.py preview_set --n 24 --preview preview --preview-n 24
```

## Quick start: training

On Windows activate the venv with `venv\Scripts\activate`; the rest is the same.

```bash
python -m venv venv && . venv/bin/activate
pip install -r requirements.txt        # a CUDA build of torch for training

# data: 10 000 training plans, 300 validation plans (another seed); ~3 min, ~480 MB
python tools/synth_plans.py data/train --n 10000 --seed 1
python tools/synth_plans.py data/val   --n 300   --seed 2

# what the model gets after augmentation
python tools/aug_preview.py data/train 24 --out aug_preview

# train: COCO start, 200 epochs, ~2 h on an RTX 5070 (batch 2, AMP, ~4 GB GPU memory)
python tools/train.py runs/r50v2_1024 --data data/train --val data/val --amp --ema 0.999
# faster: --cache 96 --val-every 10 -- a cache of ready scenes, so the GPU never waits for the loader and the
# memory does not grow with the workers; validation only on kept checkpoints. The scenes for the cache are made by
# light worker processes (tools/scene_worker.py: numpy + OpenCV, no torch); short of system memory (--mem-floor,
# 2 GB) or of the card's memory (--gpu-floor, 0.5 GB) a worker makes no scene and sleeps a second -- the number
# of workers is never cut for memory
# --say 10 speaks the epoch and the loss through the speakers every 10 epochs
# once per machine (about 10 minutes, nothing else on the GPU): the batch that fits and pays off, the workers
# -> hw.json, which train.py then reads by itself
python tools/bench_hw.py --data data/train --val data/val

# predict: <out>/<name>.json (polygons, class, score) and <out>/<name>.png (overlay)
python tools/predict.py runs/r50v2_1024/e200.pt my_plans/ --out preds
```

### With your own labelled real plans

Real plans with the same class names (COCO JSON; boxes are enough, other categories are ignored, so furniture labels
simply become background). Tell the tools where they are once, in `paths.json` at the repository root (git-ignored,
template: `paths.example.json`); a relative path is taken from the repository root, so the same file works from Linux
and Windows when the data sits on a shared disk:

```json
{"FP_REAL": "../my_labelled_real_plans"}
```

The training sets keep no symlinks: synthetic images are referenced relative to the set, real ones as `${FP_REAL}/...`
(an environment variable `FP_REAL` overrides the file). `FP_RUN` in the same file names the run folder of the current
training: `tools/train.py` without a run folder writes and resumes there.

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

Choose the checkpoint by the ruler and by eye on real plans, never by the synthetic validation.

The COCO weights are downloaded by torchvision on the first run (~180 MB, cached); a local copy in
`pretrained/maskrcnn_resnet50_fpn_v2_coco-73cbd019.pth` is used if present.

## Without PyTorch: ONNX, OpenCV, ONNX Runtime

```bash
python tools/export_onnx.py runs/r50v2_1024/e200.pt exported/model.onnx
python tools/predict_onnx.py exported/model.onnx my_plans/ --out preds_onnx          # OpenCV DNN 5.x
python tools/predict_onnx.py exported/model.onnx my_plans/ --out preds_onnx --ort    # ONNX Runtime
```

Two export-only changes keep the graph OpenCV-friendly (dense multiscale RoIAlign, raw 28×28 masks pasted in numpy);
the weights are untouched. PyTorch, OpenCV 5.1 and ONNX Runtime give the same detections.

## Training

- Mask R-CNN ResNet-50 FPN v2 (torchvision), small anchors 16…256, 2000 / 1000 proposals, up to 400 detections,
  input side 1024, BatchNorm frozen. Hyperparameters follow Matterport Mask R-CNN.
- Stages `heads` 1–20, `4+` 21–80, `all` 81–200, LR ×0.1 from epoch 170, EMA of the weights. `--epochs 120`
  stretches all of it for a quicker check: 1–12, 13–48, 49–120, drop from 102.
- Images smaller than the input are stretched by INTER_CUBIC before the model, not by torchvision: always in
  inference (`plan_io.prepare`), in training with `--cubic-up` (from v37c1). Short on purpose:
  a longer schedule did not help, and on real drawings the door classes started to flip.
- `train.py --augment FILE`: another augmentation JSON instead of `tools/augment.json` (ablation runs).
- Augmentation (`tools/augment.py`, `augment.json`): 40% of the images left as drawn (`p_clean`, from v37w1
  e063); the rest: all 8 orientations, affine (tilt, stretch, any angle), a
  downscale round trip with a random interpolation (thin dashes alias the way they do on real downscaled requests),
  scan noise, grey paper (a flat scan with mid-grey paper) and a camera in bad light, watermarks (site names and logos: light grey, dark grey, white and nearly
  transparent) and dark area badges with white numbers, grey input. Masks are augmented, boxes are recomputed from
  them.
- `tools/probe_region.py` follows one known error across checkpoints:
  ```bash
  python tools/probe_region.py plan.png 680 585 760 650 e100=runs/r50v2_1024/e100.pt e200=runs/r50v2_1024/e200.pt
  ```

## Limitations

- Only what the generator draws (and the real plans you mix in show) is learned. A drawing convention that neither
  knows (a new door symbol, an unusual wall style) is a blind spot until it is added.
- Very big requests are shrunk to the 1024 input: wall stubs of a few pixels can get lost.
- Photos of plans with strong perspective, hand-drawn sketches and coloured marketing plans are not covered yet.
- Output polygons are rotated rectangles (minAreaRect of the mask).

## License

Code: MIT, see [LICENSE](LICENSE). torchvision COCO weights: BSD-3. Fonts are not shipped; the generator uses fonts
installed on the system. No data and no trained weights are in this repository.
