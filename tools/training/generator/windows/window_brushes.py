"""
The table of window looks by wall (docs/adr/0043, spec_simulator_windows "One look a plan"): which window looks a wall
holds, reckoned once, at design time, by the generator's own _lays() and _reckon() -- not by throwing the plan's look
again while a plan is drawn.

The key is the wall at the network's input: its thickness T (whole px, 4-28), the hair of its lines (0.9-2.0 px, steps of 0.1) and
whether the lines stand on the input's pixels (grid) or on none (free); the hair in steps of 0.1 px. A look of the table is one of the discrete
looks of window_look() (the types, their lines, the band's place and frame); its continuous key -- the band's share of
the thickness, the box of a thin wall, the paper of type 3's inner group -- is kept per pair as the range at which it
reads.

The plan's look stays one a plan: the table only names, among the looks, those that enough of the plan's outer walls
hold (sheet.py _one_plan(), "One look a plan", 3-4); every wall is still reckoned exactly by window_in() before its
windows are placed.

    python tools/training/generator/windows/window_brushes.py      # reckon the table again and write tools/training/generator/windows/window_brushes.json

tests/test_window_brushes.py checks that the written table is what the generator reckons.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
JSON = os.path.join(ROOT, "window_brushes.json")
TS = range(4, 47)  # the wall's thickness at the network's input, whole px: up to the thickest real window, 46 px
# (the author, 2026-12-22: measured on the real labels, a picture over 1024 shrunk to 1024; ~~28~~)
HAIRS = tuple(round(0.9 + 0.1 * i, 1) for i in range(12))  # the hair at the network's input, 0.9-2.0 px: as
# hair_of() makes it on the sheets of the grid (1.0 or 1.5 px) and on the turned ones (anything between)
GRIDS = {"grid": 1.0, "free": 0.0}
STEP = 0.01  # the continuous keys are scanned at this step
RANGE_SHARE_MIN = 0.5  # a look of a continuous key kept only where it reads over this share of the recipe's range at
# least: one that fits in a sliver of it (type 3's inner group at 2.0 alone, a band of 0.54-0.6) is doubtful, left out


def brushes(sp, every=False):
    """the discrete window looks: name -> (the look's fixed keys, the continuous key or None, its range); every: with
    the looks of a type the recipe does not throw (type 5 until its share is set: its scenes)"""
    out = {}
    for mid in ("knots",) if every or sp.WIN1_MID_W[1] > 0 else ():  # ~~"dash"~~: out (the author, 2026-12-18); the
        # knots out 2026-12-20 (A9 moved to type 3)
        out[f"t1_{mid}"] = (dict(type=1, k=3, thick=mid == "knots", knots=mid == "knots", dash=mid == "dash",
                                 knot=sp.WIN_THICK_KNOT_STEP[0]), None, None)
    if every or sp.P_WIN1_KENDS > 0:  # A6 (2026-12-20); out the same day, A6 moved to type 3
        out["t1_kends"] = (dict(type=1, k=3, thick=True, knots=True, dash=False, kends=True,
                                knot=sp.WIN_THICK_KNOT_STEP[0]), None, None)
    out["t1_bar"] = (dict(type=1, k=3, thick=True, knots=False, dash=False), None, None)  # R01, R15 (2026-12-20)
    out["t2"] = (dict(type=2, k=2), None, None)
    out["t2_wide"] = (dict(type=2, k=2), "wide", tuple(sp.WIN3_WIDE_T))  # a box out of a thin wall past both faces
    out["t2_wide1"] = (dict(type=2, k=2, wside=1), "wide", tuple(sp.WIN3_WIDE_T))  # past one face (the author,
    # 2026-12-21)
    for k in (3, 4, 5):
        out[f"t3_k{k}"] = (dict(type=3, k=k), None, None)  # k 3: the three symmetric lines, the middle on the axis
        # (type 3 of the author, 2026-12-21); k 4, 5: the steps between the lines at random (his type 4)
        if k == 3:
            out["t3_k3_free"] = (dict(type=3, k=3, free=True), None, None)  # three lines, the middle off the axis at
            # random: his type 4 (2026-12-21)
        out[f"t3_k{k}_wide"] = (dict(type=3, k=k), "wide", tuple(sp.WIN3_WIDE_T))
    if getattr(sp, "WIN3_STEP", True):  # off since 2026-12-25 (docs/adr/0071)
        out["t3_step"] = (dict(type=3, k=4, step=True), None, None)  # the middle line a step, in its frame (the author,
    # 2026-12-23, his crops): reckoned as four equal lines -- the faces and the two halves of the middle
    for k in (3, 4):  # the cluster (spec_simulator_windows_from_pictures): 3 or 4 lines (2026-12-20)
        if every or sp.WIN_TYPES_W[4] > 0:
            out[f"t5_k{k}"] = (dict(type=5, k=k, face=0.0, rims=True, inset=0.0), None, None)
    for k in (2, 3):
        out[f"t3_uneven_k{k}"] = (dict(type=3, k=k, uneven=True, inset=0.0), "r", tuple(sp.WIN3_GAP))
        for face, fn in ((-1, "face"), (0.0, "middle")):
            for rims in (True, False):
                # a band in the middle with the faces drawn across is drawn with frame blocks alone (window_look():
                # without them it is pressed to a face)
                if rims and face == 0.0 and not sp.P_WIN_BOSS:
                    continue  # no frame blocks (the author, 2026-12-18): no band in the middle with the faces across
                if not rims and not sp.WIN_SUNK_BAND and not every:
                    continue  # the band sunk into the gap, nothing across at the faces: suspended (the author,
                    # 2026-12-21), not drawn at all
                boss = {"boss": True} if rims and face == 0.0 else {}
                out[f"t4_k{k}_{fn}{'_rims' if rims else ''}"] = (dict(type=4, k=k, face=face, rims=rims, **boss),
                                                                  "inset", tuple(sp.WIN_INSET_W))
    return out


def author_type(name):
    """the author's type of a brush (2026-12-21): 1 the faces and a middle of another make (the bar, the cluster), 2 two
    lines at the faces, 3 the three symmetric lines alone, 4 every other window of lines face to face -- four lines and
    five, the steps at random, the box out of a thin wall, the inner group, the band with the faces across it"""
    if name.startswith(("t1_", "t5_")):
        return 1
    if name.startswith("t2"):
        return 2
    return 3 if name in ("t3_k3", "t3_step") else 4  # the step: a brush of type 3 (the author, 2026-12-23)


def weights(sp):
    """name -> the share of the plans whose look window_look() throws as this one: each of the author's four types a
    quarter of the plans (2026-12-21: "the share of each type 25%"), within a type every brush alike by the coin (~~every
    brush alike, the author, 2026-12-21: "we do not play with the shares, we trust the coin to the end"~~)"""
    looks = brushes(sp)
    groups = {}
    for n in looks:
        groups.setdefault(author_type(n), []).append(n)
    return {n: 1.0 / len(groups) / len(ns) for ns in groups.values() for n in ns}


def reads(sp, look, T, h, whole):
    """the look's lines across a wall T px thick at the network's input wherever it lands on the pixels (every count
    of rows its fill may take, _lays()), or None: the look does not read there (spec_simulator_windows)"""
    keep = sp._HAIR
    sp._HAIR = h
    try:
        g = 1.0 if whole else 0.0
        return sp._lays(float(T), look, 1.0, h, g, g)
    finally:
        sp._HAIR = keep


def clean(sp, T, name, key, rng, ok):
    """whether a look that reads keeps its place in the table: the box of a thin wall only in thin walls (in a thicker
    one it is plain type 3, R22); two lines at the faces in thin walls only (spec_simulator_windows, type 2: "never in
    a thick wall, never as a white box in a grey or a black wall" -- in a wall WIN_THIN_T thick it is a white box, a
    hollow wall to the eye; seen on the table's sheets, 2026-12-18); a continuous key over RANGE_SHARE_MIN of the
    recipe's range at least"""
    if key == "wide" and T >= sp.WIN_THIN_T:
        return False
    if name == "t3_step" and T > sp.WIN3_STEP_T_MAX:  # never in a thick wall (the author, 2026-12-23)
        return False
    # ~~two lines at the faces in thin walls only~~ (the author, 2026-12-22: types 2 and 3 in thick walls too -- the
    # network never saw them there, and they are frequent)
    return key is None or ok[-1] - ok[0] >= RANGE_SHARE_MIN * (rng[1] - rng[0]) - 1e-9


def build(sp):
    """{"T|hair|grid": {look: [lo, hi] of its continuous key, or [] where it has none}} -- only the looks that read
    and that clean() keeps"""
    table = {}
    for T in TS:
        for h in HAIRS:
            for g, whole in GRIDS.items():
                row = {}
                for name, (fixed, key, rng) in brushes(sp).items():
                    if key is None:
                        if reads(sp, fixed, T, h, whole) is not None and clean(sp, T, name, key, rng, None):
                            row[name] = []
                        continue
                    n = int(round((rng[1] - rng[0]) / STEP))
                    ok = [round(rng[0] + i * STEP, 2) for i in range(n + 1)
                          if reads(sp, dict(fixed, **{key: rng[0] + i * STEP}), T, h, whole) is not None]
                    if ok and clean(sp, T, name, key, rng, ok):
                        row[name] = [ok[0], ok[-1]]
                table[f"{T}|{h:g}|{g}"] = row
    return table


def load():
    with open(JSON, encoding="utf-8") as fh:
        return json.load(fh)


if __name__ == "__main__":
    sys.path.insert(0, ROOT)
    import synth_plans as sp
    t = build(sp)
    with open(JSON, "w", encoding="utf-8") as fh:
        json.dump(t, fh, indent=1, sort_keys=True)
    print(f"{len(t)} wall keys, {sum(len(r) for r in t.values())} pairs -> {JSON}")
