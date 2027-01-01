"""
=== panedrone: inference-only copy of a training checkpoint (tools/training/torch/train.py) for the repository: the "model"
weights (EMA) in fp16, the build's version, epoch and input size; no raw weights, no optimizer. tools/common/model.py load() reads it as is
(fp16 tensors are copied into the fp32 model). ~92 MB, under GitHub's 100 MB per file.

    python tools/training/torch/slim_ckpt.py runs/x/e120.pt weights/r50v2_1024.pt
"""
import os
import sys

import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import model as mdl  # noqa: E402


def slim(src, dst):
    """the inference copy of checkpoint src written to dst (tools/training/torch/train.py calls it at the end of a run,
    docs/adr/0016)"""
    ck = torch.load(src, map_location="cpu", weights_only=False)
    out = {"model": {k: (v.half() if v.is_floating_point() else v) for k, v in ck["model"].items()},
           "version": mdl.version(ck, src), "epoch": ck.get("epoch"), "input_size": ck.get("input_size", 1024), "source": os.path.basename(src),
           **({"classes": ck["classes"]} if ck.get("classes") else {}),
           **({"colour": True} if ck.get("colour") else {}),
           **({"pad": True} if ck.get("pad") else {}),  # docs/adr/0014: the black square
           **({"neg": True} if ck.get("neg") else {})}  # docs/adr/0065: the negative
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    tmp = dst + ".tmp"  # the file the server and git see is never half-written
    torch.save(out, tmp)
    os.replace(tmp, dst)
    print(f"{src} (epoch {out['epoch']}) -> {dst}: {os.path.getsize(dst) / 1e6:.1f} MB", flush=True)


def main():
    slim(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()
