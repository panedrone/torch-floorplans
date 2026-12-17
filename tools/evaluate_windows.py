"""
=== panedrone: the windows' audit (tools/audit_synth.py: LIMITS, audit_plan()) -- does a built set keep the rules of
docs/specs/simulator/spec_simulator_windows.md? Every check is one rule of that spec, read on the finished sheet as
the network gets it (the sheet brought to the network's input), never on what the generator says it drew: the image
entry's "wins" give only where a window is (its gap, its axis, the thickness of its wall) and what its plan's look is
(its type, its lines, pale, mush).

"One look a plan, reckoned before it is drawn":
  window_one_look     1: the windows of a wall brush are of one type (ADR 0043), a plan's all pale or none, all mush or none
  window_step         2: the lines of a straight window stand 2 px apart at the network's input at least
  window_hair         2: each of them is 0.9 px wide at least
  window_wide_paper   2: the paper between two neighbours is at most three widths of the thicker (ADR 0026)
                      (the three read where every line of the window is told apart; a line's width is the ink it
                      holds, in px of the window's darkest tone, so the softness of a sheet does not change it)
  window_type2_thick  3: two lines only in a thin wall
  window_band_thin    3, Details: a band narrower than the wall never in a thin wall
  window_knots_thin   3, the recipe (R75): the knotted line in walls of 10 px and more
  window_merged       "as many lines at the network's input as it is drawn with": fewer
  window_extra        the same: more
  window_edges        "one line is never a window": fewer than two lines seen from face to face
How it looks:
  window_paper        "a window is mostly paper" (R77)
  window_bg           "its gap is cleared to the paper from face to face" (R83)
  window_black        the sheet's spec: a window of lines with no paper inside (R28, R63)
  window_paler_N      "never paler than nature": its contrast under 25, 40, 60 levels
  window_not_lighter  Details, "the whole opening lighter than the wall": the gap's mean over the wall's beside it
  window_light_part   the same: its light part 40 levels over the wall's
  window_dark_lines   the recipe (R78): its lines darker than the wall by more than the darkest offset (measured)
Where windows stand:
  window_short        two thicknesses of its wall long at least (R79)
  window_thin_wall    in a wall under 6 px at the network's input as rarely as on real drawings
  window_type_N       the share of each type (measured)
Left out by their own rules: a mush window (pale and blurred by its rule) of the checks of lines, paper and contrast;
a pale window (its lines merge into a light band, as the real ones) of merged, extra, edges, paper, background. The
lines are read on straight windows alone: a tilted wall, a turned sheet and a figured gap keep their lines as drawn.
The limits are the spec's ("The audit"); a rule with no limit there is held at none.

    python tools/evaluate_windows.py data/synth_v101.18
"""
import math
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth_plans as sp  # noqa: E402

# check -> (what is counted, the share of it that may break the check): the limits of the spec's "The audit"; none
# (0.0) where the spec gives a rule and no limit; 1.0: measured, no limit
LIMITS = {
    "window_one_look": ("plans with windows", 0.0),
    "window_step": ("windows with every line seen", 0.0),
    "window_hair": ("windows with every line seen", 0.0),
    "window_wide_paper": ("windows with every line seen", 0.0),
    "window_type2_thick": ("windows", 0.0),
    "window_band_thin": ("windows", 0.0),
    "window_knots_thin": ("windows", 0.0),
    "window_merged": ("windows of lines", 1.0),  # the author, 2026-12-17: measured, no limit
    "window_extra": ("windows of lines", 1.0),  # ... the same
    "window_edges": ("windows of lines", 0.02),
    "window_paper": ("windows of dark lines", 0.22),
    "window_bg": ("windows of three lines", 0.5),
    "window_black": ("windows of lines", 0.04),
    "window_paler_25": ("windows seen", 0.01),
    "window_paler_40": ("windows seen", 0.04),
    "window_paler_60": ("windows seen", 0.10),
    "window_not_lighter": ("windows by a wall", 1.0),  # ... the same
    "window_light_part": ("windows by a wall, not mush", 1.0),  # ... the same
    "window_dark_lines": ("windows by a wall", 1.0),
    "window_short": ("windows", 0.01),
    "window_thin_wall": ("windows", 0.12),
    "window_type_1": ("windows", 1.0),
    "window_type_2": ("windows", 1.0),
    "window_type_3": ("windows", 1.0),
    "window_type_4": ("windows", 1.0),
}

# the numbers of the spec's rules that the generator has no constant for
PALER = (25, 40, 60)  # "never paler than nature": the levels of contrast
BOX_LIGHT, BOX_DARK = 80, 5  # the measure of the real windows: the box's percentiles, its paper and its lines
BOX_MIN = 12  # ... a box of fewer pixels is not measured
DARK_MOST = 0.5  # R77: the dark at most half of the box ...
PAPER_LIGHT, FILL_OVER = 200, 100  # ... and its light level paper, or a fill this many levels over its lines
BG_TOL = 12  # R83: the levels the box may stand under the sheet's paper
BLACK_INK, BLACK_SHARE = 100, 0.8  # the sheet's spec: the middle third darker than 100 in more than 0.8 of its pixels
LIGHT_OVER = 40  # Details: the gap's light part this many levels over the wall's
WALL_OFF = (0.25, 1.0, 2.0)  # ... the wall beside: stretches a thickness long, this many thicknesses off either jamb
# how a line is read on the picture (the audit's own measures; the spec gives none)
ALONG = (0.25, 0.75)  # the middle half of the gap: clear of the lines across its ends, the frame blocks, the knots
LINE_SHARE = 1 / 3  # a row dark along this share of it is a line: a dashed one too, a joint or a knot across is none
LINE_LEAST = 0.5  # px of ink: less is no line ("a 1 px line between two pixels is seen at half its tone")
EDGE_ROWS = 1  # rows past the label read with it: a line set on the input's pixels may stand a pixel off its label
FILL = 0.25  # px: the drawing fills its lines by quarters of a pixel (hair_line()), a width is read no finer
COORD = 0.02  # px the image entry's rounding (two decimals, both ends) may take off a length


def net_of(img):
    """the sheet as the network gets it (a big one shrunk to its input, a small one as it is) -> (it, the factor)"""
    k = min(1.0, sp.NET_SIDE / max(img.shape[:2]))
    return (cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else img), k


def box_of(net, k, item):
    """a window's box at the network's input, the measure of the real windows: the box round its gap's label"""
    q = np.float32(item["poly"]).reshape(-1, 2) * k
    (x0, y0), (x1, y1) = np.floor(q.min(0)).astype(int), np.ceil(q.max(0)).astype(int)
    return net[max(0, y0):y1, max(0, x0):x1]


def straight(item):
    """a window whose lines stand on the pixels of the network's input: a straight wall, an unturned sheet, no niche"""
    x0, y0, x1, y1 = item["axis"]
    return not item.get("tilted") and not item.get("fig") and (abs(x1 - x0) < COORD or abs(y1 - y0) < COORD)


def frame(k, item):
    """a straight window at the network's input -> (whether its wall runs along x, its axis's place across, its gap
    along (from, to), the label's reach across (from, to))"""
    x0, y0, x1, y1 = (v * k for v in item["axis"])
    q = np.float32(item["poly"]).reshape(-1, 2) * k
    if abs(x1 - x0) >= abs(y1 - y0):
        return True, y0, (min(x0, x1), max(x0, x1)), (float(q[:, 1].min()), float(q[:, 1].max()))
    return False, x0, (min(y0, y1), max(y0, y1)), (float(q[:, 0].min()), float(q[:, 0].max()))


def strip(img, along_x, across, along):
    """the pixels of a straight band: rows across[0]..across[1] of it, each read along[0]..along[1] -> rows x places
    (the middles of the pixels at whole coordinates, as the labels have them), or None off the sheet"""
    r0, r1 = int(np.round(across[0])), int(np.round(across[1]))
    c0, c1 = int(np.round(along[0])), int(np.round(along[1]))
    m = img if along_x else img.T
    if r0 < 0 or c0 < 0 or r1 >= m.shape[0] or c1 >= m.shape[1] or r1 < r0 or c1 < c0:
        return None
    return m[r0:r1 + 1, c0:c1 + 1].astype(np.float32)


def lines_of(net, k, item):
    """the lines of a straight window as the network sees them: [(middle, ink)] across its label -- the middle in rows
    from the wall's first row (a line past a face: under 0, or from the wall's thickness on), ink the px of the
    window's darkest tone the line holds -> (they, the wall's rows), or None where nothing is read. Read so that the
    softness a sheet may have (the sheet's spec, R94) does not change it: the profile across the gap -- how far each
    row stands under the sheet's paper along the middle half of the gap, a row dark along LINE_SHARE of it taken at
    its dark part (a dashed line) -- is cut at its lightest rows between two darker ones; a piece is a line where it
    holds LINE_LEAST px of ink, its middle the middle of its ink"""
    along_x, c, (a, b), (lo, hi) = frame(k, item)
    half = item["t"] * k / 2
    f0, f1 = int(np.round(c - half)), int(np.round(c + half))  # the wall's outer rows
    r0 = int(np.round(lo)) - EDGE_ROWS
    s = strip(net, along_x, (r0, int(np.round(hi)) + EDGE_ROWS),
              (a + ALONG[0] * (b - a), a + ALONG[1] * (b - a)))
    if s is None or s.size == 0:
        return None
    dark = s < (sp.WIN_PAPER_TONE + float(s.min())) / 2
    tone = np.array([np.median(s[r][dark[r]]) if dark[r].mean() >= LINE_SHARE else np.median(s[r])
                     for r in range(len(s))])
    d = np.maximum(0.0, sp.WIN_PAPER_TONE - tone)
    if d.max() < 1.0:
        return [], f1 - f0 + 1
    d = d / d.max()
    tops = [i for i in range(len(d)) if d[i] > 0 and (i == 0 or d[i] > d[i - 1]) and (i == len(d) - 1 or d[i] >= d[i + 1])]
    keep = tops[:1]  # two tops are two lines where the row between them is nearer the paper than either: under half
    for i in tops[1:]:  # the depth of the paler of the two
        if d[keep[-1]:i + 1].min() < min(d[keep[-1]], d[i]) / 2:
            keep.append(i)
        elif d[i] > d[keep[-1]]:
            keep[-1] = i
    tops = keep
    cuts = [int(np.argmin(d[p:q + 1])) + p for p, q in zip(tops, tops[1:])]  # the lightest row between two lines
    out = []
    for n_, top in enumerate(tops):
        lo_, hi_ = (cuts[n_ - 1] if n_ else 0), (cuts[n_] if n_ < len(cuts) else len(d) - 1)
        w = d[lo_:hi_ + 1].copy()
        if n_:
            w[0] /= 2  # the row two lines share
        if n_ < len(cuts):
            w[-1] /= 2
        if w.sum() >= LINE_LEAST:  # its width: its ink, or -- a thick line on a soft sheet -- its rows at half its depth
            wide = float((d[lo_:hi_ + 1] >= d[top] / 2).sum()) if d[top] >= 1.0 - 1e-6 or hi_ - lo_ >= 3 else 0.0
            out.append((float((w * np.arange(lo_, hi_ + 1)).sum() / w.sum()) + r0 - f0, max(float(w.sum()), wide)))
    return out, f1 - f0 + 1


def beside(net, k, item, on_wall):
    """Details, "the whole opening lighter than the wall": the wall's body beside a straight window -> the strips of
    its stretches a thickness long, WALL_OFF thicknesses off either end of the window (of its label: a frame sunk
    into the wall's end is the window's), those wholly on a labelled wall (clear of other gaps)"""
    along_x, c, _, _ = frame(k, item)
    q = np.float32(item["poly"]).reshape(-1, 2)[:, 0 if along_x else 1] * k
    a, b = float(q.min()), float(q.max())
    t = item["t"] * k
    out = []
    for off in WALL_OFF:
        for s0, s1 in ((a - (off + 1) * t, a - off * t), (b + off * t, b + (off + 1) * t)):
            m = strip(on_wall, along_x, (c - t / 2, c + t / 2), (s0, s1))
            if m is not None and m.size and m.all():
                out.append(strip(net, along_x, (c - t / 2, c + t / 2), (s0, s1)))
    return out


def light_part(profile, strict):
    """Details: "the mean of the points of the profile lighter than the profile's own mean"; strict: a flat profile (a
    solid grey) has none -> None; else the flat profile's own level"""
    v = profile[profile > profile.mean()]
    return float(v.mean()) if v.size else None if strict else float(profile.mean())


def audit_plan(p, found, n):
    """the window checks of one plan (p: tools/audit_synth.py's plan)"""
    wins = [w for w in p.im.get("wins", []) if w.get("axis")]
    for unit in {u for u, _ in LIMITS.values()}:
        n.setdefault(unit, 0)
    if not wins:
        return True
    n["plans with windows"] += 1
    n["windows"] += len(wins)
    img = p.image()
    net, k = net_of(img)
    looks = {}  # "One look a wall brush" (ADR 0043): one type a wall brush; pale and mush still one a plan
    for w in wins:
        looks.setdefault(w.get("wb"), set()).add(w.get("type"))
    plain = {(bool(w.get("pale")), bool(w.get("mush"))) for w in wins}
    if any(len(v) > 1 for v in looks.values()) or len(plain) > 1:
        found["window_one_look"].append({"plan": p.name, "looks": sorted(f"{k}:{sorted(v)}" for k, v in looks.items())})
    on_wall = None
    for w in wins:
        t = w["t"] * k
        x0, y0, x1, y1 = w["axis"]
        here = {"plan": p.name, "t": round(t, 1), "type": w.get("type")}
        if w.get("type") in (1, 2, 3, 4):
            found[f"window_type_{w['type']}"].append({"plan": p.name})
        if math.hypot(x1 - x0, y1 - y0) < sp.WIN_MIN_T * w["t"] - COORD * (1 + sp.WIN_MIN_T):  # R79
            found["window_short"].append(dict(here, len=round(math.hypot(x1 - x0, y1 - y0) * k, 1)))
        if t < sp.WIN_THIN_T:
            found["window_thin_wall"].append(here)
            if w.get("band") or w.get("type") == 4:  # "One look a plan", 3; Details
                found["window_band_thin"].append(here)
        elif w.get("type") == 2:  # "One look a plan", 3
            found["window_type2_thick"].append(here)
        if w.get("thick") and t < sp.WIN_THICK_T:  # the recipe, R75
            found["window_knots_thin"].append(here)
        box = box_of(net, k, w).ravel().astype(np.float32)
        if box.size >= BOX_MIN and not w.get("mush"):
            light, dark = float(np.percentile(box, BOX_LIGHT)), float(np.percentile(box, BOX_DARK))
            n["windows seen"] += 1
            for lv in PALER:  # never paler than nature
                if light - dark < lv:
                    found[f"window_paler_{lv}"].append(dict(here, seen=round(light - dark), pale=bool(w.get("pale"))))
            if not w.get("pale"):
                n["windows of dark lines"] += 1
                share = float((box < (light + dark) / 2).mean())  # R77
                if share > DARK_MOST or (light < PAPER_LIGHT and light - dark < FILL_OVER):
                    found["window_paper"].append(dict(here, dark=round(share, 2), light=round(light), lines=round(dark)))
                if w.get("type") != 2:  # R83; two lines of a thin wall keep less paper (Details)
                    n["windows of three lines"] += 1
                    if light < sp.WIN_PAPER_TONE - BG_TOL:
                        found["window_bg"].append(dict(here, bg=round(light)))
        if not straight(w):
            continue
        on_wall = _lighter(p, net, k, w, on_wall, found, n, here)
        if w.get("mush"):
            continue
        got = lines_of(net, k, w)
        if got is None:
            continue
        lines, rows = got
        drawn = w.get("lines", 3 if w.get("thick") else w["k"])
        if not w.get("pale"):
            n["windows of lines"] += 1
            if len(lines) < drawn:
                found["window_merged"].append(dict(here, drawn=drawn, seen=len(lines)))
            if len(lines) > drawn:
                found["window_extra"].append(dict(here, drawn=drawn, seen=len(lines)))
            if len(lines) < 2:
                found["window_edges"].append(dict(here, seen=len(lines)))
        if len(lines) != drawn:  # the measures of its lines are read where every line is told apart
            continue
        # "One look a plan", 2: every line; the sill box off a face is a box of hair lines, its paper its own depth
        own = [ln for ln in lines if not w.get("sill") or -0.5 <= ln[0] <= rows - 0.5]
        n["windows with every line seen"] += 1
        if any(ink < sp.HAIR_SEEN - FILL for _, ink in lines):
            found["window_hair"].append(dict(here, ink=round(min(v for _, v in lines), 2)))
        for (m0, w0), (m1, w1) in zip(own, own[1:]):
            if m1 - m0 < sp.WIN_STEP_NET - FILL:
                found["window_step"].append(dict(here, step=round(m1 - m0, 2)))
                break
        for (m0, w0), (m1, w1) in zip(own, own[1:]):
            if m1 - m0 - (w0 + w1) / 2 > sp.WIN_GAP_MAX * max(w0, w1) + FILL:
                found["window_wide_paper"].append(dict(here, paper=round(m1 - m0 - (w0 + w1) / 2, 2),
                                                       line=round(max(w0, w1), 2)))
                break
        if w.get("pale"):
            continue
        along_x, c, (a, b), _ = frame(k, w)
        mid = strip(net, along_x, (c - t / 6, c + t / 6), (a, b))  # the middle third across the wall
        if mid is not None and mid.size and float((mid < BLACK_INK).mean()) > BLACK_SHARE:
            found["window_black"].append(here)
    return True


def _lighter(p, net, k, w, on_wall, found, n, here):
    """Details, "the whole opening lighter than the wall", and the recipe's R78, of one straight window -> the mask of
    the plan's labelled walls at the network's input (made once a plan)"""
    if on_wall is None:
        on_wall = (p.ids() > 0).astype(np.uint8)
        for a_ in p.anns:  # "on the wall and clear of other cuts": a wall's label runs on under the labels of its gaps
            if p.cls(a_) != "wall":
                for seg in a_["segmentation"]:
                    cv2.fillPoly(on_wall, [np.int32(np.round(np.float32(seg).reshape(-1, 2)))], 0)
        for fr in p.im.get("frames", []):  # a door's frame over the wall's end: under the wall's label, the door's
            q = np.int32(np.round(np.float32(fr).reshape(-1, 2)))
            cv2.fillPoly(on_wall, [q], 0)
            cv2.polylines(on_wall, [q], True, 0, 3)  # its outline line with it
        if k < 1:
            on_wall = cv2.resize(on_wall, (net.shape[1], net.shape[0]), interpolation=cv2.INTER_NEAREST)
    along_x, c, (a, b), _ = frame(k, w)
    t = w["t"] * k
    gap, walls = strip(net, along_x, (c - t / 2, c + t / 2), (a, b)), beside(net, k, w, on_wall)
    if gap is None or not gap.size or not walls or len(gap) <= 2:
        return on_wall
    n["windows by a wall"] += 1
    if float(gap.mean()) <= max(float(s.mean()) for s in walls):  # "equal breaks it"
        found["window_not_lighter"].append(dict(here, gap=round(float(gap.mean())),
                                                wall=round(max(float(s.mean()) for s in walls))))
    by = min(float(np.percentile(s, BOX_DARK)) for s in walls) - float(np.percentile(gap, BOX_DARK))
    if by > -min(*sp.WIN_INK_SOLID, *sp.WIN_INK_GREY):  # R78: darker than the darkest of the plan's offsets
        found["window_dark_lines"].append(dict(here, by=round(by)))
    if not w.get("mush"):
        n["windows by a wall, not mush"] += 1
        mine = light_part(gap.mean(axis=1), True)
        # the wall's own rows: its label is filled half a pixel past each face, so the outer row of a strip may be the
        # paper beside the wall -- no part of its body
        wall = min(light_part(s.mean(axis=1)[1:-1], False) for s in walls if len(s) > 2)
        if mine is None or mine < wall + LIGHT_OVER:
            found["window_light_part"].append(dict(here, gap=None if mine is None else round(mine), wall=round(wall)))
    return on_wall


if __name__ == "__main__":
    import audit_synth

    audit_synth.main_for(sys.modules[__name__])
