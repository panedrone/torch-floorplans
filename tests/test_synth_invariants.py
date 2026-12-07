"""
Invariants of the synthetic plans (tools/synth_plans.py) against the rules and the recipe of
docs/adr/0006-synthetic-set.md and the label rules of docs/adr/0001 / 0007 / 0010.

The tests do not change the generator: they wrap its functions from outside (as the measurements of 0006 do), draw a
small set once and check what came out. A failing test is a finding -- by the project rules it ends as a changed rule
in the ADR or as the Python brought to the ADR, never as a loosened test.

Known departures from the ADR are marked @expectedFailure with the reason; when the generator is brought to the ADR,
they turn into "unexpected success" and the marker is to be removed.

    venv/bin/python -m unittest discover -s tests -v

Standard library + the generator's own dependencies (numpy, OpenCV); no pytest needed (pytest runs them as well).
"""
import collections
import contextlib
import io
import filecmp
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
import unittest

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import synth_plans as sp  # noqa: E402

ADR = os.path.join(ROOT, "docs", "adr", "0006-synthetic-set.md")
N_PLANS, SEED = 30, 11
GAP_CLASSES = ("window", "opening", "door-s")  # labelled as the rectangle of their wall gap
DOOR_CLASSES = ("door", "door2", "door-f")  # labelled as gap + swing, with door_kp

# filled in by setUpModule
OUT = None  # folder of the set
COCO = None
ANNS = None  # image_id -> [annotation]
PLANS = []  # per plan: {"walls", "rooms", "poly", "look"} as render() left them
PIECES = []  # every furniture piece PLACED on a plan: (source, kind, P, walls' look of its plan)
_PENDING = []  # the piece made last, until furnish() places it (counts it with _look("wall")) or drops it
FLOORS = []  # per floor_fills() call: (image after, walls' tones of the plan)
_TMP = None


def _wrap(name, after=None, before=None):
    """replace sp.<name> by a wrapper: before(*args), the original, after(result, *args); returns the original"""
    orig = getattr(sp, name)

    def wrapper(*a, **k):
        if before:
            before(*a)
        r = orig(*a, **k)
        if after:
            after(r, *a)
        return r

    setattr(sp, name, wrapper)
    return orig


def setUpModule():
    global OUT, COCO, ANNS, _TMP
    os.chdir(ROOT)  # the generator finds its pieces by paths relative to the project
    _TMP = tempfile.TemporaryDirectory(prefix="synth_test_")
    OUT = os.path.join(_TMP.name, "set")
    def made(piece):
        _PENDING[:] = [piece]

    def look(cls, n=1):  # furnish() counts a placed piece as a wall look-alike right after pasting it
        if cls == "wall" and _PENDING:
            PIECES.append(_PENDING.pop())

    def drop(*_):  # furnish() rejected the last piece; the negatives and phantoms that follow count look-alikes too
        _PENDING.clear()

    origs = {
        "render": _wrap("render", lambda img, walls, rooms, poly, rnd: PLANS.append(
            {"walls": walls, "rooms": rooms, "poly": poly, "look": dict(sp._WLOOK)})),
        # a stamp is made before the size check, a drawn symbol after it: both wait for _look("wall")
        "furniture_stamp": _wrap("furniture_stamp", lambda r, *a: made(("stamp", r[1], r[0], dict(sp._WLOOK)))),
        "_symbol": _wrap("_symbol", lambda P, kind, *a: made(("drawn", kind, P, dict(sp._WLOOK)))),
        "_look": _wrap("_look", before=look),
        "furnish": _wrap("furnish", drop),
        "paste_negatives": _wrap("paste_negatives", before=drop),
        "phantom": _wrap("phantom", before=drop),
        "floor_fills": _wrap("floor_fills", lambda _, img, *a: FLOORS.append(
            (img.copy(), list(sp._WLOOK["tones"])))),
    }
    try:
        sheet_short, sp.SHEET_SHORT = sp.SHEET_SHORT, None  # the rules are checked in the drawing's pixels (R28 off)
        try:
            sp.generate(OUT, N_PLANS, SEED)
        finally:
            sp.SHEET_SHORT = sheet_short
    finally:
        for name, f in origs.items():
            setattr(sp, name, f)
    with open(os.path.join(OUT, "instances_synth.json")) as f:
        COCO = json.load(f)
    ANNS = collections.defaultdict(list)
    for a in COCO["annotations"]:
        ANNS[a["image_id"]].append(a)


def tearDownModule():
    _TMP.cleanup()


def _poly(a):
    return np.array(a["segmentation"][0], np.float32).reshape(-1, 2)


def _mask(a):
    m = np.zeros((sp.SIZE, sp.SIZE), np.uint8)
    cv2.fillPoly(m, [np.round(_poly(a)).astype(np.int32)], 1)
    return m > 0


# ... the command line and the recipe (the project rules: the ADR decides, the Python mirrors) .........................
class TestCommandLine(unittest.TestCase):
    def test_no_rule_or_recipe_parameters(self):
        """the project rules: the command line says where, how many, which seed (plus the preview) -- nothing else"""
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "synth_plans.py"), "--help"],
                           capture_output=True, text=True, check=True)
        opts = set(re.findall(r"(?<![\w-])(--?[a-zA-Z][\w-]*)", r.stdout))
        self.assertEqual(opts, {"-h", "--help", "--n", "--seed", "--preview", "--preview-n"})


@unittest.skipUnless(os.path.isfile(ADR), "docs/adr/0006 is not in this checkout (docs/ is not published)")
class TestRecipeMirrorsAdr(unittest.TestCase):
    """every share of "The recipe of the set" in ADR 0006 equals its constant in tools/synth_plans.py"""

    # the row of the recipe table (its first cell starts so) -> the constants, in the order the numbers stand there
    ROWS = {
        "canvas": lambda: [sp.P_SQUARE, *sp.ASPECT, sp.SIZE / 640],  # square share, aspect, "pixel scale 1 .. 1.6"
        "plans over the whole frame; thick outer walls": lambda: [sp.P_TIGHT, sp.P_THICK],
        "chamfered corners": lambda: [sp.P_CHAMFER],
        "inner walls in their own style": lambda: [sp.MIX_STYLES],
        "a faint pattern in solid walls": lambda: [sp.P_FAINT_FILL],
        "windows with mullions": lambda: [sp.P_WIN_MULLION, *sp.WIN_MULLIONS_W, sp.P_MULLION_BOX],
        "balconies": lambda: [sp.P_WIN_BALCONY, sp.BALCONY_GAPS, sp.P_BALCONY_CROSS],
        "sills in door gaps": lambda: [sp.P_DOOR_SILL, sp.DOOR_SILL_GAPS],
        "windows (R45)": lambda: [sp.P_WIN_ONE_LINE, *sp.WIN_LINES_W, sp.P_WIN_INSET, *sp.WIN_INSET_W,
                                  sp.P_WIN_TO_FACE, sp.P_WIN_ENDS, sp.P_WIN_BOSS, sp.P_WIN_SILL],
        "pillar rows": lambda: [sp.P_PILLAR_ROW],
        "strips glued": lambda: [sp.P_WALL_STRIP],
        "a sheet that does not fill the frame": lambda: [sp.P_SHEET],
        "a small picture blown up": lambda: [sp.P_SOFT],
        "dense plans": lambda: [sp.P_DENSE],
        "closet strips": lambda: [sp.P_CLOSETS, sp.CLOSET_CLEAR],
        "a corridor ending in an empty passage": lambda: [sp.P_HALL],
        "a garage front; a patio outline": lambda: [sp.P_GARAGE, sp.P_PATIO],
        "dimension chains,": lambda: [sp.P_DIMS],
        "dimension chains inside rooms": lambda: [sp.P_INNER_DIM],
        "large-scale plans": lambda: [sp.P_GRAND, *sp.GRAND_T_IN],
        "floor tones per room": lambda: [sp.P_FLOOR],
        "clean white plans": lambda: [sp.P_CLEAN],
        "tiled floors": lambda: [sp.P_TILES],
        "small marks": lambda: [sp.P_MARKS, sp.MARK_LIGHT, sp.MARK_SOFT, sp.MARK_GREY_CIRCLE, sp.MARK_TEXTURE,
                                sp.MARK_INK_SQUARE, sp.MARK_NO_OUTLINE, sp.MARK_PLAIN_FIRST],
        "door jambs": lambda: [sp.P_JAMBS],
        "clutter pressed to the walls": lambda: [sp.P_CLUTTER],
        "text": lambda: [sp.P_TTF, sp.P_SLANT, sp.P_CYR, sp.P_EAST, sp.P_DOOR_TEXT],
        "sidelights; the whole sweep of a double door": lambda: [sp.P_SIDELIGHT, sp.P_DOOR2_SWEEP],
        "furniture": lambda: [*sp.FURN_SCALE, sp.P_FURN_STAMP],
        "armchairs turned by an angle": lambda: [sp.P_TILT, sp.TILT_CORNER, sp.P_NEAR_GAP],
        "arcs that are no door": lambda: [sp.P_ARC],
        "doors with no opening": lambda: [sp.P_NOGAP_DOOR],
        "negative pieces": lambda: [sp.P_NEG],
        "colour": lambda: [sp.P_COLOUR, sp.COLOUR_SAT[0], sp.P_ZONES],
    }

    @classmethod
    def setUpClass(cls):
        with open(ADR, encoding="utf-8") as f:
            text = f.read()
        table = text.split("## The recipe of the set", 1)[1].split("\n## ", 1)[0]
        cls.cells = {}
        for line in table.splitlines():
            parts = [p.strip() for p in line.strip().strip("|").split("|")]
            if len(parts) >= 2 and parts[0] and not set(parts[0]) <= set("-: "):
                cls.cells[parts[0]] = parts[1]

    def _cell(self, key):
        hits = [v for k, v in self.cells.items() if k.startswith(key)]
        self.assertEqual(len(hits), 1, f"recipe row {key!r} not found once in ADR 0006")
        return hits[0]

    def test_shares(self):
        for key, consts in self.ROWS.items():
            with self.subTest(row=key):
                cell = re.sub(r"`[^`]*`", "", self._cell(key))  # paths in backticks carry digits of their own
                adr = [float(x) for x in re.findall(r"\d+\.\d+", cell)]
                if key == "canvas":
                    adr = adr[:4]
                self.assertEqual(adr, [float(c) for c in consts()], f"ADR 0006: {self._cell(key)!r}")

    def test_resolution(self):
        """R28: the sheet's sides and the limits of the objects in pixels"""
        cell = self._cell("the sheet's resolution").replace("R28", "")
        ints = [int(x) for x in re.findall(r"\d+", cell)]
        o = sp.OBJ_PX
        self.assertEqual(ints, [*sp.SHEET_SHORT, *o["wall"], *o["door"], sp.LONG_MAX])

    def test_canvas_and_wall_styles(self):
        self.assertIn(f"{sp.SIZE} px", self._cell("canvas"))
        self.assertEqual(re.findall(r"[\w-]+", self._cell("wall styles").split(" equally")[0]), sp.WALL_STYLES)
        self.assertIn("no group is hatched", self._cell("pillars"))  # R43
        self.assertEqual(re.findall(r"\d+\.\d+", self._cell("wall styles")), [])  # no share: the styles are equal
        self.assertIn(f"free-standing pillar at most {sp.GREY_FREE_PILLAR_MAX},", self._cell("pillars"))  # R41
        self.assertIn("{}-{} levels".format(*sp.FAINT_DEPTH), self._cell("a faint pattern in solid walls"))  # R44

    def test_piece_folders(self):
        self.assertIn(f"`{sp.FURN_DIR}`", self._cell("furniture"))
        self.assertIn(f"`{sp.NEG_DIR}`", self._cell("negative pieces"))


class TestSheetResolution(unittest.TestCase):
    """R28: the sheet resampled to a short side in SHEET_SHORT (the long side at most LONG_MAX), the labels with it"""

    def test_sizes_and_labels(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "r28")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                sp.generate(out, 6, 11)
            with open(os.path.join(out, "instances_synth.json"), encoding="utf-8") as f:
                coco = json.load(f)
            for im in coco["images"]:
                w, h = im["width"], im["height"]
                g = cv2.imread(os.path.join(out, "images", im["file_name"]), cv2.IMREAD_UNCHANGED)
                self.assertEqual(g.shape[:2], (h, w))
                self.assertLessEqual(max(w, h), sp.LONG_MAX)
                capped = max(w, h) >= sp.LONG_MAX - 1
                self.assertTrue(min(w, h) >= sp.SHEET_SHORT[0] - 1 or capped, (w, h))
                walls = []
                for a in coco["annotations"]:
                    if a["image_id"] == im["id"]:
                        p = np.array(a["segmentation"][0]).reshape(-1, 2)
                        self.assertTrue((p >= -0.5).all() and (p[:, 0] <= w + 0.5).all() and (p[:, 1] <= h + 0.5).all())
                        if sp.CATS[a["category_id"]] == "wall":
                            walls.append(min(cv2.minAreaRect(np.float32(p))[1]))
                # the object limits of R28: the median wall not under its minimum (rounding of the resample aside)
                self.assertTrue(capped or np.median(walls) >= sp.OBJ_PX["wall"][0] - 0.5, (w, h, np.median(walls)))

    def test_colour_keeps_brightness(self):
        """R30: a colour plan greys back to its grey plan (the zones aside); black and white stay"""
        rnd = random.Random(3)
        g = np.tile(np.arange(256, dtype=np.uint8), (64, 1))
        roles = (np.arange(64)[:, None] * len(sp.ROLES) // 64).repeat(256, 1).astype(np.uint8)
        zones, sp.P_ZONES = sp.P_ZONES, 0.0
        try:
            for _ in range(20):
                c = sp.colourize(g, roles.copy(), [], [(0, 0), (1, 0), (1, 1)], rnd)
                back = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY).astype(int)
                self.assertLessEqual(np.abs(back - g).max(), 8)  # the paper cast: a few levels on the light
                self.assertTrue((c[:, 0] <= 1).all())
        finally:
            sp.P_ZONES = zones


# ... the set as a file ................................................................................................
class TestDeterminism(unittest.TestCase):
    def test_same_seed_same_set(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = os.path.join(d, "a"), os.path.join(d, "b")
            sp.generate(a, 3, 5)
            sp.generate(b, 3, 5)
            self.assertTrue(filecmp.cmp(f"{a}/instances_synth.json", f"{b}/instances_synth.json", shallow=False))
            names = sorted(os.listdir(f"{a}/images"))
            self.assertEqual(names, sorted(os.listdir(f"{b}/images")))
            _, mismatch, errors = filecmp.cmpfiles(f"{a}/images", f"{b}/images", names, shallow=False)
            self.assertEqual((mismatch, errors), ([], []))


class TestAudit(unittest.TestCase):
    """tools/audit_synth.py runs over a set and reports every check of ADR 0006 (the audit of a built set)"""

    def test_report(self):
        import audit_synth
        with contextlib.redirect_stderr(io.StringIO()):
            report, failed = audit_synth.audit(OUT)
        self.assertEqual(report["plans"], N_PLANS)
        self.assertEqual(set(report["checks"]), set(audit_synth.LIMITS))
        self.assertEqual(failed, [k for k, c in report["checks"].items() if c["over"]])
        self.assertEqual(report["checks"]["no_labels"]["count"], 0)


class TestCoco(unittest.TestCase):
    def test_categories(self):
        self.assertEqual(COCO["categories"], [{"id": i, "name": c} for i, c in enumerate(sp.CATS)])

    def test_ids_and_images(self):
        self.assertEqual([im["id"] for im in COCO["images"]], list(range(N_PLANS)))
        self.assertEqual([a["id"] for a in COCO["annotations"]], list(range(len(COCO["annotations"]))))
        for im in COCO["images"]:
            g = cv2.imread(os.path.join(OUT, "images", im["file_name"]), cv2.IMREAD_UNCHANGED)
            self.assertIsNotNone(g, im["file_name"])
            self.assertEqual((g.shape[:2], g.dtype), ((im["height"], im["width"]), np.uint8))  # R30: grey or BGR
            w, h = im["width"], im["height"]  # R27: the long side SIZE, square or an aspect within ASPECT
            self.assertEqual(max(w, h), sp.SIZE)
            self.assertTrue(w == h or sp.ASPECT[0] - 0.01 <= max(w, h) / min(w, h) <= sp.ASPECT[1] + 0.01, (w, h))
            self.assertTrue(ANNS[im["id"]], f"{im['file_name']} has no labels")

    def test_polygons(self):
        for a in COCO["annotations"]:
            p = _poly(a)
            name = sp.CATS[a["category_id"]]
            with self.subTest(id=a["id"], cls=name):
                self.assertTrue(((p >= 0) & (p <= sp.SIZE - 1)).all(), "outside the canvas")
                self.assertGreater(a["area"], 0)
                # the area is of the polygon before its corners were rounded to 0.01 px
                self.assertAlmostEqual(a["area"], float(cv2.contourArea(p)), delta=0.01 * cv2.arcLength(p, True))
                # the box is of the corners rounded to whole pixels before they were rounded to 0.01 px: 1 px off
                box = cv2.boundingRect(np.round(p).astype(np.int32))
                self.assertLessEqual(max(abs(u - v) for u, v in zip(a["bbox"], box)), 1, (a["bbox"], box))
                self.assertEqual(a["iscrowd"], 0)
                if name == "wall" or name in GAP_CLASSES:
                    self.assertEqual(len(p), 4, "a wall piece or a gap is a 4-corner polygon")

    def test_attributes(self):
        styles = set(sp.WALL_STYLES)
        for a in COCO["annotations"]:
            name = sp.CATS[a["category_id"]]
            with self.subTest(id=a["id"], cls=name):
                if name == "wall":
                    self.assertIn(a.get("style"), styles)
                elif name in DOOR_CLASSES:
                    self.assertIn("hinge", a.get("door_kp", {}))
                else:
                    self.assertNotIn("door_kp", a)
                    self.assertNotIn("style", a)

    def test_no_folding_door_class(self):
        """ADR 0001: the folding door is door2; door-f stays in CATS for the ids only and is never labelled"""
        self.assertNotIn(sp.CATS.index("door-f"), {a["category_id"] for a in COCO["annotations"]})


class TestWindowBand(unittest.TestCase):
    """docs/adr/0006 R45: a window is labelled as the band of its lines; nothing of it but the sill is drawn outside"""

    def test_drawn_inside_the_label(self):
        rnd = random.Random(5)
        for i in range(400):
            look = dict(sp.window_look(rnd), sill=False)
            t, L = rnd.uniform(3, 30), rnd.uniform(20, 150)
            ang = math.radians(rnd.choice([0, 90, rnd.uniform(0, 180)]))
            wl = sp.Wall((256.0, 256.0), (256 + L * math.cos(ang), 256 + L * math.sin(ang)), t)
            band = sp.window_band(t, look)
            wl.win = {(0, wl.len): band}
            img = np.full((512, 512), 255, np.uint8)
            sp.draw_window(img, wl, 0, wl.len, 0, rnd, look, band)
            lab = np.zeros_like(img)
            cv2.fillPoly(lab, [np.round(np.float32(sp.window_label(wl, 0, wl.len))).astype(np.int32)], 1)
            # an antialiased line spills a pixel, a tilted one rounded to whole pixels half a pixel more
            lab = cv2.dilate(lab, np.ones((5, 5), np.uint8))
            n0, n1, k = band
            with self.subTest(i=i, look=look, t=round(t, 1)):
                self.assertFalse(((img < 200) & (lab == 0)).any(), "ink outside the label")
                self.assertTrue(-t / 2 <= n0 <= n1 <= t / 2)
                self.assertTrue(k == 1 or (n1 - n0) / (k - 1) >= 2 - 1e-9, "lines closer than 2 px")
                if k > 1 and look["inset"] is None:
                    self.assertEqual((n0, n1), (-t / 2, t / 2), "a flush window is the whole gap")

    def test_sills_on_swing_doors_only(self):
        """R46: a sill is flagged on swing doors only, and the set of the tests has some"""
        flagged = [sp.CATS[a["category_id"]] for a in COCO["annotations"] if a.get("sill")]
        self.assertTrue(flagged, "no door with a sill in the set of the tests")
        self.assertLessEqual(set(flagged), {"door", "door2", "door-f"})

    def test_sill_outside_the_label(self):
        rnd = random.Random(6)
        look = {"k": 3, "inset": None, "face": 0, "ends": False, "boss": False, "sill": True}
        wl = sp.Wall((100.0, 200.0), (300.0, 200.0), 10.0)
        band = sp.window_band(10.0, look)
        wl.win = {(0, wl.len): band}
        img = np.full((400, 400), 255, np.uint8)
        sp.draw_window(img, wl, 0, wl.len, 0, rnd, look, band)
        ys = np.nonzero((img < 200).any(1))[0]
        self.assertTrue(ys.min() < 195 or ys.max() > 205, "the sill stands off a face")


# ... labels against what is drawn ......................................................................................
class TestLabels(unittest.TestCase):
    def test_cuts_inside_their_wall_and_disjoint(self):
        for i, plan in enumerate(PLANS):
            for wl in plan["walls"]:
                cuts = sorted(c[:3] for c in wl.cuts)
                for a, b, kind in cuts:
                    with self.subTest(plan=i, cut=kind):
                        self.assertLess(a, b)
                        self.assertGreaterEqual(a, -wl.e0 - 1e-6)
                        self.assertLessEqual(b, wl.len + wl.e1 + 1e-6)
                for (_, b1, k1), (a2, _, k2) in zip(cuts, cuts[1:]):
                    with self.subTest(plan=i, cuts=(k1, k2)):
                        self.assertGreaterEqual(a2, b1 - 1e-6, "two gaps overlap in one wall")

    def test_every_gap_but_empty_is_labelled_once(self):
        """ADR 0001: an empty passage is not labelled; every other gap is, once, by its class"""
        for i, plan in enumerate(PLANS):
            cuts = collections.Counter(sp.cut_class(c[2], c[4] if len(c) > 4 else 0)
                                       for wl in plan["walls"] for c in wl.cuts if c[2] != "empty")
            labels = collections.Counter(sp.CATS[a["category_id"]] for a in ANNS[i] if a["category_id"])
            self.assertEqual(labels, cuts, f"plan {i}")

    def test_one_drawing_one_class(self):
        """ADR 0001: a drawing is never labelled two ways -- no two gap / door labels cover the same place"""
        for i in range(N_PLANS):
            ms = [(sp.CATS[a["category_id"]], _mask(a)) for a in ANNS[i] if a["category_id"]]
            for j in range(len(ms)):
                for k in range(j + 1, len(ms)):
                    inter = (ms[j][1] & ms[k][1]).sum()
                    if inter:
                        iou = inter / (ms[j][1] | ms[k][1]).sum()
                        self.assertLess(iou, 0.5, f"plan {i}: {ms[j][0]} and {ms[k][0]} are one drawing")

    def test_faint_fill_stays_a_dark_wall(self):
        """R44: the pattern only lightens the ink, by FAINT_DEPTH at most, inside the mask only; darker than any grey"""
        self.assertLess(60 + sp.FAINT_DEPTH[1], 110)  # the darkest grey wall (render(): 110..190)
        mask = np.zeros((sp.SIZE, sp.SIZE), np.uint8)
        mask[100:140, 50:600] = 255
        for kind in sp.FAINT_KINDS:
            for ink, depth in ((0, sp.FAINT_DEPTH[0]), (60, sp.FAINT_DEPTH[1])):
                with self.subTest(kind=kind, ink=ink):
                    img = np.full((sp.SIZE, sp.SIZE), 255, np.uint8)
                    img[mask > 0] = ink
                    sp.faint_fill(img, mask, ink, kind, depth, random.Random(3))
                    inside = img[mask > 0]
                    self.assertTrue((img[mask == 0] == 255).all())
                    self.assertGreaterEqual(int(inside.min()), ink)
                    self.assertLessEqual(int(inside.max()), ink + depth)
                    self.assertGreater(int(inside.max()), int(inside.min()), "no pattern drawn")
        for i, plan in enumerate(PLANS):
            for wl in plan["walls"]:
                if wl.faint:
                    self.assertEqual(wl.style, "solid", f"plan {i}")
                    self.assertIn(wl.faint, sp.FAINT_KINDS)

    def test_no_hollow_no_hatched_wall(self):
        """R42, R43: no wall is an empty outline and none is hatched -- solid, grey or grey-framed only"""
        self.assertEqual(sp.WALL_STYLES, ["solid", "grey", "grey-framed"])
        for i, plan in enumerate(PLANS):
            for wl in plan["walls"]:
                self.assertIn(wl.style, sp.WALL_STYLES, f"plan {i}")

    @unittest.expectedFailure  # 2026-12-04: ~0.7 empty gaps per labelled one in inner walls, ~0.85 in outer
    def test_as_many_empty_gaps_as_labelled(self):
        """ADR 0006 recipe / 0007: as many unlabelled empty gaps as labelled ones, outer and inner walls apart"""
        for outer in (True, False):
            empty = labelled = 0
            for plan in PLANS:
                for wl in plan["walls"]:
                    if wl.outer == outer and not wl.pillar:
                        empty += sum(c[2] == "empty" for c in wl.cuts)
                        labelled += sum(c[2] != "empty" for c in wl.cuts)
            with self.subTest(outer=outer):
                self.assertGreaterEqual(empty, 0.9 * labelled, f"{empty} empty against {labelled} labelled")


# ... the drawing rules of ADR 0006 ......................................................................................
class TestFurnitureRules(unittest.TestCase):
    def test_pieces_were_made(self):
        self.assertGreater(len(PIECES), 4 * N_PLANS)  # 5 to 10 a plan, by the seed
        stamps = any(src == "stamp" for src, *_ in PIECES)
        if not sp.P_FURN_STAMP:  # R29: none of the old hand-labelled set
            self.assertFalse(stamps, "a real piece used though its share is 0")
        elif os.path.isfile(os.path.join(sp.FURN_DIR, "index.json")):
            self.assertTrue(stamps, "no real piece used")

    def test_r10_short_side(self):
        """R10: the short side of a piece is at least max(8 px, two median wall thicknesses of its plan)"""
        for src, kind, P, look in PIECES:
            with self.subTest(src=src, kind=kind):
                self.assertGreaterEqual(min(P.shape) + 1, max(8, 2 * look["t_med"]))

    def test_r11_never_darker_than_walls(self):
        """R11: furniture is drawn in the walls' ink or lighter, never darker"""
        for src, kind, P, look in PIECES:
            with self.subTest(src=src, kind=kind):
                self.assertGreaterEqual(int(P.min()), look["ink"])

    @unittest.expectedFailure  # 2026-12-04: on dense plans (thin walls) small drawn symbols merge into solid
    def test_r1_no_solid_stroke(self):  # strokes: the double rim of a bath, the leaves of a plant, the tap of a sink
        """R1: no part of a piece is a solid stroke. A stroke is measured as in R15: as thick as 0.6 of the plan's
        median wall, two median wall thicknesses long"""
        bad = collections.Counter()
        for src, kind, P, look in PIECES:
            t = max(3, int(round(0.6 * look["t_med"])))
            dark = (P <= (int(P.min()) + 255) // 2).astype(np.uint8)
            core = cv2.erode(dark, np.ones((t, t), np.uint8))
            _, _, stats, _ = cv2.connectedComponentsWithStats(core)
            if any(max(s[2], s[3]) + t - 1 >= 2 * look["t_med"] for s in stats[1:]):
                bad[f"{src}:{kind}"] += 1
        self.assertFalse(bad, f"pieces with a solid stroke: {dict(bad)}")


class TestFloorRules(unittest.TestCase):
    def test_r14_floor_lighter_than_walls(self):
        """R14: a floor is lighter than every wall tone of its plan by 40 levels (capped at 248 by the generator).
        Checked on the tones that cover a large area: the faint tile grid and threshold lines are not floors"""
        self.assertTrue(FLOORS, "no plan with floor tones in the test set")
        for n, (img, tones) in enumerate(FLOORS):
            lo = min(248, max(tones + [0]) + 40)
            # one-pixel lines are not floors: a tile grid (3 px apart on a dense plan) and threshold lines go under a
            # max filter wider than the grid, the floors (large areas) stay
            flat = cv2.medianBlur(cv2.dilate(img, np.ones((7, 7), np.uint8)), 5)
            vals, cnt = np.unique(flat[flat < 255], return_counts=True)
            floors = vals[cnt > 0.02 * cnt.sum()]
            if not floors.size:  # every room skipped: no floor tone on this plan
                continue
            with self.subTest(plan=n):
                self.assertGreaterEqual(int(floors.min()), lo)


if __name__ == "__main__":
    unittest.main()
