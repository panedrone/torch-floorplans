"""
=== panedrone: the brushes of the windows (docs/adr/0043): which window looks a wall takes, reckoned once, at design
time, by the generator's own _reckon() -- not while a plan is drawn.

A wall brush is the wall at the network's input: its thickness T (whole px, 4-28), the hair of its lines (1 or 2 px)
and whether the lines stand on the input's pixels (grid) or on none (free). A window brush is one of the discrete looks
of window_look() (spec_simulator_windows: the types, their lines, the band's place and frame); its continuous key --
the band's share of the thickness, the box of a thin wall, the paper of type 3's inner group -- is kept per pair as
the range at which it reads (the multiplier's bounds of ADR 0043, the band reading where the recipe's 0.2-0.6 does not).

    python tools/window_brushes.py      # reckon the table again and write tools/window_brushes.json

tests/test_window_brushes.py checks that the written table is what the generator reckons and that every pair reads at
both ends of its range. Nothing here draws; the tone of the wall (the window lighter than it) is not in the key yet.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
JSON = os.path.join(ROOT, "window_brushes.json")
TS = range(4, 29)  # the wall's thickness at the network's input, whole px
HAIRS = (1.0, 2.0)
GRIDS = {"grid": 1.0, "free": 0.0}  # and "exact": a straight wall whose rows on the input's pixels are known
STEP = 0.01  # the continuous keys are scanned at this step


def brushes(sp):
    """the discrete window looks: name -> (the look's fixed keys, the continuous key or None, its range)"""
    out = {}
    for mid in ("knots", "dash"):
        out[f"t1_{mid}"] = (dict(type=1, k=3, thick=mid == "knots", knots=mid == "knots", dash=mid == "dash",
                                 knot=sp.WIN_THICK_KNOT_STEP[0]), None, None)
    out["t2"] = (dict(type=2, k=2), None, None)
    for k in (3, 4, 5):
        out[f"t3_k{k}"] = (dict(type=3, k=k), None, None)
        out[f"t3_k{k}_wide"] = (dict(type=3, k=k), "wide", tuple(sp.WIN3_WIDE_T))
    for k in (2, 3):
        out[f"t3_uneven_k{k}"] = (dict(type=3, k=k, uneven=True, inset=0.0), "r", tuple(sp.WIN3_GAP))
        for face, fn in ((-1, "face"), (0.0, "middle")):
            for rims in (True, False):
                out[f"t4_k{k}_{fn}{'_rims' if rims else ''}"] = (dict(type=4, k=k, face=face, rims=rims), "inset",
                                                                  tuple(sp.WIN_INSET_W))
    return out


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


def reads_exact(sp, look, T, n):
    """the look across a straight wall whose fill takes T whole px of the input's own pixels, its own thickness there
    n to n + 1 px, as draw_window() lays it -- one landing, the one the wall has (windows.exact_key()); two lines only
    where three flush lines do not stand; held at both ends of the thickness"""
    out = None
    for Tn in (float(n), n + 0.999):
        if look.get("type") == 2 and Tn >= sp.WIN_THIN_T and sp._reckon({"type": 3, "k": 3}, float(T), Tn, 1.0, 1.0) is not None:
            return None
        out = sp._reckon(look, float(T), Tn, 1.0, 1.0)
        if out is None:
            return None
    return out


def build(sp):
    """{"T|hair|grid": {brush: [lo, hi] of its continuous key, or [] where it has none}} -- only the brushes that read"""
    table = {}
    for T in TS:
        for h in HAIRS:
            for g, whole in GRIDS.items():
                row = {}
                for name, (fixed, key, rng) in brushes(sp).items():
                    if key is None:
                        if reads(sp, fixed, T, h, whole) is not None:
                            row[name] = []
                        continue
                    n = int(round((rng[1] - rng[0]) / STEP))
                    ok = [round(rng[0] + i * STEP, 2) for i in range(n + 1)
                          if reads(sp, dict(fixed, **{key: rng[0] + i * STEP}), T, h, whole) is not None]
                    if ok:
                        row[name] = [ok[0], ok[-1]]
                table[f"{T}|{h:g}|{g}"] = row
        for tn in (T - 2, T - 1, T):
            if tn < 1:
                continue
            row = {}
            for name, (fixed, key, rng) in brushes(sp).items():
                if key is None:
                    if reads_exact(sp, fixed, T, tn) is not None:
                        row[name] = []
                    continue
                n = int(round((rng[1] - rng[0]) / STEP))
                ok = [round(rng[0] + i * STEP, 2) for i in range(n + 1)
                      if reads_exact(sp, dict(fixed, **{key: rng[0] + i * STEP}), T, tn) is not None]
                if ok:
                    row[name] = [ok[0], ok[-1]]
            table[f"{T}|{tn}|exact"] = row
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
    print(f"{len(t)} wall brushes, {sum(len(r) for r in t.values())} pairs -> {JSON}")
