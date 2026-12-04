"""
=== panedrone: a scene worker of train.py -- one process whose whole job is to make training scenes and hand them over
for the cache (started by data.ScenePool, never by hand). numpy and OpenCV only: it knows nothing about torch.

Before every scene it asks the guard (scenes.short_of_memory(): system memory or the card's memory short). Short ->
no scene is made: it sleeps scenes.SKIP_SLEEP and looks again. Asleep it holds no scene -- the last one was sent off
before. A scene that was made is always sent: nothing is thrown away. When the cache is full the send simply waits.
The number of workers never changes for memory (docs/adr/0027).

    python tools/scene_worker.py ADDRESS        # the key of the connection: environment variable FP_SCENE_KEY
"""
import os
import sys
import time
from multiprocessing.connection import Client

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):  # as in train.py: no thread pool per worker
    os.environ.setdefault(_v, "1")

import cv2  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import augment  # noqa: E402
import scenes  # noqa: E402


def main():
    conn = Client(sys.argv[1], authkey=bytes.fromhex(os.environ["FP_SCENE_KEY"]))
    cfg = conn.recv()  # what to make: the set, the classes, the augmentation, the floors of the guard, the seed
    np.random.seed(cfg["seed"])
    cv2.setNumThreads(1)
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


if __name__ == "__main__":
    try:
        main()
    except (EOFError, ConnectionError, KeyboardInterrupt):  # the trainer is gone, or Ctrl-C in its console: leave
        pass                                                 # quietly. Anything else is an error and is shown
