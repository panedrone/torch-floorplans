"""
=== panedrone: the walls evaluator (docs/adr/0006 R25, R37, R42-R44; tools/training/generator/walls/walls.py, tools/training/generator/common/plan.py):
no two labelled walls glued face to face, no hollow or hatched wall, as many irregular marks as pillars. Its checks
run in the audit (tools/training/generator/common/audit_synth.py); alone it audits a set with them only.

    python tools/training/generator/walls/evaluate_walls.py data/synth_v86
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import synth_plans as sp  # noqa: E402

LIMITS = {
    "glued_walls": ("plans", 0.005),
    "wall_look": ("plans", 0.0),
    "pillar_balance": ("plans", 0.005),
}


def rect(seg):
    """polygon -> (centre, unit long axis, length, thickness) of its min-area rectangle"""
    p = np.float32(seg).reshape(-1, 2)
    (cx, cy), (w, h), ang = cv2.minAreaRect(p)
    a = np.deg2rad(ang)
    u = np.float32([np.cos(a), np.sin(a)])
    if h > w:
        u, w, h = np.float32([-u[1], u[0]]), h, w
    return np.float32([cx, cy]), u, float(w), float(h)


def wall_ids(walls, h, w):
    """-> the index + 1 of the wall at every pixel (0: no wall; where walls overlap, the last one)"""
    m = np.zeros((h, w), np.int32)
    for k, a in enumerate(walls):
        cv2.fillPoly(m, [np.round(np.float32(a["segmentation"][0]).reshape(-1, 2)).astype(np.int32)], k + 1)
    return m


def glued(walls, ids):
    """pairs of labelled parallel walls closer than CLOSET_CLEAR thicknesses of the thicker, face to face, along more
    than two thicknesses (R25). Pillars (pieces under two thicknesses long) are left out, and so are the pairs whose strip
    between the faces is mostly wall: a wall that goes on past a crossing wall a little off its line"""
    rs = [rect(w["segmentation"][0]) for w in walls]
    out = []
    for i in range(len(rs)):
        ci, ui, li, ti = rs[i]
        if li < 2 * ti:
            continue
        for j in range(i + 1, len(rs)):
            cj, uj, lj, tj = rs[j]
            if lj < 2 * tj or abs(float(ui @ uj)) < 0.996:  # parallel within 5 degrees
                continue
            d = cj - ci
            along, across = float(d @ ui), abs(float(d @ np.float32([-ui[1], ui[0]])))
            overlap = min(li / 2, along + lj / 2) - max(-li / 2, along - lj / 2)
            t = max(ti, tj)
            gap = across - (ti + tj) / 2  # face to face
            # side by side (touching or overlapping too), not one line; 1 px: the rounding of the resample
            if overlap > 2 * t and across > 0.5 * min(ti, tj) and gap < sp.CLOSET_CLEAR * t - 1.0:
                # the midline between the two axes, over the overlap: across a crossing wall it lies in a third wall
                nrm = np.float32([-ui[1], ui[0]]) * (1 if float(d @ np.float32([-ui[1], ui[0]])) > 0 else -1)
                mid = ci + nrm * (across / 2)
                s0, s1 = max(-li / 2, along - lj / 2), min(li / 2, along + lj / 2)
                pts = np.round([mid + ui * s for s in np.linspace(s0, s1, 16)]).astype(int)
                hgt, wid = ids.shape
                pts = pts[(pts[:, 0] >= 0) & (pts[:, 0] < wid) & (pts[:, 1] >= 0) & (pts[:, 1] < hgt)]
                v = ids[pts[:, 1], pts[:, 0]] if len(pts) else np.zeros(0, np.int32)
                if len(v) and np.mean((v != 0) & (v != i + 1) & (v != j + 1)) > 0.5:
                    continue
                out.append({"walls": [walls[i]["id"], walls[j]["id"]], "gap_px": round(gap, 1),
                            "need_px": round(sp.CLOSET_CLEAR * t, 1), "at": [round(float(x)) for x in (ci + cj) / 2]})
    return out


def audit_plan(p, found, n):
    """the checks of one plan (p: tools/training/generator/common/audit_synth.py's plan)"""
    g = glued(p.walls, p.ids())
    if g:
        found["glued_walls"].append({"plan": p.name, "pairs": g[:5], "n": len(g)})
    look = [a["id"] for a in p.walls  # R42, R43: not hollow, not hatched; R44: a faint pattern in a solid fill only
            if a.get("style") not in sp.WALL_STYLES or (a.get("faint") and a.get("style") != "solid")]
    if look:
        found["wall_look"].append({"plan": p.name, "walls": look[:10]})
    pillars = [a for a in p.walls if a.get("pillar")]
    marks = p.im.get("marks", 0)
    if abs(marks - len(pillars)) > max(1, 0.1 * len(pillars)):  # R37: as many irregular as regular ones
        found["pillar_balance"].append({"plan": p.name, "pillars": len(pillars), "marks": marks})
    return True


if __name__ == "__main__":
    import audit_synth  # noqa: E402

    audit_synth.main_for(sys.modules[__name__])
