"""
=== panedrone: procedural synthetic floor plans with exact polygon labels (COCO), for Mask R-CNN training.

A plan: an outer outline with chamfers at 45 and 30/60 degrees and bays, inner walls (straight and 45-degree), wall
styles solid / grey / grey-framed (docs/adr/0006 R42, R43: no hollow and no hatched wall) -- one per plan, or in 40% of the
plans the inner walls in their own style. Cut into the walls:
  - windows of any length (small ones too, on tilted walls too), piers between windows, sidelights right next to
    doors; one window look per plan (2-4 parallel lines, docs/adr/0006 R45; never one line, R56), sometimes lighter than the walls;
  - doors: single "door" and double "door2" swing doors, fully or partially open, with a short arc, no arc, or the
    whole sweep back to the gap centre (a W touching the wall in the middle -- still "door2"); folding
    "door-f" (zigzag W in front of the gap); sliding "door-s" (thin staggered leaves in the gap);
  - "opening": a single or double DASHED line in a wall gap (docs/adr/0001) -- and empty passages (the wall just
    stops) that are NOT annotated;
  - free-standing pillars and short stubs (walls).
Not annotated noise, so that the model learns what is NOT a wall / door / opening: room names, areas, dimension lines,
dashed look-alikes (ceiling / beam / axis lines, overhead cabinets, a dashed X, porch outlines, titles with an
underline, scale bars), procedural furniture and fixtures (bath, toilet, kitchen, beds, sofas, stairs, plants, TV,
lamps, appliances, ...), notes and dimensions in feet, bold room labels lying over door swings. Text in one face per
plan: OpenCV Hershey or, with Pillow, a real font found on the system (DejaVu, Liberation, Nimbus, Noto, ...;
$SYNTH_FONT_DIR adds a folder).

Labels: walls are cut into pieces by windows and doors, every piece is a 4-corner polygon (rotated for tilted walls);
a window / opening / door-s is the rectangle of its wall gap; a door is the rectangle over the gap and the swing (leaf +
arc). Doors also get "door_kp" (gap ends, hinge, leaf end) for a future "whole door" target; tools/training/torch/data.py ignores it.

The canvas is SIZE px; absolute sizes are multiplied by a per-plan pixel scale PX in [1, SIZE / 640] (1 == a finely
detailed drawing, SIZE / 640 == a coarse plan blown up); lines stay 1 px.

WHAT is drawn and how often is not decided here: docs/adr/0006 holds the rules and the recipe of the set (every
share), this file reproduces them. The command line only says where to write, how many plans and with which seed --
there is no rule or recipe parameter. To change the set: change the ADR, then the constants and the code here.

    python tools/training/generator/common/synth_plans.py data/train --n 10000 --seed 1 [--preview preview --preview-n 24]

Output: <out>/images/*.png, <out>/instances_synth.json (COCO).
"""
import argparse
import copy
import glob
import json
import math
import multiprocessing
import os
import random
import re
import string
import types
import time
import zlib

import cv2
import numpy as np

import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
from banner import banner, finished
from progress import progress
import full_speed  # noqa: E402,F401  (no power throttling of a hidden window)

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # no Pillow: Hershey fonts only
    Image = None


# the generator in parts, one file per class of drawn objects: a drawn class's part in its own folder of
# tools/training/generator/ (walls, windows, doors, fireplaces), the rest in common/ next to this file; run here, in this
# order, in this module's namespace: the parts share it as the single file did (sp.NAME is what every part sees, a test
# may patch it)
PARTS = ("geom", "text", "plan", "bays", "porches", "walls", "windows", "doors", "lookalikes", "furniture", "fireplaces", "floors", "order",
         "sheet")
PART_FOLDER = {"walls": "walls", "windows": "windows", "doors": "doors", "fireplaces": "fireplaces"}  # else common
for _part in PARTS:
    _path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), PART_FOLDER.get(_part, "common"),
                         _part + ".py")
    with open(_path, encoding="utf-8") as _fh:
        exec(compile(_fh.read(), _path, "exec"))

if __name__ == "__main__":
    run()
