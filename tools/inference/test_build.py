"""
=== panedrone: the measure of a build (the author, 2026-12-26/27, docs/adr/0079): the build draws its own test set by
its own code (data/test_VER, 1000 scenes of seed 2, tools/training/torch/test_set.py) -- every build draws and labels by
its own rules, a set of one build is a foreign ruler to another -- and the new run and the previous winner are both
measured on it (tools/inference/eval_coco.py): the balls between the two of them on the same scenes, 🟢 the new one
better, 🔴 worse, ⚪ within 0.01. The pair kept in runs/test_builds.json under the build's version.

    python tools/inference/test_build.py winner VER     (the shipped weights on data/test_VER, before the training
                                                         ships the new run over them; done once)
    python tools/inference/test_build.py winner VER NAME CKPT   (the previous winner given by hand)
    python tools/inference/test_build.py VER [CKPT]     (CKPT: default the newest eNNN.pt of runs/r50v2_1024_VER)
    python tools/inference/test_build.py on SET VER     (VER's newest checkpoint on data/test_SET as well, the set of an
                                                         older build: how it reads the plans it was not trained on)
    python tools/inference/test_build.py --table VER
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROWS = os.path.join(ROOT, "runs", "test_builds.json")
SHIPPED = os.path.join(ROOT, "weights", "r50v2_1024.pt")
EVEN = 0.01  # a difference this small is no difference (the author, 2026-12-25: one hundredth up or down)
COLS = [("poly AP", "ap"), ("AP50", "ap50"), ("wall", "wall"), ("window", "window"), ("door", "door"),
        ("door-s", "door-s"), ("opening", "opening"), ("ends long over", "long_over"),  # no "door2" from v222, docs/adr/0101; "gap-line" and "open-line" to v227, docs/adr/0109
        ("ends long under", "long_under")]
LOWER = {"long_over", "long_under"}  # the less the better


def test_set(ver):
    return os.path.join(ROOT, "data", f"test_{ver}")


def load():
    if not os.path.exists(ROWS):
        return {}
    with open(ROWS, encoding="utf-8") as fh:
        return json.load(fh)


def save(d):
    with open(ROWS, "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=1)


def shipped_version():
    """the version whose run is marked keep (tools/training/torch/ship.py), else None"""
    runs = os.path.join(ROOT, "runs")
    for d in sorted(os.listdir(runs)):
        f = os.path.join(runs, d, "run.json")
        if d.startswith("r50v2_1024_") and os.path.exists(f):
            with open(f, encoding="utf-8") as fh:
                if json.load(fh).get("keep"):
                    return d[len("r50v2_1024_"):]
    return None


def measure(ver, ckpt):
    import eval_coco
    import torch
    s = test_set(ver)
    gt, classes = eval_coco.ground_truth(os.path.join(s, "instances_test.json"), os.path.join(s, "images"), None, False)
    preds, epoch = eval_coco.predict(ckpt, gt, os.path.join(s, "images"), "cuda" if torch.cuda.is_available() else "cpu", progress=100)
    p = eval_coco.coco_ap(gt, preds, classes, "segm")
    e = eval_coco.wall_ends(gt, preds, classes)
    row = {"ckpt": os.path.abspath(ckpt).replace("\\", "/"), "epoch": epoch, "ap": round(p[0], 4),
           "ap50": round(p[1], 4), "long_over": round(e[2], 4), "long_under": round(e[3], 4)}
    row.update({c: round(p[2].get(c, -1), 4) for c in classes if p[2].get(c, -1) >= 0})
    return row


def ball(v, ref, key):
    if v is None or ref is None:
        return "  "
    d = (ref - v) if key in LOWER else (v - ref)
    return "⚪" if round(abs(d), 4) <= EVEN else ("🟢" if d > 0 else "🔴")


def table(ver, name=None):
    """name: the run set against the winner of the set, default the build's own"""
    name = name or ver
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # the balls, whatever the console's code page
    b = load().get(ver)
    if not b:
        print(f"{ver}: not measured")
        return
    w, rows = b.get("winner"), b.get("rows", {})
    ref = rows.get(w)
    print(f"the test set of {ver} (data/test_{ver}, its own code), poly AP50 per class; {name} against the previous "
          f"winner {w or 'none'}")
    print(f"{'build':12s} " + " ".join(f"{c:>9s}" for c, _ in COLS))
    for row in [w, name]:
        r = rows.get(row)
        if r is None or row is None:
            continue
        cells = []
        for _, k in COLS:
            v = r.get(k)
            s = "-" if v is None else (f"{100 * v:.1f}%" if k in LOWER else f"{v:.3f}")
            cells.append(f"{s:>7s}" + (ball(v, ref and ref.get(k), k) if row == name else ""))
        print(f"{row:12s} " + " ".join(f"{c:>9s}" for c in cells), flush=True)


def run(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--table"]:
        table(argv[1])
        return
    d = load()
    if argv[:1] == ["winner"]:  # before the training: the weights shipped now are the previous winner
        ver = argv[1]
        b = d.setdefault(ver, {"winner": None, "rows": {}})
        if b["winner"] and b["winner"] in b["rows"]:
            print(f"{ver}: the previous winner {b['winner']} already measured", flush=True)
            return
        w, ck = (argv[2], argv[3]) if len(argv) > 3 else (shipped_version() or "shipped", SHIPPED)
        if w == ver:
            raise SystemExit(f"{ver} is shipped already: the previous winner is gone from {SHIPPED} (give it: winner "
                             f"{ver} NAME CKPT)")
        b["winner"], b["rows"][w] = w, measure(ver, ck)
        save(d)
        table(ver)
        return
    on = None
    if argv[:1] == ["on"]:
        on, argv = argv[1], argv[2:]
        if not os.path.exists(os.path.join(test_set(on), "instances_test.json")):
            print(f"no test set of {on}: not measured on it", flush=True)
            return
    ver = argv[0]
    if len(argv) > 1:
        ckpt = argv[1]
    else:
        r = os.path.join(ROOT, "runs", f"r50v2_1024_{ver}")
        eps = sorted(f for f in os.listdir(r) if re.fullmatch(r"e\d{3}\.pt", f))
        if not eps:
            raise SystemExit(f"{r}: no checkpoint")
        ckpt = os.path.join(r, eps[-1])
    on = on or ver
    d.setdefault(on, {"winner": None, "rows": {}})["rows"][ver] = measure(on, ckpt)
    save(d)
    table(on, ver)


if __name__ == "__main__":
    run()
