"""
=== panedrone: the augmentation as a pass of its own (docs/adr/0012): the training scenes of a whole run, spoiled by
docs/adr/0008 at the sheet's size, at most the model's (docs/adr/0014), written to disk -- images/eEEE_KKKK.png and labels/eEEE_KKKK.json (the image
entry and its COCO annotations, the category by name), one label file a scene: a loader reads only the scenes it
makes (one JSON of a whole run is 1 GB, parsed by every loader). train.py --pre DIR trains on them in order.

Scene k of epoch e comes from a random plan of the set with its own seed ("seed:e:k"): the same bytes on any number
of processes; with --once (docs/adr/0022) scene j of the run is plan j, every plan augmented once; with --draw SEED (0022, amended 2026-12-10) the plans are not read
from a set but drawn in the same worker by the generator (tools/training/generator/common/synth_plans.py, the plan j of SEED, its clean image and
labels written to --data for the audit) and augmented there at once: no worker reads the set's JSON (1.5 GB at
63600 plans, parsed by each of 18 workers, took the machine's memory). The pass keeps a
copy of the augmentation it was made with (augment.py). Every core but two works on it; the pixel-wise steps of 0008 (camera light, grey paper, noise) run
on the card, one CUDA context a process (augment.use_gpu(); --cpu: all on the processor).

    python tools/training/augmentation/augment_set.py data/aug_v47 --data data/train_v47 --augment runs/augment_v41dust.json --epochs 200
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

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import augment  # noqa: E402
import plan_source  # noqa: E402
import scenes  # noqa: E402
from banner import banner, finished  # noqa: E402
from progress import progress  # noqa: E402
import full_speed  # noqa: E402,F401  (no power throttling of a hidden window)

_W = {}  # per process: the plans, the augmentation, the job's constants
def _init(src, aug_json, out, size, seed, gpu, once=False):
    cv2.setNumThreads(1)
    if gpu:
        augment.use_gpu()
    cats_of = os.path.join(out, "plans", "categories.json") if once else src[0]  # --once: not the set's 1.5 GB
    with open(cats_of, encoding="utf-8") as fh:
        cats = {c["id"]: c["name"] for c in json.load(fh)["categories"]}
    _W.update(items=None if once else scenes.read_coco(*src), aug=augment.Augment.from_json(aug_json), out=out,
              size=size, seed=seed, cats=cats, once=once)  # --once: each job brings its plan (read here only once)


def _init_draw(synth, draw_seed, aug_json, out, size, seed, gpu, keep, resume=False):
    """the workers of --draw: the generator instead of the set; keep: the plans' images written into it; resume: a
    plan whose every scene is on disk is not drawn again"""
    cv2.setNumThreads(1)
    if gpu:
        augment.use_gpu()
    import synth_plans
    synth_plans.KEEP_PLAN = keep
    _W.update(sp=synth_plans, synth=synth, draw_seed=draw_seed, aug=augment.Augment.from_json(aug_json), out=out,
              size=size, seed=seed, cats=dict(enumerate(synth_plans.CATS)), once=True, resume=resume)


def _done(todo):
    """--resume: the objects of a plan's scenes when every one of them was written whole (its label, written after its
    image, parses), else None"""
    kept = 0
    for e, k, s in todo:
        try:
            with open(os.path.join(_W["out"], "labels", f"e{e:03d}_{k:04d}.json"), encoding="utf-8") as fh:
                kept += len(json.load(fh)["annotations"])
        except (OSError, ValueError, KeyError):
            return None
    return kept


def _draw(job):
    """(plan j, [(epoch, k, scene id)]) -> (image entry, labels, tilted, objects kept): plan j drawn into the set (its
    clean image for the audit) and made into its scenes at once, each with its own dice (docs/adr/0022)"""
    j, todo = job
    sp = _W["sp"]
    if _W.get("resume"):
        kept = _done(todo)
        if kept is not None:
            return None, [], 0, kept
    entry, anns, tilted = plan_source.one_plan((_W["synth"], _W["draw_seed"], j))
    labelled = []
    for a in anns:
        name = scenes.class_name(sp.CATS[a["category_id"]], a, scenes.CLASSES)
        if name in scenes.CLASSES:
            labelled.append((scenes.CLASSES.index(name) + 1, a))
    path = os.path.join(_W["synth"], "images", entry["file_name"])
    img = sp.LAST_PLAN  # the plan as just drawn: its scenes from memory, its file left to the audit
    kept, clean = 0, False
    for e, k, s in todo:  # one clean scene a plan (docs/adr/0040, the author 2026-12-17): two were the same bytes
        n, c = _scene(random.Random(f"{_W['seed']}:{e}:{k}"), e, k, s, entry, labelled, path, img, clean_ok=not clean)
        kept, clean = kept + n, clean or c
    return entry, anns, tilted, kept


def _one(job):
    """(epoch, k, image id) -> the number of objects kept; the image and its labels are written"""
    e, k, img_id, item = job
    r = random.Random(f"{_W['seed']}:{e}:{k}")
    if _W["once"]:  # docs/adr/0022: one fresh plan a scene, its labels in a file of its own (_split())
        with open(item, encoding="utf-8") as fh:
            d = json.load(fh)
        im, anns, path = d["image"], [(c, a) for c, a in d["anns"]], d["path"]
    else:
        im, anns, path = _W["items"][r.randrange(len(_W["items"]))]
    return _scene(r, e, k, img_id, im, anns, path)[0]


def _scene(r, e, k, img_id, im, anns, path, img=None, clean_ok=True):
    """scene k of epoch e (its dice r) from the plan im (its labels anns, its image at path, or img when it is in
    memory) -> (the objects kept, whether it came out clean); clean_ok False: never clean (its plan has a clean scene
    already, docs/adr/0040)"""
    # ~~the sheet shrunk to the network's side first, then augmented~~ (the author, 2026-12-23: augmented as the
    # picture the generator gave, then shrunk to the side by INTER_AREA, as plan_io.prepare() does at inference)
    _, rgb, polys, _ = scenes.load_image_polys(path, im, anns, 1 << 30, img)
    aug = augment.Augment({**_W["aug"].cfg, "seed": r.randrange(2 ** 63), **({} if clean_ok else {"p_clean": 0.0})})
    img, kept, keep, boxes, area = aug.augment_polys(rgb, polys)
    h, w = img.shape[:2]
    f = min(1.0, _W["size"] / max(h, w))
    if f < 1.0:
        h, w = round(h * f), round(w * f)
        img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
        kept = [[ring * f for ring in rings] for rings in kept]
        lo = (0, 0) if getattr(aug, "clean", False) else (aug.cfg["min_area_px"], aug.cfg["min_side_px"])
        k2, boxes, area = augment.boxes_from_polys(kept, h, w, *lo)  # a sliver at the network's side dropped
        kept, keep = [kept[int(j)] for j in k2], np.asarray(keep)[k2]
    name = f"e{e:03d}_{k:04d}.png"
    cv2.imwrite(os.path.join(_W["out"], "images", name), img[:, :, 0] if aug.cfg["gray"] else img[:, :, ::-1])
    out = []
    for j, rings, b, ar in zip(keep, kept, boxes, area):
        a = anns[int(j)][1]
        y0, x0, y1, x1 = (float(v) for v in b * np.float32([h, w, h, w]))
        ann = {key: v for key, v in a.items()  # "gap" (R102): in the plan's own place, moved by nothing here
               if key not in ("id", "image_id", "segmentation", "bbox", "area", "gap")}
        ann.update(id=len(out), image_id=img_id, category=_W["cats"][a["category_id"]],
                   segmentation=[[round(float(v), 2) for v in ring.reshape(-1)] for ring in rings],
                   bbox=[round(x0, 2), round(y0, 2), round(x1 - x0, 2), round(y1 - y0, 2)], area=float(ar),
                   iscrowd=0)
        out.append(ann)
    entry = {"id": img_id, "file_name": name, "width": w, "height": h, "source_plan": im["file_name"]}
    with open(os.path.join(_W["out"], "labels", name[:-4] + ".json"), "w", encoding="utf-8") as fh:
        json.dump({"image": entry, "annotations": out}, fh, separators=(",", ":"))
    return len(out), bool(getattr(aug, "clean", False))


def run(argv=None):
    """the pass (the command line's arguments, or argv): opens with its banner, closes with its time"""
    ap = argparse.ArgumentParser()
    ap.add_argument("out", help="the new pass (images/, labels/, augment.json, pass.json)")
    ap.add_argument("--data", required=True, help="the training set (instances_synth.json, images/); with --draw "
                    "the set to draw into")
    ap.add_argument("--draw", type=int, default=None, metavar="SEED",
                    help="draw the plans here, seed SEED, each augmented at once (docs/adr/0022); implies --once")
    ap.add_argument("--keep", action="store_true", help="with --draw: the clean plans and their labels kept in --data "
                    "for the audit (default: not written, the scenes made from the plan in memory; the author, "
                    "2026-12-16)")
    ap.add_argument("--augment", default=scenes.AUG_JSON, help="the recipe (docs/adr/0008), default tools/training/augmentation/augment.json")
    ap.add_argument("--epochs", type=int, default=200)
    ap.add_argument("--steps", type=int, default=318, help="scenes per epoch, as train.py --steps")
    ap.add_argument("--size", type=int, default=1024, help="the model's input side")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--workers", type=int, default=None, help="default: every core but two")
    ap.add_argument("--cpu", action="store_true", help="the card is not touched (default: the pixel-wise steps on it)")
    ap.add_argument("--resume", action="store_true", help="with --draw: a pass stopped half way goes on, the plans "
                    "whose scenes are all on disk not drawn again")
    ap.add_argument("--once", action="store_true", help="scene s is plan s mod PLANS (docs/adr/0022)")
    ap.add_argument("--plans", type=int, default=None, help="with --once or --draw: the set's plans, scene s made "
                    "from plan s mod PLANS (docs/adr/0022, amended 2026-12-15); default one plan a scene")
    a = ap.parse_args(argv)
    a.once = a.once or a.draw is not None
    if os.path.exists(os.path.join(a.out, "pass.json")):
        sys.exit(f"{a.out} already holds a pass")
    if a.resume and a.keep:
        sys.exit("--resume with --keep: the plans not drawn again would be missing from the kept set")
    banner("one pass: plans " + ("drawn" if a.draw is not None else "read") + " and augmented",
           f"{a.out} from {a.data}: {a.epochs} epochs of {a.steps} scenes, recipe {a.augment}")
    for d in ("images", "labels"):
        os.makedirs(os.path.join(a.out, d), exist_ok=True)
    # every class of the set, so that the labels are read back as they were (read_coco maps them by name)
    src = (os.path.join(a.data, "instances_synth.json"), os.path.join(a.data, "images"), scenes.CLASSES)
    jobs = [(e, k, (e - 1) * a.steps + k) for e in range(1, a.epochs + 1) for k in range(a.steps)]
    n_plans = min(a.plans or len(jobs), len(jobs))
    if a.once and a.draw is None:  # the set's labels split, one file a plan, by a process of its own that gives its
        # memory back before the workers start: 1.5 GB of JSON at 63600 plans is many GB parsed, and parsed by each of
        # 18 workers, or held by this process next to them, it took the machine's memory (2026-12-10)
        split = os.path.join(a.out, "plans")
        if not all(os.path.isfile(os.path.join(split, f)) for f in (f"{n_plans - 1:06d}.json", "categories.json")):
            p = multiprocessing.get_context("spawn").Process(target=_split, args=(src, split, n_plans))
            p.start()
            p.join()
            if p.exitcode:
                sys.exit(f"--once: the labels of {a.data} not split (exit {p.exitcode})")
        jobs = [job + (os.path.join(split, f"{job[2] % n_plans:06d}.json"),) for job in jobs]
    elif a.draw is None:
        jobs = [job + (None,) for job in jobs]
    n = a.workers or max(1, (os.cpu_count() or 1) - 2)
    t0, n_obj = time.time(), 0
    if a.draw is not None:
        n_obj = _draw_all(a, [(j, jobs[j::n_plans]) for j in range(n_plans)], n, t0)
    else:
        init = (src, a.augment, a.out, a.size, a.seed, not a.cpu, a.once)
        with multiprocessing.get_context("spawn").Pool(n, _init, init) as pool:
            for i, k in enumerate(pool.imap(_one, jobs, chunksize=8)):
                n_obj += k
                progress(i, len(jobs), t0, "scenes")
    shutil.rmtree(os.path.join(a.out, "plans"), ignore_errors=True)  # the split labels, done with
    shutil.copyfile(a.augment, os.path.join(a.out, "augment.json"))
    shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "augment.py"),
                    os.path.join(a.out, "augment.py"))  # the augmentation as it made the pass (0022)
    with open(os.path.join(a.out, "pass.json"), "w", encoding="utf-8") as fh:
        json.dump({"data": a.data, "augment": a.augment, "epochs": a.epochs, "steps": a.steps, "size": a.size,
                   "seed": a.seed, "pad": True, "gpu": not a.cpu, "once": a.once, "draw": a.draw, "plans": n_plans},  # docs/adr/0014: small sheets kept as they are
                  fh, indent=1)
    print(f"{len(jobs)} scenes ({a.epochs} epochs of {a.steps}), {n_obj} objects, in {a.out}, "
          f"{time.time() - t0:.0f} s, {n} processes" + ("" if a.cpu else ", the card"))
    finished()


def _split(src, split, n):
    """the labels of the set's first n plans, one file a plan (split/IIIIII.json: the image entry, its labelled
    annotations, the image's path); plan j must be image j"""
    with open(src[0], encoding="utf-8") as fh:
        cats = json.load(fh)["categories"]
    items = scenes.read_coco(*src)
    if len(items) < n or any(it[0]["id"] != j for j, it in enumerate(items[:n])):
        sys.exit(f"{len(items)} plans, {n} wanted: plan j must be image j")
    os.makedirs(split, exist_ok=True)
    with open(os.path.join(split, "categories.json"), "w", encoding="utf-8") as fh:
        json.dump({"categories": cats}, fh)  # what the workers read instead of the whole set
    t0 = time.time()
    for j, (im, anns, path) in enumerate(items[:n]):
        with open(os.path.join(split, f"{j:06d}.json"), "w", encoding="utf-8") as fh:
            json.dump({"image": im, "anns": anns, "path": path}, fh, separators=(",", ":"))
        progress(j, n, t0, "plans split")


def _draw_all(a, jobs, n, t0):
    """--draw: the plans drawn and augmented by the workers; with --keep the set's labels (instances_synth.json)
    written here, as synth_plans.generate() writes them, and its images by the workers -> the objects kept in the
    scenes"""
    import synth_plans
    os.makedirs(os.path.join(a.data, "images") if a.keep else a.data, exist_ok=True)
    coco = {"images": [], "annotations": [], "categories": [{"id": i, "name": c} for i, c in enumerate(synth_plans.CATS)]}
    n_obj = n_tilted = skipped = 0
    what = f"gen 1 aug {sum(len(js) for _, js in jobs) / max(len(jobs), 1):.1f}"  # a plan drawn once, its scenes
    init = (a.data, a.draw, a.augment, a.out, a.size, a.seed, not a.cpu, a.keep, a.resume)
    with multiprocessing.get_context("spawn").Pool(n, _init_draw, init) as pool:
        for i, (entry, anns, tilted, k) in enumerate(pool.imap(_draw, jobs, chunksize=4)):
            if a.keep and entry is not None:
                coco["images"].append(entry)
                for ann in anns:
                    coco["annotations"].append({"id": len(coco["annotations"]), **ann})
            n_tilted += tilted
            n_obj += k
            skipped += entry is None  # --resume: a plan found on disk, not drawn
            progress(i, len(jobs), t0, what, skipped)
    if a.keep:
        with open(os.path.join(a.data, "instances_synth.json"), "w", encoding="utf-8") as fh:
            json.dump(coco, fh)
        print(f"{len(jobs)} plans, {len(coco['annotations'])} objects ({n_tilted} tilted walls/windows) -> {a.data}")
    return n_obj


if __name__ == "__main__":
    run()
