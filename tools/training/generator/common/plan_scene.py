"""
=== panedrone: scene i of a training on the plans drawn on the fly (the author, 2026-12-23: "what we have just run,
made with no files, on the fly") -- numpy and OpenCV only, no torch, so that a scene worker (tools/training/torch/scene_worker.py)
fits the memory one a core.

Scene i is scene i % steps of epoch i // steps + 1: plan i % plans of the seed draw (tools/training/generator/common/synth_plans.py), augmented
with the dice of (seed, epoch, scene), shrunk to the model's side, its labels rounded as they are written, its masks
drawn and its image greyed as data.PreScenes reads them -- the same bytes as the pass of
tools/training/augmentation/augment_set.py --draw DRAW --plans PLANS --seed SEED --cpu read back by PreScenes (docs/adr/0022; 0040: one
clean scene a plan). -> scenes.pack()'s compact scene
"""
import random

import cv2
import numpy as np

import augment
import scenes
from scenes import CLASSES, class_name


class Plans:
    def __init__(self, draw, plans, steps, aug_json, size=1024, seed=0, classes=CLASSES, neg=False):
        self.draw, self.plans, self.steps, self.size, self.seed, self.classes = draw, plans, steps, size, seed, classes
        self.neg = neg  # docs/adr/0065: the network sees the negative, the scene's picture turned over
        self.cfg = augment.Augment.from_json(aug_json).cfg

    def _aug_seed(self, s):
        e, k = s // self.steps + 1, s % self.steps
        return random.Random(f"{self.seed}:{e}:{k}").randrange(2 ** 63)

    def _clean_ok(self, i):
        """no scene of the plan before this one came out clean (augment_set._draw(): its scenes in order)"""
        p = self.cfg["p_clean"]
        if not p:
            return True
        for s in range(i % self.plans, i, self.plans):
            if augment.Augment({**self.cfg, "seed": self._aug_seed(s)})._rng().random() < p:
                return False  # a clean scene of the plan before: none after it (Augment.augment_polys's first die)
        return True

    def scene(self, i):
        """-> scenes.pack(): (image HxWx3 uint8, target of numpy arrays, the masks packed)"""
        import synth_plans as sp
        sp.KEEP_PLAN = False
        i = int(i)
        entry, anns, _ = sp._one_plan(("", self.draw, i % self.plans))
        labelled = []
        for a in anns:  # augment_set._draw()
            name = class_name(sp.CATS[a["category_id"]], a, CLASSES)
            if name in CLASSES:
                labelled.append((CLASSES.index(name) + 1, a))
        _, rgb, polys, _ = scenes.load_image_polys(None, entry, labelled, 1 << 30, sp.LAST_PLAN)
        ok = self._clean_ok(i)
        aug = augment.Augment({**self.cfg, "seed": self._aug_seed(i), **({} if ok else {"p_clean": 0.0})})
        img, kept, keep, boxes, area = aug.augment_polys(rgb, polys)  # augment_set._scene() from here
        h, w = img.shape[:2]
        f = min(1.0, self.size / max(h, w))
        if f < 1.0:
            h, w = round(h * f), round(w * f)
            img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
            kept = [[ring * f for ring in rings] for rings in kept]
            lo = (0, 0) if getattr(aug, "clean", False) else (aug.cfg["min_area_px"], aug.cfg["min_side_px"])
            k2, boxes, area = augment.boxes_from_polys(kept, h, w, *lo)
            kept, keep = [kept[int(j)] for j in k2], np.asarray(keep)[k2]
        grey = img[:, :, 0] if aug.cfg["gray"] else cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)  # as written, then read
        rgb2 = cv2.cvtColor(grey, cv2.COLOR_GRAY2RGB) if aug.cfg["gray"] else img
        out = []
        for j, rings in zip(keep, kept):  # as written (rounded) and read back (PreScenes)
            a = labelled[int(j)][1]
            b = {key: v for key, v in a.items() if key not in ("id", "image_id", "segmentation", "bbox", "area", "gap")}
            b["segmentation"] = [[round(float(v), 2) for v in ring.reshape(-1)] for ring in rings]
            c = class_name(sp.CATS[a["category_id"]], b, self.classes)
            if c in self.classes:
                out.append((self.classes.index(c) + 1, b))
        return _packed(i, 255 - rgb2 if self.neg else rgb2, out, h, w)


def _packed(i, rgb, out, h, w):
    """scenes.pack(*scenes.scene({"id": i}, rgb, masks, labels)) of the masks scenes.ann_mask() draws, made without a
    whole sheet a mask: each object's mask drawn in the band of rows it takes (its pixels the same: a polygon moved by
    whole pixels fills the same pixels), its box, area and packed rows reckoned there -- the masks of a whole sheet
    each were the most of the scene's own time (2026-12-23). boxes_from_masks(masks, 0, 0)'s rules kept: every object
    kept, an empty mask's box the whole sheet"""
    n = len(out)
    packed = np.zeros((n, h, (w + 7) // 8), np.uint8)
    y0s, x0s, y1s, x1s = (np.zeros(n, np.int64) for _ in range(4))
    area = np.zeros(n, np.int64)
    for k, (_, b) in enumerate(out):
        rings = [np.round(np.array(p, np.float64).reshape(-1, 2)).astype(np.int32)
                 for p in b["segmentation"] if len(p) >= 6]
        if not rings:  # ann_mask()'s box of a label with no polygon: as it does, on the whole sheet
            m = scenes.ann_mask(b, h, w)
            r0, band = 0, m
        else:
            ys = np.concatenate([r[:, 1] for r in rings])
            r0, r1 = max(int(ys.min()), 0), min(int(ys.max()), h - 1)
            band = np.zeros((max(r1 - r0 + 1, 0), w), np.uint8)
            if band.size:
                for r in rings:
                    cv2.fillPoly(band, [r - np.int32([0, r0])], 1)
        area[k] = np.count_nonzero(band)
        if not area[k]:
            y0s[k], x0s[k], y1s[k], x1s[k] = 0, 0, h, w  # argmax of no pixel: 0 from both ends
            continue
        rows, cols = np.nonzero(band.any(axis=1))[0], np.nonzero(band.any(axis=0))[0]
        y0s[k], y1s[k], x0s[k], x1s[k] = r0 + rows[0], r0 + rows[-1] + 1, cols[0], cols[-1] + 1
        packed[k, r0:r0 + band.shape[0]] = np.packbits(band, axis=-1)
    if n:
        boxes_n = np.stack([y0s / h, x0s / w, y1s / h, x1s / w], axis=1).astype(np.float32)
    else:
        boxes_n = np.zeros((0, 4), np.float32)
    boxes = boxes_n[:, [1, 0, 3, 2]] * np.array([w, h, w, h], np.float32)
    return np.ascontiguousarray(scenes.gray3(rgb)), {
        "boxes": np.asarray(boxes, np.float32).reshape(-1, 4), "labels": np.array([c for c, _ in out], np.int64),
        "masks": packed, "image_id": int(i), "area": area.astype(np.float32), "mask_w": int(w)}


def run_order(n_items, per_epoch, take, first, last):
    """the scenes of epochs first..last in the order of the run (train.RunSlices), each once"""
    for e in range(first, last + 1):
        start = (e - 1) * per_epoch
        yield from ((start + i) % n_items for i in range(take))
