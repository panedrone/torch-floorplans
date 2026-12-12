"""
=== panedrone: part of the synthetic plan generator (tools/synth_plans.py) -- junk: line art from outside the plans.

Not a module of its own: tools/synth_plans.py runs every part of tools/synth/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did. What is drawn and how often is decided by
docs/specs/simulator/spec_simulator_junk.md (ADR 0023); the constants here mirror its recipe.
"""
# flake8: noqa: F821

# ADR 0023: the symbol, icon and script fonts the junk is cut from -- a file name and the code points tried in it
JUNK_FONTS = (
    (r"^webdings\.ttf$", ((0xF021, 0xF0FF),)),
    (r"^wingding\.ttf$", ((0xF021, 0xF0FF),)),
    (r"^symbol\.ttf$", ((0xF021, 0xF0FF),)),
    (r"^marlett\.ttf$", ((0xF021, 0xF07A),)),
    (r"^segmdl2\.ttf$", ((0xE700, 0xF8B3),)),
    (r"^seguisym\.ttf$", ((0x2190, 0x23FF), (0x2460, 0x27BF), (0x2900, 0x2BFF), (0x1F300, 0x1F64F))),
    (r"^msyh\.ttc$", ((0x4E00, 0x9FFF),)),
    (r"^malgun\.ttf$", ((0xAC00, 0xD7A3),)),
    (r"^nirmala\.ttc$", ((0x0900, 0x0DFF),)),
    (r"^ebrima\.ttf$", ((0x1200, 0x137F),)),
    (r"^gadugi\.ttf$", ((0x13A0, 0x13F4),)),
    (r"^seguihis\.ttf$", ((0x16A0, 0x16F0),)),
    (r"^javatext\.ttf$", ((0xA980, 0xA9DF),)),
    (r"^dejavusans\.ttf$", ((0x2190, 0x23FF), (0x2500, 0x27BF))),  # Linux
)
CHAOS = False  # ADR 0023: the chaos mode (--chaos of synth_plans, draw_scenes, build_run): junk and photographs
# instead of the furniture and the look-alikes; a mode the author switches, not the generator's own decision


def set_chaos(on):
    """the mode of this process (a pool's worker gets it as its initializer)"""
    global CHAOS
    CHAOS = bool(on)


P_JUNK = 0.9  # the junk's spec: plans with junk
JUNK_N = (0, 60)  # pieces a plan
JUNK_SIZE = (0.01, 0.2)  # a piece's height, of the sheet
JUNK_INK = (0, 220)  # a piece's ink
JUNK_TRIES = 8  # places tried for a piece before it is left out

_JUNK_FILES = None


def junk_files():
    """the fonts of JUNK_FONTS found on the machine, with their code points: [(path, ranges)]"""
    global _JUNK_FILES
    if _JUNK_FILES is None:
        found = {}
        for d in FONT_DIRS:
            if d and os.path.isdir(d):
                for root, _, files in os.walk(d):
                    for f in files:
                        for pat, ranges in JUNK_FONTS:
                            if re.search(pat, f, re.I) and pat not in found:
                                found[pat] = (os.path.join(root, f), ranges)
        _JUNK_FILES = [found[p] for p, _ in JUNK_FONTS if p in found] if Image is not None else []  # no Pillow: none
    return _JUNK_FILES


_GLYPH_PX = 128  # a glyph is rendered this high once, then scaled to its piece


_JUNK_FACES = {}


def _glyph(path, cp):
    """the glyph of code point cp of the font at path, _GLYPH_PX high: an ink mask 0..1 cropped to its ink, None for
    no ink or the font's box of a missing character"""
    if path not in _JUNK_FACES:
        font = ImageFont.truetype(path, _GLYPH_PX)
        _JUNK_FACES[path] = (font, None)
        _JUNK_FACES[path] = (font, _glyph_ink(font, 0x10FFFD))
    font, box = _JUNK_FACES[path]
    m = _glyph_ink(font, cp)
    if m.max() < 0.5 or (box is not None and m.shape == box.shape and np.array_equal(m, box)):
        return None
    ys, xs = np.nonzero(m > 0.05)
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def _glyph_ink(font, cp):
    """the ink of one character on a canvas of its own, 0..1"""
    im = Image.new("L", (3 * _GLYPH_PX, 3 * _GLYPH_PX), 0)
    ImageDraw.Draw(im).text((_GLYPH_PX // 2, _GLYPH_PX // 2), chr(cp), fill=255, font=font)
    return np.asarray(im, np.float32) / 255.0


def junk(img, walls, rnd):
    """the junk's spec (ADR 0023): JUNK_N glyphs of the fonts of JUNK_FONTS, any size, angle and ink, at random places
    of the sheet; the one law: none covers a labelled object or a pixel next to it (JUNK_TRIES places, then left out)"""
    files = junk_files()
    if not files:
        return
    taken = np.zeros(img.shape, np.uint8)
    for kind, pp, _ in annotate(walls):
        cv2.fillPoly(taken, [ipoly(pp)], 1, cv2.LINE_8)
    taken = cv2.dilate(taken, np.ones((3, 3), np.uint8)) > 0
    lay = np.full_like(img, 255)
    for _ in range(rnd.randint(*JUNK_N)):
        path, ranges = rnd.choice(files)
        lo, hi = rnd.choice(ranges)
        m = _glyph(path, rnd.randint(lo, hi))
        if m is None:
            continue
        k = rnd.uniform(*JUNK_SIZE) * min(img.shape) / m.shape[0]
        m = cv2.resize(m, (max(1, round(m.shape[1] * k)), max(1, round(m.shape[0] * k))), interpolation=cv2.INTER_AREA)
        h, w = m.shape
        d = int(math.ceil(math.hypot(h, w))) + 2
        R = cv2.getRotationMatrix2D((w / 2, h / 2), rnd.uniform(0, 360), 1.0)
        R[:, 2] += (d - w) / 2, (d - h) / 2
        m = cv2.warpAffine(m, R, (d, d), flags=cv2.INTER_LINEAR)
        H, W = img.shape
        if d >= min(H, W):
            continue
        ink = rnd.randint(*JUNK_INK)
        for _ in range(JUNK_TRIES):
            x, y = rnd.randint(0, W - d), rnd.randint(0, H - d)
            if not (taken[y:y + d, x:x + d] & (m > 0)).any():  # every pixel it darkens, its faint rim too
                piece = 255 - (255 - ink) * m
                np.minimum(lay[y:y + d, x:x + d], piece.astype(np.uint8), out=lay[y:y + d, x:x + d])
                break
    np.minimum(img, lay, out=img)


# ADR 0023 (amended the same day): the plan's lines laid over a crop of a photograph, as the hand over the city
P_PHOTO = 0.5  # the junk's spec: plans laid over a photograph
PHOTO_ZOOM = (0.5, 3.0)  # a photograph's pixel -> this many pixels of the sheet
PHOTO_INK = (0, 255)  # the plan's lines in one intensity, black to white
PHOTO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "synth", "backgrounds")  # __file__: synth_plans.py
_PHOTOS = []  # the photographs, grey, read once


def photos():
    """-> the photographs of PHOTO_DIR, grey"""
    if not _PHOTOS:
        for f in sorted(os.listdir(PHOTO_DIR)):
            if f.lower().endswith((".jpg", ".jpeg", ".png")):
                _PHOTOS.append(cv2.imdecode(np.fromfile(os.path.join(PHOTO_DIR, f), np.uint8), cv2.IMREAD_GRAYSCALE))
    return _PHOTOS


def photo_under(img, rnd):
    """the junk's spec (ADR 0023): a random photograph, scaled by PHOTO_ZOOM, turned by any angle, cropped at a random
    place to the sheet, lies under the plan; the plan's lines (how dark a pixel is: how much of it is line) are laid
    over it in one intensity of PHOTO_INK"""
    ph = rnd.choice(photos())
    H, W = img.shape
    z = rnd.uniform(*PHOTO_ZOOM)
    c = (rnd.uniform(0, ph.shape[1]), rnd.uniform(0, ph.shape[0]))  # the photograph's point at the sheet's middle
    R = cv2.getRotationMatrix2D(c, rnd.uniform(0, 360), z)
    R[:, 2] += (W / 2 - c[0], H / 2 - c[1])
    under = cv2.warpAffine(ph, R, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    a = (255 - img.astype(np.float32)) / 255
    ink = rnd.randint(*PHOTO_INK)
    return np.clip(under * (1 - a) + ink * a + 0.5, 0, 255).astype(np.uint8)
