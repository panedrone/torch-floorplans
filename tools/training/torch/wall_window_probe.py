"""
=== panedrone: a utility, not a test and not a build step -- the walls and the windows of the generator alone, read
back by a model, and where the model says the opposite of the labels (the author, 2026-12-20: the network mixes up
windows and walls, and the smallest shift of the generator brings it back).

Each plan is the generator's own (tools/training/generator/common/synth_plans.py, its tables and dice as they are), with every gap but the
windows closed and nothing else drawn: no doors, openings, sliding doors, empty gaps, furniture, text, floors,
look-alikes, marks, balconies, sheets. The model predicts on the plan as drawn; each labelled wall and window is
then told:
  ok       -- predicted masks of its own class cover half of it or more;
  swapped  -- those of the other class do (a wall read as a window, a window as a wall);
  missed   -- neither.
And each prediction lying half or more on the labels of the other class is a false one of its class (a window on a
wall, a wall on a window). Every object carries what drew it: the plan's window look (type, middle, faces, ends), the
window's lines and band, the wall's style, its tone as drawn and its thickness at the network's input.

    python tools/training/torch/wall_window_probe.py OUT [--plans 200] [--seed 7] [--weights weights/r50v2_1024.pt] [--crops 40]

OUT/report.json: every object with its outcome; OUT/crops: the first --crops bad ones and every false one, three
panels each -- the picture, the generator's labels, the model's masks (walls blue, windows magenta); the shares by
setting printed.
"""
import argparse
import json
import os
import sys
from collections import Counter, defaultdict

import cv2
import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import model as mdl  # noqa: E402
import plan_io  # noqa: E402
import synth_plans as sp  # noqa: E402

OFF = ("P_FLOOR", "P_MARKS", "P_INNER_DIM", "P_WALL_STRIP", "P_JAMBS", "P_WALL_PLANT", "P_WALL_LETTERS", "P_ENTRY",
       "P_AT_WIN", "P_DOOR_SILL", "P_FACE_LINE", "P_SHEET", "P_WIN_GLUED",
       "P_WIN_BALCONY")
COVER = 0.5  # the share of an object a class's masks cover to name it


def simplify():
    """the generator drawing the walls and the windows alone"""
    for k in OFF:
        if k in vars(sp):
            setattr(sp, k, 0.0)
    sp.FALSE_DOORS_N = (0, 0)  # no false door
    for f in ("decorate", "distract", "furnish", "label_doors", "inner_dims"):
        setattr(sp, f, lambda *a, **k: None)
    gaps = sp.make_plan_gaps

    def windows_only(walls, *a, **k):
        r = gaps(walls, *a, **k)
        for wl in walls:  # every gap but a window closed: the wall whole there
            wl.cuts = [c for c in wl.cuts if c[2] == "window"]
        return r
    sp.make_plan_gaps = windows_only


def mask_of(seg, shape):
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.round(np.asarray(seg, np.float32).reshape(-1, 2)).astype(np.int32)], 1)
    return m > 0


def predict(net, size, img, device, thr):
    g, s = plan_io.prepare(img, size, net.colour, up=not net.pad, neg=net.neg)
    with torch.no_grad():
        r = net([torch.from_numpy(plan_io.chw(g)).to(device)])[0]
    out = []
    for lab, sc, m in zip(r["labels"].cpu(), r["scores"].cpu(), r["masks"].cpu().numpy()[:, 0]):
        if float(sc) < thr:
            continue
        c = net.class_names[int(lab) - 1]
        if c in ("wall", "window"):
            mm = cv2.resize((m >= 0.5).astype(np.uint8), (img.shape[1], img.shape[0]), interpolation=cv2.INTER_NEAREST)
            out.append((c, float(sc), mm > 0))
    return out


def window_info(entry, seg):
    """the plan's window entry nearest to this label (its gap's middle)"""
    c = np.asarray(seg, np.float32).reshape(-1, 2).mean(0)
    best = min(entry.get("wins", []), default=None,
               key=lambda w: float(np.linalg.norm(np.asarray(w["poly"], np.float32).reshape(-1, 2).mean(0) - c)))
    return {k: best.get(k) for k in ("type", "lines", "k", "band", "mush", "pale", "dark", "sunk")} if best else {}


COLOURS = {"wall": (240, 140, 40), "window": (230, 40, 230)}  # BGR: the viewer's blue and magenta


def paint(bare, objs):
    """objs: (class, mask) -> the crop with each mask filled half through in its class's colour, outlined"""
    out = bare.astype(np.float32)
    for c, m in objs:
        out[m] = out[m] * 0.55 + np.float32(COLOURS[c]) * 0.45
    out = out.astype(np.uint8)
    for c, m in objs:
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(out, cs, -1, COLOURS[c], 1)
    return out


def crop(img, focus, gts, preds, out):
    """three panels side by side: the picture alone, the generator's labels, the model's masks -- round focus"""
    ys, xs = np.nonzero(focus)
    y0, y1, x0, x1 = max(0, ys.min() - 40), ys.max() + 41, max(0, xs.min() - 40), xs.max() + 41
    if x1 - x0 > 320:
        c = (x0 + x1) // 2; x0, x1 = max(0, c - 160), c + 160
    if y1 - y0 > 320:
        c = (y0 + y1) // 2; y0, y1 = max(0, c - 160), c + 160
    cut = lambda objs: [(c, m[y0:y1, x0:x1]) for c, m in objs if m[y0:y1, x0:x1].any()]  # noqa: E731
    bare = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)[y0:y1, x0:x1]
    k = max(2, min(4, 600 // max(bare.shape[:2])))
    z = lambda a: cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST)  # noqa: E731
    gap = np.full((k * bare.shape[0], 10, 3), 160, np.uint8)
    cv2.imwrite(out, np.hstack([z(bare), gap, z(paint(bare, cut(gts))), gap, z(paint(bare, cut(preds)))]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("out")
    ap.add_argument("--plans", type=int, default=200)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--weights", default=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
                                                      "weights", "r50v2_1024.pt"))
    ap.add_argument("--thr", type=float, default=0.5)
    ap.add_argument("--crops", type=int, default=40)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "images"), exist_ok=True)
    os.makedirs(os.path.join(a.out, "crops"), exist_ok=True)
    simplify()
    net, size, ep = mdl.load(a.weights, a.device, score_thresh=0.05)
    rows, bad = [], []
    for i in range(a.plans):
        entry, anns, _ = sp._one_plan((a.out, a.seed, i))
        img = sp.LAST_PLAN
        cv2.imwrite(os.path.join(a.out, "images", entry["file_name"]), img)
        preds = predict(net, size, img, a.device, a.thr)
        cls_of = {0: "wall", 1: "window"}
        gts = [(cls_of[x["category_id"]], x) for x in anns if x["category_id"] in cls_of]
        masks = {c: np.zeros(img.shape[:2], bool) for c in ("wall", "window")}
        for c, _, m in preds:
            masks[c] |= m
        labelled = {c: np.zeros(img.shape[:2], bool) for c in ("wall", "window")}
        gt_masks = [(c, mask_of(x["segmentation"][0], img.shape[:2])) for c, x in gts]
        pr_masks = [(c, m) for c, _, m in preds]
        shown = 0
        plan = {k: entry.get(k) for k in ("wtype", "wmid", "wface", "wboss", "wends", "wuneven", "turn")}
        for c, x in gts:
            gt = mask_of(x["segmentation"][0], img.shape[:2])
            labelled[c] |= gt
            n = max(1, int(gt.sum()))
            other = "window" if c == "wall" else "wall"
            own, oth = masks[c][gt].sum() / n, masks[other][gt].sum() / n
            outcome = "ok" if own >= COVER else "swapped" if oth >= COVER else "missed"
            er = cv2.erode(gt.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
            r = {"plan": entry["file_name"], "kind": c, "outcome": outcome, "own": round(float(own), 2),
                 "other": round(float(oth), 2), "bbox": x["bbox"], "thick": round(float(min(cv2.minAreaRect(np.asarray(x["segmentation"][0], np.float32).reshape(-1, 2))[1])), 1),
                 "tone": int(np.median(img[er if er.any() else gt])), **plan}
            if c == "wall":
                r["style"] = x.get("style")
            else:
                r.update(window_info(entry, x["segmentation"][0]))
            rows.append(r)
            if outcome != "ok":
                bad.append(r)
                if len(bad) <= a.crops or outcome == "swapped":
                    crop(img, gt, gt_masks, pr_masks, os.path.join(
                        a.out, "crops", f"{len(bad):03d}_{c}_{outcome}_{entry['file_name'][:-4]}.png"))
        for c, sc, m in preds:  # a prediction lying on the labels of the other class
            other = "window" if c == "wall" else "wall"
            n = max(1, int(m.sum()))
            if labelled[other][m].sum() / n >= COVER and labelled[c][m].sum() / n < 0.2:
                rows.append({"plan": entry["file_name"], "kind": f"false {c}", "outcome": f"{c} on a {other}",
                             "score": round(sc, 2), **plan})
                crop(img, m, gt_masks, pr_masks, os.path.join(
                    a.out, "crops", f"false_{c}_on_{other}_{entry['file_name'][:-4]}.png"))
        if i % 20 == 0:
            print(f"{i}/{a.plans} plans, {len(rows)} objects, {len(bad)} bad", flush=True)
    json.dump(rows, open(os.path.join(a.out, "report.json"), "w"), indent=1)
    print(f"\n{a.weights} (epoch {ep}), {a.plans} plans, seed {a.seed}, threshold {a.thr}")
    for kind in ("wall", "window"):
        rs = [r for r in rows if r["kind"] == kind]
        oc = Counter(r["outcome"] for r in rs)
        print(f"\n{kind}: {len(rs)}  " + "  ".join(f"{o} {oc[o]} ({100 * oc[o] / max(1, len(rs)):.1f}%)"
                                                 for o in ("ok", "swapped", "missed")))
        keys = (("style", lambda r: r.get("style")), ("tone", lambda r: r["tone"] // 25 * 25),
                ("thick", lambda r: min(int(r["thick"] // 3 * 3), 24))) if kind == "wall" else (
            ("type", lambda r: r.get("type")), ("lines", lambda r: r.get("lines")), ("wmid", lambda r: r.get("wmid")),
            ("wface", lambda r: r.get("wface")), ("tone", lambda r: r["tone"] // 25 * 25),
            ("thick", lambda r: min(int(r["thick"] // 3 * 3), 24)), ("mush", lambda r: bool(r.get("mush"))))
        for name, f in keys:
            by = defaultdict(Counter)
            for r in rs:
                by[f(r)][r["outcome"]] += 1
            print(f"  by {name}: " + "; ".join(
                f"{v}: {sum(c.values())}, swapped {100 * c['swapped'] / sum(c.values()):.0f}%, missed "
                f"{100 * c['missed'] / sum(c.values()):.0f}%" for v, c in sorted(by.items(), key=lambda t: str(t[0]))))
    fc = Counter(r["outcome"] for r in rows if r["kind"].startswith("false"))
    print("\nfalse: " + ", ".join(f"{k} {v}" for k, v in fc.items()))


if __name__ == "__main__":
    main()
