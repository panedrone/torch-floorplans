"""
=== panedrone: the shipped weights (docs/adr/0016): a run that trained its last epoch -> the inference copy of its
checkpoint (tools/training/torch/slim_ckpt.py) is weights/r50v2_1024.pt, the run is the "keep" run and no other run of its folder is
(the next start cleans the one shipped before). tools/training/torch/train.py runs it at the end of a finished run.

    python tools/training/torch/ship.py runs/r50v2_1024_v110 runs/r50v2_1024_v110/e200.pt
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
from banner import banner, finished  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SHIPPED = os.path.join(ROOT, "weights", "r50v2_1024.pt")


def run(argv=None):
    """a run's checkpoint shipped (the command line's arguments, or argv)"""
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", help="the run that becomes the keep run")
    ap.add_argument("ckpt", help="its checkpoint (the last epoch: its model is the EMA when the run had --ema)")
    ap.add_argument("--to", default=SHIPPED, help="the shipped file")
    a = ap.parse_args(argv)
    import slim_ckpt
    banner("shipped weights", f"{a.ckpt} -> {a.to}")
    slim_ckpt.slim(a.ckpt, a.to)
    me = os.path.abspath(a.run_dir)
    root = os.path.dirname(me)
    for name in sorted(os.listdir(root)):
        f = os.path.join(root, name, "run.json")
        if not os.path.isfile(f):
            continue
        try:
            info = json.load(open(f, encoding="utf-8"))
        except ValueError:
            continue
        mine = os.path.normcase(os.path.join(root, name)) == os.path.normcase(me)
        if bool(info.get("keep")) == mine:
            continue
        if mine:
            info["keep"] = True
        else:
            info.pop("keep", None)
        with open(f, "w", encoding="utf-8") as fh:
            json.dump(info, fh, indent=1)
    print(f"shipped: {os.path.basename(me)} -> {a.to} (the \"keep\" run now)", flush=True)
    finished()


if __name__ == "__main__":
    run()
