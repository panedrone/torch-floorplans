"""
=== panedrone: numbered contact sheets of the stamps (tools/training/generator/common/stamps_furniture.py) per class, for the review by eye;
rejected numbers go to the index with --reject.

    python tools/training/generator/common/stamps_sheet.py stamps_furniture_internal                       # -> stamps_furniture_internal/sheet_<class>_<page>.png
    python tools/training/generator/common/stamps_sheet.py stamps_furniture_internal --reject door 3 17 22  # mark as wrong ("ok": false)
    python tools/training/generator/common/stamps_sheet.py stamps_furniture_internal --accept-rest          # every unmarked stamp -> "ok": true
"""
import json
import os
import sys

import cv2
import numpy as np

CELL = 150
PAGE = 100  # stamps per sheet


def main():
    root = sys.argv[1]
    idx_path = os.path.join(root, "index.json")
    index = json.load(open(idx_path))
    if "--reject" in sys.argv:
        k = sys.argv.index("--reject")
        cls, nums = sys.argv[k + 1], {int(v) for v in sys.argv[k + 2:]}
        for i, e in enumerate(x for x in index if x["class"] == cls):
            if i in nums:
                e["ok"] = False
        json.dump(index, open(idx_path, "w"), indent=1)
        print("rejected", len(nums), cls)
        return
    if "--accept-rest" in sys.argv:
        for e in index:
            if e["ok"] is None:
                e["ok"] = True
        json.dump(index, open(idx_path, "w"), indent=1)
        print("accepted", sum(e["ok"] is True for e in index), "of", len(index))
        return
    for cls in sorted({e["class"] for e in index}):
        es = [e for e in index if e["class"] == cls]
        for page in range(0, len(es), PAGE):
            out = os.path.join(root, f"sheet_{cls}_{page // PAGE:02d}.png")
            cv2.imwrite(out, sheet(root, es[page:page + PAGE], page))
            print(out, len(es[page:page + PAGE]))


def sheet(root, es, first):
    cols = 10
    rows = (len(es) + cols - 1) // cols
    out = np.full((rows * (CELL + 18), cols * CELL), 255, np.uint8)
    for i, e in enumerate(es):
        im = cv2.imread(os.path.join(root, e["file"]), 0)
        f = (CELL - 6) / max(im.shape)
        im = cv2.resize(im, (max(1, round(im.shape[1] * f)), max(1, round(im.shape[0] * f))),
                        interpolation=cv2.INTER_AREA)
        r, c = divmod(i, cols)
        y, x = r * (CELL + 18) + 16, c * CELL + 3
        out[y:y + im.shape[0], x:x + im.shape[1]] = im
        cv2.rectangle(out, (x - 1, y - 1), (x + im.shape[1], y + im.shape[0]), 160, 1)
        mark = "" if e["ok"] is None else (" ok" if e["ok"] else " X")
        cv2.putText(out, f"{first + i}{mark}", (x, y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.45, 0, 1, cv2.LINE_AA)
    return out


if __name__ == "__main__":
    main()
