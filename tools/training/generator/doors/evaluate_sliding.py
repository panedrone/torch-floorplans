"""
=== panedrone: the sliding doors evaluator (spec_simulator_sliding_doors, "The audit"): a drawn sliding door looks
like no window and no opening. Read off the picture inside each sliding door's label, straightened along its wall:
no dark line runs whole from jamb to jamb, leaves closing the whole gap shift across the wall (neither for the halves,
NOT_HALVES), the gap holds ink. Its checks run in
the audit (tools/training/generator/common/audit_synth.py); alone it audits a set with them only.

    python tools/training/generator/doors/evaluate_sliding.py data/synth_v101.4
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import synth_plans as sp  # noqa: E402  (label_gap())

LIMITS = {
    "slide_straight": ("sliding doors", 0.0),  # a dark line from jamb to jamb: a window's line
    "slide_no_shift": ("sliding doors", 0.0),  # the whole gap closed by leaves on one track: a window's bar
    "slide_empty": ("sliding doors", 0.0),  # little ink in the gap: an opening
}
DARK = 50  # a pixel this many levels under the paper is ink
WHOLE = 0.9  # a line along this share of the label runs from jamb to jamb
SHIFT = 2.0  # the leaves' middles this many px of the drawing apart across the wall at least
INKED = 0.5  # this share of the label's length holds ink at least
# the halves (spec_simulator_sliding_doors, 2026-12-18): two leaves of 1-2 px about the axis with a pixel of paper
# between them, the author's (2026-12-20: "keep 1 px") -- shrunk with the sheet that pixel may close and the leaves
# read as one line on one track: neither check is theirs (v101.49: 48 of 208 halves over slide_straight, 9 over
# slide_no_shift, every other brush none)
NOT_HALVES = ("slide_straight", "slide_no_shift")
PAPER_ACROSS = 5


def straighten(img, poly, along=None):
    """-> the picture inside the label, rows across the wall, columns along it (along: the wall's direction, a unit
    vector; else the label's long side, wrong where the gap is shorter than the wall is thick)"""
    pts = np.float32(poly).reshape(-1, 2)
    if along is None:
        (cx, cy), (w, h), ang = cv2.minAreaRect(pts)
        along = (np.cos(np.radians(ang)), np.sin(np.radians(ang))) if w >= h else \
            (-np.sin(np.radians(ang)), np.cos(np.radians(ang)))
    u = np.float32(along) / np.hypot(*along)
    v = np.float32([-u[1], u[0]])
    x, y = pts @ u, pts @ v
    w, h = max(1, int(round(x.max() - x.min()))), max(1, int(round(y.max() - y.min())))
    m = np.float32([[u[0], u[1], -x.min()], [v[0], v[1], -y.min()]])
    return cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR, borderValue=255)


def wall_along(ids, poly):
    """-> the direction of the wall a label stands in: the long side of a label twice as long as wide (a wall joined
    nearby skews the wall pixels' axis), else the main axis of the wall pixels round it"""
    pts = np.float32(poly).reshape(-1, 2)
    (_, _), (rw, rh), ang = cv2.minAreaRect(pts)
    if max(rw, rh) >= 2 * max(1e-6, min(rw, rh)):
        t = np.radians(ang if rw >= rh else ang + 90)
        return float(np.cos(t)), float(np.sin(t))
    c = pts.mean(0)
    r = float(np.hypot(*(pts.max(0) - pts.min(0))))
    h, w = ids.shape
    x0, y0 = np.clip((c - r).astype(int), 0, [w - 1, h - 1])
    x1, y1 = np.clip((c + r).astype(int), 0, [w - 1, h - 1])
    ys, xs = np.nonzero(ids[y0:y1 + 1, x0:x1 + 1] > 0)
    if len(xs) < 10:
        return None
    q = np.float32(np.stack([xs + x0, ys + y0], 1)) - c
    q = q[np.hypot(q[:, 0], q[:, 1]) <= r]
    if len(q) < 10:
        return None
    _, vec = np.linalg.eigh(q.T @ q)
    return tuple(vec[:, -1])


def faults(img, poly, f=1.0, along=None):
    """-> the checks one sliding door fails (img: grey; poly: its label; f: image px per drawing px; along: the
    wall's direction)"""
    r = straighten(img, poly, along)
    if r.shape[0] < 3 or r.shape[1] < 8:
        return []
    # the paper of a pixel: the lighter of the two sides across the wall, each the lightest within PAPER_ACROSS px
    # (paper past the label) -- a floor's tone and its edge, wherever it falls in the gap, are no ink; a line is
    # lighter on both sides (up to 2026-12-15 the paper of each half: a floor running past the middle read as a
    # line from jamb to jamb)
    k = PAPER_ACROSS
    pad = np.pad(r.astype(np.int32), ((k, k), (0, 0)), constant_values=255)
    n = r.shape[0]
    up = np.max([pad[k - j:k - j + n] for j in range(1, k + 1)], 0)
    down = np.max([pad[k + j:k + j + n] for j in range(1, k + 1)], 0)
    ink = r.astype(np.int32) < np.minimum(up, down) - DARK
    out = []
    if (ink.mean(1) >= WHOLE).any():
        out.append("slide_straight")
    cols = ink.any(0)
    if cols.mean() < INKED:
        out.append("slide_empty")
    rows = np.arange(r.shape[0], dtype=np.float32)[:, None]
    mid = (ink * rows).sum(0)[cols] / ink.sum(0)[cols]
    if cols.mean() >= WHOLE and mid.size and np.percentile(mid, 90) - np.percentile(mid, 10) < SHIFT * f:
        out.append("slide_no_shift")
    return out


def brush_of(im, bbox):
    """-> the slider brush the generator drew in the label bbox (the image entry's "slides": its brush and its gap's
    axis on the sheet), the one whose axis's middle is nearest the box's; None without them"""
    x, y, w, h = bbox
    cx, cy = x + w / 2, y + h / 2
    best = min(im.get("slides", []), default=None,
               key=lambda s: ((s["axis"][0] + s["axis"][2]) / 2 - cx) ** 2 + ((s["axis"][1] + s["axis"][3]) / 2 - cy) ** 2)
    return best["sub"] if best else None


def audit_plan(p, found, n):
    """the checks of one plan (p: tools/training/generator/common/audit_synth.py's plan); counts its sliding doors"""
    doors = [a for a in p.anns if p.cls(a) == "door-s"]
    n["sliding doors"] = n.get("sliding doors", 0) + len(doors)
    if not doors or not any(k in found for k in LIMITS):
        return True
    img, ids = p.image(), p.ids()
    for a in doors:
        poly = sp.label_gap(a)  # R102: the gap, not the wall its label takes
        halves = brush_of(p.im, a["bbox"]) == "halves"
        for k in faults(img, poly, p.f, wall_along(ids, poly)):
            if k in found and not (halves and k in NOT_HALVES):
                found[k].append({"plan": p.name, "bbox": [int(v) for v in a["bbox"]]})
    return True


if __name__ == "__main__":
    import audit_synth  # noqa: E402

    audit_synth.main_for(sys.modules[__name__])
