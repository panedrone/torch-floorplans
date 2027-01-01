"""
=== panedrone: part of the synthetic plan generator (tools/training/generator/common/synth_plans.py) -- text on the plans: the faces (Hershey, TrueType, the Cyrillic and Eastern scripts), room names, labels, dimension chains.

Not a module of its own: tools/training/generator/common/synth_plans.py runs every part of tools/training/generator/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/adr/0006; the constants here mirror its rules and recipe.
"""
# flake8: noqa: F821

P_TTF = 0.65  # share of plans whose text is drawn with a real (TrueType / OpenType) font instead of OpenCV Hershey


# v29: share of plans with technical-drawing dimensions (dimensions(): chains in tiers, extension lines, axis bubbles,
# leaders); 0 == the single top / right dimension line of v28 and before
P_DIMS = 1.0  # docs/adr/0006 R35: every plan (was 0.6)


P_INNER_DIM = 1.0  # R35: every plan (was 0.3); R25: dimension chains inside rooms along a wall's face


ROOM_NAMES = ["Kitchen", "Living room", "Bedroom", "Bath", "WC", "Hall", "Dining", "Store", "Closet", "Office",
              "Foyer", "Laundry", "Master bedroom", "Bedroom 2", "Entry", "Pantry", "Garage", "Study"]


# ... text: OpenCV Hershey or a real font, one per plan ...................................................

FONT_DIRS = [os.environ.get("SYNTH_FONT_DIR", ""), "/usr/share/fonts", "/usr/local/share/fonts",
             os.path.expanduser("~/.fonts"), "C:/Windows/Fonts"]


# Latin text faces only (no symbols, dingbats, emoji, non-Latin scripts, hairline / italic cuts)
FONT_OK = re.compile(r"(dejavu|liberation|lato|nimbus|c059|p052|urwbookman|urwgothic|notosans-|notoserif-|notomono|"
                     r"arial|times|verdana|tahoma|georgia|calibri|cour|segoeui|consola|ocr)", re.I)


FONT_BAD = re.compile(r"(italic|oblique|bdita|hairline|thin|symbol|emoji|cjk|georgian|d050000l|webdings|wingding)", re.I)


_FONTS = None


_FONT_CACHE = {}


TEXT_FONT = None  # per plan: None == Hershey, otherwise a font file path


# v31 (___41): technical notes in a slanted (italic) hand and in Cyrillic -- the strokes of a slanted line of text run
# like hatching, and v30s3 e010 called such lines walls. Per plan, in P_SLANT / P_CYR of the plans; 0 == as up to v30
P_SLANT = 0.35


P_CYR = 0.3


TEXT_SLANT = 0.0  # per plan: shear of every text (0 == upright)


TEXT_CYR = False  # per plan: every text in Cyrillic letters (a TrueType face with Cyrillic)


# faces with Cyrillic glyphs among FONT_OK
FONT_CYR = re.compile(r"(dejavu|liberation|arial|times|verdana|tahoma|georgia|calibri|cour|segoeui|consola|notosans-|"
                      r"notoserif-)", re.I)


_LAT = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


_CYR = "\u0430\u0431\u0446\u0434\u0435\u0444\u0433\u0445\u0438\u0439\u043a\u043b\u043c\u043d\u043e\u043f" \
       "\u044f\u0440\u0441\u0442\u0443\u0432\u0448\u0436\u044b\u0437"


_CYR += _CYR.upper()


_TO_CYR = str.maketrans(_LAT, _CYR)


# v42 (docs/adr/0006 R21): share of plans whose every text is in an Eastern script, one script per plan, the seven
# scripts equally; Cyrillic (P_CYR) is drawn among the other plans
P_EAST = 0.25


# the scripts of R21: name -> (code point ranges of the letters, Latin letters per glyph). Built from code points:
# no readable literal of another script in the code (the project rules)
EAST_SCRIPTS = {
    "arabic": (((0x0627, 0x063A), (0x0641, 0x064A)), 1.0),
    "chinese": (((0x4E00, 0x62FF),), 2.0),
    "devanagari": (((0x0905, 0x0939),), 1.0),
    "hebrew": (((0x05D0, 0x05EA),), 1.0),
    "japanese": (((0x3041, 0x3096), (0x30A1, 0x30FA), (0x4E00, 0x5FFF)), 2.0),
    "korean": (((0xAC00, 0xD7A3),), 2.0),
    "thai": (((0x0E01, 0x0E2E),), 1.0),
}


# candidate faces of the Eastern scripts (Windows and Noto / Droid / WenQuanYi on Linux); each is checked glyph by
# glyph for the script it is used with (_east_ok), so a name here is only a candidate; no bold / black cuts: their
# strokes come near a thin wall
EAST_FONT = re.compile(r"(msyh|simsun|simhei|yugoth|msgothic|meiryo|malgun|gulim|batang|nirmala|mangal|leelaw|"
                       r"ebrima|arial|tahoma|segoeui|david|noto(sans|serif)(cjk|sc|tc|jp|kr|arabic|hebrew|"
                       r"devanagari|thai)|droidsansfallback|wqy)", re.I)


EAST_FONT_BAD = re.compile(r"(bold|black|heavy|italic|oblique|light|thin|extg|ariali|arialbi|msyhl|segoeuil|segoeuisl|"
                           r"segoeuiz|segoeuib|yugothl|malgunsl|bd\.|sl\.)", re.I)


TEXT_EAST = None  # per plan: None, or the name of the Eastern script every text is written in


TEXT_EAST_SALT = 0  # per plan: mixes into the letters a word becomes, so two plans write the same word differently


_EAST_FONTS = None


_EAST_OK = {}


_EAST_LETTERS = {}  # script: its letters, listed once a process (thousands of them, asked for at every word)


def _east_letters(script):
    if script not in _EAST_LETTERS:
        ranges, _ = EAST_SCRIPTS[script]
        _EAST_LETTERS[script] = [chr(c) for lo, hi in ranges for c in range(lo, hi + 1)]
    return _EAST_LETTERS[script]


def _east_word(word):
    """a Latin word -> letters of the plan's Eastern script of about the same width; the same word gives the same
    letters within a plan (text_size and put_text must agree)"""
    letters = _east_letters(TEXT_EAST)
    per = EAST_SCRIPTS[TEXT_EAST][1]
    r = random.Random(zlib.crc32(word.encode("utf-8")) ^ TEXT_EAST_SALT)
    return "".join(r.choice(letters) for _ in range(max(1, round(len(word) / per))))


def _txt(txt):
    """the plan's script: Latin letters turned into Cyrillic ones (a letter-for-letter stand-in, not a translation),
    or every Latin word into letters of an Eastern script (R21); digits and signs stay"""
    if TEXT_EAST:
        return re.sub(r"[A-Za-z]+", lambda m: _east_word(m.group(0)), txt)
    return txt.translate(_TO_CYR) if TEXT_CYR else txt


def east_font_files():
    """candidate faces of the Eastern scripts (EAST_FONT), sorted"""
    global _EAST_FONTS
    if _EAST_FONTS is None:
        fs = set()
        for d in FONT_DIRS:
            if d and os.path.isdir(d):
                for ext in ("ttf", "otf", "ttc", "TTF", "OTF", "TTC"):
                    fs.update(glob.glob(f"{d}/**/*.{ext}", recursive=True))
        _EAST_FONTS = sorted(f for f in fs if EAST_FONT.search(os.path.basename(f)) and
                             not EAST_FONT_BAD.search(os.path.basename(f))) if Image is not None else []
    return _EAST_FONTS


def _east_ok(path, script):
    """the face draws the script: a sample of its letters, none drawn as the face's empty box (the glyph of an
    unassigned code point) or as nothing"""
    k = (path, script)
    if k not in _EAST_OK:
        try:
            f = ImageFont.truetype(path, 32)
            tofu = bytes(f.getmask("\U0010fffd"))
            letters = _east_letters(script)
            sample = letters[::max(1, len(letters) // 12)]
            _EAST_OK[k] = all(f.getbbox(ch) and f.getbbox(ch)[2] > f.getbbox(ch)[0] and bytes(f.getmask(ch)) != tofu
                              for ch in sample)
        except (OSError, ValueError):
            _EAST_OK[k] = False
    return _EAST_OK[k]


def east_fonts(script):
    """the faces that draw the script"""
    return [f for f in east_font_files() if _east_ok(f, script)]


def font_files():
    global _FONTS
    if _FONTS is None:
        fs = set()
        for d in FONT_DIRS:
            if d and os.path.isdir(d):
                for ext in ("ttf", "otf", "TTF", "OTF"):
                    fs.update(glob.glob(f"{d}/**/*.{ext}", recursive=True))
        _FONTS = sorted(f for f in fs if FONT_OK.search(os.path.basename(f)) and
                        not FONT_BAD.search(os.path.basename(f))) if Image is not None else []
    return _FONTS


def _pil_font(path, size):
    k = (path, size)
    if k not in _FONT_CACHE:
        _FONT_CACHE[k] = ImageFont.truetype(path, size)
    return _FONT_CACHE[k]


def _ttf_size(txt, font, sc, thick):
    """real-font pixel size for a Hershey (font, scale): same cap height"""
    (_, h), _ = cv2.getTextSize("H", font, sc, thick)
    return max(6, int(round(h / 0.72)))


def text_size(txt, font, sc, thick):
    """cv2.getTextSize for the plan's text face"""
    txt = _txt(txt)
    if TEXT_FONT is None:
        return cv2.getTextSize(txt, font, sc, thick)
    f = _pil_font(TEXT_FONT, _ttf_size(txt, font, sc, thick))
    x0, y0, x1, y1 = f.getbbox(txt, anchor="ls", stroke_width=max(0, thick - 1))
    return (x1 - x0, -y0), y1


def put_text(img, txt, org, font, sc, ink, thick, line_type=cv2.LINE_AA):
    """cv2.putText with the plan's text face (org = left end of the baseline, as in OpenCV); slanted by TEXT_SLANT"""
    global TEXT_SLANT
    if TEXT_SLANT:  # drawn upright on a patch, sheared about its baseline, laid over the image
        k = TEXT_SLANT
        (tw, th), base = text_size(txt, font, sc, thick)
        pad = 4 + int(k * (th + base))
        ph, pw = th + base + 8, tw + 2 * pad
        patch = np.full((ph, pw), 255, np.uint8)
        TEXT_SLANT = 0.0
        try:
            put_text(patch, txt, (pad, th + 4), font, sc, 0, thick, line_type)
        finally:
            TEXT_SLANT = k
        m = np.float32([[1, -k, k * (th + 4)], [0, 1, 0]])
        patch = cv2.warpAffine(patch, m, (pw, ph), flags=cv2.INTER_LINEAR, borderValue=255)
        x0, y0 = int(org[0]) - pad, int(org[1]) - th - 4
        a, b = max(0, x0), max(0, y0)
        c, d = min(img.shape[1], x0 + pw), min(img.shape[0], y0 + ph)
        if c > a and d > b:
            pt = patch[b - y0:d - y0, a - x0:c - x0].astype(np.float32) / 255
            reg = img[b:d, a:c]
            reg[...] = np.minimum(reg, (ink + (255 - ink) * pt).astype(np.uint8))  # ink where the text is
        return
    txt = _txt(txt)
    if TEXT_FONT is None:
        cv2.putText(img, txt, org, font, sc, ink, thick, line_type)
        return
    f = _pil_font(TEXT_FONT, _ttf_size(txt, font, sc, thick))
    pil = Image.fromarray(img)
    ImageDraw.Draw(pil).text(org, txt, fill=int(ink), font=f, anchor="ls", stroke_width=max(0, thick - 2),
                             stroke_fill=int(ink))
    img[...] = np.asarray(pil)


_TEXT = None  # render(): the drawing's pixels any text was drawn on -- text may lie in a passage (R54), nothing else
_put_text_raw = put_text


def put_text(img, txt, org, font, sc, ink, thick, line_type=cv2.LINE_AA):  # noqa: F811
    """put_text above; on the drawing (or a layer of its size) the pixels it changed are marked in _TEXT"""
    thick = lw_(thick)  # R94: the stroke written in pixels, k times on a big sheet
    if _TEXT is None or img.shape[:2] != _TEXT.shape:
        return _put_text_raw(img, txt, org, font, sc, ink, thick, line_type)
    (tw, th), base = text_size(txt, font, sc, thick)
    pad = 8 + 2 * th + int(abs(TEXT_SLANT) * (th + base))
    x0, y0 = max(0, int(org[0]) - pad), max(0, int(org[1]) - th - pad)
    x1, y1 = min(img.shape[1], int(org[0]) + tw + pad), min(img.shape[0], int(org[1]) + base + pad)
    before = img[y0:y1, x0:x1].copy()
    _put_text_raw(img, txt, org, font, sc, ink, thick, line_type)
    if x1 > x0 and y1 > y0:
        _TEXT[y0:y1, x0:x1] |= img[y0:y1, x0:x1] != before


def mark_text(x, y, ink):
    """a patch of text laid on the drawing at (x, y): its pixels (ink, a bool patch) marked in _TEXT"""
    if _TEXT is not None:
        h, w = ink.shape[:2]
        _TEXT[y:y + h, x:x + w] |= ink[:_TEXT.shape[0] - y, :_TEXT.shape[1] - x]


def line_in_passage(p, q):
    """R54: does the straight line p-q, its soft edge too, run through the clearance of a passage?"""
    if _PASS is None:
        return False
    m = np.zeros(_PASS.shape, np.uint8)
    cv2.line(m, ipoly([p])[0], ipoly([q])[0], 1, lw_(1) + 2)  # every pixel the line and its anti-aliasing touch
    return bool((_PASS & (m > 0)).any())


def in_passage(mask):
    """R54: does mask (a full drawing's, or (mask, x, y) of a piece's box) meet the clearance of a passage?"""
    if _PASS is None:
        return False
    if isinstance(mask, tuple):
        m, x, y = mask
        h, w = m.shape[:2]
        return bool((_PASS[y:y + h, x:x + w] & (m[:_PASS.shape[0] - y, :_PASS.shape[1] - x] > 0)).any())
    return bool((_PASS & (mask > 0)).any())


def label_doors(img, walls, gap_mask, poly, rnd):
    """room labels in bold / serif capitals with periods ("MUD RM.") and dimensions, lying over door swings as on real
    plans (otherwise a letter over a door looks like a pillar to the model). Not annotated (text is never a wall); erased in the wall gaps; the door leaf and arc are drawn later, on
    top, so the door stays what it is."""
    if rnd.random() >= P_DOOR_TEXT:
        return
    lay = np.full_like(img, 255)
    font = rnd.choice([cv2.FONT_HERSHEY_COMPLEX, cv2.FONT_HERSHEY_TRIPLEX, cv2.FONT_HERSHEY_DUPLEX,
                       cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_COMPLEX_SMALL])
    ink = rnd.randint(0, 90)
    for kind, pp, _ in annotate(walls, objects=True):
        if kind not in ("door", "door2", "door-f") or rnd.random() >= DOOR_TEXT_EACH:
            continue
        x, y, w, h = cv2.boundingRect(ipoly(pp))
        if rnd.random() < DOOR_TEXT_BLOCK:  # the room's whole label: name, area, dimensions (the doors' spec)
            a_ = rnd.uniform(15, 300)
            lines = [rnd.choice(DOOR_ROOMS),
                     f"{a_:.2f} sq ft" if rnd.random() < 0.6 else f"{a_ / 10.76:.1f} m2",
                     f"{rnd.randint(3, 14)}' {rnd.randint(0, 11)}\" x {rnd.randint(3, 14)}' {rnd.randint(0, 11)}\""
                     if rnd.random() < 0.5 else f"{rnd.randint(3, 14)}' x {rnd.randint(3, 14)}'"]
            lines = lines[:rnd.choice([2, 3, 3])]
            sc = rnd.uniform(0.3, 0.5) * PX
            th_px = 1
        else:
            lines = [rnd.choice(DOOR_TEXT) if rnd.random() < 0.75 else
                     f"{rnd.randint(4, 24)}'{rnd.randint(0, 11)} x {rnd.randint(4, 24)}'{rnd.randint(0, 11)}"]
            sc = rnd.uniform(0.35, 0.65) * PX
            th_px = rnd.choice([1, 1, 2, 2, 3]) if PX / LW > 1.3 else rnd.choice([1, 1, 2])
        sizes = [text_size(s, font, sc, th_px)[0] for s in lines]
        th = max(s[1] for s in sizes)
        tw = max(s[0] for s in sizes)
        step = th * rnd.uniform(1.4, 1.8)
        # anchor: some point of the door rectangle; the text starts left of it, so only part of it covers the door
        ax, ay = x + rnd.uniform(0.1, 0.9) * w, y + rnd.uniform(0.2, 1.0) * h
        if len(lines) > 1:
            ay = y + rnd.uniform(0.0, 0.6) * h + th  # the block in the swing, from the gap's side on
        tx = ax - rnd.uniform(0.3, 1.0) * tw
        bottom = ay + step * (len(lines) - 1)
        if poly is not None and not (inside(poly, (tx, ay - th), 0) and inside(poly, (tx + tw, bottom), 0)):
            continue
        for j, s in enumerate(lines):
            cx = tx + (tw - sizes[j][0]) / 2  # the lines centred on one another
            put_text(lay, s, (int(cx), int(ay + j * step)), font, sc, ink, th_px, cv2.LINE_AA)
    keep = cv2.dilate(gap_mask, np.ones((3, 3), np.uint8), iterations=max(1, round(2 * PX))) > 0
    lay[keep] = 255
    np.minimum(img, lay, out=img)


TITLES = ["GROUND FLOOR PLAN", "FIRST FLOOR PLAN", "FLOOR PLAN", "LEVEL 1", "PLAN 1:100", "UPPER FLOOR",
          "Ground Floor", "Floor Plan", "BASEMENT", "Second Floor"]


def decorate(img, rooms, poly, rnd, face=0.0, keep=None):
    """not annotated: room names, areas, furniture, dimension lines; keep: where no room name or area is written (the
    strips of the thin leaves slid open, spec_simulator_sliding_doors), a name tried NAME_TRIES places, else left out"""
    font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_PLAIN,
                       cv2.FONT_HERSHEY_COMPLEX_SMALL])
    g = rnd.randint(0, 120)
    for (x0, y0, x1, y1) in rooms:
        cx, cy = (x0 + x1) / 2 + rnd.uniform(-20, 20) * PX, (y0 + y1) / 2 + rnd.uniform(-20, 20) * PX
        if rnd.random() < 0.8:
            sc = rnd.uniform(0.3, 0.55) * PX
            txt = rnd.choice(ROOM_NAMES)
            (tw, th), _ = text_size(txt, font, sc, 1)
            at_wall = _CLUTTER and rnd.random() < 0.6
            if at_wall:  # v38 (docs/adr/0006): the name pressed to one wall face; the wall drawn later cuts it there
                sc = rnd.uniform(0.4, 0.8) * PX
                (tw, th), _ = text_size(txt, font, sc, 1)
                f = face * rnd.uniform(0.3, 1.0) + rnd.uniform(0, 2)  # from the wall axis to the text edge
                side = rnd.randint(0, 3)
                if side == 0:
                    cy = y0 + f + th
                elif side == 1:
                    cy = y1 - f
                elif side == 2:
                    cx = x0 + f + tw / 2
                else:
                    cx = x1 - f - tw / 2
            def hits(cx_, cy_):  # the name and the area under it on a thin leaf's strip
                bx0, by0 = max(0, int(cx_ - tw / 2) - 2), max(0, int(cy_ - th) - 2)
                bx1, by1 = max(0, int(cx_ + tw / 2) + 2), max(0, int(cy_ + 2 * th + 8 * PX) + 2)
                return keep is not None and bool(keep[by0:by1, bx0:bx1].any())

            tries = 0
            while hits(cx, cy) and tries < NAME_TRIES:
                cx, cy, tries = rnd.uniform(x0, x1), rnd.uniform(y0 + th, y1), tries + 1
            if not hits(cx, cy):
                put_text(img, txt, (int(cx - tw / 2), int(cy)), font, sc, g, 1, cv2.LINE_AA)
            if not hits(cx, cy) and not at_wall and rnd.random() < 0.6:
                put_text(img, f"{rnd.uniform(2, 30):.1f}" + rnd.choice([" m2", "", " sq.m"]),
                            (int(cx - tw / 2), int(cy + th + 6 * PX)), font, sc * 0.8, g, 1, cv2.LINE_AA)
        for _ in range(rnd.randint(0, 3)):  # furniture: boxes and circles away from the walls
            fw, fh = rnd.uniform(12, 50) * PX, rnd.uniform(12, 50) * PX
            if x1 - x0 < fw + 30 * PX or y1 - y0 < fh + 30 * PX:
                continue
            fx, fy = rnd.uniform(x0 + 15 * PX, x1 - 15 * PX - fw), rnd.uniform(y0 + 15 * PX, y1 - 15 * PX - fh)
            if not (inside(poly, (fx, fy), 15 * PX) and inside(poly, (fx + fw, fy + fh), 15 * PX)):
                continue
            if _PASS is not None and _PASS[max(0, int(fy) - 1):int(fy + fh) + 2, max(0, int(fx) - 1):int(fx + fw) + 2].any():
                continue  # R54: no box in front of a passage
            col = rnd.randint(60, 170)
            if rnd.random() < 0.7:
                cv2.rectangle(img, (int(fx), int(fy)), (int(fx + fw), int(fy + fh)), col, lw_(1), cv2.LINE_AA)
                _look("wall")
                if rnd.random() < 0.5:
                    cv2.line(img, (int(fx), int(fy)), (int(fx + fw), int(fy + fh)), col, lw_(1), cv2.LINE_AA)
            else:
                cv2.circle(img, (int(fx + fw / 2), int(fy + fh / 2)), int(min(fw, fh) / 2), col, lw_(1), cv2.LINE_AA)
    if P_DIMS:
        if rnd.random() < P_DIMS:
            dimensions(img, poly, g, rnd, face)
    elif rnd.random() < 0.5:  # dimension lines along the bounding box (up to v28)
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
        off = rnd.uniform(14, 28) * PX
        for p, q in (((bx0, by0 - off), (bx1, by0 - off)), ((bx1 + off, by0), (bx1 + off, by1))):
            if 2 < p[0] < SIZE - 2 and 2 < p[1] < SIZE - 2 and 2 < q[0] < SIZE - 2 and 2 < q[1] < SIZE - 2:
                cv2.line(img, ipoly([p])[0], ipoly([q])[0], g, lw_(1), cv2.LINE_AA)
                _look("wall")
                for e in (p, q):
                    k = 4 * PX
                    cv2.line(img, (int(e[0] - k), int(e[1] + k)), (int(e[0] + k), int(e[1] - k)), g, lw_(1), cv2.LINE_AA)
                mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                put_text(img, f"{rnd.uniform(3, 15):.2f}", (int(mid[0] - 12 * PX), int(mid[1] - 3 * PX)),
                            cv2.FONT_HERSHEY_PLAIN, 0.8 * PX, g, 1, cv2.LINE_AA)


NAME_TRIES = 8  # spec_simulator_sliding_doors, the thin leaf: places a room name is tried in off its strip


NOTE_WORDS = ["brick", "wall", "partition", "mm", "plaster", "concrete", "block", "insulation", "load-bearing", "slab",
              "thickness", "existing", "new", "gypsum", "board", "masonry", "cement", "mortar", "condition", "good"]


def _dim_text(rnd, unit_):
    v = rnd.uniform(0.6, 12)
    if unit_ == "mm":
        return str(int(v * 100) * 10)
    if unit_ == "m":
        return f"{v:.2f}"
    return f"{int(v * 3.28)}'-{rnd.randint(0, 11)}\""


def inner_dims(img, walls, rooms, rnd):
    """docs/adr/0006 R25: dimension chains inside rooms, along a wall's face 0.5-2 of its thickness off it: one thin
    line, ticks at the inner faces of the walls across, a number by it. Unlabelled; never over a labelled object or
    a drawn thing."""
    lab = np.zeros(img.shape, np.uint8)
    for kind, pp, _ in annotate(walls, objects=True):
        if kind != "wall":
            cv2.fillPoly(lab, [ipoly(pp)], 1)
    lab = cv2.dilate(lab, np.ones((3, 3), np.uint8), iterations=max(2, round(3 * PX))) > 0
    w_ink = _WLOOK["ink"]
    ink = w_ink if rnd.random() < 0.5 else rnd.randint(min(150, w_ink + 30), 150)
    tick = rnd.choice(["slash", "slash", "dot", "arrow", "bar"])
    font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_PLAIN, cv2.FONT_HERSHEY_COMPLEX_SMALL])
    fsc = rnd.uniform(0.35, 0.55) * PX
    unit_ = rnd.choice(["mm", "m", "ft", "ft"])
    q = 3.5 * PX
    straight = [w for w in walls if not w.pillar and (abs(w.p0[0] - w.p1[0]) < 0.5 or abs(w.p0[1] - w.p1[1]) < 0.5)]

    def t_at(horiz, c, lo, hi):  # the thickest straight wall whose axis runs along c, over [lo, hi]
        ts = []
        for w in straight:
            wh = abs(w.p0[1] - w.p1[1]) < 0.5
            if wh != horiz:
                continue
            a = w.p0[1] if wh else w.p0[0]
            s0, s1 = sorted((w.p0[0], w.p1[0]) if wh else (w.p0[1], w.p1[1]))
            if abs(a - c) < 1.5 and min(s1, hi) - max(s0, lo) > 0:
                ts.append(w.t)
        return max(ts) if ts else None

    goal, done = rnd.randint(1, 4), 0
    for _ in range(3 * goal):
        if done >= goal or not rooms:
            break
        x0, y0, x1, y1 = rnd.choice(rooms)
        k = rnd.randrange(4)  # 0 top, 1 bottom, 2 left, 3 right: the wall the chain runs along
        horiz = k < 2
        edge = (y0, y1, x0, x1)[k]
        lo, hi = (x0, x1) if horiz else (y0, y1)
        t = t_at(horiz, edge, lo, hi)
        across = sorted((y0, y1) if horiz else (x0, x1))
        ta, tb = t_at(not horiz, lo, *across), t_at(not horiz, hi, *across)
        if t is None:
            continue
        a0, a1 = lo + (ta or t) / 2, hi - (tb or t) / 2  # the inner faces of the walls across
        if a1 - a0 < 40 * PX:
            continue
        inward = 1 if k in (0, 2) else -1
        n = edge + inward * (t / 2 + rnd.uniform(0.5, 2.0) * t)

        def pt(a, off=0.0):
            return (a, n + off) if horiz else (n + off, a)

        txt = _dim_text(rnd, unit_)
        (tw, th), _ = text_size(txt, font, fsc, 1)
        side = inward if rnd.random() < 0.7 else -inward  # the number mostly on the room side
        layer = np.full(img.shape, 255, np.uint8)
        cv2.line(layer, ipoly([pt(a0)])[0], ipoly([pt(a1)])[0], ink, lw_(1), cv2.LINE_AA)
        for a in (a0, a1):
            c = pt(a)
            if tick == "slash":
                cv2.line(layer, (int(c[0] - q), int(c[1] + q)), (int(c[0] + q), int(c[1] - q)), ink, lw_(1), cv2.LINE_AA)
            elif tick == "dot":
                cv2.circle(layer, ipoly([c])[0], max(1, int(1.6 * PX)), ink, -1, cv2.LINE_AA)
            elif tick == "bar":
                cv2.line(layer, ipoly([pt(a, -q)])[0], ipoly([pt(a, q)])[0], ink, lw_(1), cv2.LINE_AA)
            else:
                sg = 1 if a == a0 else -1
                for sn in (-0.6, 0.6):
                    cv2.line(layer, ipoly([c])[0], ipoly([pt(a + sg * 2 * q, sn * q)])[0], ink, lw_(1), cv2.LINE_AA)
        mid = (a0 + a1) / 2
        if horiz:
            org = (int(mid - tw / 2), int(n + (th + 4 if side > 0 else -4)))
            put_text(layer, txt, org, font, fsc, ink, 1, cv2.LINE_AA)
        else:  # a vertical chain: the number turned along it
            tl = np.full((th + 8, tw + 4), 255, np.uint8)
            put_text(tl, txt, (2, th + 2), font, fsc, ink, 1, cv2.LINE_AA)
            tl = np.rot90(tl)
            hh, ww = tl.shape
            X = int(n + 4) if side > 0 else int(n - 4 - ww)
            Y = int(mid - hh / 2)
            if X < 0 or Y < 0 or X + ww > SIZE or Y + hh > SIZE:
                continue
            np.minimum(layer[Y:Y + hh, X:X + ww], tl, out=layer[Y:Y + hh, X:X + ww])
        drawn = layer < 200
        if (drawn & lab).any() or in_passage(layer < 255) or (img[drawn] < np.median(img[drawn]) - 40).mean() > 0.01:
            continue
        np.minimum(img, layer, out=img)
        _look("wall")
        done += 1


def dimensions(img, poly, ink, rnd, face=0.0):
    """v29 (docs/adr/0001, ___41): technical-drawing annotation around the plan, NOT annotated -- dimension chains on
    1..4 sides in 1..3 tiers (two parallel thin lines with ticks look exactly like a hollow wall), extension lines from
    the chains towards the plan, axis lines with lettered / numbered bubbles, leader lines to blocks of notes. All
    outside the bounding box of the plan (the walls are drawn later anyway), partly off the frame where the margin is
    narrow, as on cropped real plans."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
    tick = rnd.choice(["slash", "slash", "dot", "arrow", "bar"])
    ext = rnd.random() < 0.6  # extension lines at every tick of the outer tier
    run_on = rnd.random() < 0.6  # chains running a little past their end ticks
    fsc = rnd.uniform(0.35, 0.6) * PX
    font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_PLAIN, cv2.FONT_HERSHEY_COMPLEX_SMALL])
    unit_ = rnd.choice(["mm", "m", "ft"])
    q = 3.5 * PX  # tick size
    sides = [k for k in range(4) if rnd.random() < 0.6] or [rnd.randrange(4)]
    for k in sides:  # 0 top, 1 right, 2 bottom, 3 left; a = along the side, n = outwards from the bounding box
        horiz = k in (0, 2)
        lo, hi = (bx0, bx1) if horiz else (by0, by1)
        base = (by0, bx1, by1, bx0)[k]
        out = -1 if k in (0, 3) else 1

        def pt(a, n):
            return (a, base + out * n) if horiz else (base + out * n, a)

        # the inner chain: corners of the outline near this side + a few random points
        verts = [p[0] if horiz else p[1] for p in poly if abs((p[1] if horiz else p[0]) - base) < 0.3 * (hi - lo)]
        cand = sorted([lo, hi] + [v for v in verts if lo + 15 * PX < v < hi - 15 * PX] +
                      [rnd.uniform(lo, hi) for _ in range(rnd.randint(0, 4))])
        inner = [cand[0]]
        for v in cand[1:]:
            if v - inner[-1] > 12 * PX:
                inner.append(v)
        if hi - inner[-1] > 1e-6:
            inner[-1] = hi
        tiers = [inner]
        if rnd.random() < 0.7:
            tiers.append([lo, hi])
        if rnd.random() < 0.25 and len(inner) > 3:
            tiers.append(sorted(rnd.sample(inner, 3)))
        # `face`: half the thickness of the outer walls. The outline runs along the wall AXES, so everything here is
        # measured from the outer FACE: up to v32 a chain 8 px from the axis lay inside a thick wall -- hidden by the
        # wall, but showing in its gaps as a line along the gap, which is a window (v31s3m e050: windows there)
        # ... and the numbers stand between the plan and the first chain on two of the four sides: room for them
        off = face + text_size("0", font, fsc, 1)[0][1] + 4 + rnd.uniform(8, 30) * PX
        step = rnd.uniform(8, 18) * PX

        def crosses(n0, n1, a0, a1):  # R54: a line from (a0, n0) to (a1, n1) through a passage's clearance
            if _PASS is None:
                return False
            for s_ in np.linspace(0.0, 1.0, int(math.hypot(a1 - a0, n1 - n0)) + 2):  # every pixel of it
                x_, y_ = (int(round(v)) for v in pt(a0 + s_ * (a1 - a0), n0 + s_ * (n1 - n0)))
                if 0 <= x_ < SIZE and 0 <= y_ < SIZE and _PASS[y_, x_]:
                    return True
            return False

        while off < SIZE and any(crosses(n_, n_, lo - 2 * q - 8 * PX, hi + 2 * q + 8 * PX)  # its run-on and ticks too
                                 for n_ in (off - 2 * q, off + q)):
            off += 2.0  # R54: the chains run beyond the clearances of the passages, off the sheet if need be
        far = off + step * (len(tiers) - 1)
        for ti, ts in enumerate(tiers):
            n = off + step * ti
            over = rnd.uniform(3, 8) * PX if run_on else 0
            cv2.line(img, ipoly([pt(ts[0] - over, n)])[0], ipoly([pt(ts[-1] + over, n)])[0], ink, lw_(1), cv2.LINE_AA)
            _look("wall")
            for a in ts:
                c = pt(a, n)
                if tick == "slash":
                    cv2.line(img, (int(c[0] - q), int(c[1] + q)), (int(c[0] + q), int(c[1] - q)), ink,
                             lw_(2 if PX / LW > 1.3 else 1), cv2.LINE_AA)
                elif tick == "dot":
                    cv2.circle(img, ipoly([c])[0], max(1, int(1.6 * PX)), ink, -1, cv2.LINE_AA)
                elif tick == "bar":
                    cv2.line(img, ipoly([pt(a, n - q)])[0], ipoly([pt(a, n + q)])[0], ink, lw_(1), cv2.LINE_AA)
                else:  # arrows both ways
                    for sg in (-1, 1):
                        for sn in (-0.6, 0.6):
                            cv2.line(img, ipoly([c])[0], ipoly([pt(a + sg * 2 * q, n + sn * q)])[0], ink, lw_(1),
                                     cv2.LINE_AA)
                if ext and (ti == len(tiers) - 1 or a in (ts[0], ts[-1])):
                    g0 = face + rnd.uniform(2, 8) * PX
                    if crosses(g0, n + 3 * PX, a, a):  # R54: no extension line through a passage
                        continue
                    cv2.line(img, ipoly([pt(a, g0)])[0], ipoly([pt(a, n + 3 * PX)])[0], ink, lw_(1),
                             cv2.LINE_AA)
            for a0, a1 in zip(ts, ts[1:]):  # the numbers: above a horizontal chain, turned along a vertical one
                txt = _dim_text(rnd, unit_)
                # measured in the face it is drawn with (text_size: the plan's font; cv2: the turned Hershey patch) --
                # measured in Hershey and drawn in a wider TrueType face, the text ran over the walls (up to v32)
                (tw, th), _ = text_size(txt, font, fsc, 1) if horiz else cv2.getTextSize(txt, font, fsc, 1)
                if a1 - a0 < tw + 4:
                    continue
                m = (a0 + a1) / 2
                if horiz:
                    put_text(img, txt, (int(m - tw / 2), int(base + out * n - 3 * PX)), font, fsc, ink, 1)
                    continue
                t = np.full((th + 6, tw + 2), 255, np.uint8)
                cv2.putText(t, txt, (1, th + 1), font, fsc, 0, lw_(1), cv2.LINE_AA)
                t = np.maximum(cv2.rotate(t, cv2.ROTATE_90_COUNTERCLOCKWISE), ink).astype(np.uint8)
                x, y = int(base + out * n - 3 * PX - t.shape[1]), int(m - t.shape[0] / 2)
                if x >= 0 and y >= 0 and x + t.shape[1] < SIZE and y + t.shape[0] < SIZE:
                    reg = img[y:y + t.shape[0], x:x + t.shape[1]]
                    np.minimum(reg, t, out=reg)
                    mark_text(x, y, t < 255)
        if rnd.random() < 0.35:  # axis lines with bubbles beyond the chains
            r = rnd.uniform(7, 12) * PX
            labels = "ABCDEFGH" if rnd.random() < 0.5 else "12345678"
            picked = [a for a in inner if rnd.random() < 0.7][:len(labels)]
            for i, a in enumerate(picked):
                e = far + rnd.uniform(8, 20) * PX
                p0, p1 = pt(a, face + rnd.uniform(2, 6) * PX), pt(a, e)
                if line_in_passage(p0, p1):  # R54: no axis line through a passage
                    continue
                cv2.line(img, ipoly([p0])[0], ipoly([p1])[0], ink, lw_(1), cv2.LINE_AA)
                _look("wall")
                c = pt(a, e + r)
                cv2.circle(img, ipoly([c])[0], int(r), ink, lw_(1), cv2.LINE_AA)
                (tw, th), _ = cv2.getTextSize(labels[i], font, fsc * 1.2, 1)
                bx, by = max(0, int(c[0] - tw / 2) - 4), max(0, int(c[1] - th / 2) - 4)
                before = img[by:by + th + 12, bx:bx + tw + 8].copy()
                cv2.putText(img, labels[i], (int(c[0] - tw / 2), int(c[1] + th / 2)), font, fsc * 1.2, ink, lw_(1),
                            cv2.LINE_AA)
                mark_text(bx, by, img[by:by + th + 12, bx:bx + tw + 8] != before)
    for _ in range(rnd.randint(1, 4) if rnd.random() < 0.3 else 0):  # leader lines to blocks of notes
        k = rnd.randrange(4)
        a = rnd.uniform(*((bx0, bx1) if k in (0, 2) else (by0, by1)))
        f2 = face + 2
        p0 = [(a, by0 - f2), (bx1 + f2, a), (a, by1 + f2), (bx0 - f2, a)][k]
        ang = math.radians(rnd.uniform(20, 70))
        dx, dy = rnd.choice([-1, 1]) * math.cos(ang), rnd.choice([-1, 1]) * math.sin(ang)
        if k == 0:
            dy = -abs(dy)
        elif k == 2:
            dy = abs(dy)
        elif k == 1:
            dx = abs(dx)
        else:
            dx = -abs(dx)
        ln = rnd.uniform(40, 160) * PX
        p1 = (p0[0] + dx * ln, p0[1] + dy * ln)
        dot = rnd.random() < 0.5
        notes = [" ".join(rnd.choice(NOTE_WORDS) for _ in range(rnd.randint(3, 7))) for _ in range(rnd.randint(1, 3))]
        sc = fsc * rnd.uniform(0.7, 1.0)
        tw = max(text_size(t, font, sc, 1)[0][0] for t in notes) + int(TEXT_SLANT * 12 * PX)
        th = text_size("Ag", font, sc, 1)[0][1] + 3 * PX
        x = int(p1[0] if dx > 0 else p1[0] - tw)
        p2 = (p1[0] + (tw if dx > 0 else -tw), p1[1])  # the shelf under the notes
        if line_in_passage(p0, p1) or line_in_passage(p1, p2):  # R54: no leader, nor its shelf, through a passage
            continue
        cv2.line(img, ipoly([p0])[0], ipoly([p1])[0], ink, lw_(1), cv2.LINE_AA)
        _look("wall")
        if dot:
            cv2.circle(img, ipoly([p0])[0], max(1, int(1.5 * PX)), ink, -1, cv2.LINE_AA)
        cv2.line(img, ipoly([p1])[0], ipoly([p2])[0], ink, lw_(1), cv2.LINE_AA)
        for i, t in enumerate(notes):
            put_text(img, t, (x, int(p1[1] - 3 * PX - (len(notes) - 1 - i) * th)), font, sc, ink, 1)
