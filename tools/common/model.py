"""
=== panedrone: torchvision Mask R-CNN ResNet-50 FPN v2 for floor plans.

Small anchors 16..256 (one size per level P2..P6, ratios 0.5/1/2), RPN 2000/2000 proposals in training, 1000/1000 at
inference, 256 RPN anchors, 256 ROIs with 33% positives, detection NMS 0.3, up to 400 detections; the input side is
fixed (min_size == max_size, 1024 by default). With pad (docs/adr/0014) a sheet is never stretched: it goes in at its
own pixels in the top left corner of a black square of the input side. Hyperparameters follow Matterport Mask R-CNN (MIT).
COCO start: everything from the COCO checkpoint except the class / box / mask output layers. BatchNorm frozen.
"""
import os
import re

import torch
import torchvision
from torchvision.models.detection.anchor_utils import AnchorGenerator
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
from torchvision.models.detection.mask_rcnn import MaskRCNNPredictor
from torchvision.models.detection.transform import GeneralizedRCNNTransform
from torchvision.ops.poolers import initLevelMapper

from plan_io import CLASSES  # noqa: E402

NUM_CLASSES = len(CLASSES) + 1  # background + classes
# optional local copy of the COCO weights; otherwise torchvision downloads them (~180 MB, cached in ~/.cache/torch)
COCO = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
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


class PadTransform(GeneralizedRCNNTransform):
    """docs/adr/0014: the resize only shrinks (a sheet bigger than the input, in proportion); every image goes into
    the top left corner of a black square of the input side (black == 0 of the 0..1 input, after the normalisation).
    The image sizes stay the sheets' own, so the boxes are clipped to the sheet and nothing is scaled back."""

    def resize(self, image, target=None):
        if max(image.shape[-2:]) > self.max_size:
            return super().resize(image, target)
        return image, target

    def batch_images(self, images, size_divisible=32):
        s = self.max_size
        mean = torch.as_tensor(self.image_mean, dtype=images[0].dtype, device=images[0].device)
        std = torch.as_tensor(self.image_std, dtype=images[0].dtype, device=images[0].device)
        out = (-mean / std).view(1, -1, 1, 1).repeat(len(images), 1, s, s)
        for i, im in enumerate(images):
            out[i, :, :im.shape[-2], :im.shape[-1]] = im
        return out


def build(coco=True, score_thresh=0.05, num_classes=None, size=1024, pad=False, neg=False):
    """size == model input side (min_size = max_size). num_classes (with background) overrides NUM_CLASSES.
    pad: the black square of docs/adr/0014 instead of torchvision's stretch; neg: only remembered (net.neg), the
    picture is turned over before it becomes a tensor (docs/adr/0065: plan_scene.Plans, data.PlanDataset in the
    training, plan_io.prepare at inference)."""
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
    if pad:
        t = m.transform
        m.transform = PadTransform(size, size, t.image_mean, t.image_std)
        # torchvision's ROI poolers infer the scale of each FPN level once, from the tallest image of the first call,
        # and keep it. With the black square the image sizes are the sheets' own: a first sheet of 724 px or less
        # gives 1/2 instead of 1/4, every level one off, for the rest of the process (docs/adr/0014). Fixed here:
        # levels '0'..'3' are strides 4..32 of the square, whatever the sheet
        for pool in (m.roi_heads.box_roi_pool, m.roi_heads.mask_roi_pool):
            pool.scales = [0.25, 0.125, 0.0625, 0.03125]
            pool.map_levels = initLevelMapper(2, 5, canonical_scale=pool.canonical_scale,
                                              canonical_level=pool.canonical_level)
    m.pad, m.neg = pad, neg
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


def version(ck, path):
    """the build a checkpoint is of ("v238"): its key "version" (written as the weights are shipped), else the name of its
    run folder (r50v2_1024_v238, keep_v238), else None"""
    m = re.search(r"_(v\d+(?:[._]\d+)*)$", os.path.basename(os.path.dirname(os.path.abspath(path))))
    return ck.get("version") or (m.group(1) if m else None)


def load(path, device="cpu", score_thresh=0.05):
    """checkpoint -> (model in eval mode, input side, epoch); net.class_names = the labels 1..n of the checkpoint
    (stored since the wall subclasses, docs/adr/0001; older checkpoints: CLASSES); net.colour: the checkpoint takes
    RGB (docs/adr/0010), grey without the key; net.pad: the black square of docs/adr/0014 (the key "pad"); the
    negative of docs/adr/0065 (the key "neg"); net.version: version()"""
    ck = torch.load(path, map_location="cpu", weights_only=False)
    n = ck["model"]["roi_heads.box_predictor.cls_score.weight"].shape[0]
    net = build(coco=False, score_thresh=score_thresh, num_classes=n, size=ckpt_size(ck), pad=bool(ck.get("pad")),
                neg=bool(ck.get("neg")))
    net.load_state_dict(ck["model"])
    net.class_names = list(ck.get("classes") or CLASSES[:n - 1])
    net.colour = bool(ck.get("colour"))
    net.version = version(ck, path)
    return net.eval().to(device), ckpt_size(ck), ck.get("epoch")
