"""which checkpoints there are: the runs' eNNN.pt, the shipped weights, GitHub's for /prod/"""
import glob
import os
import subprocess

import paths
from config import PROD_DIR, PROD_REF, ROOT, WEIGHTS


def run_checkpoints():
    """eNNN.pt of every run folder in the working folder of checkpoints, ${FP_CHECKPOINTS} (paths.json, read again
    on every call; default runs/), newest first. (train.py writes no last.pt
    since 2026-12-08; one left by an older run is skipped: it is not an inference checkpoint.)"""
    paths.reload()
    out = glob.glob(os.path.join(paths.checkpoints_dir(), "*", "e*.pt"))
    return sorted(out, key=os.path.getmtime, reverse=True)


def checkpoints():
    """what a hot reload may load: the training run first, then the shipped weights"""
    return run_checkpoints() + sorted(glob.glob(os.path.join(WEIGHTS, "*.pt")))


def prod_weights():
    """/prod/: weights/r50v2_1024.pt of PROD_REF out of git into PROD_DIR, named by its blob (written once) -> the
    path, or None when the clone has no such ref"""
    git = ["git", "-C", ROOT]
    try:
        blob = subprocess.run(git + ["rev-parse", f"{PROD_REF}:weights/r50v2_1024.pt"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as err:
        print(f"/prod/: no weights of {PROD_REF} ({err})")
        return None
    path = os.path.join(PROD_DIR, f"r50v2_1024_{blob[:12]}.pt")
    if not os.path.isfile(path):
        os.makedirs(PROD_DIR, exist_ok=True)
        with open(path + ".part", "wb") as fh:
            subprocess.run(git + ["cat-file", "blob", blob], stdout=fh, check=True)
        os.replace(path + ".part", path)
    return path
