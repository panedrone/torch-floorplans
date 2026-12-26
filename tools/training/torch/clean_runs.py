"""
=== panedrone: the old runs cleaned when a run starts (docs/adr/0016): the checkpoints of every other run in the folder
of the run go to the Recycle Bin, whatever set they were trained on (a run on the same set too: the run that starts is
the one that is looked at). Of a run with "keep": true in its run.json (the shipped weights' run) only its newest
eNNN.pt is kept; a run without run.json is never touched. tools/training/torch/train.py runs it at its start.

    python tools/training/torch/clean_runs.py runs/r50v2_1024_v110
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
from banner import banner, finished  # noqa: E402


def to_recycle_bin(files):
    """files -> the Recycle Bin (Windows, SHFileOperationW with undo); -> True when it was done. Elsewhere nothing is
    deleted: there is no bin to take a file back from"""
    if os.name != "nt" or not files:
        return False
    import ctypes
    from ctypes import wintypes

    class Op(ctypes.Structure):
        _fields_ = [("hwnd", wintypes.HWND), ("func", ctypes.c_uint), ("src", wintypes.LPCWSTR),
                    ("dst", wintypes.LPCWSTR), ("flags", ctypes.c_ushort), ("aborted", wintypes.BOOL),
                    ("maps", ctypes.c_void_p), ("title", wintypes.LPCWSTR)]
    # FO_DELETE; FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_SILENT | FOF_NOERRORUI
    op = Op(None, 3, "\0".join(os.path.abspath(f) for f in files) + "\0\0", None, 0x40 | 0x10 | 0x4 | 0x400)
    return ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op)) == 0 and not op.aborted


def run(argv=None):
    """the old runs next to a run cleaned (the command line's arguments, or argv)"""
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", help="the run that starts; every other run of its folder is cleaned")
    a = ap.parse_args(argv)
    banner("old runs", f"the checkpoints of every other run next to {a.run_dir} to the Recycle Bin")
    gone, size, unknown = [], 0, []
    me = os.path.abspath(a.run_dir)
    root = os.path.dirname(me)
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        if not os.path.isdir(d) or os.path.normcase(d) == os.path.normcase(me):
            continue
        cks = [os.path.join(d, f) for f in os.listdir(d) if f.endswith(".pt")]
        if not cks:
            continue
        try:
            info = json.load(open(os.path.join(d, "run.json"), encoding="utf-8"))
        except (OSError, ValueError):
            unknown.append(name)
            continue
        if info.get("keep"):
            epochs = sorted(f for f in cks if re.fullmatch(r"e\d+\.pt", os.path.basename(f)))
            cks = [f for f in cks if f not in epochs[-1:]]
            if not cks:
                continue
        size += sum(os.path.getsize(f) for f in cks)
        if to_recycle_bin(cks):
            gone.append(name)
    if gone:
        print(f"old runs to the Recycle Bin, {size / 2 ** 30:.1f} GB: {' '.join(gone)}", flush=True)
    if unknown:
        print(f"left as they are (no run.json): {' '.join(unknown)}", flush=True)
    finished()


if __name__ == "__main__":
    run()
