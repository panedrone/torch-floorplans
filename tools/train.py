"""
=== panedrone: train torchvision Mask R-CNN v2 on synthetic floor plans (tools/synth_plans.py), from COCO weights.

Stages (default --schedule, docs/adr/0002): epochs 1..20 'heads' LR 1e-3, 21..80 '4+' LR 1e-3, 81..200 'all' LR 1e-4,
x0.1 from --lr-drop-epoch 170; another --epochs stretches all of it (--epochs 120: 12 / 48 / 120, drop from 102,
docs/adr/0020); the LR is scaled linearly by the batch. SGD momentum 0.9, weight decay 1e-4, grad-norm
clip 5.0, mixed precision with --amp. --steps images per epoch drawn at random from the training set.
Validation loss on --val-n FIXED plans of the validation set every epoch (comparable numbers).
--ema D keeps an exponential moving average of the weights; eNNN.pt then hold the EMA weights as "model" (what
predict.py loads) and the raw ones as "model_raw"; last.pt keeps both for --resume.

    python tools/synth_plans.py data/train --n 10000 --seed 1
    python tools/synth_plans.py data/val --n 300 --seed 2
    python tools/train.py runs/r50v2_1024 --data data/train --val data/val --amp --ema 0.999
    python tools/train.py --data data/train --val data/val --amp --ema 0.999   # run folder = ${FP_RUN} (tools/paths.py)
"""
import os

# before numpy / torch are imported, here and in every loader worker (they inherit the environment): one thread for the
# maths libraries. OpenBLAS otherwise reserves memory for a thread per core in EVERY process -- 0.6 GB of commit a
# worker on 20 cores, for threads a worker never uses (docs/adr/0009)
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import collections
import gc
import json
import os
import subprocess
import sys
import threading
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as mdl  # noqa: E402
import paths  # noqa: E402
from data import (TRAIN_CLASSES, WALL_STYLE_CLASSES, PlanDataset, ScenePool, collate, gpu_free_gb,  # noqa: E402
                  ram_gb, unpack)

DEFAULT_SCHEDULE = "20:heads:1e-3,80:4+:1e-3,200:all:1e-4"


def parse_schedule(s):
    """"20:heads:1e-3,80:4+:1e-3,200:all:1e-4" -> [(last epoch, stage, LR)]"""
    out = []
    for part in s.split(","):
        last, stage, lr = part.split(":")
        out.append((int(last), stage, float(lr)))
    return out


def scaled_schedule(s, epochs, base=200):
    """the default schedule stretched to `epochs` (docs/adr/0020): every stage keeps its share of the run"""
    return ",".join(f"{round(last * epochs / base)}:{stage}:{lr}" for last, stage, lr in
                    ((int(x), y, z) for x, y, z in (p.split(":") for p in s.split(","))))


def stage_of(schedule, epoch):
    for last, stage, lr in schedule:
        if epoch <= last:
            return stage, lr
    return schedule[-1][1], schedule[-1][2]


# colours on a terminal only: a log written to a file stays plain text (and keeps the EPOCH {json} line)
TTY = sys.stdout.isatty()
if TTY and os.name == "nt":
    os.system("")  # switches the Windows console to ANSI escape codes


def col(text, code):
    """1 bold, 2 dim, 90 grey, 32 green, 33 yellow, 35 magenta, 36 cyan; "1;32" = bold green. No red (the author): a
    log that looks like an alarm is read as one; what needs attention is bold yellow"""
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


def append_durable(path, line):
    """one line appended and on the disk (the same power loss left zero bytes at the end of epochs.jsonl)"""
    with open(path, "a") as f:
        f.write(line)
        f.flush()
        os.fsync(f.fileno())


class Writer(threading.Thread):
    """writes last.pt (and eNNN.pt) from a snapshot; not a daemon: a file is never left half-written at exit.
    join() raises in the trainer whatever the writing failed with (a full disk must stop the run, not pass unseen)"""

    def __init__(self, ck=None, ema=None, ema_n=0, last=None, kept=None, decay=0.0):
        super().__init__()
        self.args, self.error = (ck, ema, ema_n, last, kept, decay), None
        if ck is not None:
            self.start()

    def run(self):
        ck, ema, ema_n, last, kept, decay = self.args
        try:
            if ema is not None:
                ck["ema"] = {"sd": {k: v.cpu() for k, v in ema.items()}, "n": ema_n}
            save_durable(ck, last)
            if kept:
                keep = {"model": ck["model"], "epoch": ck["epoch"], "input_size": ck["input_size"],
                        "classes": ck["classes"]}
                if ema is not None:  # viewer / predict.py load "model" -> the EMA weights
                    keep = {"model": ck["ema"]["sd"], "model_raw": ck["model"], "epoch": ck["epoch"], "ema": decay,
                            "input_size": ck["input_size"], "classes": ck["classes"]}
                save_durable(keep, kept)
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
    on every step (docs/adr/0027)"""
    avg, cur, rest = pairs
    with torch.no_grad():
        torch._foreach_mul_(avg, d)
        torch._foreach_add_(avg, cur, alpha=1 - d)
        for e, v in rest:
            e.copy_(v)


HW_JSON = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hw.json")


def hardware_profile(a):
    """--batch / --workers / --channels-last not given: taken from hw.json, the profile of THIS machine measured once
    by tools/bench_hw.py (docs/adr/0011); without the file, the old defaults (batch 2, 8 workers)"""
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
    """the scene supplier (docs/adr/0009): the workers produce compact scenes all the time, this thread moves them into
    a cache of `size` fresh scenes and pauses only while the cache is full; the trainer takes fresh scenes first and,
    when there is none, a random used one again -- so it never waits for the producers, however many they are.
    Memory is bounded by the cache (2 x size compact scenes), not by the number of workers. The cache does not
    think about memory: the guard does, asked by the worker before it makes a scene (data.short_of_memory(): a skip
    with a sleep, counted here as `n_low`). A scene that was made always goes in; what the cache holds is always
    there for the trainer."""

    def __init__(self, loader, size, show_mem=False):
        super().__init__(daemon=True)
        self.loader, self.size, self.show_mem = loader, size, show_mem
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
                            if len(self.fresh) < self.size:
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
                self.used.append(s)
                self.n_fresh += 1
                self.t_fresh += 1
                self.cv.notify_all()
                return s
            if not self.used:  # the very first scenes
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", nargs="?", help="default: ${FP_RUN} (paths.json)")
    ap.add_argument("--data", required=True, help="training set (output dir of synth_plans.py)")
    ap.add_argument("--val", required=True, help="validation set (output dir of synth_plans.py, another seed)")
    ap.add_argument("--val-n", type=int, default=60, help="validation plans per epoch (always the same ones)")
    ap.add_argument("--val-every", type=int, default=1,
                    help="validate every N epochs (and on kept checkpoints): validation runs in the main process, "
                         "the GPU and the loader idle meanwhile (v31: 14 s of a 45 s epoch)")
    ap.add_argument("--size", type=int, default=1024, help="model input side")
    ap.add_argument("--augment", default=None,
                    help="augmentation JSON instead of tools/augment.json (an ablation run keeps its own copy)")
    ap.add_argument("--cubic-up", action="store_true",
                    help="stretch images smaller than --size by INTER_CUBIC before the model, as plan_io.prepare() "
                         "does at inference (docs/adr/0021); without it torchvision stretches them (bilinear)")
    ap.add_argument("--epochs", type=int, default=200,
                    help="without --schedule / --lr-drop-epoch the default stages and the LR drop are scaled to it "
                         "(docs/adr/0020: --epochs 120 -> heads 1-12, 4+ 13-48, all 49-120, LR drop from 102)")
    ap.add_argument("--schedule", default=None, help='"last:stage:lr,..." stages: heads, 4+, all')
    ap.add_argument("--lr-drop-epoch", type=int, default=None,
                    help="multiply the LR by --lr-drop from this epoch on (default 170, scaled with --epochs)")
    ap.add_argument("--lr-drop", type=float, default=0.1)
    ap.add_argument("--lr-scale", type=float, default=0.0, help="LR multiplier, default = batch")
    ap.add_argument("--steps", type=int, default=318, help="images per epoch")
    ap.add_argument("--batch", type=int, default=None, help="default: hw.json (tools/bench_hw.py), else 2")
    ap.add_argument("--amp", action="store_true", help="mixed precision (fp16 autocast + GradScaler)")
    ap.add_argument("--ema", type=float, default=0.0, help="EMA decay of the weights, 0 = off")
    ap.add_argument("--workers", type=int, default=None, help="default: hw.json, else 8")
    ap.add_argument("--prefetch", type=int, default=4, help="batches prepared ahead per worker (RAM!)")
    ap.add_argument("--cache", type=int, default=0,
                    help="scene cache (docs/adr/0009): N compact scenes kept ready; the trainer never waits -- with no "
                         "fresh scene it takes a used one again -- and the producers pause while N fresh ones wait. "
                         "0 = the plain loader queue")
    ap.add_argument("--cudnn-benchmark", action="store_true",
                    help="cuDNN autotuning; measured slower here (the tensor sizes inside a step vary), "
                         "docs/adr/0011")
    ap.add_argument("--channels-last", action=argparse.BooleanOptionalAction, default=None,
                    help="NHWC weights; default: hw.json, else off")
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
    ap.add_argument("--keep-every", type=int, default=10, help="keep eNNN.pt every N epochs")
    ap.add_argument("--init", help="fine-tune: start from this checkpoint's weights, epoch = its epoch + 1")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--wall-styles", action="store_true",
                    help="two wall classes: wall and h-wall (hatched), docs/adr/0014; one wall at the output")
    ap.add_argument("--max-steps", type=int, default=0, help="stop after N steps in total (smoke run)")
    ap.add_argument("--device", default="cuda")
    a = ap.parse_args()
    a.run_dir = a.run_dir or paths.value("FP_RUN")
    hardware_profile(a)
    print(f"run {a.run_dir}", flush=True)
    if a.schedule is None:
        a.schedule = scaled_schedule(DEFAULT_SCHEDULE, a.epochs)
    if a.lr_drop_epoch is None:
        a.lr_drop_epoch = round(170 * a.epochs / 200)
    schedule = parse_schedule(a.schedule)
    keep_epochs = {last for last, _, _ in schedule}
    print(f"schedule {schedule}", flush=True)
    lr_scale = a.lr_scale or float(a.batch)
    n_steps = a.steps // a.batch
    os.makedirs(a.run_dir, exist_ok=True)
    dev = torch.device(a.device)
    classes = WALL_STYLE_CLASSES if a.wall_styles else TRAIN_CLASSES
    print(f"classes {classes}", flush=True)
    gpu_cap = cap_gpu_memory(dev, a.gpu_mem)
    net = mdl.build(coco=True, size=a.size, num_classes=len(classes) + 1).to(dev)
    torch.backends.cudnn.benchmark = a.cudnn_benchmark
    if a.channels_last:
        net = net.to(memory_format=torch.channels_last)
    start = 1
    opt_state = scaler_state = ema_state = None
    last = os.path.join(a.run_dir, "last.pt")
    if a.init and not (a.resume and os.path.exists(last)):
        ck = torch.load(a.init, map_location="cpu", weights_only=False)
        net.load_state_dict(ck["model"])
        start = ck["epoch"] + 1
        print(f"init from {a.init} (epoch {ck['epoch']})", flush=True)
    if a.resume and os.path.exists(last):
        ck = torch.load(last, map_location="cpu", weights_only=False)
        net.load_state_dict(ck["model"])
        start, opt_state = ck["epoch"] + 1, ck.get("optimizer")
        scaler_state = ck.get("scaler")
        ema_state = ck.get("ema")
        print(f"resumed from epoch {ck['epoch']}", flush=True)
    print(f"{n_steps * a.batch} images per epoch in batches of {a.batch}, amp {a.amp}, LR x{lr_scale}, "
          f"workers {a.workers}, "
          f"prefetch {a.prefetch}", flush=True)
    scaler = torch.amp.GradScaler("cuda", enabled=a.amp)
    # EMA of all floating state (parameters + frozen-BN buffers); starts from the current weights
    ema, ema_n, ema_lists = None, 0, None
    if a.ema > 0:
        src = ema_state["sd"] if ema_state else net.state_dict()
        ema = {k: v.detach().to(dev).clone() for k, v in src.items()}
        ema_lists = ema_pairs(net, ema)
        ema_n = ema_state["n"] if ema_state else 0
        print(f"EMA decay {a.ema} ({'resumed' if ema_state else 'from the start weights'})", flush=True)
    if a.lr_drop_epoch:
        print(f"LR x{a.lr_drop} from epoch {a.lr_drop_epoch}", flush=True)
    if a.resume and os.path.exists(last) and scaler_state:
        scaler.load_state_dict(scaler_state)
    up_to = a.size if a.cubic_up else None
    floors = {"mem_floor": a.mem_floor if a.workers else 0.0,
              "gpu_floor": a.gpu_floor if a.workers and dev.type == "cuda" else 0.0}
    aug = {"aug_json": a.augment} if a.augment else {}
    train_ds = PlanDataset(a.data, train=True, steps_per_epoch=n_steps * a.batch, classes=classes,
                           compact=bool(a.cache), up_to=up_to, **floors, **aug)
    if a.cache and a.workers:  # the scenes for the cache: light worker processes without torch (docs/adr/0027)
        train = ScenePool(a.workers, a.data, classes, up_to=up_to, **floors, **aug)
    else:
        train = torch.utils.data.DataLoader(
            train_ds, batch_size=1 if a.cache else a.batch, shuffle=False,
            num_workers=a.workers, collate_fn=collate, worker_init_fn=worker_init, persistent_workers=a.workers > 0,
            prefetch_factor=(1 if a.cache else a.prefetch) if a.workers else None)
    cache = SceneCache(train, a.cache, bool(a.mem_floor or a.gpu_floor)) if a.cache else None
    val_ds = PlanDataset(a.val, train=False, classes=classes, up_to=up_to)
    print(f"train {a.data} ({len(train_ds.items)} plans), validation {a.val} ({len(val_ds)} plans, {a.val_n} per "
          f"epoch)", flush=True)
    val_fixed = np.random.default_rng(0).choice(len(val_ds), size=min(a.val_n, len(val_ds)), replace=False)
    total_steps, cur_stage, opt = 0, None, None

    def forward_backward(imgs, tgts):
        """the batch onto the card, forward, backward; -> (losses, loss), None with no object in it. imgs / tgts are
        not changed: on running out of memory the same batch is tried again"""
        if cache is None:
            imgs = [i.to(dev, non_blocking=True) for i in imgs]
            tgts = [{k: (v.to(dev) if torch.is_tensor(v) else v) for k, v in t.items()} for t in tgts]
        else:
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
    prev_loss = None
    for epoch in range(start, a.epochs + 1):
        stage, lr = stage_of(schedule, epoch)
        lr *= lr_scale
        if a.lr_drop_epoch and epoch >= a.lr_drop_epoch:
            lr *= a.lr_drop
        if stage != cur_stage or opt is None:
            params = mdl.set_stage(net, stage)
            opt = torch.optim.SGD(params, lr=lr, momentum=0.9, weight_decay=1e-4)
            if opt_state is not None and epoch == start:
                try:
                    opt.load_state_dict(opt_state)
                except ValueError:
                    pass  # stage changed at the resume point: fresh momentum
            cur_stage = stage
            n_tr = sum(p.numel() for p in params)
            print(f"epoch {epoch}: stage '{stage}' LR {lr} trainable params {n_tr / 1e6:.1f}M", flush=True)
        for g in opt.param_groups:
            g["lr"] = lr
        net.train()
        mdl.freeze_bn(net)
        t0, sums, n, n_gpu_wait = time.time(), {}, 0, 0
        t_wait, t_mark = 0.0, time.time()  # time spent waiting for the loader (the GPU has nothing to do then)
        for step, (imgs, tgts) in enumerate(train if cache is None else cache.batches(a.batch, n_steps), 1):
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
                cs = f" cache {cache.stats()}" if cache else ""
                # the lines inside an epoch are grey, all of them (the author): the colour belongs to the EPOCH
                # summary. One exception, what needs attention: the cache running LOW stays bold yellow
                cs = col(cs, "1;33" if "LOW" in cs else 90)
                if n_gpu_wait:  # pauses this epoch for want of GPU memory: needs attention as well
                    cs += col(f" GPU-MEM waits {n_gpu_wait}", "1;33")
                print(col(f"epoch {epoch}/{a.epochs} "
                          # progress in images: people count pictures; the number of steps depends on the batch
                          f"img {step * a.batch}/{n_steps * a.batch} (batch {a.batch}) "
                          f"(data wait {wait_ms:.0f}ms) "
                          f"{el / step / a.batch * 1000:.0f}ms/img "
                          f"loss {loss_now:.4f} "
                          f"mask {sums['loss_mask'] / n:.4f} "
                          f"rpn_cls {sums['loss_objectness'] / n:.4f} rpn_box {sums['loss_rpn_box_reg'] / n:.4f} "
                          f"cls {sums['loss_classifier'] / n:.4f} box {sums['loss_box_reg'] / n:.4f} "
                          f"gpu {torch.cuda.max_memory_allocated() / 2 ** 30 if dev.type == 'cuda' else 0:.1f}G", 90)
                      + cs, flush=True)
            if a.max_steps and total_steps >= a.max_steps:
                break
            t_mark = time.time()
        t_val = time.time()
        # validation loss (train-mode forward without gradients; BN is frozen, so it is deterministic per image)
        vs = {}
        do_val = epoch % a.val_every == 0 or epoch in keep_epochs or epoch % a.keep_every == 0 or epoch == a.epochs
        with torch.no_grad():
            for i in (val_fixed if do_val else []):
                x, t = val_ds[int(i)]
                if t["boxes"].shape[0] == 0:
                    continue
                t = {k: (v.to(dev) if torch.is_tensor(v) else v) for k, v in t.items()}
                lv = net([x.to(dev)], [t])
                for k, v in lv.items():
                    vs[k] = vs.get(k, []) + [float(v)]
        vmean = {k: float(np.mean(v)) for k, v in vs.items()}
        val_loss = sum(vmean.values()) if do_val else float("nan")
        rec = {"epoch": epoch, "stage": stage, "lr": lr, "sec": round(time.time() - t0, 1),
               "sec_wait": round(t_wait, 1), "sec_val": round(time.time() - t_val, 1), "gpu_wait": n_gpu_wait,
               **{k: round(float(v) / max(n, 1), 5) for k, v in sums.items()},
               "val_loss": round(val_loss, 5) if do_val else None,
               "val_mask": round(vmean.get("loss_mask", 0.0), 5) if do_val else None}
        if cache is not None:  # share of this epoch's scenes that were repeats from the cache (docs/adr/0026)
            f1, a1 = cache.t_fresh, cache.t_again
            rec["again"] = round((a1 - again0[1]) / max(f1 - again0[0] + a1 - again0[1], 1), 3)
            again0 = (f1, a1)
        if TTY:  # the summary of the epoch, the words that matter in colour; the whole record goes to epochs.jsonl
            d = rec["loss"] - prev_loss if prev_loss is not None else 0.0
            saved = epoch in keep_epochs or epoch % a.keep_every == 0
            print(col(f"EPOCH {epoch}/{a.epochs}", "1;36") + f"  {rec['sec']:.0f}s  "
                  + col(f"loss {rec['loss']:.4f}", "1;32" if d <= 0 else "1;33")
                  + (col(f" ({d:+.4f})", 32 if d <= 0 else 33) if prev_loss is not None else "")
                  + (col(f"  val {rec['val_loss']:.4f}", "1;35") if do_val else "")
                  + f"  mask {rec['loss_mask']:.4f} cls {rec['loss_classifier']:.4f} box {rec['loss_box_reg']:.4f}"
                  + col(f"  {stage} lr {lr:g}", 2)
                  + (col(f"  wait {rec['sec_wait']:.0f}s", 33) if rec["sec_wait"] > 2 else "")
                  + (col(f"  -> e{epoch:03d}.pt", "1;32") if saved else ""), flush=True)
        else:
            print(f"EPOCH {json.dumps(rec)}", flush=True)
        prev_loss = rec["loss"]
        if a.say and (epoch % a.say == 0 or epoch == a.epochs):
            say(f"Epoch {epoch} of {a.epochs}. Loss {rec['loss']:.2f}."
                + (f" Validation {rec['val_loss']:.2f}." if do_val else "")
                + (" Training finished." if epoch == a.epochs else ""))
        append_durable(os.path.join(a.run_dir, "epochs.jsonl"), json.dumps(rec) + "\n")
        # the files are written by another thread (docs/adr/0009): this one only takes a snapshot on the device (the
        # weights go on changing) and returns to the steps; the copy to the CPU and the disk no longer stop the GPU
        ck = {"model": _snap(net.state_dict()), "optimizer": _snap(opt.state_dict()), "epoch": epoch,
              "scaler": scaler.state_dict(), "input_size": a.size, "classes": classes}
        ema_snap = _snap(ema) if ema is not None else None
        kept = None
        if epoch in keep_epochs or epoch % a.keep_every == 0:
            kept = os.path.join(a.run_dir, f"e{epoch:03d}.pt")
        writer.join()  # one at a time, in order; raises what the previous one failed with
        writer = Writer(ck, ema_snap, ema_n, last, kept, a.ema)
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


if __name__ == "__main__":
    main()
