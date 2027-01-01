"""The stand of the swing doors and the entrances (tools/training/generator/common/stand.py): every look the doors' spec keeps, drawn by the
generator's own functions in a fixed gap of a fixed wall -- draw_door() and door_label(), the sill as the plan's
windows under the leaf, hollow_jambs(), label_doors(), entry_marks() -- the arcs that are no door (_symbol()), the
swings with no gap (glued_doors(), doors_without_opening()) and the two single doors that are no double one
(doors_at_joint(), doors_by_pier()).
The sheet: docs/specs/simulator/images/doors/stand.png, under "The stand" of the spec.

Not here: where doors stand on a plan, the sweep that would cross another wall (the door not drawn), the double and
folding doors themselves (their own spec)."""
import random

import cv2
import numpy as np

import synth_plans as sp

IMAGES = "doors"
W, H = 320, 120  # a case: a wall near the top, the swing below it (an entrance: room above for its mark)
A, B = 130.0, 190.0

# name: (wall thickness, the hinge field (door_code(): hinge side + angle x 100 + arc mode x 100000), seed, extra, what
# it is); extra: "sill" a sill in the gap, "jambs" the jambs as outlined white blocks, "text" a room label over the
# swing ("block": the room's name, area and dimensions), "entry" the mark of an entrance ("door": at the door, "empty":
# at an empty gap), "dash" the swing dashed (no sill with it), "arc" an arc that is no door, "glued" a swing grown into the blank wall ("door" or "door2"),
# "corner" a swing in a corner, "joint" two doors at a joining wall, "pier" two doors through a pier
CASES = {
    "open_left": (10, 0, 1, {}, "open, hinged left: the leaf at 90 degrees and the whole arc"),
    "open_right": (10, 1, 2, {}, "open, hinged right"),
    "partial_45": (10, 4500, 3, {}, "partly open, 45 degrees: a short arc at the leaf's tip"),
    "partial_70": (10, 7000, 4, {}, "partly open, 70 degrees: a short arc"),
    "open_30": (10, 3000 + 200000, 3, {}, "the least a leaf opens, 30 degrees, the arc back to the closed place (the author, 2026-12-30: at random from 30 to 110)"),
    "open_110": (10, 11000 + 200000, 3, {}, "the most a leaf opens, 110 degrees: the whole sweep, the leaf's tip past the hinge, labelled out to it"),
    "stick_30": (10, 3000 + 300000, 3, {}, "open 30 degrees, a straight stick from the tip to the wall"),
    "stick_60": (10, 6000 + 300000, 3, {}, "open 60 degrees, the most with a straight stick from the tip to the wall (the author, 2026-12-30)"),
    "hollow_110": (10, 11000 + 200000, 3, {"hollow": True}, "a hollow leaf open 110 degrees"),
    "partial_no_arc": (10, 100000 + 3000 + 1, 5, {}, "partly open, 30 degrees, no arc: labelled as the whole arc would close"),
    "sector_45": (10, 4500 + 200000, 3, {}, "the leaf at 45 degrees, its arc back to the closed place (the author, 2026-12-24)"),
    "stick_45": (10, 4500 + 300000, 3, {}, "the leaf at 45 degrees, a straight stick from its tip to the wall"),
    "hollow_90": (10, 0, 1, {"hollow": True}, "the plan's leaves hollow (the author, 2026-12-24): the leaf an outline inside the swing, at 90"),
    "hollow_sector_45": (10, 4500 + 200000, 3, {"hollow": True}, "a hollow leaf, at 45 degrees, the arc"),
    "hollow_stick_45": (10, 4500 + 300000, 3, {"hollow": True}, "a hollow leaf, at 45 degrees, a stick"),
    "thin_wall": (5, 0, 6, {}, "in a thin wall"),
    "thick_wall": (20, 1, 7, {}, "in a thick wall"),
    "sill": (12, 0, 8, {"sill": True}, "a sill: one line across the gap at the face the door swings to, closing the swing's sector: still a door"),
    "sill_two": (12, 0, 8, {"sill": 2}, "a sill of two lines, one at each face (the author, 2026-12-26, as in nature): still a door"),
    "arc_dash": (10, 0, 1, {"dash": True}, "the swing dashed, the leaf solid (the author, 2026-12-26, as in nature)"),
    # (R46, the author 2026-12-22: ~~drawn as the plan's windows~~)
    "jambs": (10, 0, 9, {"jambs": True}, "the jambs as outlined white blocks: the frame, not labelled"),
    "text_over": (10, 0, 12, {"text": "line"}, "a room label over the swing: the leaf and the arc drawn over it"),
    "text_block": (10, 0, 3, {"text": "block"}, "the room's name, area and dimensions over the swing: still a door"),
    "entry_at_door": (10, 0, 11, {"entry": "door"}, "the mark of an entrance at an outer door: the door labelled as ever"),
    "entry_empty": (10, 0, 12, {"entry": "empty"}, "the mark of an entrance at an empty gap: no door, nothing labelled"),
    "stair_landing": (10, 0, 13, {"arc": "stair-arc"}, "no door: a flight ending in a half-round landing, unlabelled"),
    "stair_ring": (10, 0, 14, {"arc": "stair-arc"}, "no door: a curved stair, treads between two arcs, unlabelled"),
    "arc_free": (10, 0, 16, {"arc": "arc-free"}, "no door: a free arc, a railing, unlabelled"),
    "arc_swing": (10, 0, 15, {"arc": "arc-swing"}, "no door: a swing where no wall has a gap, unlabelled"),
    "glued_single": (10, 0, 17, {"glued": "door"}, "no door: a swing grown into a blank wall, unlabelled"),
    "glued_double": (10, 0, 18, {"glued": "door2"}, "no door: a double swing grown into a blank wall, unlabelled"),
    "corner_swing": (10, 0, 19, {"corner": True}, "no door: a double swing in a corner, the walls whole, unlabelled"),
    "corner_thin": (5, 0, 20, {"corner": True}, "no door: a swing hinged at a corner of thin walls, unlabelled"),
    "air_swing": (10, 0, 22, {"air": True}, "no door: a swing in the air, off every wall, unlabelled"),
    "two_at_joint": (10, 0, 21, {"joint": True}, "two single doors at a joining wall, the arcs meeting at it: two doors"),
    "two_by_pier": (10, 0, 21, {"pier": True}, "two single doors through a short pier: two doors, no double one"),
}


def _wall(img, wl, cuts, ink, line=cv2.LINE_AA):
    ends = [-wl.e0] + [x for c in sorted(cuts) for x in c[:2]] + [wl.len + wl.e1]
    for s0, s1 in zip(ends[::2], ends[1::2]):
        cv2.fillPoly(img, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1))], ink, line)


NEG_Y = 85.0  # its wall across the middle: a sweep has room on either side
NEG_H = 170  # a negative's case: cut from the top left of a canvas of the generator's size (its masks are that big)
CASE_PLAN = [(0.0, 0.0), (float(W), 0.0), (float(W), float(NEG_H)), (0.0, float(NEG_H))]


def _negative(name, t, extra, rnd):
    """the swings with no gap and the two single doors: the generator's own placing on a wall (and the wall joining
    it), its constants made one-hot -> (image, labels)"""
    img = np.full((sp.SIZE, sp.SIZE), 255, np.uint8)
    img[NEG_H:, :] = 0  # off the case: no paper, so nothing glued lands there
    img[:, W:] = 0
    x0 = 40.0 if extra.get("corner") else 0.0  # a corner: the wall ends at the one going down from it
    wl = sp.Wall((x0, NEG_Y), (float(W), NEG_Y), float(t), outer=False)
    walls = [wl]
    if extra.get("corner") or extra.get("joint"):  # a wall joining it from below
        x = x0 if extra.get("corner") else 160.0
        walls.append(sp.Wall((x, NEG_Y), (x, float(NEG_H)), float(t)))
    keep = (sp.GLUED_SWING_DOUBLE, sp.DOOR_T_JOINTS, sp.DOOR_PIER_WALLS)
    try:
        sp.DOOR_T_JOINTS = sp.DOOR_PIER_WALLS = 1.0
        sp.GLUED_SWING_DOUBLE = 1.0 if extra.get("glued") == "door2" else 0.0
        sp._ROOM = sp.Room(walls)  # what the two doors keep off (step 4 of a plan)
        for w in walls:
            w.nmax = sp.GAPS_MAX
        if extra.get("joint"):
            sp.doors_at_joint(walls, rnd, sp.SIZE)
        if extra.get("pier"):
            sp.doors_by_pier(walls, rnd, sp.SIZE)
        for w in walls:
            _wall(img, w, w.cuts, 0, cv2.LINE_8)  # hard edges, as render() fills the walls: no grey seam at the face
        gap = np.zeros(img.shape, np.uint8)
        if extra.get("glued") or extra.get("corner"):
            rnd.randint(1, 1)  # the die that threw their number until 2026-12-27: the approved pictures stand on it
        if extra.get("glued") and not sp.glued_doors(img, walls, gap, 0, 1, rnd):
            raise RuntimeError(f"{name}: no door glued")
        if extra.get("corner") or extra.get("air"):
            before = img.copy()
            sp.doors_without_opening(img, walls, CASE_PLAN, 0, 1, rnd, air=bool(extra.get("air")))
            if (img == before).all():
                raise RuntimeError(f"{name}: no door drawn")
        labels = []
        for a, b, kind, side, hinge in wl.cuts:
            sp.draw_door(img, wl, a, b, kind, side, hinge, 0, 1)
            labels += [p for _, p, _ in sp.door_labels(wl, a, b, kind, side, hinge)]
        if (extra.get("joint") or extra.get("pier")) and len(labels) != 2:
            raise RuntimeError(f"{name}: not two doors")
    finally:
        sp.GLUED_SWING_DOUBLE, sp.DOOR_T_JOINTS, sp.DOOR_PIER_WALLS = keep
    return img[:NEG_H, :W].copy(), labels


def hollow(extra):
    """the plan's door brushes for one case, put back after: a context -- the hollow leaves (sp._DOOR_HOLLOW, extra
    "hollow"), the dashed swing (sp._ARC_DASH, "dash"), the sill of two lines (sp._SILL_TWO, "sill": 2)"""
    import contextlib

    @contextlib.contextmanager
    def ctx():
        lists = (sp._DOOR_HOLLOW, sp._ARC_DASH, sp._SILL_TWO)
        keep = [list(x) for x in lists]
        for x, on in zip(lists, (extra.get("hollow"), extra.get("dash"), extra.get("sill") == 2)):
            x[:] = [True] if on else []
        try:
            yield
        finally:
            for x, k in zip(lists, keep):
                x[:] = k
    return ctx()


def draw_case(name):
    """-> (the image of the case, [the label polygon of the door, if any])"""
    with hollow(CASES[name][3]):
        return _draw_case(name)


def _draw_case(name):
    t, hinge, seed, extra = CASES[name][:4]
    rnd = random.Random(f"doors:{seed}")
    if {"glued", "corner", "air", "joint", "pier"} & set(extra):
        return _negative(name, t, extra, rnd)
    h, Y = (160, 80.0) if extra.get("entry") else (H, 25.0)
    img = np.full((h, W), 255, np.uint8)
    side = 1
    wl = sp.Wall((0.0, Y), (float(W), Y), float(t), outer=True)
    if "arc" in extra:  # no gap at all: the wall whole, the arc in the room
        _wall(img, wl, [], 0)
        P = sp._symbol(extra["arc"], 90, 75, 0, rnd)
        y0 = int(Y + t / 2 + 6)
        img[y0:y0 + P.shape[0], 110:110 + P.shape[1]] = np.minimum(img[y0:y0 + P.shape[0], 110:110 + P.shape[1]], P)
        return img, []
    kind = "empty" if extra.get("entry") == "empty" else "door"
    wl.cuts = [(A, B, kind, side, hinge)]
    _wall(img, wl, wl.cuts, 0)
    if extra.get("jambs"):
        sp.hollow_jambs(img, [wl], 0, rnd)
    if extra.get("text"):
        keep = sp.P_DOOR_TEXT, sp.DOOR_TEXT_EACH, sp.DOOR_TEXT_BLOCK
        sp.P_DOOR_TEXT, sp.DOOR_TEXT_EACH = 1.0, 1.0
        sp.DOOR_TEXT_BLOCK = 1.0 if extra["text"] == "block" else 0.0
        try:
            gap = np.zeros(img.shape, np.uint8)
            cv2.fillPoly(gap, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, a=A, b=B))], 1)
            plan = [(0.0, 0.0), (float(W), 0.0), (float(W), float(h)), (0.0, float(h))]
            sp.label_doors(img, [wl], gap, plan, rnd)
        finally:
            sp.P_DOOR_TEXT, sp.DOOR_TEXT_EACH, sp.DOOR_TEXT_BLOCK = keep
    if extra.get("sill"):  # R46: one line closing the swing's sector (docs/adr/0078)
        sp.draw_sill(img, wl, A, B, side, 0, 1)
    if kind == "door":
        sp.draw_door(img, wl, A, B, "door", side, hinge, 0, 1)
    if extra.get("entry"):
        keep = sp.ENTRY_AT_DOOR, sp.ENTRY_TWO, sp._WLOOK
        sp.ENTRY_AT_DOOR, sp.ENTRY_TWO = (1.0 if kind == "door" else 0.0), 0.0
        sp._WLOOK = {"tones": [0], "ink": 0, "t_med": float(t), "t_max": float(t)}
        try:
            gap = np.zeros(img.shape, np.uint8)
            plan = [(0.0, Y), (float(W), Y), (float(W), float(h)), (0.0, float(h))]  # the plan below: out is above
            if not sp.entry_marks(img, [wl], gap, plan, rnd):
                raise RuntimeError(f"{name}: no mark drawn")
        finally:
            sp.ENTRY_AT_DOOR, sp.ENTRY_TWO, sp._WLOOK = keep
    if kind == "empty":
        return img, []
    return img, [p for _, p, _ in sp.door_labels(wl, A, B, "door", side, hinge)]
