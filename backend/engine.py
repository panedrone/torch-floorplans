"""the one model of an app: its reload, a prediction under the lock"""
import os
import re
import threading
import time

import torch

import model as mdl
from checkpoints import run_checkpoints
from config import LOW, to_rel
from predict import detect


class Engine:
    """the one model of the server; a reload swaps it under the lock that every prediction takes"""

    def __init__(self, device):
        self.device = device
        self.lock = threading.Lock()  # one request on the network at a time; also guards a reload
        self.net, self.size, self.path, self.epoch = None, 1024, "", None
        self.newest = False  # /dev/: a re-infer of the viewer first loads the newest run checkpoint

    def load(self, path):
        net, size, epoch = mdl.load(path, self.device, score_thresh=LOW)  # outside the lock: requests go on
        with self.lock:
            self.net, self.size, self.path, self.epoch = net, size, path, epoch
        print(f"{to_rel(path)}: epoch {epoch}, input {size}, {self.device}")

    @property
    def name(self):
        """the viewer in web/ shows it as the checkpoint"""
        return to_rel(self.path)

    def whoiam(self):
        """which build answers and what runs it, for the viewer's header; version None: the file does not say"""
        with self.lock:
            return {"version": self.net.version, "epoch": self.epoch, "runtime": "PyTorch",
                    "runtime_version": torch.__version__, "device": self.device, "model": self.name,
                    "icon": "logos/pytorch.svg"}  # of web/public, from the page's own root: "/", /dev/, /prod/

    @property
    def winforms_name(self):
        """the .NET viewer shows the file name in its title and what follows the last "_" in its two badges (the
        checkpoint of the shown prediction, the checkpoint the server holds): runs/r50v2_1024_v41d2/e020.pt ->
        runs/r50v2_1024_v41d2/cpu_v41d2-e020, the shipped weights -> weights/cpu_r50v2-1024"""
        folder, stem = os.path.split(os.path.splitext(to_rel(self.path))[0])
        run = os.path.basename(folder).rsplit("_", 1)[-1]
        tag = f"{run}-{stem}" if re.fullmatch(r"e\d+", stem) else stem.replace("_", "-")
        return f"{folder}/{self.device}_{tag}"

    def follow(self):
        """/dev/: on the newest eNNN.pt of the runs; a checkpoint that does not load (still being written) leaves the
        model as it is"""
        run = run_checkpoints() if self.newest else []
        if run and os.path.normcase(os.path.abspath(run[0])) != os.path.normcase(os.path.abspath(self.path)):
            try:
                self.load(run[0])
            except Exception as err:  # noqa: BLE001 -- the next re-infer tries again
                print(f"{to_rel(run[0])}: not loaded ({err}); staying on {self.name}")

    def detect(self, bgr, image_name):
        t0 = time.time()
        with self.lock:
            objects = detect(self.net, bgr, self.size, self.device)
        print(f"{image_name}: {len(objects)} objects, {time.time() - t0:.2f} s")
        return objects
