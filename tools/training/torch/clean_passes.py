"""
=== panedrone: the old augmentation passes cleaned when a run starts (docs/adr/0016): the passes (folders with
pass.json) next to the run's own that neither this run nor a run with "keep": true trains on are deleted for good -- a
pass is made again from its set in minutes, and the Recycle Bin is on the same disk. A pass still being made has no
pass.json and is never touched. tools/training/torch/train.py runs it at its start.

    python tools/training/torch/clean_passes.py runs/r50v2_1024_v110 data/aug_v110
"""
import argparse
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
from banner import banner, finished  # noqa: E402


def run(argv=None):
    """the old passes next to a run's pass deleted (the command line's arguments, or argv)"""
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", help="the run that starts (its folder: the runs whose run.json may say keep)")
    ap.add_argument("pre", help="the pass the run trains on; the passes next to it are cleaned")
    a = ap.parse_args(argv)
    banner("old passes", f"every pass next to {a.pre} no run trains on, deleted")
    key = lambda q: os.path.normcase(os.path.abspath(q))  # noqa: E731
    keep = {key(a.pre)}
    runs = os.path.dirname(os.path.abspath(a.run_dir))
    for name in os.listdir(runs):
        try:
            info = json.load(open(os.path.join(runs, name, "run.json"), encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if info.get("keep") and info.get("pre"):
            keep.add(key(info["pre"]))
    root = os.path.dirname(os.path.abspath(a.pre))
    gone, size = [], 0
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        if not os.path.isfile(os.path.join(d, "pass.json")) or key(d) in keep:
            continue
        size += sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(d) for f in fs)
        shutil.rmtree(d, ignore_errors=True)
        gone.append(name)
    if gone:
        print(f"old augmentation passes deleted, {size / 2 ** 30:.1f} GB: {' '.join(gone)}", flush=True)
    finished()


if __name__ == "__main__":
    run()
