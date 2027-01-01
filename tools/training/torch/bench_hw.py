"""
=== panedrone: the training profile of THIS machine, measured once (docs/adr/0011). Not everybody trains on the same
graphics card: the batch that fits and pays off, the memory layout and the number of loader workers differ from
machine to machine. This runs short pieces of the real training (tools/training/torch/train.py, the heaviest stage, from the COCO
weights) and writes hw.json; train.py reads it whenever --batch / --workers / --channels-last are not given.

    python tools/training/torch/bench_hw.py --data data/train --val data/val            (about 10 minutes; nothing else on the GPU)
        [--batches 2,4,6,8] [--rounds 3] [--images 160] [--out hw.json] [--force]

How it measures -- the differences are small and a single run lies (two runs of one setting differed by 15%):
- every setting is run --rounds times, the settings taking turns (2 4 6 8, 2 4 6 8, ...), so a slow minute of the
  machine hits them all; the number of a setting is the MEDIAN ms per image, the first epoch of a run is not counted;
- a setting that does not fit the card's memory (or fails otherwise) is dropped -- also when it failed only once:
  a batch on the edge of the memory is not a setting to train with;
- the batch changes the training itself (the LR is tied to it), so a bigger batch is taken only if it is more than
  --gain (5%) faster than the smaller one; then channels_last is compared at that batch the same way;
- the workers are not measured but set by a rule: one per core, 4 cores left to the system, at most 12 (the scene
  cache makes more of them pointless: they pause on a full cache). Never fewer for memory: memory is guarded inside
  the worker (train.py --mem-floor: below it a worker sleeps and skips the scene), not by cutting the producers.

hw.json keeps every single measurement, so the spread is there to see.
"""
import argparse
import datetime
import json
import os
import shutil
import statistics
import subprocess
import sys

import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import train  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
RUN = os.path.join(ROOT, "runs", "_bench_hw")


def one_run(a, batch, channels_last, workers):
    """-> ms per image (the epochs after the first), or None when the run failed (out of memory, ...)"""
    shutil.rmtree(RUN, ignore_errors=True)
    cmd = [sys.executable, os.path.join(ROOT, "tools", "training", "torch", "train.py"), RUN, "--data", a.data, "--val", a.val, "--amp",
           "--ema", "0.999", "--batch", str(batch), "--workers", str(workers), "--cache", "96", "--val-every", "1000",
           "--keep-every", "1000", "--schedule", "200:all:0.0001", "--steps", str(a.images),
           "--max-steps", str(3 * (a.images // batch)), "--channels-last" if channels_last else "--no-channels-last"]
    if a.wall_styles:
        cmd.append("--wall-styles")
    try:  # train.py limits its GPU memory itself, so a batch too big fails; the timeout is the second guard
        out = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, timeout=a.timeout)
    except subprocess.TimeoutExpired:
        shutil.rmtree(RUN, ignore_errors=True)
        return None
    shutil.rmtree(RUN, ignore_errors=True)
    recs = [json.loads(line[6:]) for line in out.stdout.splitlines() if line.startswith("EPOCH {")]
    if out.returncode or len(recs) < 2:
        return None
    n = (a.images // batch) * batch
    return statistics.mean(1000 * (r["sec"] - r["sec_wait"] - r["sec_val"]) / n for r in recs[1:])


def measure(a, settings, workers, results):
    """settings: [(batch, channels_last)], taking turns for --rounds; -> {setting: median ms per image}"""
    alive = list(settings)
    for rnd in range(a.rounds):
        for s in list(alive):
            ms = one_run(a, s[0], s[1], workers)
            results.append({"batch": s[0], "channels_last": s[1], "round": rnd + 1,
                            "ms_per_image": None if ms is None else round(ms, 1)})
            print(f"  round {rnd + 1}  batch {s[0]}{' channels_last' if s[1] else ''}: "
                  + ("failed (does not fit?)" if ms is None else f"{ms:.1f} ms/image"), flush=True)
            if ms is None:
                alive.remove(s)
    med = {}
    for s in alive:
        v = [r["ms_per_image"] for r in results if (r["batch"], r["channels_last"]) == s and r["ms_per_image"]]
        if v:
            med[s] = statistics.median(v)
    return med


def gpu_busy():
    """-> what occupies the GPU ("87% load, 5.1 GB taken"), or "" when it is idle or nvidia-smi cannot tell.
    (torch.cuda.mem_get_info() is no use here: on Windows it does not show what other processes hold)"""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20).stdout
        util, used, total = (float(v) for v in out.strip().splitlines()[0].split(","))
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        return ""
    return f"{util:.0f}% load, {used / 1024:.1f} GB taken" if util > 30 or used > 0.35 * total else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--val", required=True)
    ap.add_argument("--batches", default="2,4,6,8")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--images", type=int, default=160, help="images per epoch of a run (3 epochs a run)")
    ap.add_argument("--gain", type=float, default=0.05, help="a bigger batch / channels_last must be this much faster")
    ap.add_argument("--workers", type=int, default=0, help="0 = by the rule")
    ap.add_argument("--timeout", type=int, default=240, help="seconds a single run may take before it is dropped")
    ap.add_argument("--no-wall-styles", dest="wall_styles", action="store_false")
    ap.add_argument("--out", default=train.HW_JSON)
    ap.add_argument("--force", action="store_true", help="measure although the GPU is busy")
    a = ap.parse_args()
    if not torch.cuda.is_available():
        raise SystemExit("no CUDA device: nothing to tune (train.py --device cpu runs with the defaults)")
    total = torch.cuda.get_device_properties(0).total_memory
    busy = gpu_busy()
    if busy and not a.force:
        raise SystemExit(f"the GPU is in use ({busy}): a training next to the measurement spoils both. Stop it, or "
                         "--force")
    cores, ram = os.cpu_count() or 4, train.ram_gb()[1]
    workers = a.workers or max(2, min(cores - 4, 12))
    gpu = torch.cuda.get_device_name(0)
    print(f"{gpu}, {total / 2 ** 30:.0f} GB; {cores} cores, {ram:.0f} GB RAM -> {workers} workers", flush=True)
    results = []
    batches = sorted(int(b) for b in a.batches.split(","))
    med = measure(a, [(b, False) for b in batches], workers, results)
    if not med:
        raise SystemExit("no batch size ran: see the errors of tools/training/torch/train.py")
    while True:
        best = min(med)  # the smallest batch that runs ...
        for s_ in sorted(med):  # ... unless a bigger one is clearly faster
            if med[s_] < med[best] * (1 - a.gain):
                best = s_
        print(f"batch {best[0]}: {med[best]:.1f} ms/image; channels_last?", flush=True)
        n_before = len(results)
        med2 = measure(a, [(best[0], False), (best[0], True)], workers, results)
        failed = any(r["ms_per_image"] is None and not r["channels_last"] for r in results[n_before:])
        if not failed or len(med) == 1:
            break
        # a batch that fitted three times and then did not is on the edge of the memory: not a setting to train with
        print(f"batch {best[0]} failed once: dropped", flush=True)
        del med[best]
    plain, cl = med2.get((best[0], False), med[best]), med2.get((best[0], True))
    use_cl = cl is not None and cl < plain * (1 - a.gain)
    hw = {"gpu": gpu, "vram_gb": round(total / 2 ** 30, 1), "cores": cores, "ram_gb": round(ram, 1),
          "date": datetime.date.today().isoformat(), "torch": torch.__version__,
          "best": {"batch": best[0], "channels_last": use_cl, "workers": workers},
          "median_ms_per_image": {f"batch {b}{' channels_last' if c else ''}": round(v, 1)
                                  for (b, c), v in {**med, **med2}.items()},
          "note": "workers by a rule, not measured; a bigger batch / channels_last taken only if > "
                  f"{a.gain:.0%} faster", "runs": results}
    json.dump(hw, open(a.out, "w"), indent=1)
    print(f"-> {a.out}: {hw['best']}", flush=True)


if __name__ == "__main__":
    main()
