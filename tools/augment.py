"""
=== panedrone: training augmentation for floor plans. numpy + OpenCV only (no imgaug / albumentations).

Order (Augment.augment):
  0. with p_clean the image is returned as drawn, grey, nothing else done (docs/adr/0019);
  1. grey input;
  2. GEOMETRY: always Rot90(0..3) + Fliplr(0.5) (all 8 orientations, lossless); with p_affine ONE OF
       scale 0.65..1.4, rotate +-180, translate +-4%             (arbitrary angle: tilted walls; rot_any_share of
                                                                  the affine draws)
     or, the rest split equally,
       scale 0.65..1.4, rotate +-5, shear +-4, translate +-4%   (slightly tilted scan / photo)
       scale x/y 0.8..1.25 separately, rotate +-3, translate     (mild stretching)
     image bilinear, white corners; masks nearest. Tiny leftovers (area < min_area_px or a bbox side < min_side_px)
     are dropped and the boxes are recomputed from the masks;
  3. RESCALE round trip (p_rescale): down to a random longest side with a random interpolation (AREA / LINEAR /
     CUBIC / LANCZOS4 / NEAREST) and back -- thin dashes and hatching get the aliasing that real downscaled
     requests have; masks untouched;
  3b. BADGES (p_badge): dark filled circles / boxes with a white number (room areas) where no labelled object is;
     WATERMARK (p_watermark): a big grey site name / logo rings, once or tiled, at an angle, under the lines
     (darken; dark grey ones always), over them (semi-transparent light grey), or white and nearly transparent over
     everything (seen only where it lightens black walls, as on listing sites); not annotated;
  4. SCAN / PHOTO noise in random order: grey paper (p_paper), camera in bad light (p_light), blur, Gaussian noise, salt and pepper, JPEG;
  5. grey again (the light tint is colour).

Entry point: Augment.augment(image, masks) -> (image, masks, keep_idx, boxes, area). Parameters: DEFAULTS, overridden
by a JSON file (tools/augment.json).
"""
import json

import cv2
import numpy as np

DEFAULTS = {
    "p_clean": 0.0,  # docs/adr/0019: share of images left exactly as drawn (all the steps below skipped)
    "p_affine": 0.85,
    # share of the affine draws that turn the whole plan by an arbitrary angle (1/3 up to v24; real plans are
    # drawn along the axes, so v25 keeps it small, see docs/adr/0005)
    "rot_any_share": 1 / 3,
    "min_area_px": 16,  # drop leftovers after geometry
    "min_side_px": 2,
    "p_light": 0.4,  # camera in bad light
    "light_ev": [-5.0, 1.0],  # stops: 2^-5 == 3% of the light (near darkness) .. +1 (light-grey walls fade)
    "light_min_contrast": 15,  # grey levels p90-p2 after the effect; below -> retry with half the exposure change
    "p_light_auto": 0.5,  # phone auto-brightening after a dark shot: amplifies the sensor noise
    "p_light_shadow": 0.3,  # soft cast shadow (hand / phone / lamp shade)
    "p_light_tint": 0.6,  # warm / cool / fluorescent light colour
    # grey paper (docs/adr/0015): a flat scan / photocopy whose paper is mid-grey and whose ink is only somewhat
    # darker -- no noise, no shadows, unlike the camera in bad light (tools/augment.json turns it on)
    "p_paper": 0.0,
    "paper_tone": [90, 200],  # grey level of the paper
    "paper_ink": [0.0, 0.5],  # grey level of black ink, x the paper tone (the scan that started it: 0.45)
    "p_rescale": 0.5,
    "rescale_side": [0.7, 0.95],  # x the image's own longest side
    "p_watermark": 0.0,  # light-grey site name / logo over the plan (tools/augment.json turns it on)
    "p_badge": 0.0,  # dark filled badges with a white number (room areas) away from the labelled objects
    "gray": True,
    "seed": None,  # None == fresh entropy per call
}

_TRANSLATE = 0.04
_SCALE = (0.65, 1.4)
_SCALE_ANISO = (0.8, 1.25)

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


def watermark(img, rng):
    """a light-grey site name and / or logo rings, big once or small tiled, at an angle; under the lines (darken) or
    over them (semi-transparent, the walls stay dark)"""
    h, w = img.shape[:2]
    S = max(h, w)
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

    if tile:
        step_x, step_y = target * rng.uniform(1.4, 2.0), th * scale * rng.uniform(4, 8)
        for j, y in enumerate(np.arange(0, 2 * S, step_y)):
            for x in np.arange((j % 2) * step_x / 2, 2 * S, step_x):
                stamp(x, y)
    else:
        stamp(S + rng.uniform(-0.25, 0.25) * w, S + rng.uniform(-0.25, 0.25) * h)
    ang = rng.choice([0.0, rng.uniform(-45, 45)]) if not tile else rng.uniform(-45, 45)
    m = cv2.getRotationMatrix2D((S, S), float(ang), 1.0)
    layer = cv2.warpAffine(layer, m, (2 * S, 2 * S))
    y0, x0 = S - h // 2, S - w // 2
    a = layer[y0:y0 + h, x0:x0 + w].astype(np.float32)[..., None] / 255.0
    if rng.random() < 0.5:
        a = cv2.GaussianBlur(a, (0, 0), rng.uniform(0.5, 2.0))[..., None]
    f = img.astype(np.float32)
    mode = rng.random()
    if mode < 0.35:  # white, nearly transparent, laid over: invisible on the paper, lightens black walls 0 -> 10..60
        k = rng.uniform(0.04, 0.25)
        return np.clip(f * (1 - a * k) + rng.uniform(235, 255) * a * k, 0, 255).astype(np.uint8)
    hard = mode < 0.55  # a dark mark: grey 90..170, always under the lines (the lines stay black)
    grey = rng.uniform(90, 170) if hard else rng.uniform(170, 240)
    if hard or rng.random() < 0.7:  # printed under the drawing: only the paper gets grey
        out = np.minimum(f, f * (1 - a) + grey * a)
    else:  # laid over: semi-transparent
        k = rng.uniform(0.25, 0.6)
        out = f * (1 - a * k) + grey * a * k
    return np.clip(out, 0, 255).astype(np.uint8)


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
    k = int(rng.integers(4))
    if k:
        img = np.rot90(img, k)
        masks = np.rot90(masks, k, axes=(1, 2))
    if rng.random() < 0.5:
        img = img[:, ::-1]
        masks = masks[:, :, ::-1]
    img = np.ascontiguousarray(img)
    masks = np.ascontiguousarray(masks)
    if rng.random() < cfg["p_affine"]:
        h, w = img.shape[:2]
        tx, ty = rng.uniform(-_TRANSLATE, _TRANSLATE, 2)
        kind = 2 if rng.random() < cfg["rot_any_share"] else int(rng.integers(2))
        if kind == 0:  # slightly tilted scan / photo
            s = rng.uniform(*_SCALE)
            m = _affine_matrix(h, w, s, s, rng.uniform(-5, 5), rng.uniform(-4, 4), tx, ty)
        elif kind == 1:  # mild stretching
            sx, sy = rng.uniform(*_SCALE_ANISO, 2)
            m = _affine_matrix(h, w, sx, sy, rng.uniform(-3, 3), 0.0, tx, ty)
        else:  # arbitrary angle
            s = rng.uniform(*_SCALE)
            m = _affine_matrix(h, w, s, s, rng.uniform(-180, 180), 0.0, tx, ty)
        img = cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                             borderValue=(255, 255, 255))
        masks = _warp_masks(masks, m, w, h)
    return img, masks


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


def scan_noise(img, rng, cfg):
    """in random order: grey paper (p_paper), camera light (p_light), Gaussian blur 0..0.8 (0.2), Gaussian noise 0..8 (0.2),
    salt and pepper 0..1% (0.15), JPEG 50..90 (0.2)."""
    def blur(x):
        s = rng.uniform(0.0, 0.8)
        return cv2.GaussianBlur(x, (0, 0), s) if s > 0.05 else x

    def noise(x):
        return np.clip(x + rng.normal(0, rng.uniform(0, 8), x.shape), 0, 255).astype(np.uint8)

    def salt_pepper(x):
        p = rng.uniform(0.0, 0.01)
        hit = rng.random(x.shape) < p
        return np.where(hit, (rng.random(x.shape) < 0.5).astype(np.uint8) * 255, x).astype(np.uint8)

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


def grey_paper(img, rng, cfg=None):
    """white paper -> an even grey of paper_tone, black ink -> paper_ink x that tone, everything between in
    proportion; a slow gradient of up to +-8% across the sheet. The lines keep at least light_min_contrast."""
    cfg = cfg or DEFAULTS
    tone = rng.uniform(*cfg["paper_tone"])
    ink = min(tone * rng.uniform(*cfg["paper_ink"]), tone - 2.0 * cfg["light_min_contrast"])
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = rng.uniform(0, 2 * np.pi)
    f = 1.0 + rng.uniform(0.0, 0.16) * ((xx / w - 0.5) * np.cos(a) + (yy / h - 0.5) * np.sin(a))
    if img.ndim == 3:
        f = f[..., None]
    out = (ink + (tone - ink) * img.astype(np.float32) / 255.0) * f
    return np.clip(out, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------------------------------- camera in bad light

_TINTS = [(1.0, 0.85, 0.62), (1.0, 0.92, 0.78), (0.78, 0.9, 1.0), (0.88, 1.0, 0.86)]  # warm, soft warm, cool, fluo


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

        def _contrast(im):
            g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
            return float(np.percentile(g, 90) - np.percentile(g, 2))

        need = cfg["light_min_contrast"]
        c0 = _contrast(img)
        for _ in range(3):
            out = camera_light(img, rng, cfg, ev, auto, field, shadow, tint, noise)
            c = _contrast(out)
            # darkness: absolute floor only (near-darkness is the point); overexposure: keep >= 35% of the
            # original line contrast, otherwise light-grey walls vanish while their labels stay
            if c >= need and (ev <= 0 or c >= 0.35 * c0):
                return out
            ev /= 2.0
        return img  # lines would vanish: skip the effect rather than train on invisible walls
    x = (img.astype(np.float32) / 255.0) ** 2.2
    x = 0.03 + 0.97 * x
    h, w = x.shape[:2]
    f = np.ones((h, w), np.float32)
    if field is None:
        field = True
    if field:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        a = rng.uniform(0, 2 * np.pi)
        f *= 2.0 ** (rng.uniform(0.0, 1.2) * ((xx / w - 0.5) * np.cos(a) + (yy / h - 0.5) * np.sin(a)) * 2)
        for _ in range(int(rng.integers(0, 3))):  # lamp hot spots
            cx, cy, s = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(0.15, 0.5) * max(h, w)
            f *= 1.0 + rng.uniform(0.3, 1.5) * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * s * s))
        f /= f.max()  # the brightest spot gets exactly 2^ev: hot spots / gradient only darken the rest
    if shadow is None:
        shadow = rng.random() < cfg["p_light_shadow"]
    if shadow:
        m = np.zeros((h, w), np.uint8)
        c = rng.uniform(0, 1, 2) * (w, h)
        pts = [c + rng.uniform(0.2, 0.7) * max(h, w) * np.array([np.cos(t), np.sin(t)])
               for t in np.sort(rng.uniform(0, 2 * np.pi, int(rng.integers(3, 7))))]
        cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
        m = cv2.GaussianBlur(m, (0, 0), rng.uniform(8, 40)).astype(np.float32) / 255.0
        f *= 1.0 - rng.uniform(0.3, 0.75) * m
    y = x * (2.0 ** ev) * f[..., None]
    if tint is None:
        tint = rng.random() < cfg["p_light_tint"]
    if tint:
        t = np.asarray(_TINTS[int(rng.integers(len(_TINTS)))], np.float32) * rng.uniform(0.95, 1.05, 3)
        y = y * t.astype(np.float32)[None, None, :]
    y = y + rng.uniform(0.0, 0.08) * float(y.mean())  # veiling glare: blacks turn grey
    if noise:
        k = rng.uniform(0.0005, 0.004) * noise  # shot noise: variance ~ k * signal
        r = rng.uniform(0.0005, 0.004) * noise  # read noise
        y = y + rng.normal(0.0, 1.0, y.shape).astype(np.float32) * np.sqrt(k * np.clip(y, 0, None) + r * r)
    y = np.clip(y, 0.0, 1.0)
    if auto is None:
        auto = rng.random() < cfg["p_light_auto"]
    if auto:  # auto exposure: bright paper back to 60..95% (linear), noise scaled with it
        p = float(np.percentile(y.mean(axis=2), 99))
        y = np.clip(y * (rng.uniform(0.6, 0.95) ** 2.2 / max(p, 1e-4)), 0.0, 1.0)
    out = (np.clip(y, 0, 1) ** (1 / 2.2) * 255.0).astype(np.uint8)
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
        # docs/adr/0019: the plan as drawn -- upright, no geometry, no dirt, no noise. Without it ~6% of the images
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
        if rng.random() < cfg["p_badge"]:
            img2 = badges(img2, m2[keep].any(0) if len(keep) else np.zeros(img2.shape[:2], bool), rng)
        if rng.random() < cfg["p_watermark"]:
            img2 = watermark(img2, rng)
        if rng.random() < cfg["p_rescale"]:
            img2 = rescale_roundtrip(img2, rng, cfg)
        img2 = scan_noise(img2, rng, cfg)
        if cfg["gray"]:
            img2 = _gray3(img2)  # the light tint is colour
        # masks stay uint8: float32 here was 4 MB per object in every worker (v31: MemoryError at 25 objects)
        return (np.ascontiguousarray(img2, np.uint8), m2[keep], keep, boxes, area)
