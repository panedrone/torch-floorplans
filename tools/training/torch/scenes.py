"""
=== panedrone: how a training scene is made -- numpy and OpenCV only, no torch. A scene worker (tools/training/torch/scene_worker.py)
imports this module and nothing heavier: a process that has loaded torch commits 0.83 GB before it does anything, one
with numpy, OpenCV and the augmentation 0.02 GB (docs/adr/0011). tools/training/torch/data.py wraps the same functions for torch.

Polygons first, boxes never: every annotation becomes a mask, augmentation (tools/training/augmentation/augment.py) works on the masks only,
and the GT boxes are recomputed from the augmented masks.
"""
import json
import os

import cv2
import numpy as np

import augment
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import paths

CLASSES = ["wall", "window", "door", "door-s", "door2", "opening", "door-f", "fireplace", "gap-line",
           "open-line"]  # labels 1..10, docs/adr/0001
# train.py --wall-styles: "wall" split by its fill (docs/adr/0001), labels 1..9; merged back to "wall" at the output.
# Filled walls are one class whatever their tone: sharpness and shading in the augmentation turn black into grey
# docs/adr/0001 (2026-12-03): the folding door is no class of its own any more -- a zigzag "W" and two leaves ajar
# are one drawing to the eye and to the network. "door-f" labels are read as "door2" (any set, old or new); CLASSES
# keeps its seven names only to name the outputs of the checkpoints trained with them
# "opening" two dashed lines. One line across a gap has no class, dashed (an opening) or solid (the garage gate): drawn,
# not labelled (the author, 2026-12-31, docs/adr/0109); "gap-line" (v223-v227) and "open-line" (v225-v227) stay in
# CLASSES for the checkpoints trained with them
TRAIN_CLASSES = ["wall", "window", "door", "door-s", "opening"]  # the author, 2026-12-29, from v222: no class of
# double doors, "door2" (docs/adr/0101): every leaf of a pair is a "door". CLASSES[:6] to v221 (docs/adr/0001); the
# seventh class "fireplace" (2026-12-15) out 2026-12-17, docs/adr/0049. A checkpoint names its own classes
# (ck["classes"], tools/common/model.py): the ones trained with "door2" still give it out
# docs/adr/0001 (2026-12-03): two wall classes -- "wall" (solid and hollow) and
# "h-wall" (hatched); the three subclasses of 0001 (wall-solid / wall-hollow / wall-hatched) are gone from the
# training, their names live on in the checkpoints trained with them. A synthetic wall is "h-wall" by its "style",
# a hand label by its category
WALL_STYLE_CLASSES = ["wall", "h-wall"] + TRAIN_CLASSES[1:]
WALL3_CLASSES = ["wall-solid", "wall-hollow", "wall-hatched"] + TRAIN_CLASSES[1:]  # 0001, v27s3 ... v35s3
WALL_SUBCLASS = {"solid": "solid", "grey": "solid", "grey-framed": "solid", "hollow": "hollow", "hatched": "hatched",
                 "hollow-piers": "hollow"}  # v37, docs/adr/0006
AUG_JSON = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "augmentation", "augment.json")


def gray3(rgb):
    return cv2.cvtColor(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)


def ann_mask(a, h, w, f=1.0):
    """polygon -> filled mask; bbox-only -> filled rectangle. f: the image was scaled by f (h, w are the new size)"""
    m = np.zeros((h, w), np.uint8)
    seg = a.get("segmentation")
    polys = [p for p in seg if len(p) >= 6] if isinstance(seg, list) else []
    if polys:
        for p in polys:
            cv2.fillPoly(m, [np.round(np.array(p, np.float64).reshape(-1, 2) * f).astype(np.int32)], 1)
    else:
        x, y, bw, bh = a["bbox"]
        poly = np.array([[x, y], [x + bw, y], [x + bw, y + bh], [x, y + bh]], np.float64)
        cv2.fillPoly(m, [np.round(poly * f).astype(np.int32)], 1)
    return m


def class_name(name, a, classes):
    """the training class of an annotation. Walls: "h-wall" for a hatched one (the category of a hand label, the
    "style" of a synthetic one) when the classes have it, else "wall"; "wall-<style>" for the three subclasses of
    docs/adr/0001"""
    if name == "h-wall" or (name == "wall" and a.get("style") == "hatched" and "h-wall" in classes):
        return "h-wall" if "h-wall" in classes else "wall-hatched" if "wall-hatched" in classes else "wall"
    if name == "wall" and classes[0] != "wall":
        if not a.get("style"):
            raise ValueError("wall subclasses need the 'style' of every wall label (synth_plans.py v27+)")
        return "wall-" + WALL_SUBCLASS[a["style"]]
    if name == "door-f" and "door-f" not in classes:
        return "door2"
    return name


def read_coco(json_path, img_dir, classes=CLASSES):
    """-> [(image, [(label, annotation)], image path)] for images with at least one object of CLASSES"""
    d = json.load(open(json_path))
    cats = {c["id"]: c["name"] for c in d["categories"]}
    by_img = {}
    for a in d["annotations"]:
        name = class_name(cats[a["category_id"]], a, classes)
        if name in classes:
            by_img.setdefault(a["image_id"], []).append((classes.index(name) + 1, a))
    items = [(im, by_img[im["id"]], paths.resolve(img_dir, im["file_name"])) for im in d["images"] if im["id"] in by_img]
    missing = [p for _, _, p in items if not os.path.exists(p)]
    if missing:  # a moved folder or an unset ${NAME} must not silently shrink the training set
        raise FileNotFoundError(f"{len(missing)} of {len(items)} images of {json_path} are missing, e.g. {missing[0]}")
    return items


def load_image(path, im, anns, up_to=None, down_to=None):
    """up_to: an image smaller than that (longest side) is stretched to it by INTER_CUBIC here, the masks drawn at the
    new size -- the same upscale as plan_io.prepare() at inference; torchvision's own (bilinear) is then a no-op
    (docs/adr/0003). None: as up to v37 (torchvision stretches small images). down_to: an image bigger than that is
    shrunk to it by INTER_AREA here, as plan_io.prepare() does at inference -- the masks and the augmentation then
    work at the model's size, not at up to 2560 px (docs/adr/0012). None: as before"""
    rgb = cv2.cvtColor(cv2.imread(path, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
    h, w = rgb.shape[:2]
    f = 1.0
    if up_to and max(h, w) < up_to:
        f = up_to / max(h, w)
        h, w = round(h * f), round(w * f)
        rgb = cv2.resize(rgb, (w, h), interpolation=cv2.INTER_CUBIC)
    elif down_to and max(h, w) > down_to:
        f = down_to / max(h, w)
        h, w = round(h * f), round(w * f)
        rgb = cv2.resize(rgb, (w, h), interpolation=cv2.INTER_AREA)
    masks = np.stack([ann_mask(a, h, w, f) for _, a in anns]) if anns else np.zeros((0, h, w), np.uint8)
    labels = np.array([c for c, _ in anns], np.int64)
    return im, rgb, masks, labels


def ann_polys(a, f=1.0):
    """-> the polygons of an annotation (a list of Kx2 float arrays, x y), scaled by f; bbox-only -> its rectangle.
    Drawn by ann_mask()'s rule (augment.poly_mask())"""
    seg = a.get("segmentation")
    polys = [p for p in seg if len(p) >= 6] if isinstance(seg, list) else []
    if not polys:
        x, y, bw, bh = a["bbox"]
        polys = [[x, y, x + bw, y, x + bw, y + bh, x, y + bh]]
    return [np.array(p, np.float64).reshape(-1, 2) * f for p in polys]


def load_image_polys(path, im, anns, size, img=None):
    """load_image() for the pass of docs/adr/0012: a sheet bigger than size shrunk to it (INTER_AREA, as
    plan_io.prepare()), a smaller one left as it is (docs/adr/0014: the model puts it in a black square), the objects
    as polygons, no mask drawn
    img: the plan's image already in memory (the pass draws it and makes its scenes at once), else read from path
    -> (im, rgb, polys, labels)"""
    if img is None:
        rgb = cv2.cvtColor(cv2.imread(path, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
    else:
        rgb = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB) if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    h, w = rgb.shape[:2]
    f = min(1.0, size / max(h, w))
    if f != 1.0:
        rgb = cv2.resize(rgb, (round(w * f), round(h * f)), interpolation=cv2.INTER_AREA)
    return im, rgb, [ann_polys(a, f) for _, a in anns], np.array([c for c, _ in anns], np.int64)


def ram_gb():
    """-> (free, total) memory, GB (no extra dependency: WinAPI / /proc/meminfo). On Windows "free" is the smaller of
    the free physical memory and the COMMIT still to be had (page file included): a process is refused memory when
    the commit limit is reached, however much RAM is free -- and every loader worker commits ~1.9 GB by importing
    torch with its CUDA libraries, while using 0.8 (v34s3: 12 workers, 73 of 74 GB committed, 20 GB of RAM "free")"""
    if os.name == "nt":
        import ctypes

        class MS(ctypes.Structure):
            _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (k, ctypes.c_ulonglong) for k in ("total", "avail", "tp", "ap", "tv", "av", "ext")]
        m = MS()
        m.n = ctypes.sizeof(MS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return min(m.avail, m.ap) / 2 ** 30, m.total / 2 ** 30
    v = {}
    for line in open("/proc/meminfo"):
        k, _, rest = line.partition(":")
        v[k] = int(rest.split()[0]) / 2 ** 20
    return v.get("MemAvailable", float("inf")), v.get("MemTotal", float("inf"))


_NVML = None  # (library, device handle) once opened; False: no NVML here


def gpu_free_gb(index=0):
    """-> free memory of the card as the driver counts it (every program's use), GB; None when NVML cannot tell.
    Plain NVML through ctypes: no CUDA context, so a loader worker may ask (a context of its own would cost it
    memory on the very card)"""
    global _NVML
    if _NVML is False:
        return None
    import ctypes

    class Mem(ctypes.Structure):
        _fields_ = [(k, ctypes.c_ulonglong) for k in ("total", "free", "used")]
    try:
        if _NVML is None:
            lib = ctypes.WinDLL("nvml.dll") if os.name == "nt" else ctypes.CDLL("libnvidia-ml.so.1")
            h = ctypes.c_void_p()
            if lib.nvmlInit_v2() or lib.nvmlDeviceGetHandleByIndex_v2(ctypes.c_uint(index), ctypes.byref(h)):
                raise OSError("NVML")
            _NVML = (lib, h)
        m = Mem()
        if _NVML[0].nvmlDeviceGetMemoryInfo(_NVML[1], ctypes.byref(m)):
            return None
        return m.free / 2 ** 30
    except (OSError, AttributeError):
        _NVML = False
        return None


SKIP_SLEEP = 1.0  # seconds a worker sleeps when the guard says no (2026-12-04, the author: one second)


def short_of_memory(mem_floor, gpu_floor):
    """the guard a loader worker asks before it makes a scene: less than mem_floor GB of system memory (commit) or
    less than gpu_floor GB of the card's memory free; 0 = that side is not looked at"""
    if mem_floor and ram_gb()[0] < mem_floor:
        return True
    if gpu_floor:
        free = gpu_free_gb()
        return free is not None and free < gpu_floor
    return False


def scene(im, rgb, masks, labels, aug=None, colour=False):
    """one plan (load_image()) -> (image HxWx3 uint8, boxes Nx4 float32 x1 y1 x2 y2 in pixels, labels int64, masks
    NxHxW bool, image id, areas float32). aug: an augment.Augment -- a training scene; None -- validation: grey, no
    augmentation; colour: the validation scene keeps its colour (a colour run, docs/adr/0010)"""
    h, w = rgb.shape[:2]
    if aug is not None:
        img, m, keep, boxes_n, area = aug.augment(rgb, masks)
        labels = labels[keep]
    else:
        img = rgb if colour else gray3(rgb)
        keep, boxes_n, area = augment.boxes_from_masks(masks, 0, 0)
        m, labels = masks[keep], labels[keep]
    boxes = boxes_n[:, [1, 0, 3, 2]] * np.array([w, h, w, h], np.float32)  # -> x1, y1, x2, y2 pixels
    return (np.ascontiguousarray(img), np.asarray(boxes, np.float32).reshape(-1, 4), np.asarray(labels, np.int64),
            np.asarray(m) > 0, int(im["id"]), np.asarray(area, np.float32))


def pack(img, boxes, labels, masks, image_id, area):
    """a scene small enough to cache by the hundred and to send between processes: the masks packed 8 px per byte
    (a plan of 50 objects: 6 MB instead of 62); data.unpack() restores them on the GPU"""
    return img, {"boxes": boxes, "labels": labels, "masks": np.packbits(masks, axis=-1), "image_id": image_id,
                 "area": area, "mask_w": int(masks.shape[-1])}
