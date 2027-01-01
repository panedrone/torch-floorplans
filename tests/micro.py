"""Micro-scenes (docs/adr/0030): a small piece of a plan with its objects, drawn by the generator's own functions, its
settings fixed by the test; and what a test measures on them. A scene is one straight wall along x across a strip,
its axis at y = H / 2, so a point's place along the wall is its x and across it y - H / 2."""
import os
import random
import sys

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.join(ROOT, "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import synth_plans as sp  # noqa: E402

W, H = 400, 160
INK = 20


def wall(t, cuts, length=W, e0=0.0, e1=0.0):
    """a wall of thickness t along x from 0 to length, its gaps cuts [(a, b, kind, side, hinge)]"""
    wl = sp.Wall((0.0, H / 2), (float(length), H / 2), float(t), e0, e1)
    wl.cuts = list(cuts)
    return wl


def draw(wl, seed=0, window_look=None):
    """every gap of the wall drawn by the plan's own function for its class, as render() draws it -> the image"""
    rnd = random.Random(seed)
    img = np.full((H, W), 255, np.uint8)
    mask = np.zeros((H, W), np.uint8)  # the wall's pieces between its gaps, solid in the ink, as a plan fills them
    edges = [-wl.e0] + [v for c in sorted(wl.cuts) for v in c[:2]] + [wl.len + wl.e1]
    for s0, s1 in zip(edges[::2], edges[1::2]):
        cv2.fillPoly(mask, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1))], 1)
    img[mask > 0] = INK
    for a, b, kind, side, hinge in wl.cuts:
        if kind == "window":
            look = window_look or sp.window_look(rnd)
            wl.win = getattr(wl, "win", {})
            band = sp.window_band(wl.t, look)
            if band is None:  # "One look a plan", 3: a wall that cannot hold the look gets no window
                continue
            wl.win[(a, b)] = band
            sp.draw_window(img, wl, a, b, INK, rnd, look, wl.win[(a, b)], solid=INK)
        elif kind == "empty" and hinge == sp.GAP_LINE:  # the gate's line (docs/adr/0103)
            sp.draw_gap_line(img, wl, a, b, side, INK)
        elif kind == "opening":
            sp.draw_opening(img, wl, a, b, INK, rnd)
        elif kind == "door-s":
            wl.slide = getattr(wl, "slide", {})
            wl.slide[(a, b)] = sp.draw_sliding(img, wl, a, b, hinge, INK, rnd, sub="snake")
        elif kind in ("door", "door2"):
            sp.draw_door(img, wl, a, b, kind, side, hinge, INK, 1)
    return img


def labels(wl, kind=None):
    """the plan's labels of the wall (annotate()), of one class or all -> [(class, points as an N x 2 array)]"""
    out = [(k, np.float64(pp).reshape(-1, 2)) for k, pp, _ in sp.annotate([wl])]
    return [(k, p) for k, p in out if kind is None or k == kind]


def in_wall(wl, pts):
    """the points of a label inside the wall's band, its faces included"""
    return pts[np.abs(pts[:, 1] - H / 2) <= wl.t / 2 + 1e-6]


def run_along(wl, pts):
    """where the label's part in the wall runs along it -> (from, to); a label wider than its thin wall (type 2's box,
    2026-12-21) has no corner inside it: its own run"""
    p = in_wall(wl, pts)
    if not len(p):
        p = pts
    return float(p[:, 0].min()), float(p[:, 0].max())


def thickness(wl, pts):
    """the label's own thickness across the wall: its band's"""
    p = in_wall(wl, pts)
    return float(p[:, 1].max() - p[:, 1].min())
