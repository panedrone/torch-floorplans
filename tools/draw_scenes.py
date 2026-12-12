"""
=== panedrone: the training scenes of a whole run, drawn and spoiled in one pass (docs/adr/0022, the author
2026-12-12: generation and augmentation go in one pass, nothing is done to the set afterwards). A worker draws plan j
with the generator (tools/synth_plans.py, the plan j of the plans' seed), keeps its clean image and labels in --data
for the audit, and there and then makes every scene of the run that is its own -- the scenes s with s mod PLANS == j,
three a plan at 21 200 plans, each with its own dice ("seed:e:k") -- from the sheet it holds in memory, spoiled by
docs/adr/0008 at the sheet's size, at most the model's (docs/adr/0014). Nothing is read back from the disk; there is
no other way to make a pass (the script that made one from a set's files, tools/augment_set.py, is removed).

Written: images/eEEE_KKKK.png and labels/eEEE_KKKK.json (the image entry and its COCO annotations, the category by
name), one label file a scene: a loader reads only the scenes it makes. train.py --pre DIR trains on them in order.
The pass keeps a copy of the augmentation it was made with (augment.py, augment.json). Every core but two works on
it, on the processor (a CUDA context a worker next to the generator's took the machine's memory).

    python tools/draw_scenes.py data/aug_v110 --data data/synth_v110 --augment runs/augment_v101.json --plans 21200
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
from banner import banner, finished  # noqa: E402
from progress import progress  # noqa: E402
import full_speed  # noqa: E402,F401  (no power throttling of a hidden window)

_W = {}  # per process: the generator, the augmentation, the job's constants


def _init(synth, plan_seed, aug_json, out, size, seed, chaos):
    cv2.setNumThreads(1)
    import synth_plans
    synth_plans.set_chaos(chaos)  # ADR 0023
    _W.update(sp=synth_plans, synth=synth, plan_seed=plan_seed, aug=augment.Augment.from_json(aug_json), out=out,
              size=size, seed=seed, cats=dict(enumerate(synth_plans.CATS)))


def _plan(job):
    """(plan id, its scenes) -> (image entry, labels, tilted, objects kept): plan j drawn into the set (its clean image
    for the audit) and every scene of the run that is its own made at once, from the sheet as the generator holds it"""
    j, mine = job
    sp = _W["sp"]
    entry, anns, tilted = sp._one_plan((_W["synth"], _W["plan_seed"], j))
    labelled = []
    for a in anns:
        name = scenes.class_name(sp.CATS[a["category_id"]], scenes.CLASSES)
        if name in scenes.CLASSES:
            labelled.append((scenes.CLASSES.index(name) + 1, a))
    sheet = sp._SHEET_PX  # as written to the set: grey, or BGR
    rgb = cv2.cvtColor(sheet, cv2.COLOR_GRAY2RGB if sheet.ndim == 2 else cv2.COLOR_BGR2RGB)
    _, rgb, polys, _ = scenes.sheet_polys(rgb, entry, labelled, _W["size"])
    n = 0
    for e, k, img_id in mine:
        r = random.Random(f"{_W['seed']}:{e}:{k}")
        n += _scene(r, e, k, img_id, entry, labelled, rgb.copy(), polys)
    return entry, anns, tilted, n


def _scene(r, e, k, img_id, im, anns, rgb, polys):
    """scene k of epoch e (its dice r) from the plan im (its labels anns, its sheet rgb at the model's size, its
    objects polys) -> the objects kept"""
    aug = augment.Augment({**_W["aug"].cfg, "seed": r.randrange(2 ** 63)})
    img, kept, keep, boxes, area = aug.augment_polys(rgb, polys)
    h, w = img.shape[:2]
    name = f"e{e:03d}_{k:04d}.png"
    cv2.imwrite(os.path.join(_W["out"], "images", name), img[:, :, 0])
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


def run(argv=None):
    """the pass (the command line's arguments, or argv): opens with its banner, closes with its time"""
    ap = argparse.ArgumentParser()
    ap.add_argument("out", help="the new pass (images/, labels/, augment.json, pass.json)")
    ap.add_argument("--data", required=True, help="the set to draw into (images/, instances_synth.json)")
    ap.add_argument("--plans", type=int, default=None, metavar="N",
                    help="N plans for the run's scenes, plan j makes the scenes s with s %% N == j (default: a plan a "
                         "scene)")
    ap.add_argument("--plan-seed", type=int, default=1, help="the seed of the plans (tools/synth_plans.py --seed)")
    ap.add_argument("--augment", default=scenes.AUG_JSON, help="the recipe (docs/adr/0008), default tools/augment.json")
    ap.add_argument("--epochs", type=int, default=200)
    ap.add_argument("--steps", type=int, default=318, help="scenes per epoch, as train.py --steps")
    ap.add_argument("--size", type=int, default=1024, help="the model's input side")
    ap.add_argument("--seed", type=int, default=0, help="the seed of the scenes' dice")
    ap.add_argument("--workers", type=int, default=None, help="default: every core but two")
    ap.add_argument("--chaos", action="store_true", help="the plans in the chaos mode of docs/adr/0023")
    a = ap.parse_args(argv)
    scenes_all = [(e, k, (e - 1) * a.steps + k) for e in range(1, a.epochs + 1) for k in range(a.steps)]
    n_plans = len(scenes_all) if a.plans is None else a.plans
    if not 0 < n_plans <= len(scenes_all):
        sys.exit("--plans: from 1 to the number of scenes")
    if os.path.exists(os.path.join(a.out, "pass.json")):
        sys.exit(f"{a.out} already holds a pass")
    banner("one pass: plans drawn and spoiled" + " (chaos)" * a.chaos, f"{a.out} from {a.data}: {n_plans} plans, {a.epochs} epochs of "
           f"{a.steps} scenes", f"augmentation {a.augment}")
    for d in (os.path.join(a.out, "images"), os.path.join(a.out, "labels"), os.path.join(a.data, "images")):
        os.makedirs(d, exist_ok=True)
    import synth_plans
    jobs = [(j, scenes_all[j::n_plans]) for j in range(n_plans)]  # a plan with every scene of the run that is its own
    coco = {"info": {"chaos": a.chaos}, "images": [], "annotations": [],
            "categories": [{"id": i, "name": c} for i, c in enumerate(synth_plans.CATS)]}
    n = a.workers or max(1, (os.cpu_count() or 1) - 2)
    t0, n_obj, n_tilted = time.time(), 0, 0
    init = (a.data, a.plan_seed, a.augment, a.out, a.size, a.seed, a.chaos)
    with multiprocessing.get_context("spawn").Pool(n, _init, init) as pool:
        for i, (entry, anns, tilted, k) in enumerate(pool.imap(_plan, jobs, chunksize=4)):
            coco["images"].append(entry)
            for ann in anns:
                coco["annotations"].append({"id": len(coco["annotations"]), **ann})
            n_tilted += tilted
            n_obj += k
            progress(i, len(jobs), t0, "plans drawn and augmented")
    with open(os.path.join(a.data, "instances_synth.json"), "w", encoding="utf-8") as fh:  # as synth_plans.generate()
        json.dump(coco, fh)
    print(f"{len(jobs)} plans, {len(coco['annotations'])} objects ({n_tilted} tilted walls/windows) -> {a.data}")
    shutil.copyfile(a.augment, os.path.join(a.out, "augment.json"))
    shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "augment.py"),
                    os.path.join(a.out, "augment.py"))  # the augmentation as it made the pass (0022)
    with open(os.path.join(a.out, "pass.json"), "w", encoding="utf-8") as fh:
        json.dump({"data": a.data, "augment": a.augment, "epochs": a.epochs, "steps": a.steps, "size": a.size,
                   "seed": a.seed, "plans": n_plans, "plan_seed": a.plan_seed}, fh, indent=1)
    print(f"{len(scenes_all)} scenes ({a.epochs} epochs of {a.steps}), {n_obj} objects, in {a.out}, "
          f"{time.time() - t0:.0f} s, {n} processes")
    finished()


if __name__ == "__main__":
    run()
