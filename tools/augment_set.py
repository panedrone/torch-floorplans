"""
=== panedrone: the augmentation as a pass of its own (docs/adr/0012): the training scenes of a whole run, spoiled by
docs/adr/0008 at the sheet's size, at most the model's (docs/adr/0014), written to disk -- images/eEEE_KKKK.png and labels/eEEE_KKKK.json (the image
entry and its COCO annotations, the category by name), one label file a scene: a loader reads only the scenes it
makes (one JSON of a whole run is 1 GB, parsed by every loader). train.py --pre DIR trains on them in order.

Scene k of epoch e comes from a random plan of the set with its own seed ("seed:e:k"): the same bytes on any number
of processes. Every core but two works on it; the pixel-wise steps of 0008 (camera light, grey paper, noise) run
on the card, one CUDA context a process (augment.use_gpu(); --cpu: all on the processor).

    python tools/augment_set.py data/aug_v47 --data data/train_v47 --augment runs/augment_v41dust.json --epochs 200
"""
import argparse
import json
import multiprocessing
import os
import random
import shutil
import sys
import time

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):  # one thread per process: the pass is
    os.environ.setdefault(_v, "1")                                         # parallel over plans

import cv2  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import augment  # noqa: E402
import scenes  # noqa: E402
from progress import progress  # noqa: E402

_W = {}  # per process: the plans, the augmentation, the job's constants
def _init(src, aug_json, out, size, seed, gpu):
    cv2.setNumThreads(1)
    if gpu:
        augment.use_gpu()
    with open(src[0], encoding="utf-8") as fh:
        cats = {c["id"]: c["name"] for c in json.load(fh)["categories"]}
    _W.update(items=scenes.read_coco(*src), aug=augment.Augment.from_json(aug_json), out=out, size=size, seed=seed,
              cats=cats)


def _one(job):
    """(epoch, k, image id) -> the number of objects kept; the image and its labels are written"""
    e, k, img_id = job
    r = random.Random(f"{_W['seed']}:{e}:{k}")
    im, anns, path = _W["items"][r.randrange(len(_W["items"]))]
    _, rgb, polys, _ = scenes.load_image_polys(path, im, anns, _W["size"])
    aug = augment.Augment({**_W["aug"].cfg, "seed": r.randrange(2 ** 63)})
    img, kept, keep, boxes, area = aug.augment_polys(rgb, polys)
    h, w = img.shape[:2]
    name = f"e{e:03d}_{k:04d}.png"
    cv2.imwrite(os.path.join(_W["out"], "images", name), img[:, :, 0] if aug.cfg["gray"] else img[:, :, ::-1])
    out = []
    for j, rings, b, ar in zip(keep, kept, boxes, area):
        a = anns[int(j)][1]
        y0, x0, y1, x1 = (float(v) for v in b * np.float32([h, w, h, w]))
        ann = {key: v for key, v in a.items() if key not in ("id", "image_id", "segmentation", "bbox", "area")}
        ann.update(id=len(out), image_id=img_id, category=_W["cats"][a["category_id"]],
                   segmentation=[[round(float(v), 2) for v in ring.reshape(-1)] for ring in rings],
                   bbox=[round(x0, 2), round(y0, 2), round(x1 - x0, 2), round(y1 - y0, 2)], area=float(ar),
                   iscrowd=0)
        out.append(ann)
    entry = {"id": img_id, "file_name": name, "width": w, "height": h, "source_plan": im["file_name"]}
    with open(os.path.join(_W["out"], "labels", name[:-4] + ".json"), "w", encoding="utf-8") as fh:
        json.dump({"image": entry, "annotations": out}, fh, separators=(",", ":"))
    return len(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", help="the new pass (images/, labels/, augment.json, pass.json)")
    ap.add_argument("--data", required=True, help="the training set (instances_synth.json, images/)")
    ap.add_argument("--augment", default=scenes.AUG_JSON, help="the recipe (docs/adr/0008), default tools/augment.json")
    ap.add_argument("--epochs", type=int, default=200)
    ap.add_argument("--steps", type=int, default=318, help="scenes per epoch, as train.py --steps")
    ap.add_argument("--size", type=int, default=1024, help="the model's input side")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--workers", type=int, default=None, help="default: every core but two")
    ap.add_argument("--cpu", action="store_true", help="the card is not touched (default: the pixel-wise steps on it)")
    a = ap.parse_args()
    if os.path.exists(os.path.join(a.out, "pass.json")):
        sys.exit(f"{a.out} already holds a pass")
    for d in ("images", "labels"):
        os.makedirs(os.path.join(a.out, d), exist_ok=True)
    # every class of the set, so that the labels are read back as they were (read_coco maps them by name)
    src = (os.path.join(a.data, "instances_synth.json"), os.path.join(a.data, "images"), scenes.CLASSES)
    jobs = [(e, k, (e - 1) * a.steps + k) for e in range(1, a.epochs + 1) for k in range(a.steps)]
    n = a.workers or max(1, (os.cpu_count() or 1) - 2)
    t0, n_obj = time.time(), 0
    init = (src, a.augment, a.out, a.size, a.seed, not a.cpu)
    with multiprocessing.get_context("spawn").Pool(n, _init, init) as pool:
        for i, k in enumerate(pool.imap(_one, jobs, chunksize=8)):
            n_obj += k
            progress(i, len(jobs), t0, "scenes")
    shutil.copyfile(a.augment, os.path.join(a.out, "augment.json"))
    with open(os.path.join(a.out, "pass.json"), "w", encoding="utf-8") as fh:
        json.dump({"data": a.data, "augment": a.augment, "epochs": a.epochs, "steps": a.steps, "size": a.size,
                   "seed": a.seed, "pad": True, "gpu": not a.cpu},  # docs/adr/0014: small sheets kept as they are
                  fh, indent=1)
    print(f"{len(jobs)} scenes ({a.epochs} epochs of {a.steps}), {n_obj} objects, in {a.out}, "
          f"{time.time() - t0:.0f} s, {n} processes" + ("" if a.cpu else ", the card"))


if __name__ == "__main__":
    main()
