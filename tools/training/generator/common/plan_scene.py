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
import math
import random

import cv2
import numpy as np

import augment
import label_ink
import plan_source
import scenes
from scenes import CLASSES, class_name

FOUR_SETS = True  # docs/adr/0131 (the author, 2027-01-01): a scene belongs to one of four sets, one throw says which ...
SETS = ("clean", "augmented", "turned", "turned and augmented")  # ... a quarter each
SPOIL_TRIES = 50  # an augmented scene none of whose steps fired is thrown again; one in 25 is such, 50 in a row never


def set_of(draw, p):
    """plan p of the seed `draw` -> (its set, a name of SETS, its turn in degrees): one even throw of its own for the set,
    the turn of the two turned ones uniform over sheet.TURN_DEG"""
    import synth_plans as sp
    r = random.Random(f"{draw}:{p}:set")
    name = r.choice(SETS)
    return name, r.uniform(*sp.TURN_DEG) if name.startswith("turned") else 0.0


DARK_SHEET = 205  # docs/adr/0127: a sheet whose median grey is under this (the floor until 2026-12-31) is dark ...
DARK_TRIES = 3  # ... and taken where every labelled thing is seen on it, in this many throws of the dice; then not darkened


SHAKE_ARC = 30.0  # degrees: the edges of a polygon that turn by less than this from one to the next are one edge (an arc)

SHAKE_MAX = 3.0  # px: ... and no edge moves by more, a door's sector is no thickness (15% of the widest walls, 20 px)


def shaken(ring, share, r):
    """a label as a hand draws it (docs/adr/0118): every edge of the polygon moved along its normal, out or in, by up
    to `share` of the object's thickness (the short side of its least box), SHAKE_MAX at most, each edge by its own dice; an arc moves
    as one edge -> the ring, Kx2"""
    p = np.asarray(ring, np.float64).reshape(-1, 2)
    p = p[np.hypot(*(p - np.roll(p, 1, 0)).T) > 1e-3]
    if len(p) < 3:
        return ring
    m = min(share * min(cv2.minAreaRect(np.float32(p))[1]), SHAKE_MAX)
    d = np.roll(p, -1, 0) - p
    d /= np.hypot(d[:, 0], d[:, 1])[:, None]  # edge k: from corner k to k + 1
    before = np.roll(d, 1, 0)
    cos, sin = (before * d).sum(1), before[:, 0] * d[:, 1] - before[:, 1] * d[:, 0]
    new = np.degrees(np.abs(np.arctan2(sin, cos))) >= SHAKE_ARC  # corner k starts an edge of its own
    first = int(np.argmax(new))
    by = np.empty(len(p))
    for k in range(len(p)):
        j = (first + k) % len(p)
        if k == 0 or new[j]:
            v = r.uniform(-m, m)
        by[j] = v
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    n0, b0 = np.roll(n, 1, 0), np.roll(by, 1)  # a corner: where its two edges, moved, meet
    out = p + n * by[:, None]
    wide = np.abs(sin) > math.sin(math.radians(SHAKE_ARC)) - 1e-9
    # q = p + n * by + d * s with (q - p) . n0 == b0
    s = np.divide(b0 - by * (n * n0).sum(1), (d * n0).sum(1), out=np.zeros(len(p)), where=wide)
    s = np.clip(s, -3 * m, 3 * m)
    return (out + d * s[:, None]).astype(np.float32)


class Plans:
    def __init__(self, draw, plans, steps, aug_json, size=1024, seed=0, classes=CLASSES, neg=False, shake=0.0):
        self.shake = shake  # docs/adr/0118: the labels' edges moved by up to this share of the thickness, in the
        # training alone: a test set keeps the exact ones (0)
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
        return unpack(self.drawn(i))

    def _spoiled(self, aug, rgb, polys):
        """the plan through the augmentation, at the network's size -> (picture, its polygons, their numbers, h, w)"""
        return self._shrunk(aug, *aug.augment_polys(rgb, polys)[:3])

    def _shrunk(self, aug, img, kept, keep):
        """the augmented picture at the network's size (augment_set._scene())"""
        h, w = img.shape[:2]
        f = min(1.0, self.size / max(h, w))
        if f < 1.0:
            h, w = round(h * f), round(w * f)
            img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
            kept = [[ring * f for ring in rings] for rings in kept]
            lo = (0, 0) if getattr(aug, "clean", False) else (aug.cfg["min_area_px"], aug.cfg["min_side_px"])
            k2, _, _ = augment.boxes_from_polys(kept, h, w, *lo)
            kept, keep = [kept[int(j)] for j in k2], np.asarray(keep)[k2]
        return img, kept, keep, h, w

    def _sure(self, cfg, rgb, polys):
        """_spoiled() of a scene of an augmented set: at least one step has left its mark on the picture -> (the
        augmentation, the scene)"""
        for k in range(SPOIL_TRIES):
            aug = augment.Augment({**cfg, "seed": (cfg["seed"] + k * 7368787) % 2 ** 63})
            img, kept, keep, _, _ = got = aug.augment_polys(rgb, polys)
            plain = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY) if cfg.get("gray", True) else rgb
            now = img[:, :, 0] if cfg.get("gray", True) else img
            if now.shape != plain.shape or not np.array_equal(now, plain):
                break
        return aug, self._shrunk(aug, *got[:3])

    def _seen(self, got, labelled):
        """docs/adr/0127: on a dark sheet (its median under DARK_SHEET) every labelled thing stands over the limits of
        label_ink.py; a lighter one is not looked at"""
        img, kept, keep, _, _ = got
        grey = img[:, :, 0] if self.cfg.get("gray", True) else cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        if np.median(grey) >= DARK_SHEET:
            return True
        objects = [(CLASSES[labelled[int(j)][0] - 1], ring) for j, rings in zip(keep, kept) for ring in rings]
        return not label_ink.failures(grey, objects)

    def drawn(self, i):
        """-> scene i as the pass writes it to its files (the author, 2026-12-26: "as the file pass, through the
        memory"): (i, its grey picture as PNG bytes, its objects as polygons [(class, annotation)], h, w) -- what
        the first cache holds (tools/training/torch/scene_store.py), no mask drawn; unpack() makes the training scene"""
        import synth_plans as sp
        sp.KEEP_PLAN = False
        i = int(i)
        kind, turn = set_of(self.draw, i % self.plans) if FOUR_SETS else (None, None)  # None: by the dice of the sheet
        entry, anns, _ = plan_source.one_plan(("", self.draw, i % self.plans, turn))
        labelled = []
        for a in anns:  # augment_set._draw()
            name = class_name(sp.CATS[a["category_id"]], a, CLASSES)
            if name in CLASSES:
                labelled.append((CLASSES.index(name) + 1, a))
        _, rgb, polys, _ = scenes.load_image_polys(None, entry, labelled, 1 << 30, sp.LAST_PLAN)
        sure = kind is not None and kind.endswith("augmented")
        clean = self.cfg["p_clean"] if kind is None and self._clean_ok(i) else float(kind is not None and not sure)
        for t in range(DARK_TRIES + 1):  # a dark sheet with every labelled thing seen on it, else other dice, else no darkening
            cfg = {**self.cfg, "seed": (self._aug_seed(i) + t * 1000003) % 2 ** 63, "p_clean": clean}
            if t == DARK_TRIES:
                cfg.update(seed=self._aug_seed(i), p_light=0.0, p_paper=0.0)
            if sure:
                aug, got = self._sure(cfg, rgb, polys)
            else:
                aug = augment.Augment(cfg)
                got = self._spoiled(aug, rgb, polys)
            if t == DARK_TRIES or self._seen(got, labelled):
                break
        img, kept, keep, h, w = got
        grey = img[:, :, 0] if aug.cfg["gray"] else cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)  # as written, then read
        rgb2 = cv2.cvtColor(grey, cv2.COLOR_GRAY2RGB) if aug.cfg["gray"] else img
        out, hand = [], random.Random(f"{self.seed}:{i}:shake")
        for j, rings in zip(keep, kept):  # as written (rounded) and read back (PreScenes)
            a = labelled[int(j)][1]
            b = {key: v for key, v in a.items() if key not in ("id", "image_id", "segmentation", "bbox", "area", "gap")}
            if self.shake:
                rings = [shaken(ring, self.shake, hand) for ring in rings]
            b["segmentation"] = [[round(float(v), 2) for v in ring.reshape(-1)] for ring in rings]
            c = class_name(sp.CATS[a["category_id"]], b, self.classes)
            if c in self.classes:
                out.append((self.classes.index(c) + 1, b))
        grey = 255 - grey if self.neg else grey  # gray3() of the RGB _packed() was given: the same bytes
        ok, png = cv2.imencode(".png", np.ascontiguousarray(grey), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        if not ok:
            raise RuntimeError(f"scene {i}: the picture did not encode as PNG")
        return i, png.tobytes(), out, h, w


def unpack(item):
    """Plans.drawn()'s scene -> scenes.pack()'s training scene: the PNG read back, the masks drawn (a reader of the
    first cache, as data.PreScenes reads the pass's files)"""
    i, png, out, h, w = item
    grey = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_GRAYSCALE)
    return _packed(i, cv2.cvtColor(grey, cv2.COLOR_GRAY2RGB), out, h, w)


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
