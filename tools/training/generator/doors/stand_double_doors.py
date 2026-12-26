"""The stand of the double doors (tools/training/generator/common/stand.py double_doors): every look the double doors' spec keeps, drawn by the
generator's own functions in a fixed gap of a fixed wall -- draw_door() and door_label() for "door2", the sill and
the sidelights as the plan's windows, label_doors(), entry_marks() -- and what is no double door: two single doors at
a joining wall and through a pier (doors_at_joint(), doors_by_pier(), as on the doors' stand). The bi-fold door has a
stand of its own (tools/training/generator/doors/stand_folding_doors.py, 2026-12-16).
The sheet: docs/specs/simulator/images/double_doors/stand.png, under "The stand" of the spec.

Not here: where the double doors stand on a plan, the sweep that would cross another wall (the door not drawn)."""
import random

import cv2
import numpy as np

import stand_doors
import synth_plans as sp

IMAGES = "double_doors"
W, H = 360, 130  # a case: a wall near the top, the swings below it (an entrance: room above for its mark)
A, B = 110.0, 230.0

# name: (wall thickness, the hinge field (door_code(): 2 bi-fold, else the angle x 100 + the arc mode x 100000 + the
# paper between the leaves, per cent of the gap, x 1000000 (door_apart())), seed,
# extra, what it is); extra: "french" a second double door through a pier (its hinge field), "sidelights" narrow
# windows at both jambs, "sill" a sill under the leaves, "text" a room label over the swings, "entry" the mark of an
# entrance, "neg" a pair of single doors that is no double one ("joint" or "pier")
CASES = {
    "open": (10, 0, 1, {}, "fully open: two leaves at the jambs, the whole arcs meeting in the middle"),
    "open_thin": (5, 0, 2, {}, "in a thin wall"),
    "open_thick": (20, 0, 3, {}, "in a thick wall"),
    "partial_short": (10, 4500, 4, {}, "partly open, 45 degrees: short arcs at the tips; labelled as the whole arcs close"),
    "past_90": (10, 12000, 4, {}, "open past the right angle, 120 degrees (the author, 2026-12-22): the whole sweeps, the tips past the hinges, labelled out to them"),
    "partial_no_arc": (10, 100000 + 3500, 5, {}, "partly open, 35 degrees, no arcs"),
    "open_135": (10, 13500, 4, {}, "the brush open135 (the author, 2026-12-24): the leaves at 135 degrees, the whole sweeps"),
    "sector_45": (10, 4500 + 200000, 6, {}, "the brush sector45: both leaves at 45 degrees, the arcs back to the middle"),
    "stick_45": (10, 4500 + 300000, 7, {}, "the brush stick45: both leaves at 45 degrees, a straight stick from each tip to the middle"),
    "hollow_open": (10, 0, 1, {"hollow": True}, "the plan's leaves hollow (the author, 2026-12-24): fully open"),
    "hollow_135": (10, 13500, 4, {"hollow": True}, "hollow leaves at 135 degrees"),
    "hollow_stick_45": (10, 4500 + 300000, 7, {"hollow": True}, "hollow leaves, the brush stick45"),
    "hollow_apart": (10, 1000000 * 20, 8, {"hollow": True}, "hollow leaves short of the middle: a fifth of the gap between"),
    "sweep_w": (10, 200000 + 4000, 6, {}, "partly open, the sweeps drawn back to the middle: a W touching the wall"),
    "sweep_chord": (10, 300000 + 5000, 7, {}, "partly open, a straight line from each tip back to the middle"),
    "apart": (10, 1000000 * 20, 8, {}, "fully open, the leaves short of the middle: paper of a fifth of the gap between"),
    "apart_partial": (10, 1000000 * 40 + 200000 + 4500, 14, {}, "the author's crop: partly open, 45 degrees, the sweeps back to the wall, two fifths of the gap between the leaves"),
    "french": (10, 0, 9, {"french": 100 * 40}, "French doors: a second double door through a pier, partly open: two"),
    "sidelights": (12, 0, 10, {"sidelights": True}, "sidelights: narrow windows at both jambs through a pier"),
    "sill": (12, 0, 11, {"sill": True}, "a sill in the gap, drawn as a window of type 2 (the faces alone), under the leaves"),
    # (R46, the author 2026-12-22: ~~drawn as the plan's windows~~)
    "text_over": (10, 0, 12, {"text": True}, "a room label over the swings: the leaves and the arcs drawn over it"),
    "entry_at_door": (10, 0, 13, {"entry": True}, "the mark of an entrance at an outer double door"),
    "two_at_joint": (10, 0, 21, {"neg": "joint"}, "no double door: two single doors at a joining wall, two doors"),
    "two_by_pier": (10, 0, 21, {"neg": "pier"}, "no double door: two single doors through a short pier, two doors"),
}

LOOK = {"type": 3, "k": 3, "inset": None, "face": 0, "rims": True, "ends": False, "boss": False, "bhollow": False,
        "sill": False, "sunk": False, "thick": False, "knots": False, "dash": False,
        "wide": 0.0, "balcony": False, "brush": True}  # the windows of the sill and the sidelights: type 3, the doors' stand's


def _window(img, wl, a, b, rnd):
    band = sp.window_band(wl.t, LOOK)
    wl.win = {**getattr(wl, "win", {}), (a, b): band}
    sp.draw_window(img, wl, a, b, 0, rnd, LOOK, band)


def draw_case(name):
    """-> (the image of the case, [the label polygons])"""
    with stand_doors.hollow(CASES[name][3].get("hollow")):
        return _draw_case(name)


def _draw_case(name):
    t, hinge, seed, extra = CASES[name][:4]
    rnd = random.Random(f"double_doors:{seed}")
    if extra.get("neg"):
        img, labels = stand_doors._negative(name, t, {extra["neg"]: True}, rnd)
        return img, labels
    h, Y = (170, 80.0) if extra.get("entry") else (H, 25.0)
    img = np.full((h, W), 255, np.uint8)
    side = 1
    wl = sp.Wall((0.0, Y), (float(W), Y), float(t), outer=True)
    wl.cuts = [(A, B, "door2", side, hinge)]
    if extra.get("french"):  # the second one through a pier of a thickness, as french_pair() puts it
        a2 = B + 1.0 * t
        wl.cuts.append((a2, a2 + (B - A) * 0.8, "door2", side, extra["french"]))
    lights = []
    if extra.get("sidelights"):
        pier, lw_ = 0.6 * t, sp.win_len(0.35 * (B - A), wl)
        lights = [(A - pier - lw_, A - pier), (B + pier, B + pier + lw_)]
    stand_doors._wall(img, wl, wl.cuts + [(a, b, "window") for a, b in lights], 0)
    for a, b in lights:
        _window(img, wl, a, b, rnd)
    if extra.get("text"):
        keep = sp.P_DOOR_TEXT, sp.DOOR_TEXT_EACH, sp.DOOR_TEXT_BLOCK
        sp.P_DOOR_TEXT, sp.DOOR_TEXT_EACH, sp.DOOR_TEXT_BLOCK = 1.0, 1.0, 1.0
        try:
            gap = np.zeros(img.shape, np.uint8)
            cv2.fillPoly(gap, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=A, b=B))], 1)
            plan = [(0.0, 0.0), (float(W), 0.0), (float(W), float(h)), (0.0, float(h))]
            sp.label_doors(img, [wl], gap, plan, rnd)
        finally:
            sp.P_DOOR_TEXT, sp.DOOR_TEXT_EACH, sp.DOOR_TEXT_BLOCK = keep
    if extra.get("sill") and sp.DOORS_V101:  # R46 as v101.35: a window of type 2 (the author, 2026-12-24)
        wl.tones = ("solid", 0, None)
        keep = sp._WB_LOOKS, sp._WB_W  # the window table read here put back (build_run's check)
        try:
            sp.sill_window(img, wl, A, B, sp.window_look(rnd, want=sp._table()[0]["t2"]), rnd)
        finally:
            sp._WB_LOOKS, sp._WB_W = keep
    elif extra.get("sill"):  # R46: a double line at the faces (the author, 2026-12-22)
        sp.draw_sill(img, wl, A, B, 0)
    labels = []
    for a, b, kind, s, hg in wl.cuts:
        sp.draw_door(img, wl, a, b, kind, s, hg, 0, 1)
        labels += [poly for _, poly, _ in sp.door_labels(wl, a, b, kind, s, hg)]  # a double door apart: two singles
    if extra.get("entry"):
        keep = sp.ENTRY_AT_DOOR, sp.ENTRY_TWO, sp._WLOOK
        sp.ENTRY_AT_DOOR, sp.ENTRY_TWO = 1.0, 0.0
        sp._WLOOK = {"tones": [0], "ink": 0, "t_med": float(t), "t_max": float(t)}
        try:
            plan = [(0.0, Y), (float(W), Y), (float(W), float(h)), (0.0, float(h))]  # the plan below: out is above
            if not sp.entry_marks(img, [wl], np.zeros(img.shape, np.uint8), plan, rnd):
                raise RuntimeError(f"{name}: no mark drawn")
        finally:
            sp.ENTRY_AT_DOOR, sp.ENTRY_TWO, sp._WLOOK = keep
    return img, labels
