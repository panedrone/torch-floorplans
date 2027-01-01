r"""The stand: every look the specs keep, class by class, drawn by the generator's own functions and frozen.

The author, 2026-12-15: "where can I see what we keep? how do we make sure you draw no more crap?". A class has a
module tools/stand_<class>.py: its CASES (name -> the case's settings, the last one what it is), draw_case(name) ->
(the image, its label polygons), IMAGES (the folder of its spec's pictures). Each case is drawn by the generator's own
drawing function in a fixed place, at the scale of the network's input, its look set by the case (the recipe's own
keys: a subtype, a one-hot weight), the rest by its fixed random stream.

`draw` writes the sheet for the author's eye (docs/specs/simulator/images/<IMAGES>/stand.png: every case bare, and
with its labels as a pale fill); `approve` writes the drawn cases as the references in tests/stand/<class>/ with the
date, the author's note and the machine (approvals.json); tests/test_stand_<class>.py fails when a case no longer
draws its reference, and tools/training/build_run.py runs every class's test before anything is drawn.

    .venv\Scripts\python.exe tools\training\generator\common\stand.py windows draw
    .venv\Scripts\python.exe tools\training\generator\common\stand.py windows approve "the author's word"

Not covered: what the sheet does round an object (the inks of the plan, the resample to the sheet, the augmentation).
"""
import datetime
import importlib
import json
import os
import platform
import sys

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
sys.path.insert(0, os.path.join(ROOT, "tools", "common"))
import tools_path  # noqa: E402,F401
import synth_plans as sp  # noqa: E402

CLASSES = ("sliding", "windows", "doors", "double_doors", "folding_doors", "fireplaces", "openings", "walls",
           "gap_lines")
# one stand a class (the author, 2026-12-16: "each class has its own laws of labelling"): the class of the network ->
# its stand; tests/test_stand_every_class.py fails on a class with none
STAND_OF = {"wall": "walls", "window": "windows", "door": "doors", "door2": "double_doors", "opening": "openings",
            "door-s": "sliding", "door-f": "folding_doors", "fireplace": "fireplaces", "gap-line": "gap_lines",
            "open-line": "openings"}  # the last two no classes of the network (docs/adr/0109), in CATS for the ids


def module(cls):
    return importlib.import_module(f"stand_{cls}")


def ref_dir(cls):
    return os.path.join(ROOT, "tests", "stand", cls)


def sheet_path(cls):
    return os.path.join(os.path.dirname(ROOT), "docs", "specs", "simulator", "images", module(cls).IMAGES, "stand.png")


def machine():
    """what the pictures depend on: the libraries that draw them and the system's fonts (the wardrobe's name)"""
    return {"opencv": cv2.__version__, "numpy": np.__version__, "system": platform.system()}


# the generator's per-plan state as a fresh process has it, at the scale of the network's input: a plan drawn before
# would leave its own (its font and slant, its sheet's factors, its share of pale windows); every plan sets it anew
PLAN_STATE = {"PX": 1.0, "_HAIR": 1, "_GAP_HAIR": 1, "TEXT_FONT": None, "TEXT_SLANT": 0.0, "TEXT_EAST": None,
              "TEXT_EAST_SALT": 0, "TEXT_CYR": False, "_TSCALE": 1.0, "_GX": 0.0, "_GY": 0.0,
              "_NET_CAP": 0.0, "_PALE_SHARE": 0.0}


def fresh():
    """the generator's per-plan state (PLAN_STATE) as a fresh process has it"""
    for k, v in PLAN_STATE.items():
        setattr(sp, k, v)
    sp._TURN[:] = [0.0]  # the plan not turned (the label boxes, label_free()), its leaves lines (_DOOR_HOLLOW): kept in
    sp._DOOR_HOLLOW[:] = []  # place, the generator's parts hold these very lists; the swings solid, the sills one line
    sp._ARC_DASH[:] = []
    sp._STRAY[:] = []
    sp._SILL_TWO[:] = []


def drawn(cls, name):
    """-> the case drawn by its stand module; the sliding doors and openings drawn whatever SLIDE_DRAWN and
    OPEN_DRAWN say (the stand shows
    every look as it is drawn when drawn; the switch says only whether plans draw them), the switch then restored"""
    keep = sp.SLIDE_DRAWN, sp.OPEN_DRAWN
    sp.SLIDE_DRAWN = sp.OPEN_DRAWN = True  # ~~WIN_GROWN: the windows' labels as approved under R102~~ (R102 struck
    # 2026-12-21)
    try:
        return module(cls).draw_case(name)
    finally:
        sp.SLIDE_DRAWN, sp.OPEN_DRAWN = keep


def round_poly(poly):
    return [[round(float(x), 2), round(float(y), 2)] for x, y in poly]


def sheet(cls, cases):
    """every case: its name and what it is, the bare drawing, the drawing with its labels as a pale fill"""
    mod, rows = module(cls), []
    width = 2 * 3 * max(img.shape[1] for img, _ in cases.values()) + 12
    for name, (img, labels) in cases.items():
        bare = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        fill = bare.copy()
        for label in labels:
            cv2.fillPoly(fill, [np.round(np.float32(label)).astype(np.int32)], (255, 170, 60), cv2.LINE_8)
        lab = cv2.addWeighted(fill, 0.35, bare, 0.65, 0)
        big = [cv2.resize(x, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST) for x in (bare, lab)]
        gap = np.full((big[0].shape[0], 12, 3), 200, np.uint8)
        row = np.hstack([big[0], gap, big[1]])
        row = np.hstack([row, np.full((row.shape[0], width - row.shape[1], 3), 200, np.uint8)])
        head = np.full((24, width, 3), 255, np.uint8)
        cv2.putText(head, f"{name}: {mod.CASES[name][-1]}", (4, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1,
                    cv2.LINE_AA)
        rows += [head, row, np.full((10, width, 3), 200, np.uint8)]
    return np.vstack(rows)


def draw_all(cls):
    mod = module(cls)
    out = {}
    for n in mod.CASES:
        fresh()
        img, labels = drawn(cls, n)
        out[n] = (img, [round_poly(p) for p in labels])
    return out


def foreign(cls):
    """-> what differs from the machine the class was approved on (a CI runner cannot draw its pixels again), or None"""
    with open(os.path.join(ref_dir(cls), "approvals.json"), encoding="utf-8") as fh:
        was = json.load(fh)["machine"]
    now = machine()
    diff = {k: (was[k], now[k]) for k in was if was[k] != now.get(k)}
    return f"approved on another machine: {diff}" if diff else None


def check(cls, name):
    """-> None when the case draws its reference, else what differs"""
    fresh()
    img, labels = drawn(cls, name)
    labels = [round_poly(p) for p in labels]
    ref = cv2.imread(os.path.join(ref_dir(cls), f"{name}.png"), cv2.IMREAD_GRAYSCALE)
    if ref is None:
        return "no reference"
    with open(os.path.join(ref_dir(cls), f"{name}.json"), encoding="utf-8") as fh:
        ref_labels = json.load(fh)["labels"]
    if not np.array_equal(img, ref):
        return f"the drawing changed, see tools/training/generator/common/stand.py {cls} draw"
    if labels != ref_labels:
        return "the label changed"
    return None


def run(argv):
    cls = argv[0] if argv else ""
    if cls not in CLASSES:
        sys.exit(f"tools/training/generator/common/stand.py CLASS [draw | approve NOTE]: CLASS one of {', '.join(CLASSES)}")
    cmd = argv[1] if len(argv) > 1 else "draw"
    cases = draw_all(cls)
    path = sheet_path(cls)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cv2.imwrite(path, sheet(cls, cases))
    print(f"{cls}: {len(cases)} cases -> {path}")
    if cmd == "approve":
        note = " ".join(argv[2:]) or "approved"
        ref = ref_dir(cls)
        os.makedirs(ref, exist_ok=True)
        for n, (img, labels) in cases.items():
            cv2.imwrite(os.path.join(ref, f"{n}.png"), img)
            with open(os.path.join(ref, f"{n}.json"), "w", encoding="utf-8") as fh:
                json.dump({"labels": labels}, fh)
        with open(os.path.join(ref, "approvals.json"), "w", encoding="utf-8") as fh:
            json.dump({"date": datetime.date.today().isoformat(), "note": note, "cases": sorted(cases),
                       "machine": machine()}, fh, indent=1)
        print(f"{cls}: approved, {len(cases)} references -> {ref}")


if __name__ == "__main__":
    run(sys.argv[1:])
