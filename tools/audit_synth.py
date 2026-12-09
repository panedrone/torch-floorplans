"""
=== panedrone: the audit of a built synthetic set by docs/adr/0006 ("The audit of a built set").

Every plan of the set is read (labels and image) and checked against the rules that the labels and the pictures
can show: glued walls (R25), a hollow or a hatched wall (R42, R43, R44), a wall through a door (R24), the object
limits in pixels (R28), polygons off the sheet or degenerate, plans with no label, as many marks as pillars (R37),
and per gap class the objects drawn unlabelled off the openings against the labelled ones (R65, OFFGAP_MIN).
The report goes to <set>/audit.json; the exit code is 1 when a check is over its limit, so that a build stops
before the mixes; tools/train.py calls ensure() on every synthetic set behind its data and does not start on a
failed one.

    python tools/audit_synth.py data/synth_v46
"""
import argparse
import json
import os
import sys
import time

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth_plans as sp  # noqa: E402
from progress import progress  # noqa: E402

# check -> (what is counted, the limit as a share of it); docs/adr/0006 "The audit of a built set"
LIMITS = {
    "glued_walls": ("plans", 0.005),
    "wall_look": ("plans", 0.0),
    "wall_through_door": ("doors", 0.005),
    "object_px": ("plans", 0.005),
    "bad_polygon": ("plans", 0.0),
    "no_labels": ("plans", 0.0),
    "pillar_balance": ("plans", 0.005),
}
# R65: class -> the least share of its objects drawn unlabelled off the openings (the image entry's "offgap"), counted
# against the labelled ones of the set; a check fails when the share is UNDER it
OFFGAP_MIN = {"door": 0.5, "door2": 0.5, "door-s": 0.5, "window": 0.5, "opening": 0.5}
CHECKS = [*LIMITS, *(f"offgap_{c}" for c in OFFGAP_MIN)]
EXAMPLES = 20  # kept per check in the report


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


def through_doors(ids, doors):
    """doors whose box a labelled wall spans from side to side (the measure used on the predictions)"""
    m = (ids > 0).astype(np.uint8)
    h, w = m.shape
    out = []
    for a in doors:
        p = np.float32(a["segmentation"][0]).reshape(-1, 2)
        lo, hi = p.min(0), p.max(0)
        k = np.maximum(2.0, 0.1 * (hi - lo))  # in from the edges: a wall face may run along the box's side
        x0, y0 = np.clip(np.ceil(lo + k).astype(int), 0, [w - 1, h - 1])
        x1, y1 = np.clip(np.floor(hi - k).astype(int), 0, [w - 1, h - 1])
        if x1 - x0 < 4 or y1 - y0 < 4:
            continue
        box = m[y0:y1 + 1, x0:x1 + 1]
        if (box.mean(1) >= 0.9).any() or (box.mean(0) >= 0.9).any():
            out.append({"door": a["id"], "at": [int((x0 + x1) / 2), int((y0 + y1) / 2)]})
    return out


def audit(set_dir):
    with open(os.path.join(set_dir, "instances_synth.json"), encoding="utf-8") as fh:
        coco = json.load(fh)
    cats = {c["id"]: c["name"] for c in coco["categories"]}
    by = {}
    for a in coco["annotations"]:
        by.setdefault(a["image_id"], []).append(a)
    found = {k: [] for k in LIMITS}
    n_doors = 0
    n_lab = {c: 0 for c in OFFGAP_MIN}
    n_off = {c: 0 for c in OFFGAP_MIN}
    t0 = time.time()
    for k, im in enumerate(coco["images"]):
        W, H = im["width"], im["height"]
        f = max(W, H) / sp.SIZE  # sheet px per drawing px (R27: the drawing's long side is SIZE)
        anns = by.get(im["id"], [])
        name = im["file_name"]
        for a in anns:
            if cats[a["category_id"]] in n_lab:
                n_lab[cats[a["category_id"]]] += 1
        for o in im.get("offgap", []):
            if o["cls"] in n_off:
                n_off[o["cls"]] += 1
        if not anns:
            found["no_labels"].append({"plan": name})
            progress(k, len(coco["images"]), t0, "plans")
            continue
        walls = [a for a in anns if cats[a["category_id"]] == "wall"]
        doors = [a for a in anns if cats[a["category_id"]].startswith("door") and cats[a["category_id"]] != "door-s"]
        n_doors += len(doors)
        bad = []
        for a in anns:
            p = np.float32(a["segmentation"][0]).reshape(-1, 2)
            if (p < -0.5).any() or (p[:, 0] > W + 0.5).any() or (p[:, 1] > H + 0.5).any() or cv2.contourArea(p) < 4:
                bad.append(a["id"])
        if bad:
            found["bad_polygon"].append({"plan": name, "objects": bad[:10]})
        ids = wall_ids(walls, H, W)
        g = glued(walls, ids)
        if g:
            found["glued_walls"].append({"plan": name, "pairs": g[:5], "n": len(g)})
        look = [a["id"] for a in walls  # R42, R43: not hollow, not hatched; R44: a faint pattern in a solid fill only
                if a.get("style") not in sp.WALL_STYLES or (a.get("faint") and a.get("style") != "solid")]
        if look:
            found["wall_look"].append({"plan": name, "walls": look[:10]})
        pillars = [a for a in walls if a.get("pillar")]
        marks = im.get("marks", 0)
        if abs(marks - len(pillars)) > max(1, 0.1 * len(pillars)):  # R37: as many irregular as regular ones
            found["pillar_balance"].append({"plan": name, "pillars": len(pillars), "marks": marks})
        for d in through_doors(ids, doors):
            found["wall_through_door"].append({"plan": name, **d})
        capped = max(W, H) >= sp.LONG_MAX - 1
        if not capped and walls:
            mw = float(np.median([rect(a["segmentation"][0])[3] for a in walls]))
            md = float(np.median([rect(a["segmentation"][0])[2] for a in doors])) if doors else None
            (w0, w1), (d0, d1) = sp.OBJ_PX["wall"], sp.OBJ_PX["door"]
            out = []
            if not w0 - 0.5 <= mw <= w1 + 0.5:
                out.append(f"median wall {mw:.1f} px")
            if md is not None and not d0 - 0.5 <= md <= d1 + 0.5:
                out.append(f"median door {md:.1f} px")
            if out:
                found["object_px"].append({"plan": name, "what": out, "size": [W, H]})
        progress(k, len(coco["images"]), t0, "plans")
    n_plans = len(coco["images"])
    report, failed = {"set": set_dir, "plans": n_plans, "doors": n_doors, "checks": {}}, []
    for key, (unit, limit) in LIMITS.items():
        hits = found[key]
        n = len({h["plan"] for h in hits}) if unit == "plans" else len(hits)
        share = n / max(1, n_plans if unit == "plans" else n_doors)
        over = share > limit
        report["checks"][key] = {"count": n, "of": unit, "share": round(share, 5), "limit": limit,
                                 "over": over, "examples": hits[:EXAMPLES]}
        if over:
            failed.append(key)
    for c, least in OFFGAP_MIN.items():  # R65
        share = n_off[c] / max(1, n_lab[c])
        over = n_lab[c] > 0 and share < least
        report["checks"][f"offgap_{c}"] = {"count": n_off[c], "of": f"{n_lab[c]} labelled", "share": round(share, 5),
                                           "least": least, "over": over, "examples": []}
        if over:
            failed.append(f"offgap_{c}")
    return report, failed


def run(set_dir):
    """audits the set, writes audit.json, prints the checks -> the failed checks"""
    report, failed = audit(set_dir)
    with open(os.path.join(set_dir, "audit.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    for key, c in report["checks"].items():
        bound = f"limit {100 * c['limit']:.1f}%" if "limit" in c else f"at least {100 * c['least']:.0f}%"
        print(f"{key:18s} {c['count']:5d} {c['of']:7s} {100 * c['share']:6.2f}%  ({bound})"
              f"{'  OVER' if c['over'] else ''}")
    if failed:
        print(f"audit failed: {', '.join(failed)} -- see {set_dir}/audit.json")
    else:
        print(f"audit passed: {set_dir}, {report['plans']} plans")
    return failed


def ensure(set_dir):
    """the audit before a training (docs/adr/0006 R37): audit.json is taken as it is when it is newer than the set's
    labels and this file and has every check of CHECKS; else the set is audited again -> the failed checks"""
    f = os.path.join(set_dir, "audit.json")
    if os.path.exists(f) and os.path.getmtime(f) > max(os.path.getmtime(os.path.join(set_dir, "instances_synth.json")),
                                                      os.path.getmtime(os.path.abspath(__file__))):
        with open(f, encoding="utf-8") as fh:
            checks = json.load(fh).get("checks", {})
        if set(CHECKS) <= set(checks):
            return [k for k in CHECKS if checks[k]["over"]]
    return run(set_dir)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set", help="a set of tools/synth_plans.py (instances_synth.json, images/)")
    a = ap.parse_args()
    if run(a.set):
        sys.exit(1)


if __name__ == "__main__":
    main()
