r"""A subtype's sheet for the author's eye (docs/adr/0027, the author's of 2026-12-16): small scenes of one object of
the subtype each, drawn by the generator's own functions in a piece of wall, everything else the plan would deal (the
wall's thickness and tone, the look) at random -- a new set each run. Each scene bare and with its label as a pale
fill. Never approved and never a reference: that is the stand's (tools/stand.py).

    .venv\Scripts\python.exe tools\subtype_sheet.py windows/mush
    .venv\Scripts\python.exe tools\subtype_sheet.py windows/mush --n 24 --seed 7 --out data\review\mush.png
"""
import argparse
import os
import random
import sys

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import synth_plans as sp  # noqa: E402

W, H = 320, 72  # a scene: a wall across the middle, the gap in it
T = (3.0, 20.0)  # the wall's thickness at the network's input, px: thin walls too, where a type 3 box is wider than the wall (WIN_THIN_T)


def wall_scene(rnd, t, a, L):
    """a wall across the scene with a gap [a, a + L], of a style dealt a third each -- solid, grey, grey with a dark
    frame -- drawn by draw_wall_style() as a plan draws it; on one side of it a room's toned floor in half the scenes
    (FLOOR_TONE) -> (the image, the wall, its style, the plan's ink, the wall's fill)"""
    style = rnd.choice(sp.WALL_STYLES)
    pen = rnd.randint(0, 40)  # the plan's ink
    fill = rnd.randint(sp.GREY_MIN, sp.GREY_MAX if style == "grey" else sp.GREY_FRAMED_MAX) if style != "solid" else pen
    img = np.full((H, W), 255, np.uint8)
    if rnd.random() < 0.5:
        side = slice(0, H // 2) if rnd.random() < 0.5 else slice(H // 2, H)  # the room on one side, paper on the other
        img[side, :] = rnd.randint(*sp.FLOOR_TONE)
    wl = sp.Wall((0.0, H / 2), (float(W), H / 2), t)
    wl.cuts = [(a, a + L, "window", 0, 0)]
    mask = np.zeros((H, W), np.uint8)
    for s0, s1 in ((0.0, a), (a + L, float(W))):
        cv2.fillPoly(mask, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1))], 1)
    img[mask > 0] = 255
    sp.draw_wall_style(img, mask, style, pen, rnd, tone=None if style == "solid" else fill)
    wl.frame = sp.wall_frame(img, [(mask, style)])  # kept at the gap once the window is drawn (sp.keep_frame())
    return img, wl, style, pen, fill


def mush(rnd):
    """spec_simulator_windows, mush windows: one window of a mush plan in a wall of any style, its look and its
    degree dealt as a plan deals them, reckoned from its own wall (the grey's fill, the black's ink) to the tone round
    it -> (the image, [its label polygon])"""
    t = rnd.uniform(*T)
    look = sp.mush_look(sp.window_look(rnd))
    L = rnd.uniform(max(sp.WIN_MIN_T * t, 40.0), 200.0)
    a = (W - L) / 2
    img, wl, style, pen, fill = wall_scene(rnd, t, a, L)
    band = sp.window_band(t, look)
    wl.win = {(a, a + L): band}
    before = img.copy()
    sp.draw_window(img, wl, a, a + L, fill, rnd, look, band)
    sp.window_mush(img, before, wl, a, a + L, fill, sp.mush_degree(rnd))
    sp.keep_frame(img, *wl.frame)
    return img, [sp.window_label(wl, a, a + L)]


def type3(rnd):
    """spec_simulator_windows, type 3: one window drawn as type 3 in a wall of each style in turn by chance -- solid,
    grey, grey with a dark frame, a third each (draw_wall_style(), as a plan draws them) -- as a plan with no mush
    draws it: its look dealt by window_look() until it draws a type 3 (the plan's own shares of the type's variants),
    its ink over the wall's darkest by R78 -> (the image, [its label polygon])"""
    while True:
        t = rnd.uniform(*T)
        look = sp.window_look(rnd)
        band = sp.window_band(t, look)
        if sp.window_type(t, look, band) == 3:
            break
    L = rnd.uniform(max(sp.WIN_MIN_T * t, 40.0), 200.0)
    a = (W - L) / 2
    img, wl, style, pen, fill = wall_scene(rnd, t, a, L)
    over = (sp.WIN_INK_SOLID if style == "solid" else sp.WIN_INK_GREY)[rnd.randrange(len(sp.WIN_INK_SOLID))]
    dark = max(pen, fill) if style == "grey" else pen  # R78: a frame is ink
    ink = int(min(max(0, dark + over), sp.WIN_PAPER_TONE - sp.WIN_BG_OVER))
    wl.win = {(a, a + L): band}
    sp.draw_window(img, wl, a, a + L, ink, rnd, look, band)
    sp.keep_frame(img, *wl.frame)
    return img, [sp.window_label(wl, a, a + L)]


SUBTYPES = {"windows/mush": mush, "windows/type3": type3}


def sheet(scenes, cols=4):
    """-> the scenes in rows, each bare and with its labels as a pale fill"""
    cells = []
    for img, polys in scenes:
        bare = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        ov = bare.copy()
        for p in polys:
            cv2.fillPoly(ov, [np.round(np.float32(p).reshape(-1, 2)).astype(np.int32)], (255, 120, 0))
        lab = cv2.addWeighted(bare, 0.6, ov, 0.4, 0)
        cells.append(np.vstack([bare, np.full((2, W, 3), 160, np.uint8), lab, np.full((10, W, 3), 255, np.uint8)]))
    while len(cells) % cols:
        cells.append(np.full_like(cells[0], 255))
    rows = [np.hstack([c for x in cells[i:i + cols] for c in (x, np.full((x.shape[0], 10, 3), 255, np.uint8))])
            for i in range(0, len(cells), cols)]
    return np.vstack(rows)


def run(argv=None):
    """the sheet of a subtype (the command line's arguments, or argv)"""
    ap = argparse.ArgumentParser()
    ap.add_argument("subtype", choices=sorted(SUBTYPES))
    ap.add_argument("--n", type=int, default=16)
    ap.add_argument("--seed", type=int, default=None, help="none: a new set each run")
    ap.add_argument("--out", default=None, help="default data/review/<subtype>.png")
    a = ap.parse_args(argv)
    rnd = random.Random(a.seed)
    out = a.out or os.path.join(ROOT, "data", "review", a.subtype.replace("/", "_") + ".png")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    cv2.imwrite(out, sheet([SUBTYPES[a.subtype](rnd) for _ in range(a.n)]))
    print(out)


if __name__ == "__main__":
    run()
