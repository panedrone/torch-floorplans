"""
=== panedrone: run the exported ONNX model (tools/inference/export_onnx.py) with OpenCV DNN (default) or ONNX Runtime (--ort):
no PyTorch needed, numpy + OpenCV only. Same outputs as tools/inference/predict.py.

    python tools/inference/predict_onnx.py exported/r50v2_1024_e200.onnx plans/ --out preds_onnx [--size 1024] [--ort]
"""
import argparse
import os
import sys
import time

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import plan_io  # noqa: E402

OUTS = ["boxes", "labels", "scores", "masks"]


def paste_poly(mask28, box, cls):
    """28x28 mask probabilities -> polygon in image pixels (mask pasted into its box); docs/adr/0021: the polygon
    for a class of plan_io.POLY_CLASSES, the rectangle for the rest"""
    x0, y0, x1, y1 = box
    bw, bh = max(int(round(x1 - x0)), 1), max(int(round(y1 - y0)), 1)
    m = cv2.resize(mask28.astype(np.float32), (bw, bh), interpolation=cv2.INTER_LINEAR) >= 0.5
    p = plan_io.mask_poly(m, cls)
    if p is None:
        return None
    p = p.reshape(-1, 2)
    p[:, 0] += round(x0)
    p[:, 1] += round(y0)
    return p.reshape(-1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("onnx")
    ap.add_argument("images", nargs="+", help="image files or directories")
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", type=int, default=1024, help="model input side (as trained)")
    ap.add_argument("--conf", type=float, default=0.5)
    ap.add_argument("--neg", action="store_true", help="the model was trained on the negative (docs/adr/0065)")
    ap.add_argument("--ort", action="store_true", help="ONNX Runtime instead of OpenCV DNN")
    a = ap.parse_args()
    if a.ort:
        import onnxruntime as ort
        sess = ort.InferenceSession(a.onnx, providers=["CPUExecutionProvider"])
        run = lambda x: sess.run(OUTS, {"image": x})  # noqa: E731
    else:
        net = cv2.dnn.readNetFromONNX(a.onnx)

        def run(x):
            net.setInput(x, "image")
            return net.forward(OUTS)
    for path in plan_io.list_images(a.images):
        bgr = cv2.imread(path, cv2.IMREAD_COLOR)
        if bgr is None:
            print("cannot read", path)
            continue
        h, w = bgr.shape[:2]
        g, s = plan_io.prepare(bgr, a.size, neg=a.neg)
        x = plan_io.chw(g)
        t0 = time.time()
        boxes, labels, scores, masks = run(x)
        objects = []
        for b, c, sc, m in zip(boxes, labels, scores, masks):
            if sc < a.conf or plan_io.out_class(plan_io.CLASSES[int(c) - 1]) in plan_io.OFF_CLASSES:  # 0049
                continue
            poly = paste_poly(m[0], [float(v) for v in b], plan_io.out_class(plan_io.CLASSES[int(c) - 1]))
            if poly is not None:
                objects.append(plan_io.obj(c, sc, poly, s))
        objects = plan_io.one_opening(objects, plan_io.CLASSES)
        plan_io.save(a.out, path, bgr, objects, os.path.basename(a.onnx))
        print(f"{path}: {len(objects)} objects, {time.time() - t0:.2f} s "
              f"({'ONNX Runtime' if a.ort else 'OpenCV ' + cv2.__version__})")


if __name__ == "__main__":
    main()
