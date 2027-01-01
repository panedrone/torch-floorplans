"""
=== panedrone: train torchvision Mask R-CNN v2 on synthetic floor plans (tools/training/generator/common/synth_plans.py), from COCO weights.

Stages (SCHEDULE, the one place, docs/adr/0015, 0019): epochs 1..20 'heads' LR 1e-3, 21..120 '4+' LR 1e-3 (2026-12-27,
v210: epochs of 2000 scenes; ~~1..40, 41..200~~ of 1000; no 'all': res2-res3 stay COCO's; two stages, 1..40 and 41..180, no slow end, since 2026-12-29, docs/adr/0015);
another --epochs stretches all of it (--epochs 60: 10 / 60,
docs/adr/0002); the LR is scaled linearly by the batch. SGD momentum 0.9, weight decay 1e-4, grad-norm
clip 5.0, mixed precision with --amp. --steps images per epoch drawn at random from the training set; with --pre the
scenes of a pass of tools/training/augmentation/augment_set.py are read in order instead (docs/adr/0012).
Validation loss on --val-n FIXED plans of the validation set every epoch (comparable numbers).
At the start the run writes its synthetic set into run.json, and the checkpoints of every other run in runs/ go to
the Recycle Bin ("keep": true and runs without run.json are left; docs/adr/0016); the augmentation passes in use by
neither this run nor a "keep" run are deleted.
A run that trains its last epoch writes the inference copy of that checkpoint to weights/r50v2_1024.pt and becomes
the "keep" run (docs/adr/0016; --no-ship: not this run).
--ema D keeps an exponential moving average of the weights; eNNN.pt then hold the EMA weights as "model" (what
predict.py loads) and the raw ones as "model_raw". eNNN.pt is written every --keep-every epochs, 5 (the author,
2026-12-27: "let it be every five"; ~~after every epoch, the one between deleted~~ the same day, ~~every 10~~ before:
ten epochs lost to a reboot), at the ends of the stages and after the last epoch; all of them stay.
There is no last.pt: --resume goes on from the newest eNNN.pt (fresh momentum), so a power cut costs five epochs at
most; the shipped weights are made from the last eNNN.pt.

    python tools/training/generator/common/synth_plans.py data/train --n 10000 --seed 1
    python tools/training/generator/common/synth_plans.py data/val --n 300 --seed 2
    python tools/training/torch/train.py runs/r50v2_1024 --data data/train --val data/val --amp --ema 0.999
    python tools/training/torch/train.py --data data/train --val data/val --amp --ema 0.999   # run folder = ${FP_RUN} (tools/common/paths.py)
    python tools/training/augmentation/augment_set.py data/aug --data data/train --epochs 200            # docs/adr/0012
    python tools/training/torch/train.py runs/r50v2_1024_pre --pre data/aug --val data/val --amp --ema 0.999
"""
import os

# before numpy / torch are imported, here and in every loader worker (they inherit the environment): one thread for the
# maths libraries. OpenBLAS otherwise reserves memory for a thread per core in EVERY process -- 0.6 GB of commit a
# worker on 20 cores, for threads a worker never uses (docs/adr/0011)
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import collections
import gc
import itertools
import json
import re
import os
import subprocess
import sys
import threading
import time

import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import model as mdl  # noqa: E402
import paths  # noqa: E402
import full_speed  # noqa: E402,F401  (no power throttling of a hidden window)
import audit_sets  # noqa: E402
import clean_passes  # noqa: E402
import clean_runs  # noqa: E402
import ship  # noqa: E402
from banner import banner, finished  # noqa: E402
from progress import SEP, head  # noqa: E402  (how a log line begins: the time on the way, ETA, the processor's load)
from data import (AUG_JSON, TRAIN_CLASSES, WALL_STYLE_CLASSES, DrawnScenes, PlanDataset, PlanScenes, PreScenes, ScenePool, WallScenes,  # noqa: E402
                  collate, gpu_free_gb, ram_gb, unpack)

from schedule import SCHEDULE, parse_schedule, scaled_schedule, stage_of  # noqa: E402  (tools/common/schedule.py: the one place)


# colours on a terminal, and through a pipe when FP_COLOR=1 (build.py prints the build's output in its console,
# which shows the colours); else a log written to a file stays plain text (and keeps the EPOCH {json} line)
TTY = sys.stdout.isatty() or os.environ.get("FP_COLOR") == "1"
if TTY and os.name == "nt":
    os.system("")  # switches the Windows console to ANSI escape codes


def val_text(v, prev):
    """the validation loss of the epoch line: bright blue when it fell since the last validation, bold yellow when it
    rose (the author: the steady magenta read as an alarm when the loss was falling), bold when there is none before"""
    if prev is None:
        return col(f"val {v:.4f}", 1)
    d = v - prev
    return col(f"val {v:.4f}", "1;94" if d <= 0 else "1;33") + col(f" ({d:+.4f})", 94 if d <= 0 else 33)


def col(text, code):
    """1 bold, 2 dim, 90 grey, 32 green, 33 yellow, 35 magenta, 36 cyan, 94 bright blue, "38;5;100" olive; "1;32" =
    bold green. No red (the author): a log that looks like an alarm is read as one; what needs attention is bold
    yellow"""
    return f"[{code}m{text}[0m" if TTY else str(text)


def say(text):
    """speak a line through the speakers, not waiting for it: Windows' own synthesizer (System.Speech), `say` on
    macOS, spd-say on Linux; silently nothing when there is none"""
    try:
        if os.name == "nt":
            ps = ("Add-Type -AssemblyName System.Speech; "
                  f"(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{text}')")
            subprocess.Popen(["powershell", "-NoProfile", "-Command", ps], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        else:
            subprocess.Popen(["say" if sys.platform == "darwin" else "spd-say", text], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
    except OSError:
        pass


def worker_init(wid):
    np.random.seed((torch.initial_seed() + wid) % 2 ** 32)
    # one thread per data worker: OpenCV otherwise starts a pool over all cores in EVERY worker
    import cv2
    cv2.setNumThreads(1)
    torch.set_num_threads(1)
    threading.Thread(target=_die_with_parent, daemon=True).start()


def _die_with_parent():
    """a loader worker must not outlive the trainer. torch's own watchdog only looks while the worker waits for work;
    a worker whose finished scene nobody reads any more (the trainer was killed: Ctrl-C, a closed terminal) hangs for
    ever in the queue's feeder thread, holding its memory. Wait on the parent process itself and leave at once."""
    import multiprocessing
    import multiprocessing.connection
    parent = multiprocessing.parent_process()
    if parent is not None:
        multiprocessing.connection.wait([parent.sentinel])
        os._exit(0)


def _snap(x):
    """a copy of a state (tensors in nested dicts / lists) that later steps cannot change; stays on its device"""
    if torch.is_tensor(x):
        return x.detach().clone()
    if isinstance(x, dict):
        return {k: _snap(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return type(x)(_snap(v) for v in x)
    return x


def save_durable(obj, path):
    """torch.save through a .tmp file that is on the disk (fsync) before it replaces path. Without the fsync a power
    loss right after os.replace left neither file readable: the rename was on the disk, the data not yet
    (v36w1, 2026-12-03: last.pt gone, last.pt.tmp unreadable, 5 epochs lost)"""
    with open(path + ".tmp", "wb") as f:
        torch.save(obj, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(path + ".tmp", path)


def newest_kept(run_dir):
    """-> the eNNN.pt of the highest epoch in run_dir, or None"""
    kept = [f for f in os.listdir(run_dir) if re.fullmatch(r"e\d+\.pt", f)] if os.path.isdir(run_dir) else []
    return os.path.join(run_dir, max(kept, key=lambda f: int(f[1:-3]))) if kept else None


def append_durable(path, line):
    """one line appended and on the disk (the same power loss left zero bytes at the end of epochs.jsonl)"""
    with open(path, "a") as f:
        f.write(line)
        f.flush()
        os.fsync(f.fileno())


class Writer(threading.Thread):
    """writes eNNN.pt from a snapshot; not a daemon: a file is never left half-written at exit.
    join() raises in the trainer whatever the writing failed with (a full disk must stop the run, not pass unseen).
    There is no last.pt (the author, 2026-12-08): --resume goes on from the newest eNNN.pt, and the shipped weights
    are made from the last one -- the EMA weights the viewer showed (last.pt held the raw ones under "model", so the
    shipped copy was the raw weights)"""

    def __init__(self, ck=None, ema=None, ema_n=0, kept=None, decay=0.0, drop=None):
        """drop: the file of the epoch before, deleted once this one is on the disk (one that is not kept)"""
        super().__init__()
        self.args, self.error = (ck, ema, ema_n, kept, decay, drop), None
        if ck is not None:
            self.start()

    def run(self):
        ck, ema, ema_n, kept, decay, drop = self.args
        keep = None
        try:
            keep = dict(ck)
            if ema is not None:  # viewer / predict.py load "model" -> the EMA weights; --resume takes "model_raw"
                keep.update(model={k: v.cpu() for k, v in ema.items()}, model_raw=ck["model"], ema=decay,
                            ema_n=ema_n)
            save_durable(keep, kept)
            if drop and os.path.exists(drop):
                os.remove(drop)
        except BaseException as e:
            self.error = e
        # let the snapshot go, now: left to the cyclic garbage collector it stayed on the GPU for epochs (the device
        # memory in use grew by a snapshot every epoch or two, v31s3m: 4.2 -> 7.8 GB in 23 epochs)
        self.args = ck = ema = keep = None
        gc.collect()

    def join(self, timeout=None):
        if self.is_alive():
            super().join(timeout)
        if self.error is not None:
            e, self.error = self.error, None
            raise RuntimeError("writing the checkpoint failed") from e


def free_ram_gb():
    """physical memory the system can still give out, GB"""
    return ram_gb()[0]


def gpu_used_gb():
    """GPU memory taken right now by everybody (the desktop, other programs, this process), GB; None when nvidia-smi
    cannot tell. torch.cuda.mem_get_info() is no use: on Windows it does not show what other processes hold"""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=20).stdout
        return float(out.strip().splitlines()[0]) / 1024
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        return None


PIN_DEPTH = 2  # batches pinned ahead of the step (docs/adr/0012, amended 2026-12-07)


def _pinned(v):
    """a batch (tuples, lists, dicts of tensors) with every tensor in pinned memory"""
    if torch.is_tensor(v):
        return v.pin_memory()
    if isinstance(v, (list, tuple)):
        return type(v)(_pinned(x) for x in v)
    if isinstance(v, dict):
        return {k: _pinned(x) for k, x in v.items()}
    return v


def pinned_ahead(it, depth):
    """the batches of `it`, each pinned by a thread of its own `depth` batches ahead of the step: the copy to the card
    stays asynchronous (non_blocking), and the pinned memory is a few batches -- the DataLoader's own pin_memory
    pinned every batch its workers had made, 24 at 6 workers x prefetch 4, 1.9 GB of shared GPU memory in the Task
    Manager (docs/adr/0012, amended 2026-12-07). An error of the loader is raised in the trainer"""
    import queue
    q, end = queue.Queue(maxsize=depth), object()

    def run():
        try:
            for batch in it:
                q.put(_pinned(batch))
            q.put(end)
        except BaseException as e:  # noqa: BLE001 -- handed over to the trainer as it is
            q.put(e)

    threading.Thread(target=run, name="pin", daemon=True).start()
    while True:
        v = q.get()
        if v is end:
            return
        if isinstance(v, BaseException):
            raise v
        yield v


def cap_gpu_memory(dev, cap_gb):
    """a hard limit on the GPU memory of this process (docs/adr/0011). Without it Windows lets a step that does not fit
    spill into "shared GPU memory" -- system RAM -- and the training crawls on, 20 times slower, instead of failing
    (batch 8 on 12 GB: 1.4 s an image against 0.07). cap_gb None: what is free at the start, less 1 GB for the CUDA
    context and the allocator's slack; 0: no limit"""
    if dev.type != "cuda" or cap_gb == 0:
        return None
    idx = dev.index if dev.index is not None else torch.cuda.current_device()
    total = torch.cuda.get_device_properties(idx).total_memory / 2 ** 30
    if cap_gb is None:
        used = gpu_used_gb()
        cap_gb = total - (used if used is not None else 0.0) - 1.0
    cap_gb = max(1.0, min(cap_gb, total))
    torch.cuda.set_per_process_memory_fraction(cap_gb / total, idx)
    print(f"GPU memory limit {cap_gb:.1f} of {total:.1f} GB (a step that needs more fails instead of going to "
          f"shared memory)", flush=True)
    return cap_gb * 2 ** 30


def gpu_watch(dev, cap, high=0.9, pause=0.2, most=25):
    """the guard before a step: this process holding more than `high` of its GPU limit -> the allocator's cache is
    given back and, while it is still that high (the checkpoint writer's snapshot, ...), short pauses, at most `most`
    of them -- then the step goes ahead anyway (running out of memory is caught there). -> the number of pauses.
    In-process numbers only: cheap, and they are what the limit is counted against"""
    if cap is None:
        return 0
    if torch.cuda.memory_reserved(dev) < high * cap:
        return 0
    torch.cuda.empty_cache()
    n = 0
    while n < most and torch.cuda.memory_allocated(dev) >= high * cap:
        time.sleep(pause)
        torch.cuda.empty_cache()
        n += 1
    return n


def ema_pairs(net, ema):
    """the state of the net paired ONCE with its EMA copies, for ema_update(): state_dict() gives views of the
    net's own storage, and the net keeps its tensors for the whole run (every update of them is in place), so the
    lists stay current. -> (EMA floats, the net's floats in the same order, [(EMA, net)] of the integer buffers)"""
    sd = net.state_dict()
    fl = [k for k, v in sd.items() if v.dtype.is_floating_point]
    return ([ema[k] for k in fl], [sd[k] for k in fl],
            [(ema[k], v) for k, v in sd.items() if not v.dtype.is_floating_point])


def ema_update(pairs, d):
    """ema = d * ema + (1 - d) * weights: all the float tensors in one call each; integer buffers are copied. The
    same arithmetic as the loop over state_dict() it replaces (bit for bit), which was 7% of the trainer's thread
    on every step (docs/adr/0011)"""
    avg, cur, rest = pairs
    with torch.no_grad():
        torch._foreach_mul_(avg, d)
        torch._foreach_add_(avg, cur, alpha=1 - d)
        for e, v in rest:
            e.copy_(v)


HW_JSON = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "hw.json")


PRE_WORKERS = 6  # loaders of a --pre run when --workers is not given


class RunSlices(torch.utils.data.Sampler):
    """the scenes of epochs first..last of a pass of tools/training/augmentation/augment_set.py, one after another, for ONE iteration of the
    loader over the whole run: per_epoch scenes a epoch in the pass, take of them used (the batches of a training
    epoch); past the end of the pass it starts again. One iteration: a loader started anew every epoch waited ~4 s
    for its first batches (v47p, 4 of 24 s an epoch)"""

    def __init__(self, n, per_epoch, take, first, last):
        self.n, self.per_epoch, self.take, self.first, self.last = n, per_epoch, min(take, per_epoch), first, last

    def __len__(self):
        return self.take * max(0, self.last - self.first + 1)

    def __iter__(self):
        for e in range(self.first, self.last + 1):
            start = (e - 1) * self.per_epoch
            yield from ((start + i) % self.n for i in range(self.take))


def hardware_profile(a):
    """--batch / --workers / --channels-last not given: taken from hw.json, the profile of THIS machine measured once
    by tools/training/torch/bench_hw.py (docs/adr/0011); without the file, the old defaults (batch 2, 8 workers)"""
    best, src = {}, "defaults"
    if os.path.exists(HW_JSON):
        hw = json.load(open(HW_JSON))
        best, src = hw.get("best", {}), f"hw.json ({hw.get('gpu', '?')}, {hw.get('date', '?')})"
    given = []
    for k, default in (("batch", 2), ("workers", 8), ("channels_last", False)):
        if getattr(a, k) is None:
            setattr(a, k, best.get(k, default))
        else:
            given.append(k)
    print(f"hardware profile: {src}" + (f"; given on the command line: {', '.join(given)}" if given else ""),
          flush=True)


class SceneCache(threading.Thread):
    """the scene supplier (docs/adr/0011): the workers produce compact scenes all the time, this thread moves them into
    a cache of `size` fresh scenes and pauses only while the cache is full; the trainer takes fresh scenes first and,
    when there is none, a random used one again -- so it never waits for the producers, however many they are.
    Memory is bounded by the cache (2 x size compact scenes), not by the number of workers. The cache does not
    think about memory: the guard does, asked by the worker before it makes a scene (data.short_of_memory(): a skip
    with a sleep, counted here as `n_low`). A scene that was made always goes in; what the cache holds is always
    there for the trainer."""

    def __init__(self, loader, size, show_mem=False, again=True):
        """again False (the plans drawn on the fly, the author 2026-12-23: the cache only so that the card does not
        wait for the processor): every scene taken once, the trainer waits when no fresh one is there. size None: no
        bound of its own -- it grows as long as the workers' guard finds the memory free (data.short_of_memory())"""
        super().__init__(daemon=True)
        self.loader, self.size, self.show_mem, self.again = loader, size, show_mem, again
        self.n_low = 0
        self.fresh, self.used = collections.deque(), collections.deque(maxlen=size)
        self.cv = threading.Condition()
        self.n_fresh = self.n_again = self.n_paused = 0
        self.t_fresh = self.t_again = 0  # the same, never reset: the share of repeats of an epoch goes to epochs.jsonl
        self.error = None  # what killed the producer side: raised in the trainer, never swallowed
        self.start()

    def run(self):
        try:
            while True:
                for xs, ts in self.loader:
                    if not xs:  # the worker skipped the draw: the guard said short of RAM or GPU memory
                        with self.cv:
                            self.n_low += 1
                        continue
                    while True:  # the scene is made: it goes in, waiting only while the cache is full
                        with self.cv:
                            if self.size is None or len(self.fresh) < self.size:  # None: the memory is the limit
                                self.fresh.append((xs[0], ts[0]))
                                self.cv.notify_all()
                                break
                            self.n_paused += 1
                            self.cv.wait(0.5)  # until the trainer takes a scene
        except BaseException as e:  # a dead worker, MemoryError, ...: without this the trainer would go on for ever
            with self.cv:           # on the used scenes alone, and nobody would notice
                self.error = e
                self.cv.notify_all()

    def take(self):
        """called by the trainer thread only. A scene is shared, never copied: nobody may change it in place
        (data.unpack() makes its own tensors on the device)"""
        with self.cv:
            if self.error is not None:
                raise RuntimeError("the scene producers stopped") from self.error
            if self.fresh:
                s = self.fresh.popleft()
                if self.again:
                    self.used.append(s)
                self.n_fresh += 1
                self.t_fresh += 1
                self.cv.notify_all()
                return s
            if not self.used:  # the very first scenes, or no repeats at all
                self.cv.wait_for(lambda: bool(self.fresh) or self.error is not None)
                return self.take()
            self.n_again += 1
            self.t_again += 1
            return self.used[np.random.randint(len(self.used))]

    def batches(self, batch, n):
        for _ in range(n):
            imgs, tgts = [], []
            while len(imgs) < batch:
                x, t = self.take()
                if t["boxes"].shape[0]:
                    imgs.append(x)
                    tgts.append(t)
            yield imgs, tgts

    def stats(self):
        """fresh waiting / used kept; share of the takes that were repeats since the last call; producer pauses"""
        with self.cv:
            n = self.n_fresh + self.n_again
            s = f"{len(self.fresh)}+{len(self.used)} again {100 * self.n_again / max(n, 1):.0f}% paused {self.n_paused}"
            if self.show_mem:  # LOW: draws the workers skipped for want of RAM or GPU memory
                g = gpu_free_gb()
                s += f" free: ram {free_ram_gb():.1f}G" + ("" if g is None else f" gpu {g:.1f}G")
                s += f" LOW x{self.n_low}" if self.n_low else ""
            self.n_fresh = self.n_again = self.n_paused = self.n_low = 0
            return s


def run(argv=None):
    """a training (the command line's arguments, or argv): opens with its banner, closes with its time"""
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", nargs="?", help="default: ${FP_RUN} (paths.json)")
    ap.add_argument("--data", help="training set (output dir of synth_plans.py); not with --pre")
    ap.add_argument("--val", help="validation set (output dir of synth_plans.py, another seed); none: no validation "
                    "(the build since 2026-12-26, docs/adr/0077)")
    ap.add_argument("--val-n", type=int, default=60, help="validation plans per epoch (always the same ones)")
    ap.add_argument("--val-every", type=int, default=1,
                    help="validate every N epochs (and on kept checkpoints): validation runs in the main process, "
                         "the GPU and the loader idle meanwhile (v31: 14 s of a 45 s epoch)")
    ap.add_argument("--size", type=int, default=1024, help="model input side")
    ap.add_argument("--pre", default=None,
                    help="a pass of tools/training/augmentation/augment_set.py (docs/adr/0012): the scenes are read from it in order, "
                         "epoch e takes the e-th part; no augmentation, no scene cache, no scene workers here")
    ap.add_argument("--walls", type=int, default=None, metavar="SEED",
                    help="draw every scene on the fly by tools/training/generator/walls/walls_gen.py, seed SEED (the author's ADR of "
                         "2026-12-23: walls, not plans), augmented by --augment; not with --data or --pre")
    ap.add_argument("--draw", type=int, default=None, metavar="SEED",
                    help="draw the plans of tools/training/generator/common/synth_plans.py on the fly, seed SEED, no file written (the author, "
                         "2026-12-23): the scenes of the pass augment_set.py --draw SEED --plans PLANS --seed 0 --cpu, "
                         "byte for byte (data.PlanScenes); not with --data, --pre or --walls")
    ap.add_argument("--shake", type=float, default=0.0, help="--draw: every edge of a training label moved by up to "
                    "this share of its object's thickness (docs/adr/0118)")
    ap.add_argument("--neg", action="store_true", help="the network sees the negative of every picture (docs/adr/0065)")
    ap.add_argument("--plans", type=int, default=30000, help="with --draw: the plans, scene s made from plan s mod PLANS")
    ap.add_argument("--augment", default=None,
                    help="augmentation JSON instead of tools/training/augmentation/augment.json (an ablation run keeps its own copy)")
    ap.add_argument("--cubic-up", action="store_true",
                    help="stretch images smaller than --size by INTER_CUBIC before the model, as plan_io.prepare() "
                         "does at inference (docs/adr/0003); without it torchvision stretches them (bilinear)")
    ap.add_argument("--epochs", type=int, default=200,
                    help="without --schedule SCHEDULE is scaled to it "
                         "(docs/adr/0002: --epochs 120 -> heads 1-24, 4+ 25-101, 4+ 1e-4 102-120)")
    ap.add_argument("--schedule", default=None, help='"last:stage:lr,..." stages: heads, 4+, all')
    ap.add_argument("--lr-scale", type=float, default=0.0, help="LR multiplier, default = batch")
    ap.add_argument("--steps", type=int, default=318, help="images per epoch")
    ap.add_argument("--batch", type=int, default=None, help="default: hw.json (tools/training/torch/bench_hw.py), else 2")
    ap.add_argument("--amp", action="store_true", help="mixed precision (fp16 autocast + GradScaler)")
    ap.add_argument("--ema", type=float, default=0.0, help="EMA decay of the weights, 0 = off")
    ap.add_argument("--workers", type=int, default=None, help="default: hw.json, else 8")
    ap.add_argument("--prefetch", type=int, default=4, help="batches prepared ahead per worker (RAM!)")
    ap.add_argument("--readers", type=int, default=PRE_WORKERS,
                    help="with --draw: the loaders that read the scenes from the first cache and make them, as those "
                         "of a --pre run read its files (--workers: the scene workers that draw them)")
    ap.add_argument("--cache", type=int, default=0,
                    help="scene cache (docs/adr/0011): N compact scenes kept ready; the trainer never waits -- with no "
                         "fresh scene it takes a used one again -- and the producers pause while N fresh ones wait. "
                         "0 = the plain loader queue")
    ap.add_argument("--cudnn-benchmark", action="store_true",
                    help="cuDNN autotuning; measured slower here (the tensor sizes inside a step vary), "
                         "docs/adr/0011")
    ap.add_argument("--channels-last", action=argparse.BooleanOptionalAction, default=None,
                    help="NHWC weights; default: hw.json, else off")
    ap.add_argument("--step-losses", action="store_true",
                    help="the six losses in the lines inside an epoch too (loss, mask, rpn_cls, rpn_box, cls, box); "
                         "off: the EPOCH line and epochs.jsonl alone have them")
    ap.add_argument("--say", type=int, default=0,
                    help="speak the epoch and the loss through the speakers every N epochs and at the end; 0 = silent")
    ap.add_argument("--gpu-mem", type=float, default=None,
                    help="GB of GPU memory this run may take; default: what is free at the start less 1 GB; 0 = no "
                         "limit (Windows then spills into shared memory and crawls)")
    ap.add_argument("--gpu-retries", type=int, default=50,
                    help="tries of one batch that runs out of GPU memory (0.2 s apart) before the run stops")
    ap.add_argument("--mem-floor", type=float, default=2.0,
                    help="GB of memory (commit) below which a scene worker makes no scene: it sleeps a second and "
                         "looks again. The number of workers is never cut for memory; 0 = do not look")
    ap.add_argument("--gpu-floor", type=float, default=0.5,
                    help="the same for the card: GB of GPU memory free (all programs counted, NVML) below which a "
                         "loader worker makes no scene; 0 = do not look")
    ap.add_argument("--keep-every", type=int, default=5, help="eNNN.pt is written every N-th epoch")
    ap.add_argument("--init", help="fine-tune: start from this checkpoint's weights, epoch = its epoch + 1")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--val-unaudited", action="store_true",
                    help="train even when the validation set failed its audit (the author's call for that run)")
    ap.add_argument("--wall-styles", action="store_true",
                    help="two wall classes: wall and h-wall (hatched), docs/adr/0001; one wall at the output")
    ap.add_argument("--max-steps", type=int, default=0, help="stop after N steps in total (smoke run)")
    ap.add_argument("--no-ship", action="store_true",
                    help="a run that finishes does not become the shipped weights (docs/adr/0016): an ablation, a test")
    ap.add_argument("--device", default="cuda")
    a = ap.parse_args(argv)
    a.run_dir = a.run_dir or paths.value("FP_RUN")
    if (a.data is not None) + (a.pre is not None) + (a.walls is not None) + (a.draw is not None) != 1:
        ap.error("give --data (scenes made during the training), --pre (a pass of tools/training/augmentation/augment_set.py), --walls "
                 "(walls drawn on the fly) or --draw (plans drawn on the fly)")
    workers_given = a.workers is not None
    hardware_profile(a)
    if a.walls is not None and a.cache:
        print("--walls: no scene cache (--cache ignored)", flush=True)
        a.cache = 0
    if a.pre:
        if not workers_given:  # reading a PNG and filling polygons: a few loaders keep the card busy
            a.workers = min(a.workers, PRE_WORKERS)
        if a.cache:
            print("--pre: no scene cache (--cache ignored)", flush=True)
            a.cache = 0
    src = a.pre or a.data or (f"plans drawn on the fly, seed {a.draw}, {a.plans} plans" if a.draw is not None else
                              f"walls drawn on the fly, seed {a.walls}")
    banner("training", f"{a.run_dir}: {a.epochs} epochs", f"scenes {src}, validation {a.val or 'none'}")
    if a.schedule is None:
        a.schedule = scaled_schedule(SCHEDULE, a.epochs)
    schedule = parse_schedule(a.schedule)
    # the ends of the stages of layers (40, 200): a checkpoint and a validation each; a change of the LR alone (169) is
    # no such end
    keep_epochs = {last for (last, st, _), nxt in zip(schedule, schedule[1:] + [(0, None, 0)]) if st != nxt[1]}
    print(f"schedule {schedule}", flush=True)
    lr_scale = a.lr_scale or float(a.batch)
    n_steps = a.steps // a.batch
    work = paths.checkpoints_dir()  # docs/adr/0016: every run in the one working folder, which the viewers look into
    if os.path.normcase(os.path.dirname(os.path.abspath(a.run_dir))) != os.path.normcase(os.path.abspath(work)):
        sys.exit(f"{a.run_dir}: a run folder is made in the working folder of checkpoints, {work} (FP_CHECKPOINTS, "
                 "docs/adr/0016), one level down")
    # docs/adr/0014: a pass made with small sheets kept as they are trains the model with the black square
    pass_json = json.load(open(os.path.join(a.pre, "pass.json"))) if a.pre else {}
    pad = bool(pass_json.get("pad")) or a.walls is not None or a.draw is not None  # never blown up either
    # before anything is written or cleaned, and before the card is touched: a failed audit leaves the GPU alone
    sets = list(filter(None, [pass_json.get("data") or a.data] + ([] if a.val_unaudited else [a.val])))
    if sets:  # --walls / --draw with --val-unaudited: no set on disk to audit
        audit_sets.run(sets)
    os.makedirs(a.run_dir, exist_ok=True)
    dev = torch.device(a.device)
    classes = WALL_STYLE_CLASSES if a.wall_styles else TRAIN_CLASSES
    print(f"classes {classes}", flush=True)
    gpu_cap = cap_gpu_memory(dev, a.gpu_mem)
    # docs/adr/0016: the run says its synthetic set; every other run loses its checkpoints
    run_json = os.path.join(a.run_dir, "run.json")
    info = json.load(open(run_json, encoding="utf-8")) if os.path.exists(run_json) else {}
    info.setdefault("data", (pass_json.get("data") or a.data or ("tools/training/generator/common/synth_plans.py" if a.draw is not None else
                                                                 "tools/training/generator/walls/walls_gen.py")).replace("\\", "/"))
    if a.walls is not None:
        info.setdefault("walls", a.walls)
    if a.draw is not None:
        info.setdefault("draw", a.draw)
        info.setdefault("plans", a.plans)
    if a.pre:
        info.setdefault("pre", a.pre.replace("\\", "/"))
    with open(run_json, "w", encoding="utf-8") as fh:
        json.dump(info, fh, indent=1)
    clean_runs.run([a.run_dir])
    if a.pre:
        clean_passes.run([a.run_dir, a.pre])
    net = mdl.build(coco=True, size=a.size, num_classes=len(classes) + 1, pad=pad, neg=a.neg).to(dev)
    print(f"input: {'small sheets as they are in a black square (docs/adr/0014)' if pad else 'stretched to the side'}",
          flush=True)
    torch.backends.cudnn.benchmark = a.cudnn_benchmark
    if a.channels_last:
        net = net.to(memory_format=torch.channels_last)
    start = 1
    ema_state = None
    last = newest_kept(a.run_dir) if a.resume else None  # no last.pt: the newest eNNN.pt (Writer)
    if a.init and not last:
        ck = torch.load(a.init, map_location="cpu", weights_only=False)
        net.load_state_dict(ck["model"])
        start = ck["epoch"] + 1
        print(f"init from {a.init} (epoch {ck['epoch']})", flush=True)
    if last:
        ck = torch.load(last, map_location="cpu", weights_only=False)
        if bool(ck.get("neg")) != a.neg:
            raise SystemExit(f"{last} was trained {'on' if ck.get('neg') else 'off'} the negative (docs/adr/0065)")
        if bool(ck.get("pad")) != pad:
            raise SystemExit(f"{last} was trained {'with' if ck.get('pad') else 'without'} the black square of "
                             f"docs/adr/0014, the pass {a.pre} is the other kind")
        net.load_state_dict(ck.get("model_raw", ck["model"]))
        start = ck["epoch"] + 1
        if "model_raw" in ck:  # an EMA run: "model" is the EMA; a file before 2026-12-08 has no ema_n
            ema_state = {"sd": ck["model"], "n": ck.get("ema_n", ck["epoch"] * n_steps)}
        # the optimizer starts with fresh momentum, as at every change of stage; the AMP scaler finds its scale
        print(f"resumed from {os.path.basename(last)} (epoch {ck['epoch']})", flush=True)
    print(f"{n_steps * a.batch} images per epoch in batches of {a.batch}, amp {a.amp}, LR x{lr_scale}, "
          f"workers {a.workers}, "
          f"prefetch {a.prefetch}", flush=True)
    scaler = torch.amp.GradScaler("cuda", enabled=a.amp)
    # EMA of all floating state (parameters + frozen-BN buffers); starts from the current weights
    ema, ema_n, ema_lists = None, 0, None
    if a.ema > 0:
        start_sd = ema_state["sd"] if ema_state else net.state_dict()
        ema = {k: v.detach().to(dev).clone() for k, v in start_sd.items()}
        ema_lists = ema_pairs(net, ema)
        ema_n = ema_state["n"] if ema_state else 0
        print(f"EMA decay {a.ema} ({'resumed' if ema_state else 'from the start weights'})", flush=True)
    up_to = a.size if a.cubic_up else None
    floors = {"mem_floor": a.mem_floor if a.workers else 0.0,
              "gpu_floor": a.gpu_floor if a.workers and dev.type == "cuda" else 0.0}
    aug = {"aug_json": a.augment} if a.augment else {}
    pre = None
    if a.neg and a.draw is None:  # docs/adr/0065: the picture turned over by plan_scene.Plans, the --draw path alone
        raise SystemExit("--neg goes with --draw only")
    if a.walls is not None or a.draw is not None:  # every scene drawn and augmented in the loader, nothing on disk
        recipe = a.augment or AUG_JSON
        if a.draw is not None:  # the pass's epochs of --steps scenes, the batches of an epoch taken of them
            pre = {"size": a.size, "steps": a.steps, "epochs": a.epochs, "data": "tools/training/generator/common/synth_plans.py",
                   "augment": recipe}
            train_ds = PlanScenes(a.draw, a.plans, a.epochs, a.steps, recipe, size=a.size, classes=classes, neg=a.neg, shake=a.shake,
                                  **floors)
            print(f"plans drawn on the fly, seed {a.draw}, {a.plans} plans: {a.epochs} epochs of {a.steps} scenes, "
                  f"recipe {recipe}", flush=True)
        else:
            pre = {"size": a.size, "steps": n_steps * a.batch, "epochs": a.epochs, "data": "tools/training/generator/walls/walls_gen.py",
                   "augment": recipe}
            train_ds = WallScenes(a.walls, a.epochs, pre["steps"], recipe, size=a.size, classes=classes, **floors)
            print(f"walls drawn on the fly, seed {a.walls}: {a.epochs} epochs of {pre['steps']} scenes, recipe "
                  f"{recipe}", flush=True)
        sampler = RunSlices(len(train_ds), pre["steps"], n_steps * a.batch, start, a.epochs)
    pool = None
    if a.draw is not None:  # the author, 2026-12-26: as the file pass, through the memory. The scene workers
        # (tools/training/torch/scene_worker.py, one a core, below the trainer's priority, asking the system for memory before each scene)
        # draw the plans and put each scene as the pass wrote it -- the picture as PNG, the objects as polygons -- into
        # the first cache (tools/training/torch/scene_store.py); the readers, loaders as those of --pre, take them as they come,
        # make the masks and the batches, a few batches ahead of the card. Nothing of it passes this process
        pool = ScenePool(a.workers, None, classes, mem_floor=floors["mem_floor"], store=True, plans={
            "draw": a.draw, "plans": a.plans, "steps": a.steps, "aug_json": recipe, "size": a.size, "seed": 0,
            "classes": list(classes), "neg": a.neg, "shake": a.shake, "order": (len(train_ds), a.steps, n_steps * a.batch, start, a.epochs)})
        drawn = DrawnScenes(pool.store_address, pool.key, len(train_ds))
        train = torch.utils.data.DataLoader(
            drawn, batch_size=a.batch, sampler=sampler, num_workers=a.readers, collate_fn=collate,
            worker_init_fn=worker_init, prefetch_factor=a.prefetch, pin_memory=False)
        pre_batches = iter(train)
        if dev.type == "cuda":
            pre_batches = pinned_ahead(pre_batches, PIN_DEPTH)
        print(f"scene workers {a.workers} into the first cache, readers {a.readers}", flush=True)
    elif a.walls is not None or a.draw is not None:
        train = torch.utils.data.DataLoader(
            train_ds, batch_size=a.batch, sampler=sampler, num_workers=a.workers, collate_fn=collate,
            worker_init_fn=worker_init, prefetch_factor=a.prefetch if a.workers else None, pin_memory=False)
        pre_batches = iter(train)
        if dev.type == "cuda":
            pre_batches = pinned_ahead(pre_batches, PIN_DEPTH)
    elif a.pre:  # docs/adr/0012: the scenes were made before, at --size; read in the order of the run
        pre = json.load(open(os.path.join(a.pre, "pass.json")))
        if pre["size"] != a.size:
            raise SystemExit(f"{a.pre} was made at {pre['size']} px, the model takes {a.size}")
        train_ds = PreScenes(a.pre, classes=classes, **floors)
        sampler = RunSlices(len(train_ds), pre["steps"], n_steps * a.batch, start, a.epochs)
        print(f"pre-augmented scenes {a.pre}: {len(train_ds)} ({pre['epochs']} epochs of {pre['steps']}) from "
              f"{pre['data']}, recipe {pre['augment']}", flush=True)
        if a.epochs > pre["epochs"]:
            print(f"the pass holds {pre['epochs']} epochs: from epoch {pre['epochs'] + 1} its scenes come again",
                  flush=True)
        train = torch.utils.data.DataLoader(
            train_ds, batch_size=a.batch, sampler=sampler, num_workers=a.workers, collate_fn=collate,
            worker_init_fn=worker_init, prefetch_factor=a.prefetch if a.workers else None,
            pin_memory=False)  # pinned by pinned_ahead() instead, two batches deep (docs/adr/0012, amended 2026-12-07)
        pre_batches = iter(train)  # one iteration over the whole run, n_steps batches taken each epoch
        if dev.type == "cuda":
            pre_batches = pinned_ahead(pre_batches, PIN_DEPTH)
    else:
        train_ds = PlanDataset(a.data, train=True, steps_per_epoch=n_steps * a.batch, classes=classes,
                               compact=bool(a.cache), up_to=up_to, **floors, **aug)
    if pre:
        pass  # the loader is made above
    elif a.cache and a.workers:  # the scenes for the cache: light worker processes without torch (docs/adr/0011)
        train = ScenePool(a.workers, a.data, classes, up_to=up_to, **floors, **aug)
    else:
        train = torch.utils.data.DataLoader(
            train_ds, batch_size=1 if a.cache else a.batch, shuffle=False,
            num_workers=a.workers, collate_fn=collate, worker_init_fn=worker_init, persistent_workers=a.workers > 0,
            prefetch_factor=(1 if a.cache else a.prefetch) if a.workers else None)
    if a.draw is not None:
        cache = None  # the first cache is the store (scene_store.py), read by the readers
    else:
        cache = SceneCache(train, a.cache, bool(a.mem_floor or a.gpu_floor)) if a.cache else None
    # with --pre the validation is loaded at --size too, as the inference does (plan_io.prepare)
    val_ds = PlanDataset(a.val, train=False, classes=classes, up_to=None if pad else a.size if pre else up_to,
                         down_to=a.size if pre else None, neg=a.neg, **aug) if a.val else None
    if train_ds.colour:
        print("colour input (the augmentation keeps colour, docs/adr/0010)", flush=True)
    what = "scenes" if pre else "plans"
    print(f"train {src} ({len(train_ds.items)} {what}), "
          + (f"validation {a.val} ({len(val_ds)} plans, {a.val_n} per epoch)" if val_ds else "no validation"), flush=True)
    real = [i for i, (im, _, _) in enumerate(val_ds.items) if "${" in im["file_name"]] if val_ds else []  # mix_sets --real
    synth = [i for i in range(len(val_ds)) if i not in set(real)] if val_ds else []
    val_fixed = np.concatenate([np.random.default_rng(0).choice(synth, size=min(a.val_n, len(synth)), replace=False)
                                if synth else np.array([], dtype=int),
                                np.array(real, dtype=int)]).astype(int)  # every real one, every epoch (2026-12-18);
    # the build's validation is real alone since 2026-12-25 (build_run.py): no synthetic val_loss then
    total_steps, cur_stage, opt = 0, None, None

    def forward_backward(imgs, tgts):
        """the batch onto the card, forward, backward; -> (losses, loss), None with no object in it. imgs / tgts are
        not changed: on running out of memory the same batch is tried again"""
        if cache is None and not pre:
            imgs = [i.to(dev, non_blocking=True) for i in imgs]
            tgts = [{k: (v.to(dev) if torch.is_tensor(v) else v) for k, v in t.items()} for t in tgts]
        else:
            if not imgs:  # every scene of the batch skipped by the loaders' memory guard (data.collate(): ((), ()))
                return None
            imgs, tgts = map(list, zip(*[unpack(x, t, dev) for x, t in zip(imgs, tgts)]))
        keep = [j for j, t in enumerate(tgts) if t["boxes"].shape[0] > 0]
        if not keep:
            return None
        imgs, tgts = [imgs[j] for j in keep], [tgts[j] for j in keep]
        with torch.autocast("cuda", dtype=torch.float16, enabled=a.amp):
            losses = net(imgs, tgts)
            loss = sum(losses.values())
        opt.zero_grad(set_to_none=True)
        scaler.scale(loss).backward()
        return losses, loss

    again0 = (0, 0)  # the cache counters at the start of the epoch
    writer = Writer()
    prev_loss = prev_val = None
    epoch = start - 1  # a resume of a finished run trains nothing, and it still counts as finished (tools/training/torch/ship.py)
    t_run = time.time()  # this process's start: how long it runs, and the ETA by its own epochs
    for epoch in range(start, a.epochs + 1):
        stage, lr = stage_of(schedule, epoch)
        lr *= lr_scale
        if stage != cur_stage or opt is None:
            params = mdl.set_stage(net, stage)
            opt = torch.optim.SGD(params, lr=lr, momentum=0.9, weight_decay=1e-4)  # fresh momentum, a resume too
            n_tr = sum(p.numel() for p in params)
            if cur_stage is not None:
                finished()  # the stage before, with its time
            cur_stage = stage
            banner(f"stage '{stage}'", f"from epoch {epoch}", f"LR {lr:g}, trainable params {n_tr / 1e6:.1f}M")
        for g in opt.param_groups:
            g["lr"] = lr
        net.train()
        mdl.freeze_bn(net)
        t0, sums, n, n_gpu_wait = time.time(), {}, 0, 0
        t_wait, t_mark = 0.0, time.time()  # time spent waiting for the loader (the GPU has nothing to do then)
        batches = (cache.batches(a.batch, n_steps) if cache is not None else itertools.islice(pre_batches, n_steps)
                   if pre else train)
        for step, (imgs, tgts) in enumerate(batches, 1):
            t_wait += time.time() - t_mark
            # GPU memory (2026-12-04, the author): the scenes of a batch are there for the trainer always and
            # unconditionally -- none is dropped and the batch is never made smaller. Two guards:
            # - before the step, gpu_watch(): this process near its limit (cap_gpu_memory) -- the checkpoint writer
            #   still holding its snapshot on the card, the allocator's cache grown -- the cache is given back and
            #   the trainer pauses briefly until the memory falls;
            # - the step itself out of memory anyway (a scene with many objects, another program on the card): the
            #   memory is given back, a short pause, and THE SAME batch again, from its CPU / compact copy.
            # What a step needs is not known before it runs, so the second guard cannot be done away with. Only up to
            # backward(): from unscale_() on, the GradScaler holds per-step state
            tries, done = 0, None
            while True:
                n_gpu_wait += gpu_watch(dev, gpu_cap)
                oom = False
                try:
                    done = forward_backward(imgs, tgts)
                except torch.OutOfMemoryError:
                    oom = True  # cleaned up below: inside except the traceback still holds the step's tensors
                if not oom:
                    break
                opt.zero_grad(set_to_none=True)
                torch.cuda.empty_cache()
                n_gpu_wait += 1
                tries += 1
                if tries >= a.gpu_retries:  # a batch that never fits is no passing shortage: say so, loudly
                    raise RuntimeError(f"a batch did not fit the GPU memory limit {a.gpu_retries} times running")
                time.sleep(0.2)
            if done is None:  # no object in any scene of the batch
                t_mark = time.time()
                continue
            losses, loss = done
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_([p for g in opt.param_groups for p in g["params"]], 5.0)
            scaler.step(opt)  # with AMP: skips the step on inf/nan gradients and lowers the scale
            scaler.update()
            if ema is not None:
                ema_n += 1
                d = min(a.ema, (1 + ema_n) / (10 + ema_n))  # short warm-up, as in common EMA implementations
                ema_update(ema_lists, d)
            # losses stay on the GPU: .item() every step was a GPU/CPU sync on every step
            for k, v in losses.items():
                sums[k] = sums.get(k, 0.0) + v.detach().float()
            sums["loss"] = sums.get("loss", 0.0) + loss.detach().float()
            n += 1
            total_steps += 1
            if step % 50 == 0 or step == n_steps:
                el = time.time() - t0
                if not a.amp and not torch.isfinite(sums["loss"]):  # with AMP the scaler skips such steps itself
                    print(f"!!! non-finite loss at epoch {epoch} step {step}", flush=True)
                    sys.exit(2)
                wait_ms, loss_now = t_wait / step / a.batch * 1000, float(sums["loss"]) / n  # per image, as ms/img
                cs = f"{SEP}cache {cache.stats()}" if cache else f"{SEP}{pool.store_stats()}" if pool else ""
                # the lines inside an epoch are grey, all of them (the author): the colour belongs to the EPOCH
                # summary. One exception, what needs attention: the cache running LOW stays bold yellow
                # (not with --draw: there the cache is meant to grow to the memory's floor, its workers sleeping
                # there all the time -- grey too, the author 2026-12-23: "no need to scare with yellow")
                cs = col(cs, "1;33" if "LOW" in cs and a.draw is None else 90)
                if n_gpu_wait:  # pauses this epoch for want of GPU memory: needs attention as well
                    cs += col(f"{SEP}GPU-MEM waits {n_gpu_wait}", "1;33")
                # the wait for data only when there was one, in olive (the author, 2026-12-15)
                wait = col(f"data wait {wait_ms:.0f}ms", "38;5;100") + col(SEP, 90) if round(wait_ms) > 0 else ""
                # the line as progress.py's (the author, 2026-12-27): the time on the way, the time left by the steps
                # of this process, the processor's load, then the rest, " -- " between the items
                spent, made = time.time() - t_run, (epoch - start) * n_steps + step
                left = spent / made * ((a.epochs - epoch + 1) * n_steps - step)
                print(col(SEP.join([
                    head(spent, left), f"epoch {epoch}/{a.epochs}",
                    # progress in images: people count pictures; the number of steps depends on the batch
                    f"img {step * a.batch}/{n_steps * a.batch} (batch {a.batch})"]) + SEP, 90)
                      + wait
                      + col(SEP.join([
                          f"{step * a.batch / max(el, 1e-9):.0f} img/s",  # the author: images a second, as the generator
                          # the six losses only when asked for (the author, 2026-12-27: "all this is just an
                          # eyesore"): the EPOCH line and epochs.jsonl have them
                          *([f"loss {loss_now:.4f}", f"mask {sums['loss_mask'] / n:.4f}",
                             f"rpn_cls {sums['loss_objectness'] / n:.4f}", f"rpn_box {sums['loss_rpn_box_reg'] / n:.4f}",
                             f"cls {sums['loss_classifier'] / n:.4f}", f"box {sums['loss_box_reg'] / n:.4f}"]
                            if a.step_losses else []),
                          f"gpu {torch.cuda.max_memory_allocated() / 2 ** 30 if dev.type == 'cuda' else 0:.1f}G"]), 90)
                      + cs, flush=True)
            if a.max_steps and total_steps >= a.max_steps:
                break
            t_mark = time.time()
        t_val = time.time()
        # validation loss (train-mode forward without gradients; BN is frozen, so it is deterministic per image)
        vs, vr = {}, {}  # the synthetic plans (val_loss, comparable with the runs before), the real ones (val_real)
        do_val = epoch % a.val_every == 0 or epoch in keep_epochs or epoch % a.keep_every == 0 or epoch == a.epochs
        with torch.no_grad():
            for i in (val_fixed if do_val else []):
                x, t = val_ds[int(i)]
                if t["boxes"].shape[0] == 0:
                    continue
                t = {k: (v.to(dev) if torch.is_tensor(v) else v) for k, v in t.items()}
                lv = net([x.to(dev)], [t])
                into = vr if int(i) in real else vs
                for k, v in lv.items():
                    into[k] = into.get(k, []) + [float(v)]
        vmean = {k: float(np.mean(v)) for k, v in vs.items()}
        do_vs = do_val and bool(vs)  # synthetic plans in the validation set
        val_loss = sum(vmean.values()) if do_vs else float("nan")
        rec = {"epoch": epoch, "stage": stage, "lr": lr, "sec": round(time.time() - t0, 1),
               "sec_wait": round(t_wait, 1), "sec_val": round(time.time() - t_val, 1), "gpu_wait": n_gpu_wait,
               **{k: round(float(v) / max(n, 1), 5) for k, v in sums.items()},
               "val_loss": round(val_loss, 5) if do_vs else None,
               "val_mask": round(vmean.get("loss_mask", 0.0), 5) if do_vs else None,
               "val_real": round(sum(float(np.mean(v)) for v in vr.values()), 5) if do_val and vr else None}
        if cache is not None:  # share of this epoch's scenes that were repeats from the cache (docs/adr/0008)
            f1, a1 = cache.t_fresh, cache.t_again
            rec["again"] = round((a1 - again0[1]) / max(f1 - again0[0] + a1 - again0[1], 1), 3)
            again0 = (f1, a1)
        spent = time.time() - t_run
        left = spent / (epoch - start + 1) * (a.epochs - epoch)  # the mean epoch of this process, the epochs left
        if not n:  # every scene of the epoch skipped by the loaders for want of memory (v187 e045, 2026-12-23: the
            # summary below fell on the missing loss and took the build down): said loudly, the run goes on
            gpu = gpu_free_gb() if dev.type == "cuda" else None
            print(col(f"EPOCH {epoch}/{a.epochs}: no step -- every scene skipped for want of memory (free: RAM "
                      f"{ram_gb()[0]:.1f} GB, card " + ("?" if gpu is None else f"{gpu:.1f}") + " GB)", "1;33"),
                  flush=True)
        elif TTY:  # the summary of the epoch, the words that matter in colour; the whole record goes to epochs.jsonl
            d = rec["loss"] - prev_loss if prev_loss is not None else 0.0
            saved = epoch in keep_epochs or epoch % a.keep_every == 0 or epoch == a.epochs
            print(SEP.join(p for p in (  # the times first, " -- " between the items (the author, 2026-12-27)
                col(head(spent, None if epoch == a.epochs else left), 2),
                col(f"EPOCH {epoch}/{a.epochs}", "1;36"), f"{rec['sec']:.0f}s",
                (f"loss {rec['loss']:.4f}" if d <= 0 else col(f"loss {rec['loss']:.4f}", "1;33"))
                + ((f" ({d:+.4f})" if d <= 0 else col(f" ({d:+.4f})", 33)) if prev_loss is not None else ""),
                val_text(rec["val_loss"], prev_val) if do_vs else "",
                f"real {rec['val_real']:.4f}" if rec["val_real"] is not None else "",
                f"mask {rec['loss_mask']:.4f}", f"cls {rec['loss_classifier']:.4f}", f"box {rec['loss_box_reg']:.4f}",
                col(f"{stage} lr {lr:g}", 2),
                col(f"wait {rec['sec_wait']:.0f}s", 33) if rec["sec_wait"] > 2 else "",
                f"-> e{epoch:03d}.pt" if saved else "") if p), flush=True)
        else:
            print(f"EPOCH {json.dumps(rec)}", flush=True)
        prev_loss = rec.get("loss", prev_loss)
        if do_vs:
            prev_val = rec["val_loss"]
        if a.say and n and (epoch % a.say == 0 or epoch == a.epochs):
            say(f"Epoch {epoch} of {a.epochs}. Loss {rec['loss']:.2f}."
                + (f" Validation {rec['val_loss']:.2f}." if do_vs else "")
                + (f" Real {rec['val_real']:.2f}." if not do_vs and rec["val_real"] is not None else "")
                + (" Training finished." if epoch == a.epochs else ""))
        append_durable(os.path.join(a.run_dir, "epochs.jsonl"), json.dumps(rec) + "\n")
        # the files are written by another thread (docs/adr/0011): this one only takes a snapshot on the device (the
        # weights go on changing) and returns to the steps; the copy to the CPU and the disk no longer stop the GPU.
        # Only eNNN.pt, no last.pt (Writer): every keep_every epochs, at the ends of the stages and after the last one
        if epoch in keep_epochs or epoch % a.keep_every == 0 or epoch == a.epochs:
            ck = {"model": _snap(net.state_dict()), "epoch": epoch, "input_size": a.size, "classes": classes,
                  "colour": train_ds.colour, "pad": pad, **({"neg": True} if a.neg else {})}
            ema_snap = _snap(ema) if ema is not None else None
            writer.join()  # one at a time, in order; raises what the previous one failed with
            writer = Writer(ck, ema_snap, ema_n, os.path.join(a.run_dir, f"e{epoch:03d}.pt"), a.ema)
            ck = ema_snap = None  # the writer owns the snapshot now
        if dev.type == "cuda":
            # the blocks the validation and the snapshot needed go back to the driver, and the "gpu" figure of the
            # log is the peak of ONE epoch: a memory that really grows shows as a rising number, not as a maximum
            torch.cuda.empty_cache()
            torch.cuda.reset_peak_memory_stats()
        if a.max_steps and total_steps >= a.max_steps:
            print(f"max steps {a.max_steps} reached", flush=True)
            break
    writer.join()
    if cur_stage is not None:
        finished()  # the last stage
    complete = epoch == a.epochs and not (a.max_steps and total_steps >= a.max_steps)
    if complete and not a.no_ship:  # docs/adr/0016: the last checkpoint of a finished run is what a user pulls
        ship.run([a.run_dir, newest_kept(a.run_dir)])  # eNNN.pt of the last epoch: its "model" is the EMA when --ema
    finished()


if __name__ == "__main__":
    run()
