"""
=== panedrone: training augmentation for floor plans. numpy + OpenCV only (no imgaug / albumentations).

Order (Augment.augment):
  0. with p_clean the image is returned as drawn, grey, nothing else done (docs/adr/0008);
  1. grey input;
  2. GEOMETRY: with orient, Rot90(0..3) + Fliplr(0.5) (all 8 orientations, lossless; off in the recipe since
     docs/adr/0022: one fresh plan a scene); with p_affine ONE OF
       rotate +-180, translate +-4%   (arbitrary angle: tilted walls; rot_any_share of the affine draws)
     or, the rest,
       rotate +-5, translate +-4%     (slightly tilted scan / photo)
     no scale, the shift in whole pixels (2026-12-10: a scale or a sub-pixel shift resamples every pixel and blurs the
     miniatures); no shear, no x / y stretching (docs/adr/0014: the variety of scale comes from the generator)
     image bilinear, white corners; masks nearest. S2b (augment_polys() only, the author 2026-12-23): with p_shear
     a slight rhombus, sheared along one axis by up to shear_deg, the canvas grown so nothing is cut (shear_polys()); S2c with p_persp a
     slight perspective, each corner moved by up to persp of the side, the same way (persp_polys()).
     Tiny leftovers (area < min_area_px or a bbox side < min_side_px)
     are dropped and the boxes are recomputed from the masks;
  3. RESCALE round trip (p_rescale, off in the recipe since docs/adr/0014): down to a random longest side with a random interpolation (AREA / LINEAR /
     CUBIC / LANCZOS4 / NEAREST) and back -- thin dashes and hatching get the aliasing that real downscaled
     requests have; masks untouched;
  3b. BADGES (p_badge): dark filled circles / boxes with a white number (room areas) where no labelled object is;
     WATERMARK (p_watermark): a big grey site name / logo rings, once or tiled, at an angle, under the lines
     (darken; dark grey ones always), over them (semi-transparent light grey), or white and nearly transparent over
     everything (seen only where it lightens black walls, as on listing sites); not annotated;
  3c. DUST (p_dust, docs/adr/0009): specks, crumbs, hairs and tiny open marks (squares, circles, crosses) away from
     the labelled objects, scattered or in clusters; not annotated. Filled bits are at most 3 px (a filled square
     of 5 px and more is a pillar, a wall: docs/adr/0006 R16); anything bigger is drawn open (pillars never are);
  4. SCAN / PHOTO noise in random order: grey paper (p_paper), camera in bad light (p_light), blur, Gaussian noise, salt and pepper, JPEG;
  5. grey again (the light tint is colour).

Entry point: Augment.augment(image, masks) -> (image, masks, keep_idx, boxes, area); Augment.augment_polys(image,
polys) the same for objects given as polygons (docs/adr/0012). Parameters: DEFAULTS, overridden
by a JSON file (tools/training/augmentation/augment.json). What the steps do and the recipe are decided by docs/adr/0008 (a living
document); this file and tools/training/augmentation/augment.json reproduce it -- the ADR is changed first.
"""
import json
import math

import cv2
import numpy as np

DEFAULTS = {
    "p_clean": 0.0,  # docs/adr/0008: share of images left exactly as drawn (all the steps below skipped)
    "orient": True,  # docs/adr/0008 S2: one of the 8 orientations (off in the recipe since 0022, 2026-12-10)
    "p_affine": 0.85,
    # share of the affine draws that turn the whole plan by an arbitrary angle (1/3 up to v24; real plans are
    # drawn along the axes, so v25 keeps it small)
    "rot_any_share": 1 / 3,
    # S2b (the author, 2026-12-23): a slight rhombus -- the picture sheared along one axis by up to shear_deg, made
    # wider so that nothing is cut, the new corners the paper's colour; the picture is then the box round it
    "p_shear": 0.0,
    "shear_deg": 4.0,
    # S2c (the author, 2026-12-23: photos from a phone are taken): a slight perspective -- each corner of the picture
    # moved by up to persp of its side either way, the canvas grown to the box round it, the new corners the paper's
    "p_persp": 0.0,
    "persp": 0.04,
    "min_area_px": 16,  # drop leftovers after geometry
    "min_side_px": 2,
    "p_light": 0.4,  # camera in bad light
    "light_ev": [-1.5, 0.5],  # stops (docs/adr/0042, the author 2026-12-17: weakened hard; -5.0 .. 1.0 before)
    "light_field": 0.3,  # the light across the sheet: up to 2 x this many stops edge to edge (ADR 0042; 1.2 before)
    "light_shadow": [0.1, 0.3],  # a cast shadow takes this share of the light (ADR 0042; 0.3 .. 0.75 before)
    "light_min_contrast": 120,  # (ADR 0042, 2026-12-17; 90 before) grey levels p90-p2 after the effect (the lines off the paper); below -> retry with half
    # the exposure change; also the grey paper's least gap between its paper and its ink (docs/adr/0008, 2026-12-16:
    # the faintest real drawing of the galleries, 89; 15 before)
    "light_min_paper": 140,  # (docs/adr/0127, 2027-01-01; 200 since ADR 0042, 2026-12-17; 140 before) the paper (p90) after a darkening at least this light, else the same retry (the darkest
    # real paper of the galleries, 143; none before)
    "p_light_auto": 0.5,  # phone auto-brightening after a dark shot: amplifies the sensor noise
    "p_light_shadow": 0.3,  # soft cast shadow (hand / phone / lamp shade)
    "p_light_tint": 0.6,  # warm / cool / fluorescent light colour
    # grey paper (docs/adr/0008): a flat scan / photocopy whose paper is mid-grey and whose ink is only somewhat
    # darker -- no noise, no shadows, unlike the camera in bad light (tools/training/augmentation/augment.json turns it on)
    "p_paper": 0.0,
    "paper_tone": [150, 240],  # (docs/adr/0127, 2027-01-01; 200 .. 240 since ADR 0042, 150 .. 230 before) grey level of the paper (2026-12-16: the real papers of the galleries; 90..200 before)
    "paper_ink": [0.0, 0.5],  # grey level of black ink, x the paper tone (the scan that started it: 0.45)
    "p_rescale": 0.0,  # docs/adr/0014: smudge is not taught (0.5 before)
    "rescale_side": [0.7, 0.95],  # x the image's own longest side
    "p_watermark": 0.0,  # light-grey site name / logo over the plan (tools/training/augmentation/augment.json turns it on)
    "wm_over": 0.485,  # docs/adr/0008 S3: share of watermarks laid over the lines (they lighten the walls)
    "p_badge": 0.0,  # dark filled badges with a white number (room areas) away from the labelled objects
    "p_dust": 0.0,  # docs/adr/0009: specks, crumbs, hairs, tiny open marks away from the labelled objects
    "gray": True,
    "seed": None,  # None == fresh entropy per call
}

_TRANSLATE = 0.04
_SCALE = (1.0, 1.0)  # 2026-12-10: no scale, it blurs the miniatures (0.9..1.1 since docs/adr/0014, 0.65..1.4 before)

def load_config(path):
    cfg = dict(DEFAULTS)
    if path:
        with open(path) as f:
            user = json.load(f)
        unknown = set(user) - set(DEFAULTS) - {"comment"}
        if unknown:
            raise KeyError(f"{path}: unknown keys {sorted(unknown)}; known: {sorted(DEFAULTS)}")
        cfg.update({k: v for k, v in user.items() if k != "comment"})
    return cfg


# ---------------------------------------------------------------------------------------------------------- watermark

_WM_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
_WM_FONTS = [cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_TRIPLEX, cv2.FONT_HERSHEY_COMPLEX,
             cv2.FONT_HERSHEY_PLAIN]


def _wm_word(rng):
    w = "".join(rng.choice(list(_WM_CHARS), int(rng.integers(3, 10))))
    w = w.capitalize() if rng.random() < 0.5 else (w.upper() if rng.random() < 0.5 else w.lower())
    r = rng.random()
    return w + rng.choice([".com", ".ru", ".net", ".de", ".co.uk"]) if r < 0.3 else ("www." + w.lower() if r < 0.4 else w)


def watermark(img, rng, over=0.485):
    """a light-grey site name and / or logo rings, big once or small tiled, at an angle; laid over the lines in over
    of the draws (white and nearly transparent, or grey and semi-transparent: the walls get lighter), else printed
    under them (only the paper gets grey); docs/adr/0008 S3"""
    h, w = img.shape[:2]
    S = max(h, w)
    y0, x0 = S - h // 2, S - w // 2  # the image in the layer
    tile = rng.random() < 0.3
    layer = np.zeros((2 * S, 2 * S), np.uint8)  # drawn big, rotated, cropped to the image
    font = int(rng.choice(_WM_FONTS))
    word = _wm_word(rng)
    target = S * (rng.uniform(0.12, 0.3) if tile else rng.uniform(0.3, 0.9))  # text width
    (tw, th), _ = cv2.getTextSize(word, font, 1.0, 1)
    scale = target / max(1, tw)
    thick = max(1, int(round(scale * rng.uniform(1.5, 4))))
    hollow = rng.random() < 0.4
    rings = rng.random() < 0.4

    def stamp(cx, cy):
        x0, y0 = int(cx - target / 2), int(cy + th * scale / 2)
        if rings:  # a logo: a few circles to the left of the name
            r = th * scale * rng.uniform(0.5, 0.9)
            for k in range(int(rng.integers(1, 4))):
                c = (int(x0 - r * (1.3 + 2.1 * k)), int(cy))
                cv2.circle(layer, c, int(r), 255, -1 if rng.random() < 0.5 else max(1, thick // 2), cv2.LINE_AA)
        cv2.putText(layer, word, (x0, y0), font, scale, 255, thick, cv2.LINE_AA)
        if hollow:  # outline letters
            cv2.putText(layer, word, (x0, y0), font, scale, 0, max(1, thick - max(2, thick // 2)), cv2.LINE_AA)

    ang = rng.choice([0.0, rng.uniform(-45, 45)]) if not tile else rng.uniform(-45, 45)
    m = cv2.getRotationMatrix2D((S, S), float(ang), 1.0)
    if tile:
        step_x, step_y = target * rng.uniform(1.4, 2.0), th * scale * rng.uniform(4, 8)
        for j, y in enumerate(np.arange(0, 2 * S, step_y)):
            for x in np.arange((j % 2) * step_x / 2, 2 * S, step_x):
                stamp(x, y)
    else:
        stamp(S + rng.uniform(-0.25, 0.25) * w, S + rng.uniform(-0.25, 0.25) * h)
    layer = cv2.warpAffine(layer, m, (2 * S, 2 * S))
    a = layer[y0:y0 + h, x0:x0 + w].astype(np.float32)[..., None] / 255.0
    if rng.random() < 0.5:
        a = cv2.GaussianBlur(a, (0, 0), rng.uniform(0.5, 2.0))[..., None]
    f = img.astype(np.float32)
    if rng.random() < over:  # laid over the lines: the walls get lighter
        if rng.random() < 0.7:  # white, nearly transparent: invisible on the paper, black walls 0 -> 10..60
            k = rng.uniform(0.04, 0.25)
            return np.clip(f * (1 - a * k) + rng.uniform(235, 255) * a * k, 0, 255).astype(np.uint8)
        k = rng.uniform(0.25, 0.6)  # grey, semi-transparent
        return np.clip(f * (1 - a * k) + rng.uniform(170, 240) * a * k, 0, 255).astype(np.uint8)
    grey = rng.uniform(90, 170) if rng.random() < 0.4 else rng.uniform(170, 240)  # a dark mark, or a pale one
    return np.clip(np.minimum(f, f * (1 - a) + grey * a), 0, 255).astype(np.uint8)  # under: only the paper


def badges(img, occupied, rng):
    """1..10 dark filled circles / rounded boxes with a white number inside (room area / apartment badges), only
    where no labelled object is near (occupied: HxW bool), so no wall / door / window is hidden"""
    h, w = img.shape[:2]
    S = max(h, w)
    free = cv2.dilate(occupied.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=3) == 0
    out = img.copy()
    grey = int(rng.uniform(40, 150))
    r = int(S * rng.uniform(0.012, 0.035))
    shape = rng.integers(3)  # circle / rounded box / plain box
    font = int(rng.choice(_WM_FONTS[:4]))
    for _ in range(int(rng.integers(1, 11))):
        for _try in range(20):
            cx, cy = int(rng.integers(r, max(r + 1, w - r))), int(rng.integers(r, max(r + 1, h - r)))
            if free[max(0, cy - r):cy + r + 1, max(0, cx - r * 2):cx + r * 2 + 1].all():
                break
        else:
            continue
        if shape == 0:
            cv2.circle(out, (cx, cy), r, (grey,) * 3, -1, cv2.LINE_AA)
            half_w = r
        else:
            half_w = int(r * rng.uniform(1.2, 2.0))
            cv2.rectangle(out, (cx - half_w, cy - r), (cx + half_w, cy + r), (grey,) * 3, -1)
            if shape == 1:  # rounded corners
                for dx in (-half_w, half_w):
                    for dy in (-r, r):
                        cv2.circle(out, (cx + dx, cy + dy), r // 3, (grey,) * 3, -1, cv2.LINE_AA)
        t = f"{rng.integers(1, 120)}.{rng.integers(10)}" if rng.random() < 0.7 else str(rng.integers(1, 30))
        (tw, th), _ = cv2.getTextSize(t, font, 1.0, 1)
        sc = 1.4 * half_w / max(1, tw)
        sc = min(sc, 1.1 * r / max(1, th))
        (tw, th), _ = cv2.getTextSize(t, font, sc, 1)
        cv2.putText(out, t, (cx - tw // 2, cy + th // 2), font, sc, (255,) * 3, max(1, int(sc)), cv2.LINE_AA)
    return out


# --------------------------------------------------------------------------------------------------------------- dust

DUST_FILLED_MAX = 3  # px: a filled bit never larger (a filled square of 5 px is a pillar, docs/adr/0006 R16)
DUST_OPEN = (6, 12)  # px: side of the open marks (an open square is never a pillar: pillars are never hollow)


def dust(img, occupied, rng):
    """star dust and litter of a scan or a photocopy, never annotated (docs/adr/0009): specks of 1..3 px, crumbs
    (irregular filled bits within 3 px), hairs (1 px strokes of 4..24 px, straight or bent once) and tiny open marks
    (squares, circles, crosses, plus signs of 6..11 px; 1 px lines) -- the bits the model outlined as walls on real plans. Only
    where no labelled object is near (occupied: HxW bool); a light sprinkle or a heavy one, part in clusters"""
    h, w = img.shape[:2]
    free = cv2.dilate(occupied.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) == 0
    out = img.copy()
    taken = np.zeros((h, w), bool)  # drawn dust: bits never touch, two specks side by side would be a bigger blob
    k = h * w / 1024 ** 2  # the counts are per 1024 x 1024
    n = int(k * (rng.uniform(10, 60) if rng.random() < 0.6 else rng.uniform(100, 600)))
    centres = [(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(10, 80)) for _ in range(int(rng.integers(1, 6)))]
    clustered = rng.uniform(0.0, 0.7)

    def ink():
        return (int(rng.uniform(0, 120)),) * 3

    for _ in range(n):
        if rng.random() < clustered:
            cx, cy, sd = centres[int(rng.integers(len(centres)))]
            x, y = int(rng.normal(cx, sd)), int(rng.normal(cy, sd))
        else:
            x, y = int(rng.integers(w)), int(rng.integers(h))
        r = DUST_OPEN[1] + 2
        if not (r <= x < w - r and r <= y < h - r) or not free[y - r:y + r + 1, x - r:x + r + 1].all():
            continue
        kind = rng.random()
        e = DUST_FILLED_MAX + 1 if kind < 0.6 else r  # the box a bit may reach, plus a pixel of air
        if taken[y - e:y + e + 1, x - e:x + e + 1].any():
            continue
        before = out[y - r:y + r + 1, x - r:x + r + 1].copy()
        if kind < 0.45:  # speck: a dot of 1..3 px
            d = int(rng.integers(1, DUST_FILLED_MAX + 1))
            cv2.rectangle(out, (x, y), (x + d - 1, y + d - 1), ink(), -1)
        elif kind < 0.6:  # crumb: an irregular filled bit inside a 3 x 3 box
            pts = (rng.integers(0, DUST_FILLED_MAX, (int(rng.integers(3, 6)), 2)) + (x, y)).astype(np.int32)
            cv2.fillPoly(out, [pts], ink())
        elif kind < 0.8:  # hair: a 1 px stroke, straight or bent once
            L, a = rng.uniform(4, 2 * r - 2), rng.uniform(0, np.pi)  # centred on (x, y): stays in the free box
            p1 = np.array([x, y], float)
            p0 = p1 - L / 2 * np.array([np.cos(a), np.sin(a)])
            b = a + rng.normal(0, 0.6)
            p2 = p1 + L / 2 * np.array([np.cos(b), np.sin(b)])
            cv2.polylines(out, [np.array([p0, p1, p2], np.int32)], False, ink(), 1, cv2.LINE_AA)
        else:  # a tiny open mark
            s = int(rng.integers(*DUST_OPEN))
            c, shape = ink(), rng.integers(4)
            if shape == 0:
                cv2.rectangle(out, (x, y), (x + s, y + s), c, 1)
            elif shape == 1:
                cv2.circle(out, (x, y), s // 2, c, 1)  # no anti-aliasing: a grey halo would fill a small ring
            elif shape == 2:
                cv2.line(out, (x, y), (x + s, y + s), c, 1)  # no anti-aliasing: its halo fills the crossing
                cv2.line(out, (x + s, y), (x, y + s), c, 1)
            else:
                cv2.line(out, (x + s // 2, y), (x + s // 2, y + s), c, 1)
                cv2.line(out, (x, y + s // 2), (x + s, y + s // 2), c, 1)
        taken[y - r:y + r + 1, x - r:x + r + 1] |= (out[y - r:y + r + 1, x - r:x + r + 1] != before).any(-1)
    return out


# ----------------------------------------------------------------------------------------------------------- geometry

def _affine_matrix(h, w, sx, sy, rot_deg, shear_deg, tx, ty):
    """imgaug-like Affine around the image centre: scale -> shear -> rotate -> translate (2x3 for cv2)."""
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    t0 = np.array([[1, 0, -cx], [0, 1, -cy], [0, 0, 1]], np.float64)
    s = np.diag([sx, sy, 1.0])
    sh = np.array([[1, np.tan(np.deg2rad(shear_deg)), 0], [0, 1, 0], [0, 0, 1]], np.float64)
    a = np.deg2rad(rot_deg)
    r = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]], np.float64)
    t1 = np.array([[1, 0, cx + tx * w], [0, 1, cy + ty * h], [0, 0, 1]], np.float64)
    return (t1 @ r @ sh @ s @ t0)[:2].astype(np.float32)


def _warp_masks(masks, m, w, h):
    """N binary masks, nearest neighbour, ONE warp call: 8 masks are bit-packed into each uint8 channel."""
    n, h0, w0 = masks.shape
    if n == 0:
        return np.zeros((0, h, w), np.uint8)
    c = (n + 31) // 32 * 4  # channels, a multiple of 4 (see below)
    packed = np.zeros((c, h0, w0), np.uint8)  # mask 8*k+j -> bit j of channel k (np.packbits on axis 0 is ~10x slower)
    for j in range(8):
        part = masks[j::8]
        packed[:len(part)] |= part << j
    packed = packed.transpose(1, 2, 0)
    # warp 4 channels at a time: in OpenCV 5.1 INTER_NEAREST with 2 or >4 channels differs from the 1-channel result
    # at a few border pixels; 1/3/4 channels are bit-exact
    out = np.empty((c, h, w), np.uint8)
    for k in range(0, c, 4):
        o = cv2.warpAffine(np.ascontiguousarray(packed[:, :, k:k + 4]), m, (w, h), flags=cv2.INTER_NEAREST,
                           borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        out[k:k + 4] = o.transpose(2, 0, 1)
    res = np.empty((n, h, w), np.uint8)
    for j in range(8):
        k = len(range(j, n, 8))
        res[j::8] = (out[:k] >> j) & 1
    return res


def geometry(img, masks, rng, cfg):
    """img HxWx3 uint8 (white background), masks NxHxW uint8 {0,1} -> same, possibly different HxW after rot90."""
    k = int(rng.integers(4)) if cfg.get("orient", True) else 0
    if k:
        img = np.rot90(img, k)
        masks = np.rot90(masks, k, axes=(1, 2))
    if cfg.get("orient", True) and rng.random() < 0.5:
        img = img[:, ::-1]
        masks = masks[:, :, ::-1]
    img = np.ascontiguousarray(img)
    masks = np.ascontiguousarray(masks)
    if rng.random() < cfg["p_affine"]:
        h, w = img.shape[:2]
        tx, ty = rng.uniform(-_TRANSLATE, _TRANSLATE, 2)
        s = rng.uniform(*_SCALE)
        tx, ty = round(tx * w) / w, round(ty * h) / h  # 2026-12-10: whole pixels, no resampling by the shift
        rot = rng.uniform(-180, 180) if rng.random() < cfg["rot_any_share"] else rng.uniform(-5, 5)
        m = _affine_matrix(h, w, s, s, rot, 0.0, tx, ty)
        img = cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                             borderValue=(255, 255, 255))
        masks = _warp_masks(masks, m, w, h)
    return img, masks


def shear_polys(img, polys, rng, cfg):
    """S2b (the author, 2026-12-23): img sheared along x or y (a coin) by an angle uniform in +-shear_deg, the canvas
    grown to the box round the sheared picture (no corner cut), the new corners the colour of the paper (the median of
    the picture's edge); the points of every ring moved the same way -> (img, polys)"""
    h, w = img.shape[:2]
    t = math.tan(math.radians(rng.uniform(-cfg["shear_deg"], cfg["shear_deg"])))
    m = np.float64([[1, t, 0], [0, 1, 0]]) if rng.random() < 0.5 else np.float64([[1, 0, 0], [t, 1, 0]])
    cs = np.float64([[0, 0], [w - 1, 0], [0, h - 1], [w - 1, h - 1]]) @ m[:, :2].T
    m[:, 2] = -cs.min(0)
    W, H = (int(math.ceil(v)) + 1 for v in cs.max(0) - cs.min(0))
    edge = np.concatenate([img[0], img[-1], img[:, 0], img[:, -1]])
    paper = tuple(float(v) for v in np.atleast_1d(np.median(edge, 0)))
    img = cv2.warpAffine(img, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                         borderValue=paper if len(paper) > 1 else paper[0])
    a, b = m[:, :2], m[:, 2]
    return img, [[r @ a.T + b for r in rings] for rings in polys]


def persp_polys(img, polys, rng, cfg):
    """S2c (the author, 2026-12-23): a phone held at a slight angle -- each corner of img moved by up to persp of
    the picture's width (x) and height (y) either way, the canvas grown to the box round the warped picture (no
    corner cut), the new corners the colour of the paper (the median of the picture's edge); every ring's points warped
    the same way (a straight edge stays straight) -> (img, polys)"""
    h, w = img.shape[:2]
    src = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    dst = src + np.float32([[rng.uniform(-1, 1) * cfg["persp"] * w, rng.uniform(-1, 1) * cfg["persp"] * h]
                            for _ in range(4)])
    dst -= dst.min(0)
    W, H = (int(math.ceil(v)) + 1 for v in dst.max(0))
    m = cv2.getPerspectiveTransform(src, dst)
    edge = np.concatenate([img[0], img[-1], img[:, 0], img[:, -1]])
    paper = tuple(float(v) for v in np.atleast_1d(np.median(edge, 0)))
    img = cv2.warpPerspective(img, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                              borderValue=paper if len(paper) > 1 else paper[0])

    def warp(r):
        q = np.c_[r, np.ones(len(r))] @ m.T
        return q[:, :2] / q[:, 2:3]

    return img, [[warp(r) for r in rings] for rings in polys]


def _turn_points(p, k, flip, h, w):
    """points (x, y) of an h x w image -> the same points after np.rot90(k) and fliplr. A point is in the coordinates of
    the pixel indices, as scenes.ann_mask() draws it (rounded, fillPoly): a turned polygon then fills exactly the
    pixels of the turned mask"""
    for _ in range(k):
        p = np.stack([p[:, 1], (w - 1) - p[:, 0]], 1)
        h, w = w, h
    if flip:
        p = np.stack([(w - 1) - p[:, 0], p[:, 1]], 1)
    return p


def geometry_polys(img, polys, rng, cfg):
    """geometry() for objects given as polygons (docs/adr/0012): the image is turned and warped as there, the points of
    every ring of every object are moved the same way; no mask is warped. polys: per object a list of Kx2 float
    arrays (x, y). The same random draws as geometry()"""
    h, w = img.shape[:2]
    k = int(rng.integers(4)) if cfg.get("orient", True) else 0  # docs/adr/0022: off in the recipe
    flip = cfg.get("orient", True) and rng.random() < 0.5
    if k:
        img = np.rot90(img, k)
    if flip:
        img = img[:, ::-1]
    img = np.ascontiguousarray(img)
    polys = [[_turn_points(np.asarray(r, np.float64), k, flip, h, w) for r in rings] for rings in polys]
    if rng.random() < cfg["p_affine"]:
        h, w = img.shape[:2]
        tx, ty = rng.uniform(-_TRANSLATE, _TRANSLATE, 2)
        s = rng.uniform(*_SCALE)
        tx, ty = round(tx * w) / w, round(ty * h) / h  # 2026-12-10: whole pixels, no resampling by the shift
        rot = rng.uniform(-180, 180) if rng.random() < cfg["rot_any_share"] else rng.uniform(-5, 5)
        m = _affine_matrix(h, w, s, s, rot, 0.0, tx, ty)
        img = cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                             borderValue=(255, 255, 255))
        a, t = m[:, :2].astype(np.float64), m[:, 2].astype(np.float64)
        polys = [[r @ a.T + t for r in rings] for rings in polys]  # index coordinates, as warpAffine's
    return img, polys


def poly_mask(rings, h, w):
    """-> (x0, y0, crop mask uint8) of an object drawn from its polygons the way scenes.ann_mask() draws it (rounded
    points, fillPoly), in a crop of its box on an h x w image; None when nothing of it is on the image"""
    pts = [np.round(r).astype(np.int32) for r in rings if len(r) >= 3]
    if not pts:
        return None
    allp = np.concatenate(pts)
    x0, y0 = np.maximum(allp.min(0), 0)
    x1, y1 = np.minimum(allp.max(0), [w - 1, h - 1])
    if x1 < x0 or y1 < y0:
        return None
    crop = np.zeros((y1 - y0 + 1, x1 - x0 + 1), np.uint8)
    cv2.fillPoly(crop, pts, 1, offset=(-int(x0), -int(y0)))
    return int(x0), int(y0), crop


def boxes_from_polys(polys, h, w, min_area, min_side):
    """boxes_from_masks() for objects given as polygons, each drawn once in a crop of its box"""
    keep, boxes, area = [], [], []
    for i, rings in enumerate(polys):
        pm = poly_mask(rings, h, w)
        if pm is None:
            continue
        x0, y0, c = pm
        rows, cols = c.any(1), c.any(0)
        a, nr, nc = int(c.sum(dtype=np.int64)), int(rows.sum()), int(cols.sum())
        if a < max(min_area, 1) or nr < min_side or nc < min_side:
            continue
        ry, cx = np.nonzero(rows)[0], np.nonzero(cols)[0]
        keep.append(i)
        boxes.append([(y0 + ry[0]) / h, (x0 + cx[0]) / w, (y0 + ry[-1] + 1) / h, (x0 + cx[-1] + 1) / w])
        area.append(a)
    return (np.array(keep, np.int64), np.array(boxes, np.float32).reshape(-1, 4), np.array(area, np.float32))


def occupied_by(polys, h, w):
    """HxW bool: where the objects are"""
    m = np.zeros((h, w), np.uint8)
    for rings in polys:
        pts = [np.round(r).astype(np.int32) for r in rings if len(r) >= 3]
        if pts:
            cv2.fillPoly(m, pts, 1)
    return m.astype(bool)


def boxes_from_masks(masks, min_area, min_side):
    """-> keep_idx (int64), boxes normalized [ymin, xmin, ymax, xmax] (float32), area px (float32) of kept masks."""
    n, h, w = masks.shape
    if n == 0:
        return np.zeros((0,), np.int64), np.zeros((0, 4), np.float32), np.zeros((0,), np.float32)
    rows = masks.any(axis=2)  # N x H
    cols = masks.any(axis=1)  # N x W
    area = masks.reshape(n, -1).sum(axis=1, dtype=np.int64)
    nr, nc = rows.sum(axis=1), cols.sum(axis=1)
    keep = np.nonzero((area >= min_area) & (nr >= min_side) & (nc >= min_side))[0]
    rows, cols = rows[keep], cols[keep]
    y0 = rows.argmax(axis=1)
    y1 = h - rows[:, ::-1].argmax(axis=1)
    x0 = cols.argmax(axis=1)
    x1 = w - cols[:, ::-1].argmax(axis=1)
    boxes = np.stack([y0 / h, x0 / w, y1 / h, x1 / w], axis=1).astype(np.float32)
    return keep.astype(np.int64), boxes, area[keep].astype(np.float32)


def _jpeg(img, rng, lo=40, hi=90):
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, int(rng.integers(lo, hi + 1))])
    return cv2.imdecode(buf, cv2.IMREAD_UNCHANGED) if ok else img


_DOWN = [(cv2.INTER_AREA, 0.25), (cv2.INTER_LINEAR, 0.25), (cv2.INTER_CUBIC, 0.25), (cv2.INTER_LANCZOS4, 0.15),
         (cv2.INTER_NEAREST, 0.10)]


def rescale_roundtrip(img, rng, cfg, down=None, side=None):
    """down to a random longest side with a random interpolation, back up (LINEAR or CUBIC) to the same size; image
    only, masks are untouched. down / side force the choice (preview)."""
    h, w = img.shape[:2]
    L = side if side is not None else rng.uniform(*cfg["rescale_side"]) * max(h, w)
    if L >= max(h, w):
        return img
    if down is None:
        down = _DOWN[rng.choice(len(_DOWN), p=[q for _, q in _DOWN])][0]
    r = L / max(h, w)
    small = cv2.resize(img, (max(1, round(w * r)), max(1, round(h * r))), interpolation=down)
    up = cv2.INTER_LINEAR if rng.random() < 0.5 else cv2.INTER_CUBIC
    return cv2.resize(small, (w, h), interpolation=up)


LIGHT_SIDE_MIN = 256  # camera in bad light only on a sheet whose long side is over this many px: never on the
# smallest, 256 x 256 or 256 long (the author, 2026-12-22: "such sizes with such distortions we do not draw")


def scan_noise(img, rng, cfg):
    """in random order: grey paper (p_paper), camera light (p_light), Gaussian blur 0..0.8 (0.2), Gaussian noise 0..8 (0.2),
    salt and pepper 0..1% (0.15), JPEG 50..90 (0.2)."""
    def blur(x):
        s = rng.uniform(0.0, 0.8)
        return cv2.GaussianBlur(x, (0, 0), s) if s > 0.05 else x

    def noise(x):
        sd = np.float32(rng.uniform(0, 8))
        n = _randn(_seed(rng), x.shape)
        if _GPU:
            return _host((_dev(x).float() + sd * n).clip(0, 255).to(_GPU["torch"].uint8))
        return np.clip(x + sd * n, 0, 255).astype(np.uint8)

    def salt_pepper(x):
        p = rng.uniform(0.0, 0.01)
        u = _rand(_seed(rng), (2,) + x.shape)  # hit or not, then black or white
        if _GPU:
            torch = _GPU["torch"]
            return _host(torch.where(u[0] < p, (u[1] < 0.5).to(torch.uint8) * 255, _dev(x)))
        return np.where(u[0] < p, (u[1] < 0.5).astype(np.uint8) * 255, x).astype(np.uint8)

    light = cfg["p_light"] if max(img.shape[:2]) > LIGHT_SIDE_MIN else 0.0  # no bad light on the smallest sheets
    ops = [(cfg["p_paper"], lambda x: grey_paper(x, rng, cfg)),
           (light, lambda x: camera_light(x, rng, cfg)), (0.2, blur), (0.2, noise), (0.15, salt_pepper),
           (0.2, lambda x: _jpeg(x, rng, 50, 90))]
    for i in rng.permutation(len(ops)):
        p, f = ops[i]
        if rng.random() < p:
            img = f(img)
    return img


def _gray3(img):
    return cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)


PAPER_MEDIAN_MIN = 140  # the sheet's median grey after the camera or the grey paper at least this light, or no darker
# than it was (docs/adr/0127, 2027-01-01: a real photo has 151, its lines 127 off its paper; 205 from 2026-12-22, when the
# lightest tenth alone let a bright corner pass a sheet dark all over)


def _median_ok(before, after):
    """PAPER_MEDIAN_MIN: the sheet after an effect no darker overall than the darkest real one, or than it was"""
    g0 = cv2.cvtColor(before, cv2.COLOR_RGB2GRAY) if before.ndim == 3 else before
    g1 = cv2.cvtColor(after, cv2.COLOR_RGB2GRAY) if after.ndim == 3 else after
    return float(np.median(g1)) >= min(PAPER_MEDIAN_MIN, float(np.median(g0))) - 1e-6


def grey_paper(img, rng, cfg=None):
    """white paper -> an even grey of paper_tone, black ink -> paper_ink x that tone, everything between in
    proportion; a slow gradient of up to +-8% across the sheet. The ink at least light_min_contrast below the paper;
    a result below the floors of the camera (light_min_paper, light_min_contrast: a plan of grey walls has no black
    to keep the gap) is not taken -- the image as it was (docs/adr/0008, 2026-12-16)"""
    cfg = cfg or DEFAULTS
    out = _grey_paper(img, rng, cfg)
    g = cv2.cvtColor(out, cv2.COLOR_RGB2GRAY) if out.ndim == 3 else out
    p90, p2 = _percentile_u8(g, (90, 2))
    if float(p90) >= cfg["light_min_paper"] and float(p90 - p2) >= cfg["light_min_contrast"] and _median_ok(img, out):
        return out
    return img


def _grey_paper(img, rng, cfg):
    """grey_paper() without its check"""
    tone = rng.uniform(*cfg["paper_tone"])
    ink = max(0.0, min(tone * rng.uniform(*cfg["paper_ink"]), tone - cfg["light_min_contrast"]))
    h, w = img.shape[:2]
    a = rng.uniform(0, 2 * np.pi)
    s = rng.uniform(0.0, 0.16)
    fy = _dev((s * (np.arange(h, dtype=np.float32) / h - 0.5) * np.sin(a)).astype(np.float32))
    fx = _dev((1.0 + s * (np.arange(w, dtype=np.float32) / w - 0.5) * np.cos(a)).astype(np.float32))
    f = fy[:, None] + fx[None, :]  # the gradient is a sum of a column and a row
    if img.ndim == 3:
        f = f[..., None]
    x = _dev(img)
    out = (np.float32(ink) + np.float32(tone - ink) * (x.float() if _GPU else x.astype(np.float32)) / 255.0) * f
    if _GPU:
        return _host(out.clip(0, 255).to(_GPU["torch"].uint8))
    return np.clip(out, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------------------------------- camera in bad light

_TINTS = [(1.0, 0.85, 0.62), (1.0, 0.92, 0.78), (0.78, 0.9, 1.0), (0.88, 1.0, 0.86)]  # warm, soft warm, cool, fluo


# camera_light() in linear light: the sRGB curve and its inverse as tables (the same values, without a power per pixel)
_TO_LINEAR = (0.03 + 0.97 * (np.arange(256, dtype=np.float32) / 255.0) ** 2.2).astype(np.float32)
_FROM_LINEAR = (np.linspace(0.0, 1.0, 65536, dtype=np.float32) ** (1 / 2.2) * 255.0).astype(np.uint8)

# the pixel-wise steps (camera light, grey paper, Gaussian noise, salt and pepper) on the card when use_gpu() was
# called (tools/training/augmentation/augment_set.py): the same random draws from rng in the same order, the noise itself from a seed drawn
# from rng, so a scene is the same bytes on any number of processes. Without it (train.py, the tests) all is numpy.
_GPU = {}


def use_gpu(device="cuda"):
    """the pixel-wise steps on the card from now on in this process; torch is imported here, not by the module"""
    import torch
    _GPU.update(torch=torch, dev=torch.device(device), to_lin=torch.from_numpy(_TO_LINEAR).to(device),
                from_lin=torch.from_numpy(_FROM_LINEAR).to(device))


def _seed(rng):
    return int(rng.integers(2 ** 63))


def _randn(seed, shape):
    """standard normal noise of a shape from a seed: a torch tensor on the card, or numpy"""
    if _GPU:
        torch = _GPU["torch"]
        g = torch.Generator(device=_GPU["dev"]).manual_seed(seed)
        return torch.randn(shape, generator=g, device=_GPU["dev"], dtype=torch.float32)
    return np.random.default_rng(seed).standard_normal(shape, dtype=np.float32)


def _rand(seed, shape):
    if _GPU:
        torch = _GPU["torch"]
        g = torch.Generator(device=_GPU["dev"]).manual_seed(seed)
        return torch.rand(shape, generator=g, device=_GPU["dev"], dtype=torch.float32)
    return np.random.default_rng(seed).random(shape, dtype=np.float32)


def _dev(a):
    """a numpy array on the card when the card is used (a no-op otherwise)"""
    return _GPU["torch"].from_numpy(np.ascontiguousarray(a)).to(_GPU["dev"]) if _GPU else a


def _host(a):
    return a.cpu().numpy() if _GPU else a


def _blur_mask(m, sigma):
    """cv2.GaussianBlur(m, (0, 0), sigma) / 255 of a uint8 mask, as float32 (on the card: two 1-D convolutions,
    the kernel and the reflected border of OpenCV)"""
    if not _GPU:
        return cv2.GaussianBlur(m, (0, 0), sigma).astype(np.float32) / 255.0
    torch = _GPU["torch"]
    k = cv2.getGaussianKernel(int(round(sigma * 6 + 1)) | 1, sigma).astype(np.float32).reshape(-1)
    k = torch.from_numpy(k).to(_GPU["dev"])
    r = len(k) // 2
    x = _dev(m).float()[None, None] / 255.0
    pad_y, pad_x = min(r, x.shape[2] - 1), min(r, x.shape[3] - 1)
    x = torch.nn.functional.pad(x, (0, 0, pad_y, pad_y), mode="reflect")
    x = torch.nn.functional.conv2d(x, k[r - pad_y:r + pad_y + 1].view(1, 1, -1, 1))
    x = torch.nn.functional.pad(x, (pad_x, pad_x, 0, 0), mode="reflect")
    x = torch.nn.functional.conv2d(x, k[r - pad_x:r + pad_x + 1].view(1, 1, 1, -1))
    return x[0, 0]


def _percentile_u8(g, qs):
    """np.percentile(g, qs) of a uint8 image from its histogram (the same values, linear interpolation)"""
    c = np.cumsum(np.bincount(g.reshape(-1), minlength=256))
    out = []
    for q in qs:
        pos = q / 100.0 * (c[-1] - 1)
        lo = int(np.floor(pos))
        v0 = int(np.searchsorted(c, lo, side="right"))
        v1 = int(np.searchsorted(c, min(lo + 1, c[-1] - 1), side="right"))
        out.append(v0 + (v1 - v0) * (pos - lo))
    return out


def camera_light(img, rng, cfg=None, ev=None, auto=None, field=None, shadow=None, tint=None, noise=1.0):
    """
    Photo of a printed plan in bad light, simulated in LINEAR light (sRGB ~ gamma 2.2):
      ink is not pure black (3% reflectance) -> exposure 2^ev -> illumination field (gradient, lamp spots) ->
      soft cast shadow -> light colour -> veiling glare -> sensor noise (shot ~ sqrt(signal) + read noise,
      per channel == chroma noise) -> clipping (overexposure) -> optional phone auto-brightening (scales signal
      AND noise) -> gamma -> sometimes noise-reduction smear -> JPEG.
    Geometry is untouched. Any parameter given explicitly overrides the random choice (fixed levels for evaluation).
    """
    cfg = cfg or DEFAULTS
    if ev is None:  # random mode: never let the lines vanish (labels would then point at nothing)
        lo, hi = cfg["light_ev"]
        ev = rng.uniform(lo, 0.0) if rng.random() < 0.75 else rng.uniform(0.0, hi)

        def _paper_contrast(im):
            p90, p2 = _percentile_u8(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY), (90, 2))
            return float(p90), float(p90 - p2)

        need, paper = cfg["light_min_contrast"], cfg["light_min_paper"]
        c0 = _paper_contrast(img)[1]
        for _ in range(3):
            out = camera_light(img, rng, cfg, ev, auto, field, shadow, tint, noise)
            p, c = _paper_contrast(out)
            # darkness: the paper and the lines no darker and no fainter than the real drawings' (docs/adr/0008,
            # 2026-12-16); overexposure: keep >= 35% of the original line contrast, otherwise light-grey walls
            # vanish while their labels stay
            if c >= need and p >= paper and (ev <= 0 or c >= 0.35 * c0) and _median_ok(img, out):
                return out
            ev /= 2.0
        return img  # lines would vanish: skip the effect rather than train on invisible walls
    x = _GPU["to_lin"][_dev(img).long()] if _GPU else _TO_LINEAR[img]  # ink: 0.03 + 0.97 * (v / 255) ** 2.2
    h, w = x.shape[:2]
    f = None  # the illumination, HxW; None: 1 everywhere
    if field is None:
        field = True
    if field:  # every term is separable in x and y: two 1-D vectors and their outer product, no pixel grid
        xs, ys = np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)
        a = rng.uniform(0, 2 * np.pi)
        g = rng.uniform(0.0, cfg["light_field"]) * 2
        fy, fx = 2.0 ** (g * (ys / h - 0.5) * np.sin(a)), 2.0 ** (g * (xs / w - 0.5) * np.cos(a))
        f = _dev(fy.astype(np.float32))[:, None] * _dev(fx.astype(np.float32))[None, :]
        for _ in range(int(rng.integers(0, 3))):  # lamp hot spots
            cx, cy, s = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(0.15, 0.5) * max(h, w)
            sy = _dev(np.exp(-(ys - cy) ** 2 / (2 * s * s)).astype(np.float32))
            sx = _dev(np.exp(-(xs - cx) ** 2 / (2 * s * s)).astype(np.float32))
            f = f * (1.0 + np.float32(rng.uniform(0.3, 1.5)) * (sy[:, None] * sx[None, :]))
        f = f / f.max()  # the brightest spot gets exactly 2^ev: hot spots / gradient only darken the rest
    if shadow is None:
        shadow = rng.random() < cfg["p_light_shadow"]
    if shadow:
        m = np.zeros((h, w), np.uint8)
        c = rng.uniform(0, 1, 2) * (w, h)
        pts = [c + rng.uniform(0.2, 0.7) * max(h, w) * np.array([np.cos(t), np.sin(t)])
               for t in np.sort(rng.uniform(0, 2 * np.pi, int(rng.integers(3, 7))))]
        cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
        m = _blur_mask(m, rng.uniform(8, 40))
        sh = 1.0 - np.float32(rng.uniform(*cfg["light_shadow"])) * m
        f = sh if f is None else f * sh
    y = x * np.float32(2.0 ** ev)
    if f is not None:
        y = y * f[..., None]
    if tint is None:
        tint = rng.random() < cfg["p_light_tint"]
    if tint:
        t = np.asarray(_TINTS[int(rng.integers(len(_TINTS)))], np.float32) * rng.uniform(0.95, 1.05, 3)
        y = y * _dev(t.astype(np.float32))[None, None, :]
    y = y + np.float32(rng.uniform(0.0, 0.08) * float(y.mean()))  # veiling glare: blacks turn grey
    if noise:
        k = rng.uniform(0.0005, 0.004) * noise  # shot noise: variance ~ k * signal
        r = rng.uniform(0.0005, 0.004) * noise  # read noise
        n = _randn(_seed(rng), tuple(y.shape))
        y = y + n * ((np.float32(k) * y.clip(0, None) + np.float32(r * r)) ** 0.5)
    y = y.clip(0.0, 1.0)
    if auto is None:
        auto = rng.random() < cfg["p_light_auto"]
    if auto:  # auto exposure: bright paper back to 60..95% (linear), noise scaled with it
        if _GPU:
            p = float(_GPU["torch"].quantile(y.mean(2).reshape(-1), 0.99))
        else:
            p = float(np.percentile(y.mean(axis=2), 99))
        y = (y * np.float32(rng.uniform(0.6, 0.95) ** 2.2 / max(p, 1e-4))).clip(0.0, 1.0)
    if _GPU:  # the gamma by table
        out = _host(_GPU["from_lin"][(y * 65535.0).long()])
    else:
        out = _FROM_LINEAR[(y * 65535.0).astype(np.int32)]
    if rng.random() < 0.4:  # phone noise reduction smears fine lines
        out = cv2.GaussianBlur(out, (0, 0), rng.uniform(0.5, 1.2))
    if rng.random() < 0.7:
        out = _jpeg(out, rng, 50, 90)
    return out


# fixed levels for the robustness curve (evaluation: same test drawings, increasingly bad light; field/shadow/tint
# off so that only the exposure changes; noise on at the middle level, seeded per image)
LIGHT_LEVELS = {
    "ev0": dict(ev=0.0, auto=False),
    "ev-2": dict(ev=-2.0, auto=False),
    "ev-3": dict(ev=-3.0, auto=False),
    "ev-4": dict(ev=-4.0, auto=False),
    "ev-5": dict(ev=-5.0, auto=False),
    "ev-4_auto": dict(ev=-4.0, auto=True),
    "ev-5_auto": dict(ev=-5.0, auto=True),
    "ev+1": dict(ev=1.0, auto=False),
}


def light_level(img, level, seed=0):
    """deterministic 'bad light' version of img for evaluation (see LIGHT_LEVELS)."""
    rng = np.random.default_rng(seed)
    return camera_light(img, rng, DEFAULTS, field=False, shadow=False, tint=False, **LIGHT_LEVELS[level])


class Augment:
    def __init__(self, cfg=None):
        self.cfg = dict(DEFAULTS) if cfg is None else {**DEFAULTS, **cfg}
        self._seed_rng = None if self.cfg["seed"] is None else np.random.default_rng(self.cfg["seed"])

    @classmethod
    def from_json(cls, path):
        return cls(load_config(path))

    def _rng(self):
        if self._seed_rng is None:
            return np.random.default_rng()
        return np.random.default_rng(int(self._seed_rng.integers(2 ** 63)))

    def augment(self, image, masks):
        """
        image: HxWx3 uint8 RGB; masks: NxHxW (any dtype, >0 == object).
        -> image uint8, masks float32 {0,1} (only kept), keep_idx int64, boxes float32 [N',4] normalized
           [ymin,xmin,ymax,xmax], area float32 (mask pixels)
        """
        rng = self._rng()
        cfg = self.cfg
        img = np.asarray(image, np.uint8)
        if cfg["gray"]:
            img = _gray3(img)
        m = (np.asarray(masks) > 0).astype(np.uint8)
        n_in = m.shape[0]
        # docs/adr/0008: the plan as drawn -- upright, no geometry, no dirt, no noise. Without it ~6% of the images
        # came out clean; most real drawings are. No random draw while p_clean is 0 (as up to v37w1 e040)
        if cfg["p_clean"] and rng.random() < cfg["p_clean"]:
            keep, boxes, area = boxes_from_masks(m, 0, 0)
            return np.ascontiguousarray(img, np.uint8), m[keep], keep, boxes, area
        for attempt in range(4):
            img2, m2 = geometry(img, m, rng, cfg)
            keep, boxes, area = boxes_from_masks(m2, cfg["min_area_px"], cfg["min_side_px"])
            if n_in == 0 or len(keep) > 0:
                break
        else:  # every instance vanished 4 times in a row (scaled-out tiny plan): keep the original geometry
            img2, m2 = img, m
            keep, boxes, area = boxes_from_masks(m2, 0, 0)
        occupied = m2[keep].any(0) if len(keep) else np.zeros(img2.shape[:2], bool)
        if rng.random() < cfg["p_badge"]:
            img2 = badges(img2, occupied, rng)
        if cfg["p_dust"] and rng.random() < cfg["p_dust"]:  # no random draw while p_dust is 0 (as up to v41)
            img2 = dust(img2, occupied, rng)
        if rng.random() < cfg["p_watermark"]:
            img2 = watermark(img2, rng, cfg["wm_over"])
        if rng.random() < cfg["p_rescale"]:
            img2 = rescale_roundtrip(img2, rng, cfg)
        img2 = scan_noise(img2, rng, cfg)
        if cfg["gray"]:
            img2 = _gray3(img2)  # the light tint is colour
        # masks stay uint8: float32 here was 4 MB per object in every worker (v31: MemoryError at 25 objects)
        return (np.ascontiguousarray(img2, np.uint8), m2[keep], keep, boxes, area)

    def augment_polys(self, image, polys):
        """augment() for objects given as polygons (docs/adr/0012, tools/training/augmentation/augment_set.py): the same steps and draws,
        the geometry moves the points (geometry_polys()), no mask stack is made.
        image: HxWx3 uint8 RGB; polys: per object a list of Kx2 float arrays (x, y in pixels).
        -> image uint8, polys of the kept objects, keep_idx int64, boxes float32 normalized [ymin,xmin,ymax,xmax],
           area float32 (pixels of the mask drawn from the polygon)"""
        rng = self._rng()
        cfg = self.cfg
        img = np.asarray(image, np.uint8)
        if cfg["gray"]:
            img = _gray3(img)
        polys = [[np.asarray(r, np.float64).reshape(-1, 2) for r in rings] for rings in polys]
        n_in = len(polys)
        h, w = img.shape[:2]
        self.clean = bool(cfg["p_clean"]) and rng.random() < cfg["p_clean"]  # read by tools/training/augmentation/augment_set.py (ADR 0040)
        if self.clean:
            keep, boxes, area = boxes_from_polys(polys, h, w, 0, 0)
            return np.ascontiguousarray(img, np.uint8), [polys[i] for i in keep], keep, boxes, area
        # a spoiled scene none of whose steps fired stays as it came out, no dice again (the author, 2026-12-23)
        return self._spoil_polys(img, polys, n_in, rng, cfg)

    def _spoil_polys(self, img, polys, n_in, rng, cfg):
        """augment_polys()'s steps after the clean coin, once"""
        h, w = img.shape[:2]
        for attempt in range(4):
            img2, p2 = geometry_polys(img, polys, rng, cfg)
            h2, w2 = img2.shape[:2]
            keep, boxes, area = boxes_from_polys(p2, h2, w2, cfg["min_area_px"], cfg["min_side_px"])
            if n_in == 0 or len(keep) > 0:
                break
        else:
            img2, p2, (h2, w2) = img, polys, (h, w)
            keep, boxes, area = boxes_from_polys(p2, h2, w2, 0, 0)
        p2 = [p2[i] for i in keep]
        if cfg["p_shear"] and rng.random() < cfg["p_shear"]:  # S2b; no random number drawn when off
            img2, p2 = shear_polys(img2, p2, rng, cfg)
            h2, w2 = img2.shape[:2]
            k2, boxes, area = boxes_from_polys(p2, h2, w2, cfg["min_area_px"], cfg["min_side_px"])
            p2, keep = [p2[int(j)] for j in k2], np.asarray(keep)[k2]
        if cfg["p_persp"] and rng.random() < cfg["p_persp"]:  # S2c; no random number drawn when off
            img2, p2 = persp_polys(img2, p2, rng, cfg)
            h2, w2 = img2.shape[:2]
            k2, boxes, area = boxes_from_polys(p2, h2, w2, cfg["min_area_px"], cfg["min_side_px"])
            p2, keep = [p2[int(j)] for j in k2], np.asarray(keep)[k2]
        occupied = occupied_by(p2, h2, w2)
        if rng.random() < cfg["p_badge"]:
            img2 = badges(img2, occupied, rng)
        if cfg["p_dust"] and rng.random() < cfg["p_dust"]:
            img2 = dust(img2, occupied, rng)
        if rng.random() < cfg["p_watermark"]:
            img2 = watermark(img2, rng, cfg["wm_over"])
        if rng.random() < cfg["p_rescale"]:
            img2 = rescale_roundtrip(img2, rng, cfg)
        img2 = scan_noise(img2, rng, cfg)
        if cfg["gray"]:
            img2 = _gray3(img2)
        return np.ascontiguousarray(img2, np.uint8), p2, keep, boxes, area
