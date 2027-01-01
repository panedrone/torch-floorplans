"""every folder of tools/ that holds modules, on the import path: the scripts import one another by name wherever they
lie (tools/common, tools/inference, tools/training and its generator/<instance>, augmentation, torch). A script puts
tools/common on the path and imports this; a worker it starts does the same"""
import os
import sys

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def folders():
    """the folders under tools/ with a .py in them"""
    out = []
    for here, subs, files in os.walk(TOOLS):
        subs[:] = sorted(s for s in subs if s != "__pycache__")
        if any(f.endswith(".py") for f in files):
            out.append(here)
    return out


for _d in reversed(folders()):
    if _d not in sys.path:
        sys.path.insert(0, _d)
