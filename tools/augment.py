"""
=== panedrone: training augmentation for floor plans. numpy + OpenCV only (no imgaug / albumentations).

Order (Augment.augment_polys):
  0. with p_clean the image is returned as drawn, grey, nothing else done (docs/adr/0008);
  1. grey input;
  2. no geometry (withdrawn 2026-12-12, docs/adr/0008 S2): the sheet and its objects stay where they are. What
     stays of it: in a spoiled scene an object of under min_area_px pixels or under min_side_px on a side is not
     labelled; the boxes are those of the masks the polygons draw;
  3. BADGES (p_badge): dark filled circles / boxes with a white number (room areas) where no labelled object is;
     WATERMARK (p_watermark): a big grey site name / logo rings, once or tiled, at an angle, under the lines
     (darken; dark grey ones always), over them (semi-transparent light grey), or white and nearly transparent over
     everything (seen only where it lightens black walls, as on listing sites); not annotated;
  3b. DUST (p_dust, docs/adr/0009): specks, crumbs, hairs and tiny open marks (squares, circles, crosses) away from
     the labelled objects, scattered or in clusters; not annotated. Filled bits are at most 3 px (a filled square
     of 5 px and more is a pillar, a wall: docs/adr/0006 R16); anything bigger is drawn open (pillars never are);
  4. SCAN / PHOTO noise in random order: grey paper (p_paper), camera in bad light (p_light), blur, Gaussian noise, salt and pepper, JPEG;
  5. grey again (the light tint is colour).

Entry point: Augment.augment_polys(image, polys) -> (image, polys, keep_idx, boxes, area): the objects are polygons,
no mask stack is made (docs/adr/0012; called by the pass, tools/draw_scenes.py). Parameters: DEFAULTS, overridden
by a JSON file (tools/augment.json). What the steps do and the recipe are decided by docs/adr/0008 (a living
document); this file and tools/augment.json reproduce it -- the ADR is changed first.
"""
import json

import cv2
import numpy as np

DEFAULTS = {
    "p_clean": 0.0,  # docs/adr/0008: share of images left exactly as drawn (all the steps below skipped)
    # docs/adr/0008 S2, what stays of it: in a spoiled scene an object smaller than this is not labelled
    "min_area_px": 16,
    "min_side_px": 2,
    "p_light": 0.4,  # camera in bad light
    "light_ev": [-5.0, 1.0],  # stops: 2^-5 == 3% of the light (near darkness) .. +1 (light-grey walls fade)
    "light_min_contrast": 15,  # grey levels p90-p2 after the effect; below -> retry with half the exposure change
    "p_light_auto": 0.5,  # phone auto-brightening after a dark shot: amplifies the sensor noise
    "p_light_shadow": 0.3,  # soft cast shadow (hand / phone / lamp shade)
    "p_light_tint": 0.6,  # warm / cool / fluorescent light colour
    # grey paper (docs/adr/0008): a flat scan / photocopy whose paper is mid-grey and whose ink is only somewhat
    # darker -- no noise, no shadows, unlike the camera in bad light (tools/augment.json turns it on)
    "p_paper": 0.0,
    "paper_tone": [90, 200],  # grey level of the paper
    "paper_ink": [0.0, 0.5],  # grey level of black ink, x the paper tone (the scan that started it: 0.45)
    "p_watermark": 0.0,  # light-grey site name / logo over the plan (tools/augment.json turns it on)
    "wm_over": 0.485,  # docs/adr/0008 S3: share of watermarks laid over the lines (they lighten the walls)
    "p_badge": 0.0,  # dark filled badges with a white number (room areas) away from the labelled objects
    "p_dust": 0.0,  # docs/adr/0009: specks, crumbs, hairs, tiny open marks away from the labelled objects
    "seed": None,  # None == fresh entropy per call
}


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


# -------------------------------------------------------------------------------------------------------- the objects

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
    """-> keep_idx (int64), boxes normalized [ymin, xmin, ymax, xmax] (float32), area px (float32) of the objects
    kept: each drawn once in a crop of its box, dropped under min_area px or min_side on a side"""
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
    """-> keep_idx (int64), boxes normalized [ymin, xmin, ymax, xmax] (float32), area px (float32) of kept masks
    (the validation scenes, scenes.scene())."""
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


def scan_noise(img, rng, cfg):
    """in random order: grey paper (p_paper), camera light (p_light), Gaussian blur 0..0.8 (0.2), Gaussian noise 0..8 (0.2),
    salt and pepper 0..1% (0.15), JPEG 50..90 (0.2)."""
    def blur(x):
        s = rng.uniform(0.0, 0.8)
        return cv2.GaussianBlur(x, (0, 0), s) if s > 0.05 else x

    def noise(x):
        sd = np.float32(rng.uniform(0, 8))
        return np.clip(x + sd * rng.standard_normal(x.shape, dtype=np.float32), 0, 255).astype(np.uint8)

    def salt_pepper(x):
        p = rng.uniform(0.0, 0.01)
        u = rng.random((2,) + x.shape, dtype=np.float32)  # hit or not, then black or white
        return np.where(u[0] < p, (u[1] < 0.5).astype(np.uint8) * 255, x).astype(np.uint8)

    ops = [(cfg["p_paper"], lambda x: grey_paper(x, rng, cfg)),
           (cfg["p_light"], lambda x: camera_light(x, rng, cfg)), (0.2, blur), (0.2, noise), (0.15, salt_pepper),
           (0.2, lambda x: _jpeg(x, rng, 50, 90))]
    for i in rng.permutation(len(ops)):
        p, f = ops[i]
        if rng.random() < p:
            img = f(img)
    return img


def _gray3(img):
    return cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)


def grey_paper(img, rng, cfg):
    """white paper -> an even grey of paper_tone, black ink -> paper_ink x that tone, everything between in
    proportion; a slow gradient of up to +-8% across the sheet. The lines keep at least light_min_contrast."""
    tone = rng.uniform(*cfg["paper_tone"])
    ink = min(tone * rng.uniform(*cfg["paper_ink"]), tone - 2.0 * cfg["light_min_contrast"])
    h, w = img.shape[:2]
    a = rng.uniform(0, 2 * np.pi)
    s = rng.uniform(0.0, 0.16)
    fy = (s * (np.arange(h, dtype=np.float32) / h - 0.5) * np.sin(a)).astype(np.float32)
    fx = (1.0 + s * (np.arange(w, dtype=np.float32) / w - 0.5) * np.cos(a)).astype(np.float32)
    f = fy[:, None] + fx[None, :]  # the gradient is a sum of a column and a row
    if img.ndim == 3:
        f = f[..., None]
    out = (np.float32(ink) + np.float32(tone - ink) * img.astype(np.float32) / 255.0) * f
    return np.clip(out, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------------------------------- camera in bad light

_TINTS = [(1.0, 0.85, 0.62), (1.0, 0.92, 0.78), (0.78, 0.9, 1.0), (0.88, 1.0, 0.86)]  # warm, soft warm, cool, fluo


# camera_light() in linear light: the sRGB curve and its inverse as tables (the same values, without a power per pixel)
_TO_LINEAR = (0.03 + 0.97 * (np.arange(256, dtype=np.float32) / 255.0) ** 2.2).astype(np.float32)
_FROM_LINEAR = (np.linspace(0.0, 1.0, 65536, dtype=np.float32) ** (1 / 2.2) * 255.0).astype(np.uint8)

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


def camera_light(img, rng, cfg, ev=None):
    """
    Photo of a printed plan in bad light, simulated in LINEAR light (sRGB ~ gamma 2.2):
      ink is not pure black (3% reflectance) -> exposure 2^ev -> illumination field (gradient, lamp spots) ->
      soft cast shadow -> light colour -> veiling glare -> sensor noise (shot ~ sqrt(signal) + read noise,
      per channel == chroma noise) -> clipping (overexposure) -> optional phone auto-brightening (scales signal
      AND noise) -> gamma -> sometimes noise-reduction smear -> JPEG.
    Geometry is untouched. ev None: the exposure is drawn here and halved (up to three tries) until the lines keep
    their contrast; ev given: one try at that exposure.
    """
    if ev is None:  # never let the lines vanish (labels would then point at nothing)
        lo, hi = cfg["light_ev"]
        ev = rng.uniform(lo, 0.0) if rng.random() < 0.75 else rng.uniform(0.0, hi)

        def _contrast(im):
            p90, p2 = _percentile_u8(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY), (90, 2))
            return float(p90 - p2)

        need = cfg["light_min_contrast"]
        c0 = _contrast(img)
        for _ in range(3):
            out = camera_light(img, rng, cfg, ev)
            c = _contrast(out)
            # darkness: absolute floor only (near-darkness is the point); overexposure: keep >= 35% of the
            # original line contrast, otherwise light-grey walls vanish while their labels stay
            if c >= need and (ev <= 0 or c >= 0.35 * c0):
                return out
            ev /= 2.0
        return img  # lines would vanish: skip the effect rather than train on invisible walls
    x = _TO_LINEAR[img]  # ink: 0.03 + 0.97 * (v / 255) ** 2.2
    h, w = x.shape[:2]
    # the illumination f, HxW: every term is separable in x and y -- two 1-D vectors and their outer product
    xs, ys = np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)
    a = rng.uniform(0, 2 * np.pi)
    g = rng.uniform(0.0, 1.2) * 2
    fy, fx = 2.0 ** (g * (ys / h - 0.5) * np.sin(a)), 2.0 ** (g * (xs / w - 0.5) * np.cos(a))
    f = fy.astype(np.float32)[:, None] * fx.astype(np.float32)[None, :]
    for _ in range(int(rng.integers(0, 3))):  # lamp hot spots
        cx, cy, s = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(0.15, 0.5) * max(h, w)
        sy = np.exp(-(ys - cy) ** 2 / (2 * s * s)).astype(np.float32)
        sx = np.exp(-(xs - cx) ** 2 / (2 * s * s)).astype(np.float32)
        f = f * (1.0 + np.float32(rng.uniform(0.3, 1.5)) * (sy[:, None] * sx[None, :]))
    f = f / f.max()  # the brightest spot gets exactly 2^ev: hot spots / gradient only darken the rest
    if rng.random() < cfg["p_light_shadow"]:
        m = np.zeros((h, w), np.uint8)
        c = rng.uniform(0, 1, 2) * (w, h)
        pts = [c + rng.uniform(0.2, 0.7) * max(h, w) * np.array([np.cos(t), np.sin(t)])
               for t in np.sort(rng.uniform(0, 2 * np.pi, int(rng.integers(3, 7))))]
        cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
        m = cv2.GaussianBlur(m, (0, 0), rng.uniform(8, 40)).astype(np.float32) / 255.0
        f = f * (1.0 - np.float32(rng.uniform(0.3, 0.75)) * m)
    y = x * np.float32(2.0 ** ev) * f[..., None]
    if rng.random() < cfg["p_light_tint"]:
        t = np.asarray(_TINTS[int(rng.integers(len(_TINTS)))], np.float32) * rng.uniform(0.95, 1.05, 3)
        y = y * t.astype(np.float32)[None, None, :]
    y = y + np.float32(rng.uniform(0.0, 0.08) * float(y.mean()))  # veiling glare: blacks turn grey
    k = rng.uniform(0.0005, 0.004)  # shot noise: variance ~ k * signal
    r = rng.uniform(0.0005, 0.004)  # read noise
    n = rng.standard_normal(y.shape, dtype=np.float32)
    y = y + n * ((np.float32(k) * y.clip(0, None) + np.float32(r * r)) ** 0.5)
    y = y.clip(0.0, 1.0)
    if rng.random() < cfg["p_light_auto"]:  # auto exposure: bright paper back to 60..95% (linear), noise with it
        p = float(np.percentile(y.mean(axis=2), 99))
        y = (y * np.float32(rng.uniform(0.6, 0.95) ** 2.2 / max(p, 1e-4))).clip(0.0, 1.0)
    out = _FROM_LINEAR[(y * 65535.0).astype(np.int32)]  # the gamma by table
    if rng.random() < 0.4:  # phone noise reduction smears fine lines
        out = cv2.GaussianBlur(out, (0, 0), rng.uniform(0.5, 1.2))
    if rng.random() < 0.7:
        out = _jpeg(out, rng, 50, 90)
    return out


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

    def augment_polys(self, image, polys):
        """one scene (docs/adr/0008 S0-S6; called by tools/draw_scenes.py). Nothing is moved: the objects come back
        as they came, without the ones too small for a spoiled scene (docs/adr/0008 S2).
        image: HxWx3 uint8 RGB; polys: per object a list of Kx2 float arrays (x, y in pixels).
        -> image uint8 grey (three equal channels), polys of the kept objects, keep_idx int64, boxes float32
           normalized [ymin,xmin,ymax,xmax], area float32 (pixels of the mask drawn from the polygon)"""
        rng = self._rng()
        cfg = self.cfg
        img = _gray3(np.asarray(image, np.uint8))
        polys = [[np.asarray(r, np.float64).reshape(-1, 2) for r in rings] for rings in polys]
        h, w = img.shape[:2]
        # docs/adr/0008: the plan as drawn -- no dirt, no noise. Without it ~6% of the images came out clean; most
        # real drawings are. No random draw while p_clean is 0
        if cfg["p_clean"] and rng.random() < cfg["p_clean"]:
            keep, boxes, area = boxes_from_polys(polys, h, w, 0, 0)
            return np.ascontiguousarray(img, np.uint8), [polys[i] for i in keep], keep, boxes, area
        keep, boxes, area = boxes_from_polys(polys, h, w, cfg["min_area_px"], cfg["min_side_px"])
        if polys and not len(keep):  # every object is that small: all of them stay
            keep, boxes, area = boxes_from_polys(polys, h, w, 0, 0)
        polys = [polys[i] for i in keep]
        occupied = occupied_by(polys, h, w)
        if rng.random() < cfg["p_badge"]:
            img = badges(img, occupied, rng)
        if cfg["p_dust"] and rng.random() < cfg["p_dust"]:  # no random draw while p_dust is 0
            img = dust(img, occupied, rng)
        if rng.random() < cfg["p_watermark"]:
            img = watermark(img, rng, cfg["wm_over"])
        img = _gray3(scan_noise(img, rng, cfg))  # grey again: the light tint is colour
        return np.ascontiguousarray(img, np.uint8), polys, keep, boxes, area
