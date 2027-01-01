"""
=== panedrone: a scene worker of train.py -- one process whose whole job is to make training scenes and hand them over
for the cache (started by data.ScenePool, never by hand). numpy and OpenCV only: it knows nothing about torch.

Before every scene it asks the guard (scenes.short_of_memory(): system memory or the card's memory short). Short ->
no scene is made: it sleeps scenes.SKIP_SLEEP and looks again. Asleep it holds no scene -- the last one was sent off
before. A scene that was made is always sent: nothing is thrown away. When the cache is full the send simply waits.
The number of workers never changes for memory (docs/adr/0011).

With "plans" in what it is told (train.py --draw --cache, the author 2026-12-23) it draws the plans of
tools/training/generator/common/synth_plans.py itself and makes their scenes (tools/training/generator/common/plan_scene.py): worker k of n takes scenes k, k + n, ... of
the run's order, each once; when its share is done it waits.

    python tools/training/torch/scene_worker.py ADDRESS        # the key of the connection: environment variable FP_SCENE_KEY
"""
import os
import sys
import time
from multiprocessing.connection import Client

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):  # as in train.py: no thread pool per worker
    os.environ.setdefault(_v, "1")

import cv2  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import augment  # noqa: E402
import scenes  # noqa: E402


def main():
    conn = Client(sys.argv[1], authkey=bytes.fromhex(os.environ["FP_SCENE_KEY"]))
    cfg = conn.recv()  # what to make: the set, the classes, the augmentation, the floors of the guard, the seed
    np.random.seed(cfg["seed"])
    cv2.setNumThreads(1)
    if cfg.get("plans"):
        return plans(conn, cfg)
    items = scenes.read_coco(*cfg["src"])
    aug = augment.Augment.from_json(cfg["aug_json"])
    while True:
        if scenes.short_of_memory(cfg["mem_floor"], cfg["gpu_floor"]):
            time.sleep(scenes.SKIP_SLEEP)
            conn.send(None)  # "skipped": the trainer counts it (LOW in its step line)
            continue
        im, anns, path = items[np.random.randint(len(items))]
        try:
            s = scenes.pack(*scenes.scene(*scenes.load_image(path, im, anns, cfg["up_to"]), aug))
        except MemoryError:  # the guard said yes and the memory went meanwhile: the same skip
            time.sleep(scenes.SKIP_SLEEP)
            conn.send(None)
            continue
        conn.send(s)
        del s


def plans(conn, cfg):
    """the plans drawn here: scenes k, k + n, ... of the run, each once (tools/training/generator/common/plan_scene.py)"""
    import itertools

    import plan_scene
    p = cfg["plans"]
    maker = plan_scene.Plans(p["draw"], p["plans"], p["steps"], p["aug_json"], p["size"], p["seed"], p["classes"],
                              p.get("neg", False), p.get("shake", 0.0))
    todo = itertools.islice(plan_scene.run_order(*p["order"]), cfg["k"], None, cfg["n"])
    store = cfg.get("store")  # the first cache (tools/training/torch/scene_store.py, the author 2026-12-26): the scene
    # as drawn goes there, PNG and polygons, and the readers of the training make it; else to the trainer, made here
    out = Client(store, authkey=bytes.fromhex(os.environ["FP_SCENE_KEY"])) if store else conn  # the trainer's
    # connection kept open all the same: its end watches this worker
    low = ("low",) if store else None
    for i in todo:
        while scenes.short_of_memory(cfg["mem_floor"], cfg["gpu_floor"]):
            time.sleep(scenes.SKIP_SLEEP)
            out.send(low)  # "skipped": counted (LOW in the trainer's step line); the scene is made after
        try:
            s = maker.drawn(i) if store else maker.scene(i)
        except MemoryError:  # the guard said yes and the memory went meanwhile: the same scene again after a sleep
            time.sleep(scenes.SKIP_SLEEP)
            out.send(low)
            s = maker.drawn(i) if store else maker.scene(i)
        out.send(("put", i, s) if store else s)
        del s
    while True:  # its share done: the run ends before long
        time.sleep(60)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, ConnectionError, KeyboardInterrupt):  # the trainer is gone, or Ctrl-C in its console: leave
        pass                                                 # quietly. Anything else is an error and is shown
