"""
=== panedrone: synthetic floor-plan dataset (output of tools/training/generator/common/synth_plans.py) for torchvision Mask R-CNN.

Polygons first, boxes never: every annotation becomes a mask, augmentation (tools/training/augmentation/augment.py) works on the masks only,
and the GT boxes are recomputed from the augmented masks.
"""
import atexit
import json
import os
import queue
import subprocess
import sys
import threading
import time
from multiprocessing.connection import Client, Listener

import numpy as np
import torch

import augment
import scenes
from scenes import (AUG_JSON, CLASSES, TRAIN_CLASSES, WALL3_CLASSES, WALL_STYLE_CLASSES, WALL_SUBCLASS,  # noqa: F401
                    ann_mask, class_name, gpu_free_gb, gray3, load_image, ram_gb, read_coco, short_of_memory)


class PlanDataset(torch.utils.data.Dataset):
    """train=True: random draws with augmentation, steps_per_epoch items per epoch; train=False: every plan once,
    grey, no augmentation (validation)."""

    def __init__(self, data_dir, train, aug_json=AUG_JSON, steps_per_epoch=None, classes=CLASSES, compact=False,
                 up_to=None, mem_floor=0.0, gpu_floor=0.0, down_to=None, neg=False):
        self.neg = neg  # docs/adr/0065: the picture turned over (the validation of a run on the negative)
        # mem_floor / gpu_floor: GB of system memory (commit) / of the card's memory below which a draw is not made
        # at all -- the worker asks the guard (short_of_memory()) before the scene, sleeps a moment and gives back
        # None (collate() drops it). The guard is asked here and nowhere else: the cache does not think, a scene
        # that was made always goes into it. The number of workers stays as it is (2026-12-04, the author: memory
        # is guarded per scene, not by fewer producers)
        self.mem_floor, self.gpu_floor = mem_floor, gpu_floor
        # compact: a scene small enough to cache by the hundred -- the image uint8, the masks packed 8 px per byte
        # (a plan of 50 objects: 6 MB instead of 62); unpack() restores both on the GPU
        self.compact = compact
        self.up_to = up_to  # docs/adr/0003: small images stretched by INTER_CUBIC to this side, see load_image()
        self.down_to = down_to  # docs/adr/0012: big images shrunk by INTER_AREA to this side, see load_image()
        self.src = (f"{data_dir}/instances_synth.json", f"{data_dir}/images", classes)
        self.items = read_coco(*self.src)
        if not self.items:
            raise FileNotFoundError(f"no annotated images in {data_dir}")
        self.n_items = len(self.items)
        self.train = train
        self.aug = augment.Augment.from_json(aug_json) if train else None
        # docs/adr/0010: a run is colour when its augmentation keeps colour; the validation follows it
        self.colour = not augment.load_config(aug_json)["gray"]
        self.steps_per_epoch = steps_per_epoch if train else None

    def __getstate__(self):
        # a loader worker reads the labels itself: sent along, they are 15 MB per worker, and on Windows the workers
        # then start one after another, each waiting for its copy (12 workers: 22 s before the first scene)
        d = dict(self.__dict__)
        d["items"] = None
        return d

    def __len__(self):
        return self.steps_per_epoch or self.n_items

    def __getitem__(self, idx):
        if short_of_memory(self.mem_floor, self.gpu_floor):
            time.sleep(scenes.SKIP_SLEEP)  # short of memory: no scene now -- a sleep and an early return
            return None
        if self.items is None:
            self.items = read_coco(*self.src)
        i = np.random.randint(len(self.items)) if self.steps_per_epoch else idx
        im, anns, path = self.items[i]
        return self.prepare(*load_image(path, im, anns, self.up_to, self.down_to))

    def prepare(self, im, rgb, masks, labels):
        img, boxes, labels, m, image_id, area = scenes.scene(im, rgb, masks, labels, self.aug if self.train else None,
                                                                    colour=self.colour)
        if self.neg:
            img = 255 - img
        target = {"boxes": torch.from_numpy(boxes), "labels": torch.from_numpy(labels),
                  "masks": torch.from_numpy(m.astype(np.uint8)), "image_id": image_id,
                  "area": torch.from_numpy(area)}
        if self.compact:
            target["mask_w"] = int(target["masks"].shape[-1])
            target["masks"] = torch.from_numpy(np.packbits(target["masks"].numpy().astype(bool), axis=-1))
            return torch.from_numpy(img).permute(2, 0, 1), target
        x = torch.from_numpy(img).permute(2, 0, 1).float() / 255.0
        return x, target


class PreScenes(torch.utils.data.Dataset):
    """the scenes of a pass of tools/training/augmentation/augment_set.py (docs/adr/0012), in the order of the run: item i is scene i % steps
    of epoch i // steps + 1. Each is read from its own label file and image; no augmentation, grey, at the size the
    pass was made at"""

    def __init__(self, pre_dir, classes=CLASSES, mem_floor=0.0, gpu_floor=0.0):
        self.dir, self.classes = pre_dir, classes
        self.mem_floor, self.gpu_floor = mem_floor, gpu_floor
        with open(os.path.join(pre_dir, "pass.json"), encoding="utf-8") as fh:
            self.info = json.load(fh)
        self.n_items = self.info["epochs"] * self.info["steps"]
        self.items = range(self.n_items)  # for the count train.py prints
        self.colour = False

    def __len__(self):
        return self.n_items

    def __getitem__(self, i):
        if short_of_memory(self.mem_floor, self.gpu_floor):
            time.sleep(scenes.SKIP_SLEEP)
            return None
        name = f"e{i // self.info['steps'] + 1:03d}_{i % self.info['steps']:04d}"
        with open(os.path.join(self.dir, "labels", name + ".json"), encoding="utf-8") as fh:
            d = json.load(fh)
        anns = []
        for a in d["annotations"]:
            c = class_name(a["category"], a, self.classes)
            if c in self.classes:
                anns.append((self.classes.index(c) + 1, a))
        im = d["image"]
        img, boxes, labels, m, image_id, area = scenes.scene(
            *load_image(os.path.join(self.dir, "images", name + ".png"), im, anns))
        # compact (unpack() on the card): the masks packed 8 px per byte, the image uint8. Unpacked, a batch of 4 was
        # ~300 MB of masks and 50 MB of float image copied to the card while it stood idle (53 + 10 ms of a 228 ms
        # step, v47p e014; docs/adr/0012)
        target = {"boxes": torch.from_numpy(boxes), "labels": torch.from_numpy(labels),
                  "masks": torch.from_numpy(np.packbits(m, axis=-1)), "mask_w": int(m.shape[-1]),
                  "image_id": image_id, "area": torch.from_numpy(area)}
        return torch.from_numpy(np.ascontiguousarray(img.transpose(2, 0, 1))), target


class PlanScenes(torch.utils.data.Dataset):
    """tools/training/generator/common/plan_scene.py's scenes as a torch dataset (train.py --draw without --cache; the test of the same bytes as
    the pass): item i is scene i of the run"""

    def __init__(self, draw, plans, epochs, steps, aug_json, size=1024, seed=0, classes=CLASSES, mem_floor=0.0,
                 gpu_floor=0.0, neg=False, shake=0.0):
        import plan_scene
        self.plans = plan_scene.Plans(draw, plans, steps, aug_json, size, seed, classes, neg, shake)
        self.mem_floor, self.gpu_floor = mem_floor, gpu_floor
        self.n_items = epochs * steps
        self.items = range(self.n_items)  # for the count train.py prints
        self.colour = False

    def __len__(self):
        return self.n_items

    def __getitem__(self, i):
        if short_of_memory(self.mem_floor, self.gpu_floor):
            time.sleep(scenes.SKIP_SLEEP)
            return None
        img, t = self.plans.scene(i)
        return torch.from_numpy(np.ascontiguousarray(img.transpose(2, 0, 1))), {
            k: (torch.from_numpy(v) if isinstance(v, np.ndarray) else v) for k, v in t.items()}


class DrawnScenes(torch.utils.data.Dataset):
    """the scenes of a training on the plans drawn on the fly, read from the first cache (tools/training/torch/scene_store.py; the
    author, 2026-12-26: the readers of the file pass, their source the memory): whatever i is, the next scene
    of the store is taken (2026-12-30: any scene will do, docs/adr/0075) -- waiting while it has none -- and made here: the PNG read
    back, the masks drawn (plan_scene.unpack()). One connection a loader worker"""

    def __init__(self, address, key, n_items):
        self.address, self.key, self.n_items = address, key, n_items
        self.items = range(n_items)  # for the count train.py prints
        self.colour = False
        self.conn = None

    def __getstate__(self):
        d = dict(self.__dict__)
        d["conn"] = None  # each loader worker its own
        return d

    def __len__(self):
        return self.n_items

    def __getitem__(self, i):
        import plan_scene
        if self.conn is None:
            self.conn = Client(self.address, authkey=self.key)
        self.conn.send(("get",))
        img, t = plan_scene.unpack(self.conn.recv())
        return torch.from_numpy(np.ascontiguousarray(img.transpose(2, 0, 1))), {
            k: (torch.from_numpy(v) if isinstance(v, np.ndarray) else v) for k, v in t.items()}


class WallScenes(torch.utils.data.Dataset):
    """the author's ADR of 2026-12-23 (walls, not plans): every scene drawn on the fly by tools/training/generator/walls/walls_gen.py and
    augmented here, in the order of the run -- item i is scene i % steps of epoch i // steps + 1, drawn from the seed
    seed * 10**9 + i, so a run started again gets the same scenes. The picture augmented at its own size, then shrunk
    to the model's side by INTER_AREA, as tools/training/augmentation/augment_set.py and the inference do (docs/adr/0061); grey, compact as
    PreScenes"""

    def __init__(self, seed, epochs, steps, aug_json, size=1024, classes=CLASSES, mem_floor=0.0, gpu_floor=0.0):
        self.seed, self.size, self.classes = seed, size, classes
        self.mem_floor, self.gpu_floor = mem_floor, gpu_floor
        self.cfg = augment.load_config(aug_json)
        self.n_items = epochs * steps
        self.items = range(self.n_items)  # for the count train.py prints
        self.colour = False

    def __len__(self):
        return self.n_items

    def __getitem__(self, i):
        if short_of_memory(self.mem_floor, self.gpu_floor):
            time.sleep(scenes.SKIP_SLEEP)
            return None
        return self.make(i)

    def make(self, i):
        import cv2
        import walls_gen
        s = self.seed * 10 ** 9 + int(i)
        if getattr(self, "stats", None) is None:  # one a loader's worker: what its drawings came out as so far
            self.stats = walls_gen.Stats()
        grey, objs = walls_gen.draw(s, self.stats)
        objs = [(self.classes.index(c) + 1, rings) for c, rings in objs if c in self.classes]
        rgb = cv2.cvtColor(grey, cv2.COLOR_GRAY2RGB)
        aug = augment.Augment({**self.cfg, "seed": s})
        img, kept, keep, boxes, area = aug.augment_polys(rgb, [rings for _, rings in objs])
        h, w = img.shape[:2]
        f = min(1.0, self.size / max(h, w))
        if f < 1.0:
            h, w = round(h * f), round(w * f)
            img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
            kept = [[ring * f for ring in rings] for rings in kept]
            lo = (0, 0) if getattr(aug, "clean", False) else (aug.cfg["min_area_px"], aug.cfg["min_side_px"])
            k2, boxes, area = augment.boxes_from_polys(kept, h, w, *lo)  # a sliver at the network's side dropped
            kept, keep = [kept[int(j)] for j in k2], np.asarray(keep)[k2]
        labels = np.array([objs[int(j)][0] for j in keep], np.int64)
        m = np.zeros((len(kept), h, w), np.uint8)
        for k, rings in enumerate(kept):  # the masks by ann_mask()'s rule
            for ring in rings:
                cv2.fillPoly(m[k], [np.round(np.asarray(ring, np.float64).reshape(-1, 2)).astype(np.int32)], 1)
        bx = np.asarray(boxes, np.float32).reshape(-1, 4)[:, [1, 0, 3, 2]] * np.array([w, h, w, h], np.float32)
        img = gray3(img)
        target = {"boxes": torch.from_numpy(bx), "labels": torch.from_numpy(labels),
                  "masks": torch.from_numpy(np.packbits(m > 0, axis=-1)), "mask_w": int(w),
                  "image_id": int(i), "area": torch.from_numpy(np.asarray(area, np.float32))}
        return torch.from_numpy(np.ascontiguousarray(img.transpose(2, 0, 1))), target


def unpack(x, target, dev):
    """a compact scene (PlanDataset(compact=True)) -> float image and uint8 masks on the device"""
    t = {k: (v.to(dev, non_blocking=True) if torch.is_tensor(v) else v) for k, v in target.items()}
    w = t.pop("mask_w")
    shifts = torch.arange(7, -1, -1, device=dev, dtype=torch.uint8)
    m = (t["masks"].unsqueeze(-1) >> shifts) & 1  # N x H x W/8 x 8, most significant bit first (np.packbits)
    t["masks"] = m.reshape(m.shape[0], m.shape[1], -1)[..., :w].contiguous()
    return x.to(dev, non_blocking=True).float().div_(255.0), t


def collate(batch):
    """None (a draw skipped for want of memory, PlanDataset.mem_floor) is dropped; all of them: ((), ())"""
    batch = [b for b in batch if b is not None]
    return tuple(zip(*batch)) if batch else ((), ())


class ScenePool:
    """the scene workers of a training: n processes of tools/training/torch/scene_worker.py -- numpy and OpenCV, no torch -- that make
    compact training scenes all the time, each asking the guard before a scene (scenes.short_of_memory()) and
    sleeping when it says no. A torch DataLoader worker commits 1.2 GB asleep (torch alone is 0.83), one of these
    next to nothing, so a sleeping worker really gives the memory of its scene back (docs/adr/0011).

    Iterating gives what a DataLoader of batch 1 with collate() gives: ((image,), (target,)) for a scene, ((), ())
    for a draw a worker skipped. A finished scene waits in a queue of n until the cache takes it; with the queue full
    the workers wait with one finished scene each. No scene is dropped; the number of workers is fixed."""

    def __init__(self, n, data_dir, classes, aug_json=AUG_JSON, up_to=None, mem_floor=0.0, gpu_floor=0.0, plans=None,
                 store=False):
        """plans: the plans drawn by the workers themselves (tools/training/generator/common/plan_scene.py: draw, plans, steps, aug_json, size,
        seed, classes, order = run_order()'s arguments), worker k of n making scenes k, k + n, ... of the run.
        store (with plans; the author, 2026-12-26): the workers put the scenes as drawn into the first cache
        (tools/training/torch/scene_store.py, a process of its own started here), nothing comes to this process; DrawnScenes reads
        them from self.store_address with self.key"""
        self.q, self.closed, self.failed, self.started = queue.Queue(maxsize=n), False, False, False
        key = os.urandom(16)
        self.key = key
        self.listener = Listener(authkey=key)
        here = os.path.dirname(os.path.abspath(__file__))
        worker = os.path.join(here, "scene_worker.py")
        env, exe = dict(os.environ, FP_SCENE_KEY=key.hex()), sys.executable
        if os.name == "nt" and getattr(sys, "_base_executable", exe) != exe:
            # a venv's python.exe is a stub that starts the real one as its child: twice the processes, and stopping
            # the stub leaves the child. Start the real interpreter the way multiprocessing does
            env["__PYVENV_LAUNCHER__"], exe = exe, sys._base_executable
        self.store, self.store_address = None, None
        if store:
            self.store = subprocess.Popen([exe, os.path.join(here, "scene_store.py")], env=env, stdout=subprocess.PIPE,
                                          text=True)
            self.store_address = self.store.stdout.readline().strip()
            if not self.store_address:
                raise RuntimeError("the scene store stopped before it said its address (its error is above)")
            self.store_conn = Client(self.store_address, authkey=key)
        cfg = {"src": (f"{data_dir}/instances_synth.json", f"{data_dir}/images", classes), "aug_json": aug_json,
               "up_to": up_to, "mem_floor": mem_floor, "gpu_floor": gpu_floor, "plans": plans, "n": n,
               "store": self.store_address}
        seed = int.from_bytes(os.urandom(4), "little")
        low = {}  # the plans drawn by the workers: below the trainer (the author, 2026-12-23), the system giving the
        # processor to the training first and the rest to them -- no threshold of the processor's load
        if plans and os.name == "nt":
            low = {"creationflags": subprocess.BELOW_NORMAL_PRIORITY_CLASS}
        elif plans:
            low = {"preexec_fn": lambda: os.nice(10)}
        self.procs = [subprocess.Popen([exe, worker, self.listener.address], env=env, **low) for _ in range(n)]
        atexit.register(self.close)
        threading.Thread(target=self._start_watch, args=(key,), daemon=True).start()
        for i in range(n):
            conn = self.listener.accept()
            if self.failed:
                raise RuntimeError("a scene worker stopped before it connected (its error is above)")
            conn.send(dict(cfg, seed=(seed + i) % 2 ** 32, k=i))
            threading.Thread(target=self._pump, args=(conn,), daemon=True).start()
        self.started = True

    def _start_watch(self, key):
        """accept() has no timeout: a worker that dies before it connects would hang the start for ever"""
        while not self.started and not self.closed:
            if any(p.poll() is not None for p in self.procs):
                self.failed = True
                Client(self.listener.address, authkey=key).close()  # wakes accept()
                return
            time.sleep(0.5)

    def _pump(self, conn):
        try:
            while True:
                self.q.put(conn.recv())
        except (EOFError, OSError):  # the worker is gone: __iter__ sees it by its exit code
            pass

    def __iter__(self):
        while True:
            dead = [p.returncode for p in self.procs if p.poll() is not None]
            if dead and not self.closed:
                raise RuntimeError(f"{len(dead)} scene worker(s) stopped, exit codes {dead} (their errors are above)")
            try:
                s = self.q.get(timeout=1.0)
            except queue.Empty:
                continue
            if s is None:
                yield (), ()
                continue
            img, t = s
            yield (torch.from_numpy(img).permute(2, 0, 1),), (
                {k: (torch.from_numpy(v) if isinstance(v, np.ndarray) else v) for k, v in t.items()},)

    def store_stats(self):
        """the first cache: "N scenes X.XG", and LOW xK -- the draws skipped for want of memory since the last call"""
        if self.store is not None and self.store.poll() is not None:
            raise RuntimeError(f"the scene store stopped, exit code {self.store.returncode} (its error is above)")
        dead = [p.returncode for p in self.procs if p.poll() is not None]
        if dead:
            raise RuntimeError(f"{len(dead)} scene worker(s) stopped, exit codes {dead} (their errors are above)")
        self.store_conn.send(("stats",))
        n, b, low = self.store_conn.recv()
        return f"store {n} scenes {b / 2 ** 30:.1f}G free ram {scenes.ram_gb()[0]:.1f}G" + (f" LOW x{low}" if low else "")

    def close(self):
        self.closed = True
        for p in self.procs + ([self.store] if self.store is not None else []):
            if p.poll() is None:
                p.terminate()
