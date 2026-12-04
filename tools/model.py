"""
=== panedrone: torchvision Mask R-CNN ResNet-50 FPN v2 for floor plans.

Small anchors 16..256 (one size per level P2..P6, ratios 0.5/1/2), RPN 2000/2000 proposals in training, 1000/1000 at
inference, 256 RPN anchors, 256 ROIs with 33% positives, detection NMS 0.3, up to 400 detections; the input side is
fixed (min_size == max_size, 1024 by default). Hyperparameters follow Matterport Mask R-CNN (MIT).
COCO start: everything from the COCO checkpoint except the class / box / mask output layers. BatchNorm frozen.
"""
import os

import torch
import torchvision
from torchvision.models.detection.anchor_utils import AnchorGenerator
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
from torchvision.models.detection.mask_rcnn import MaskRCNNPredictor

from data import CLASSES  # noqa: E402

NUM_CLASSES = len(CLASSES) + 1  # background + classes
# optional local copy of the COCO weights; otherwise torchvision downloads them (~180 MB, cached in ~/.cache/torch)
COCO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "pretrained/maskrcnn_resnet50_fpn_v2_coco-73cbd019.pth")

# training stages (ResNet res2..res5 == body.layer1..layer4)
STAGES = {
    "heads": ("backbone.fpn", "rpn", "roi_heads"),
    "4+": ("backbone.body.layer3", "backbone.body.layer4", "backbone.fpn", "rpn", "roi_heads"),
    "all": ("",),
}


def coco_state_dict():
    if os.path.exists(COCO):
        return torch.load(COCO, map_location="cpu", weights_only=True)
    w = torchvision.models.detection.MaskRCNN_ResNet50_FPN_V2_Weights.COCO_V1
    return w.get_state_dict(progress=True)


def build(coco=True, score_thresh=0.05, num_classes=None, size=1024):
    """size == model input side (min_size = max_size). num_classes (with background) overrides NUM_CLASSES."""
    num_classes = num_classes or NUM_CLASSES
    m = torchvision.models.detection.maskrcnn_resnet50_fpn_v2(
        weights=None, weights_backbone=None, num_classes=91,
        min_size=size, max_size=size,
        rpn_pre_nms_top_n_train=2000, rpn_post_nms_top_n_train=2000,
        rpn_pre_nms_top_n_test=1000, rpn_post_nms_top_n_test=1000,
        rpn_nms_thresh=0.7, rpn_batch_size_per_image=256,
        box_batch_size_per_image=256, box_positive_fraction=0.33,
        box_nms_thresh=0.3, box_detections_per_img=400, box_score_thresh=score_thresh)
    if coco:
        m.load_state_dict(coco_state_dict())
    # anchors after loading: the RPN head keeps 3 anchors per location, so its COCO weights stay usable
    m.rpn.anchor_generator = AnchorGenerator(sizes=((16,), (32,), (64,), (128,), (256,)),
                                             aspect_ratios=((0.5, 1.0, 2.0),) * 5)
    m.roi_heads.box_predictor = FastRCNNPredictor(1024, num_classes)
    m.roi_heads.mask_predictor = MaskRCNNPredictor(256, 256, num_classes)
    return m


def freeze_bn(m):
    for mod in m.modules():
        if isinstance(mod, torch.nn.BatchNorm2d):
            mod.eval()
            for p in mod.parameters():
                p.requires_grad_(False)


def set_stage(m, stage):
    """trainable = the modules of the stage; BN stays frozen."""
    prefixes = STAGES[stage]
    for name, p in m.named_parameters():
        p.requires_grad_(any(name.startswith(pre) for pre in prefixes))
    freeze_bn(m)
    return [p for p in m.parameters() if p.requires_grad]


def ckpt_size(ck):
    """model input side stored in a checkpoint"""
    return int(ck.get("input_size", 1024))


def load(path, device="cpu", score_thresh=0.05):
    """checkpoint -> (model in eval mode, input side, epoch); net.class_names = the labels 1..n of the checkpoint
    (stored since the wall subclasses, docs/adr/0007; older checkpoints: CLASSES)"""
    ck = torch.load(path, map_location="cpu", weights_only=False)
    n = ck["model"]["roi_heads.box_predictor.cls_score.weight"].shape[0]
    net = build(coco=False, score_thresh=score_thresh, num_classes=n, size=ckpt_size(ck))
    net.load_state_dict(ck["model"])
    net.class_names = list(ck.get("classes") or CLASSES[:n - 1])
    return net.eval().to(device), ckpt_size(ck), ck.get("epoch")
