"""
=== panedrone: export a trained checkpoint (tools/training/torch/train.py) to ONNX for OpenCV DNN 5.x / ONNX Runtime.

Two export-only changes, the model code and weights are untouched:
  - dense multiscale RoIAlign: every ROI is pooled on every FPN level and the one of its own level is gathered.
    torchvision splits ROIs per level, and an empty level breaks the OpenCV ONNX runtime (Gather out of range).
    Same numbers, 4x the RoIAlign work;
  - raw 28x28 mask probabilities: they are pasted into their boxes in numpy / OpenCV (tools/inference/predict_onnx.py).
Input "image": float32 [3, H, W], grey in 3 channels, 0..1, H and W dynamic (the model resizes inside); a checkpoint
trained on the negative (docs/adr/0065) takes the picture turned over, 1 less every level (predict_onnx.py --neg).

    python tools/inference/export_onnx.py runs/r50v2_1024/e200.pt exported/r50v2_1024_e200.onnx [min_conf]
"""
import os
import sys

import torch
import torchvision.ops.poolers as poolers
from torchvision.models.detection.transform import GeneralizedRCNNTransform, resize_boxes

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import model as mdl  # noqa: E402
import plan_io  # noqa: E402


def _dense_multiscale_roi_align(x_filtered, boxes, output_size, sampling_ratio, scales, mapper):
    rois = poolers._convert_to_roi_format(boxes)
    levels = mapper(boxes)
    pooled = torch.stack([poolers.roi_align(f, rois, output_size=output_size, spatial_scale=s,
                                            sampling_ratio=sampling_ratio) for f, s in zip(x_filtered, scales)])
    return pooled[levels, torch.arange(rois.shape[0])]


def _postprocess_raw_masks(self, result, image_shapes, original_image_sizes):
    for i, (pred, im_s, o_im_s) in enumerate(zip(result, image_shapes, original_image_sizes)):
        result[i]["boxes"] = resize_boxes(pred["boxes"], im_s, o_im_s)
    return result


def main():
    ckpt, out = sys.argv[1], sys.argv[2]
    min_conf = float(sys.argv[3]) if len(sys.argv) > 3 else 0.05
    poolers._multiscale_roi_align = _dense_multiscale_roi_align
    GeneralizedRCNNTransform.postprocess = _postprocess_raw_masks
    net, size, epoch = mdl.load(ckpt, "cpu", score_thresh=min_conf)
    if net.class_names != plan_io.CLASSES[:len(net.class_names)]:
        raise SystemExit(f"{ckpt}: classes {net.class_names} -- the ONNX path knows only plan_io.CLASSES "
                         "(wall subclasses, docs/adr/0001, are not exported yet)")
    x = torch.rand(3, size * 3 // 4, size)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    torch.onnx.export(net, ([x],), out, opset_version=17, input_names=["image"],
                      output_names=["boxes", "labels", "scores", "masks"],
                      dynamic_axes={"image": {1: "h", 2: "w"}, "boxes": {0: "n"}, "labels": {0: "n"},
                                    "scores": {0: "n"}, "masks": {0: "n"}},
                      dynamo=False)
    print(f"epoch {epoch}, input {size}{', the picture turned over (--neg)' if net.neg else ''} ->", out, f"{os.path.getsize(out) / 2 ** 20:.0f} MB")


if __name__ == "__main__":
    main()
