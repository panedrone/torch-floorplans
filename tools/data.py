"""
=== panedrone: the data of a training for torchvision Mask R-CNN: the scenes of a pass (tools/draw_scenes.py) and the
plans of a validation set (output of tools/synth_plans.py). Nothing is drawn or spoiled here.

Polygons first, boxes never: every annotation becomes a mask, and the GT boxes are those of the masks.
"""
import json
import os
import time

import numpy as np
import torch

import scenes
from scenes import CLASSES, TRAIN_CLASSES, class_name, load_image, read_coco, short_of_memory  # noqa: F401


class ValPlans(torch.utils.data.Dataset):
    """the plans of a validation set (output of tools/synth_plans.py), every plan once: grey, as drawn"""

    def __init__(self, data_dir, classes=CLASSES, down_to=None):
        self.down_to = down_to  # docs/adr/0012: big images shrunk by INTER_AREA to this side, see load_image()
        self.items = read_coco(f"{data_dir}/instances_synth.json", f"{data_dir}/images", classes)
        if not self.items:
            raise FileNotFoundError(f"no annotated images in {data_dir}")

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        im, anns, path = self.items[i]
        img, boxes, labels, m, image_id, area = scenes.scene(*load_image(path, im, anns, self.down_to))
        target = {"boxes": torch.from_numpy(boxes), "labels": torch.from_numpy(labels),
                  "masks": torch.from_numpy(m.astype(np.uint8)), "image_id": image_id,
                  "area": torch.from_numpy(area)}
        return torch.from_numpy(img).permute(2, 0, 1).float() / 255.0, target


class PreScenes(torch.utils.data.Dataset):
    """the scenes of a pass of tools/draw_scenes.py (docs/adr/0012), in the order of the run: item i is scene i % steps
    of epoch i // steps + 1. Each is read from its own label file and image; no augmentation, grey, at the size the
    pass was made at"""

    def __init__(self, pre_dir, classes=CLASSES, mem_floor=0.0, gpu_floor=0.0):
        self.dir, self.classes = pre_dir, classes
        self.mem_floor, self.gpu_floor = mem_floor, gpu_floor
        with open(os.path.join(pre_dir, "pass.json"), encoding="utf-8") as fh:
            self.info = json.load(fh)
        self.n_items = self.info["epochs"] * self.info["steps"]

    def __len__(self):
        return self.n_items

    def __getitem__(self, i):
        if short_of_memory(self.mem_floor, self.gpu_floor):
            time.sleep(scenes.SKIP_SLEEP)
            return None
        name = f"e{i // self.info['steps'] + 1:03d}_{i % self.info['steps']:04d}"
        with open(os.path.join(self.dir, "labels", name + ".json"), encoding="utf-8") as fh:
            d = json.load(fh)
        anns = []
        for a in d["annotations"]:
            c = class_name(a["category"], self.classes)
            if c in self.classes:
                anns.append((self.classes.index(c) + 1, a))
        im = d["image"]
        img, boxes, labels, m, image_id, area = scenes.scene(
            *load_image(os.path.join(self.dir, "images", name + ".png"), im, anns))
        # compact (unpack() on the card): the masks packed 8 px per byte, the image uint8. Unpacked, a batch of 4 was
        # ~300 MB of masks and 50 MB of float image copied to the card while it stood idle (53 + 10 ms of a 228 ms
        # step, v47p e014; docs/adr/0012)
        target = {"boxes": torch.from_numpy(boxes), "labels": torch.from_numpy(labels),
                  "masks": torch.from_numpy(np.packbits(m, axis=-1)), "mask_w": int(m.shape[-1]),
                  "image_id": image_id, "area": torch.from_numpy(area)}
        return torch.from_numpy(np.ascontiguousarray(img.transpose(2, 0, 1))), target


def unpack(x, target, dev):
    """a compact scene (PreScenes: the image uint8, the masks packed 8 px a byte) -> float image and uint8 masks on
    the device"""
    t = {k: (v.to(dev, non_blocking=True) if torch.is_tensor(v) else v) for k, v in target.items()}
    w = t.pop("mask_w")
    shifts = torch.arange(7, -1, -1, device=dev, dtype=torch.uint8)
    m = (t["masks"].unsqueeze(-1) >> shifts) & 1  # N x H x W/8 x 8, most significant bit first (np.packbits)
    t["masks"] = m.reshape(m.shape[0], m.shape[1], -1)[..., :w].contiguous()
    return x.to(dev, non_blocking=True).float().div_(255.0), t


def collate(batch):
    """None (a scene a loader did not read for want of memory, PreScenes.mem_floor) is dropped; all of them:
    ((), ())"""
    batch = [b for b in batch if b is not None]
    return tuple(zip(*batch)) if batch else ((), ())

