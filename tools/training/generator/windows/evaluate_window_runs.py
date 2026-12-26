"""
=== panedrone: windows labelled whole (docs/specs/simulator/spec_simulator_windows.md, "The audit"): the lines of a
window stop where its label stops -- a line running on past the end of the label over paper, into no wall and no
other gap's label, is part of the window left unlabelled (a row read as one window, a band through a joint). Its
check runs in the audit (tools/training/generator/common/audit_synth.py); alone it audits a set with it only.

    python tools/training/generator/windows/evaluate_window_runs.py data/synth_v101.4
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import evaluate_sliding  # noqa: E402  (straighten())

# key -> (what it is counted against, the most share)
LIMITS = {"window_runs_on": ("windows looked at", 0.0)}
LEAST = {}
DARK = 50  # a line: this much darker than the paper of the label
LINE = 0.6  # a row of the label inked along this share of it is a line
ON = 0.8  # ... running on over this share of the strip past an end, a line there (paler SIDE px across it)
SIDE = 3


def _axis(poly):
    (_, _), (rw, rh), ang = cv2.minAreaRect(np.float32(poly).reshape(-1, 2))
    t = np.radians(ang if rw >= rh else ang + 90)
    return float(np.cos(t)), float(np.sin(t))


def _grow(poly, ext, al, across=0.0):
    """the label lengthened by ext at both ends along al, widened by across at both sides"""
    P = np.float32(poly).reshape(-1, 2)
    u = np.float32(al)
    v = np.float32((-al[1], al[0]))
    c = P.mean(0)
    return (P + np.outer(np.sign((P - c) @ u) * ext, u) + np.outer(np.sign((P - c) @ v) * across, v)).reshape(-1).tolist()


def runs_on(img, held, poly):
    """does a line of the window labelled poly run on past an end over paper (held: wall or another gap's label)?"""
    al = _axis(poly)
    r = evaluate_sliding.straighten(img, poly, al)
    if r.shape[0] < 3 or r.shape[1] < 8:
        return False
    k = r.shape[0]
    big = _grow(poly, float(k), al, float(SIDE))
    R = evaluate_sliding.straighten(img, big, al).astype(np.int32)
    held = cv2.dilate(held, np.ones((3, 3), np.uint8))  # the soft edge of a wall's face is the wall's
    H = evaluate_sliding.straighten(held, big, al) > 127
    e = (R.shape[1] - r.shape[1]) // 2
    if e < 2 or R.shape[0] != k + 2 * SIDE:
        return False
    paper = float(np.percentile(r, 95))
    ink = r < paper - DARK
    for i in range(k):
        if ink[i].mean() < LINE:
            continue
        j = i + SIDE
        for side in (slice(0, e), slice(R.shape[1] - e, R.shape[1])):
            row = R[j, side]
            near = np.maximum(R[j - SIDE, side], R[j + SIDE, side])  # a line: paler across it on one side at least
            seg = (row < paper - DARK) & (near - row >= DARK / 2) & ~H[j, side]
            if seg.mean() >= ON:
                return True
    return False


def audit_plan(p, found, n):
    """counts the windows; one whose line runs on past its label is found"""
    wins = [a for a in p.anns if p.cls(a) == "window"]
    n["windows looked at"] = n.get("windows looked at", 0) + len(wins)
    if not wins:
        return True
    img = p.image()
    for a in wins:
        held = np.zeros(img.shape, np.uint8)
        for b in p.anns:
            if b is not a:
                for seg in b["segmentation"]:  # a wall cut by its gaps is several polygons
                    cv2.fillPoly(held, [np.round(np.float32(seg).reshape(-1, 2)).astype(np.int32)], 255)
        if runs_on(img, held, evaluate_sliding.sp.label_gap(a)):  # R102: the window's gap, its lines in it
            found["window_runs_on"].append({"plan": p.name, "bbox": [int(v) for v in a["bbox"]]})
    return True


if __name__ == "__main__":
    import audit_synth

    audit_synth.main_for(sys.modules[__name__])
