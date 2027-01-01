"""
=== panedrone: paths that differ between machines and operating systems, so that the same data folders work from
Linux and from Windows (no symlinks).

A path may contain ${NAME}; NAME comes from
  1. the environment variable NAME, or
  2. paths.json in the repository root (git-ignored; see paths.example.json): {"NAME": "path"}. A relative path is
     taken from the repository root, so a folder next to the repository is found from Linux and Windows alike.

    FP_REAL   the folder with the labelled real plans (train/, val/, test/, annotations/), used by tools/training/torch/mix_sets.py,
              tools/training/torch/data.py and tools/inference/eval_coco.py
    FP_RUN    the run folder tools/training/torch/train.py writes eNNN.pt to (and resumes from the newest) when no run
              folder is given on the command line
    FP_CHECKPOINTS the working folder of checkpoints (default runs/): backend/ offers the eNNN.pt of every
              run folder in it, newest first, and starts with the newest; it stays the same from run to run
    FP_WINFORMS the folder the .NET viewer's image paths are relative to (front-end/static/pool/shared/<name>),
              used by the .NET viewer API of backend/
    FP_ORT_LIB ONNX Runtime's shared library (onnxruntime.dll, libonnxruntime.so) and FP_ONNX the model file
              (default exported/r50v2_1024.onnx): read by the Go server of the viewer, goserve/ (docs/adr/0094)

Dataset JSON (instances_synth.json) keeps image paths relative to <dataset>/images or with ${NAME}; they are resolved
here, at read time.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SETTINGS = os.path.join(ROOT, "paths.json")
_VAR = re.compile(r"\$\{(\w+)\}")
_cache = None


def _settings():
    global _cache
    if _cache is None:
        _cache = json.load(open(SETTINGS, encoding="utf-8")) if os.path.exists(SETTINGS) else {}
    return _cache


def reload():
    """forget paths.json, so that the next value() reads it again (a long-running server)"""
    global _cache
    _cache = None


def value(name):
    if name in os.environ:
        return os.environ[name]
    v = _settings().get(name)
    if v is None:
        raise KeyError(f"${{{name}}} is not set: set the environment variable {name} or add it to {SETTINGS}")
    return v if os.path.isabs(v) else os.path.join(ROOT, v)


def checkpoints_dir():
    """the working folder of checkpoints: ${FP_CHECKPOINTS}, default runs/ of the repository (docs/adr/0016). The
    viewer's server offers what is in it, for both viewers; train.py starts a run only in it and keeps it clean"""
    try:
        return os.path.normpath(value("FP_CHECKPOINTS"))
    except KeyError:
        return os.path.join(ROOT, "runs")


def expand(path):
    """${NAME} -> its value; the result is normalised for this OS"""
    return os.path.normpath(_VAR.sub(lambda m: value(m.group(1)), path))


def resolve(images_dir, file_name):
    """image path of a dataset entry: ${NAME}/... as is, anything else relative to images_dir"""
    if file_name.startswith("${") or os.path.isabs(file_name):
        return expand(file_name)
    return expand(os.path.join(images_dir, file_name))
