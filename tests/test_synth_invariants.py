"""
Invariants of the synthetic plans (tools/training/generator/common/synth_plans.py) against the rules and the recipe of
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
from unittest import mock

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.join(ROOT, "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import synth_plans as sp  # noqa: E402

SPECS = os.path.join(os.path.dirname(ROOT), "docs", "specs", "simulator")  # the specs of the simulator (ADR 0006 until 2026-12-09)
N_PLANS, SEED = 30, 11
GAP_CLASSES = ("window", "opening", "door-s")  # a rectangle in the gap (R45: the window's band; R64)
DOOR_CLASSES = ("door", "door2", "door-f")  # labelled as gap + swing (R57), with door_kp

# filled in by setUpModule
OUT = None  # folder of the set
COCO = None
ANNS = None  # image_id -> [annotation]
PLANS = []  # per plan: {"walls", "rooms", "poly", "look"} as render() left them
PIECES = []  # every furniture piece PLACED on a plan: (source, kind, P, walls' look of its plan)
_PENDING = []  # the piece made last, until furnish() places it (counts it with _look("wall")) or drops it
FLOORS = []  # per floor_fills() call: (image after, walls' tones of the plan)
_TMP = None
_MARK = [0]  # how many pieces were recorded before the plan being drawn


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

    def again(walls, *_):
        if PLANS and PLANS[-1]["walls"] is walls:
            del PIECES[PLANS.pop()["pieces"]:]
        _MARK[0] = len(PIECES)

    def drop(*_):  # furnish() rejected the last piece; the negatives and phantoms that follow count look-alikes too
        _PENDING.clear()

    origs = {
        # a plan drawn again (a thin leaf with no clean room taken back): its first drawing's records dropped
        "render": _wrap("render", lambda img, walls, rooms, poly, rnd: PLANS.append(
            {"walls": walls, "rooms": rooms, "poly": poly, "look": dict(sp._WLOOK), "pieces": _MARK[0],
             "tscale": sp._TSCALE, "cells": list(sp._CELLS), "winlook": sp._WINLOOK,
             "door": (sp._DOOR_W, sp.SIZE, sp._DK, sp._WINLOOK)}),
                        before=again),
        # a stamp is made before the size check, a drawn symbol after it: both wait for _look("wall")
        "furniture_stamp": _wrap("furniture_stamp", lambda r, *a: made(("stamp", r[1], r[0], dict(sp._WLOOK)))),
        "_symbol": _wrap("_symbol", lambda P, kind, *a: made(("drawn", kind, P, dict(sp._WLOOK)))),
        "_look": _wrap("_look", before=look),
        "furnish": _wrap("furnish", drop),
        "paste_negatives": _wrap("paste_negatives", before=drop),
        "phantom": _wrap("phantom", before=drop),
        # R1: a piece refused for a solid stroke is never placed; without this it waited for the next _look("wall")
        "solid_stroke": _wrap("solid_stroke", lambda r, *a: drop() if r else None),
        "floor_fills": _wrap("floor_fills", lambda _, img, *a: FLOORS.append(
            (img.copy(), list(sp._WLOOK["tones"])))),
    }
    try:
        sheet_long, sp.SHEET_LONG = sp.SHEET_LONG, None  # the rules are checked in the drawing's pixels (R28 off)
        turn, sp.P_TURN = sp.P_TURN, 0.0  # ... and its axes (R91 off; TestSheetResolution draws turned sheets)
        square, sp.SQUARE_SHEET = sp.SQUARE_SHEET, False  # ... and its frame (the square sheet off)
        try:
            sp.generate(OUT, N_PLANS, SEED)
        finally:
            sp.SHEET_LONG, sp.P_TURN, sp.SQUARE_SHEET = sheet_long, turn, square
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
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "training", "generator", "common", "synth_plans.py"), "--help"],
                           capture_output=True, text=True, check=True)
        opts = set(re.findall(r"(?<![\w-])(--?[a-zA-Z][\w-]*)", r.stdout))
        self.assertEqual(opts, {"-h", "--help", "--n", "--seed", "--preview", "--preview-n"})


@unittest.skipUnless(os.path.isdir(SPECS), "docs/specs/simulator is not here (the specs stand in the folder above the checkout, not published)")
class TestRecipeMirrorsAdr(unittest.TestCase):
    """every share of the recipe tables of docs/specs/simulator equals its constant in tools/training/generator/common/synth_plans.py"""

    # the row of the recipe table (its first cell starts so) -> the constants, in the order the numbers stand there
    ROWS = {
        "canvas": lambda: [sp.SIZE / 640],
        "a turned sheet (R91)": lambda: [sp.P_TURN, *{abs(v) for v in sp.TURN_DEG}],  # the same either way
        "stairs with a turn": lambda: [sp.FURN_W[sp.FURN.index("stairs-turn")], *sp.STAIR_TURN_W],
        "narrow rims at the wall": lambda: [sp.P_RIM, *sp.RIM_IN, sp.P_RIM, *sp.RIM_IN],  # square share, aspect, "pixel scale 1 .. 1.6"
        "plans over the whole frame; thick outer walls": lambda: [sp.P_TIGHT, sp.P_THICK],
        "chamfered corners": lambda: [sp.P_CHAMFER],
        "inner walls in their own style": lambda: [sp.MIX_STYLES],
        "a faint pattern in solid walls": lambda: [sp.P_FAINT_FILL],
        "balconies": lambda: [sp.P_WIN_BALCONY, sp.BALCONY_GAPS, sp.P_BALCONY_CROSS, sp.P_BALCONY_DOUBLE],
        "sills in door gaps": lambda: [sp.P_DOOR_SILL_V101 if sp.DOORS_V101 else sp.P_DOOR_SILL],
        "passages kept clear": lambda: [sp.CLEAR_DEPTH, sp.CLEAR_MIN, sp.CLEAR_MAX],
        "anything right against a window": lambda: [sp.P_AT_WIN, sp.AT_WIN_TOILET, sp.AT_WIN_SMALL, sp.AT_WIN_TOILET_BIG, sp.AT_WIN_OUT, *sp.AT_WIN_OUT_ALONG,
                                                           sp.AT_WIN_FLUSH, *sp.AT_WIN_FLUSH_ALONG, sp.AT_WIN_CLOSET,
                                                           *sp.AT_WIN_CLOSET_ALONG, *sp.AT_WIN_CLOSET_DEPTH],  # 8 throws: a whole number
        "figured gaps": lambda: [sp.P_FIG, sp.FIG_GAPS, *sp.FIG_NARROW, *sp.FIG_WIDEN, sp.FIG_KEEP, sp.FIG_SPLAY],
        "windows sunk into the wall": lambda: [sp.P_WIN_SUNK, *sp.WIN_SUNK_DEPTH],
        "a line along the outer face; piers between windows": lambda: [sp.P_FACE_LINE, sp.PIER_WIN, *sp.PIER_WIN_LEN],
        "window lengths": lambda: [sp.WIN_MIN_T, sp.WIN_MAX_N],
        "windows through posts": lambda: [sp.P_WIN_POSTS, *sp.WIN_POST_LEN, sp.WIN_POST_MIN],
        "rows of small windows": lambda: [sp.P_WIN_ROW],
        "window lines against their wall and paper": lambda: [sp.WIN_EDGES_T, sp.WIN_BG_OVER, sp.WIN_MIN_T, sp.HAIR_SEEN],
        "type 1's middle bar and knots": lambda: [*sp.WIN_THICK_KNOT_STEP],
        "pale letters across walls": lambda: [sp.P_WALL_LETTERS, *sp.WALL_LETTERS_H, *sp.WALL_LETTERS_K,
                                              sp.WALL_LETTERS_HOLLOW],
        "plants on walls": lambda: [sp.P_WALL_PLANT, *sp.WALL_PLANT_AT, sp.WALL_PLANT_FICUS],
        "a sill off a face": lambda: [sp.P_WIN_SILL, *sp.WIN_SILL_DEPTH, sp.WIN_SILL_OVER],
        "walls with a jog": lambda: [sp.P_JOG, *sp.JOG_OFF],
        "the length of a window, a sliding door, an opening, an empty passage": lambda: [*sp.GAP_LAW_W, *sp.SLIDE_LEN_DOORS,
                                                                                          *sp.OPEN_LEN, *sp.GAP_EMPTY_LEN],
        "the mark of an entrance": lambda: [sp.P_ENTRY, sp.ENTRY_TWO, *sp.ENTRY_STEP_ALONG, *sp.ENTRY_STEP_DEPTH,
                                            sp.ENTRY_AT_DOOR],
        "windows with ends of their own": lambda: [sp.P_WIN_FLUSH, sp.P_WIN_DOOR, *sp.WIN_DOOR_POST],
        "door look-alikes glued to walls": lambda: [*sp.FALSE_DOORS_N, sp.GLUED_SWING_DOUBLE],
        "window look-alikes glued to walls": lambda: [sp.P_WIN_GLUED],  # switched off 2026-12-10
        "framed outer walls": lambda: [sp.P_FRAMED_WALL, sp.FRAMED_WALLS, *sp.FRAMED_STRIP_W, *sp.FRAMED_RIB_STEP,
                                       sp.FRAMED_RUN_MIN],
        "thin lines at the edge of a gap": lambda: [sp.P_LOGGIA, *sp.LOGGIA_LEN, sp.EDGE_GAPS, sp.EDGE_SOLID,
                                                    *sp.EDGE_SOLID_W],
        "the windows' lines against their wall (R78)": lambda: [*sp.WIN_INK_TONES],
        "pale windows": lambda: [sp.P_WIN_PALE, *sp.WIN_PALE_UNDER],
        "the background of a window": lambda: [sp.WIN_PAPER_TONE],
        "windows by the thickness of their wall": lambda: [sp.WIN_THIN_T, sp.P_WIN_THIN, sp.WIN_STEP_NET, sp.WIN_STEP_NET_FREE],
        "window types (R45)": lambda: [*sp.WIN_TYPES_W, *sp.WIN1_MID_W, sp.P_WIN1_KENDS, *sp.WIN_DASH, *sp.WIN3_LINES_W, *sp.WIN4_LINES_W,
                                       *sp.WIN_INSET_W, sp.P_WIN_TO_FACE, sp.WIN_FACE_MIN[1], sp.P_WIN_RIMS, sp.P_WIN_ENDS,
                                       sp.P_WIN_BOSS, sp.WIN_BOSS_HOLLOW, sp.P_WIN3_UNEVEN, *sp.WIN3_INNER_W, *sp.WIN3_GAP, sp.WIN4_EQUAL],
        "windows wider than their thin wall": lambda: [sp.P_WIN3_WIDE, *sp.WIN3_WIDE_T],
        "pillar rows": lambda: [sp.P_PILLAR_ROW],
        "strips glued": lambda: [sp.P_WALL_STRIP],
        "a sheet that does not fill the frame": lambda: [sp.P_SHEET],
        "a small picture blown up": lambda: [sp.P_SOFT],
        "the lines a wall's windows take": lambda: [sp.WIN_THIN_T, sp.WIN_STEP_NET, sp.WIN_STEP_NET_FREE],
        "the subtypes of a sliding door": lambda: [],
        "the snake of a sliding door": lambda: [*sp.SLIDE_OVER, sp.SLIDE_JAMB_BOX, *sp.SLIDE_JAMB_SIZE, sp.SLIDE_JAMB_ROOM],
        "openings in an inner wall": lambda: [*sp.OPEN_LEN],
        "the subtypes of an opening": lambda: [],
        "the gap of an opening": lambda: [*sp.WALL_OFF],
        "dense plans": lambda: [sp.P_DENSE],
        "closet strips": lambda: [sp.P_CLOSETS, sp.CLOSET_CLEAR],
        "a corridor ending in an empty passage": lambda: [sp.P_HALL],
        "a garage front; a patio outline": lambda: [*sp.GARAGE_LEN, sp.P_PATIO],
        "dimension chains,": lambda: [sp.P_DIMS],
        "dimension chains inside rooms": lambda: [sp.P_INNER_DIM],
        "large-scale plans": lambda: [sp.P_GRAND, *sp.GRAND_T_IN],
        "floor tones per room": lambda: [sp.P_FLOOR, sp.FLOOR_PLAN],
        "clean white plans": lambda: [sp.P_CLEAN],
        "small marks": lambda: [sp.P_MARKS, sp.MARK_LIGHT, sp.MARK_SOFT, sp.MARK_GREY_CIRCLE, sp.MARK_TEXTURE,
                                sp.MARK_INK_SQUARE, sp.MARK_NO_OUTLINE, sp.MARK_PLAIN_FIRST],
        "door jambs": lambda: [sp.P_JAMBS],
        "clutter pressed to the walls": lambda: [sp.P_CLUTTER],
        "text": lambda: [sp.P_TTF, sp.P_SLANT, sp.P_CYR, sp.P_EAST, sp.P_DOOR_TEXT],
        "room labels over door swings": lambda: [sp.DOOR_TEXT_EACH, sp.DOOR_TEXT_BLOCK],
        "sidelights; the whole sweep of a double door": lambda: [sp.P_SIDELIGHT, sp.P_SIDELIGHT_TWO, sp.P_DOOR2_SWEEP],
        "furniture": lambda: [*sp.FURN_SCALE, sp.P_FURN_STAMP],
        "armchairs turned by an angle": lambda: [sp.P_TILT, sp.TILT_CORNER, sp.P_NEAR_GAP],
        "arcs that are no door": lambda: [sp.P_ARC],
        "doors with no opening": lambda: [*sp.FALSE_DOORS_N, sp.FALSE_AIR_OFF],
        "two doors at a joining wall": lambda: [sp.P_DOOR_T, sp.DOOR_T_JOINTS, *sp.DOOR_T_OFF],
        "two doors through a pier": lambda: [sp.P_DOOR_PIER, sp.DOOR_PIER_WALLS, *sp.DOOR_PIER],
        "fireplaces": lambda: [sp.P_FIRE, *sp.FIRE_SUB],
        "fireplace sizes": lambda: [*sp.FIRE_LEN, *sp.FIRE_DEPTH, *sp.FIRE_OUT, *sp.FIRE_BOX, *sp.FIRE_BOX_INSET,
                                    *sp.FIRE_BOX_LW],
        "fireplace firebox": lambda: [*sp.FIRE_MOUTH, *sp.FIRE_BACK],
        "fireplace hearth": lambda: [*sp.FIRE_HEARTH, *sp.FIRE_HEARTH_DEPTH, *sp.FIRE_HEARTH_WIDE],
        "fireplace fill and marks": lambda: [sp.FIRE_GREY, sp.FIRE_FLAME, sp.FIRE_FP],
        "negative pieces": lambda: [sp.P_NEG],
        "colour": lambda: [sp.P_COLOUR, sp.COLOUR_SAT[0], sp.P_ZONES],
    }

    @classmethod
    def setUpClass(cls):
        cls.cells = {}
        for name in sorted(os.listdir(SPECS)):  # the recipe rows of every spec, each under its "## The recipe"
            if not (name.startswith("spec_simulator_") and name.endswith(".md")):
                continue
            with open(os.path.join(SPECS, name), encoding="utf-8") as f:
                text = f.read()
            if "\n## The recipe" not in text:
                continue
            table = text.split("\n## The recipe", 1)[1].split("\n## ", 1)[0]
            for line in table.splitlines():
                parts = [p.strip() for p in line.strip().strip("|").split("|")]
                if line.startswith("|") and len(parts) >= 2 and parts[0] != "what" and \
                        not set(parts[0]) <= set("-: "):
                    cls.cells[parts[0]] = parts[1]

    def _cell(self, key):
        hits = [v for k, v in self.cells.items() if k.startswith(key)]
        self.assertEqual(len(hits), 1, f"recipe row {key!r} not found once in docs/specs/simulator")
        return hits[0]

    def test_shares(self):
        for key, consts in self.ROWS.items():
            with self.subTest(row=key):
                cell = re.sub(r"`[^`]*`", "", self._cell(key))  # paths in backticks carry digits of their own
                cell = re.sub(r"~~.*?~~", "", cell)  # a rule struck through is history, not the recipe
                adr = [float(x) for x in re.findall(r"\d+\.\d+", cell)]
                if key == "canvas":
                    adr = adr[:1]
                self.assertEqual(adr, [float(c) for c in consts()], f"docs/specs/simulator: {self._cell(key)!r}")

    def test_resolution(self):
        """R28: the sheet grid (0033) and the limits of the objects in pixels"""
        cell = self._cell("the sheet's resolution").replace("R28", "")
        nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", cell)]
        o = sp.OBJ_PX
        self.assertEqual(nums, [*sp.SHEET_LONG, sp.SHEET_STEP, sp.SHEET_ASPECT_MAX, 1, len(sp.SHEET_CELLS), 33,
                                *o["wall"], *o["door"]])
        self.assertEqual(sp.SHEET_LONG, (sp.SHEET_LONG_MIN, sp.SHEET_LONG_MAX))
        self.assertEqual(len(sp.SHEET_CELLS), 123)

    def test_canvas_and_wall_styles(self):
        self.assertIn(f"{sp.SIZE} px", self._cell("canvas"))
        self.assertEqual(re.findall(r"[\w-]+", self._cell("wall styles").split(" in ")[0]), sp.WALL_STYLES)
        self.assertIn("no group is hatched", self._cell("pillars"))  # R43
        self.assertEqual([float(x) for x in re.findall(r"\d+\.\d+", self._cell("wall styles"))], list(sp.WALL_STYLE_W))
        self.assertIn(f"grey group {sp.GREY_MIN}-{sp.GREY_MAX}", self._cell("wall styles"))  # 2026-12-16
        self.assertIn(f"grey-framed group {sp.GREY_MIN}-{sp.GREY_FRAMED_MAX}", self._cell("wall styles"))
        self.assertIn(f"free-standing pillar at most {sp.GREY_PILLAR_MAX}", self._cell("pillars"))  # R41
        self.assertIn("{}-{} levels".format(*sp.FAINT_DEPTH), self._cell("a faint pattern in solid walls"))  # R44

    def test_piece_folders(self):
        self.assertIn(f"`{sp.FURN_DIR}`", self._cell("furniture"))
        self.assertIn(f"`{sp.NEG_DIR}`", self._cell("negative pieces"))


class TestSheetResolution(unittest.TestCase):
    """R28 (0033): the sheet's long side in SHEET_LONG, its aspect at most SHEET_ASPECT_MAX, the labels with it"""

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
                # a turned sheet: the box round the turned drawing area, up to its diagonal (2026-12-23), shrunk to
                # the network's side only after the augmentation (tools/training/augmentation/augment_set.py)
                top = sp.SHEET_LONG[1] * (math.sqrt(2) if im.get("turn") else 1)
                self.assertTrue(sp.SHEET_LONG[0] - 1 <= max(w, h) <= top + 1, (w, h))
                # drawn big (R94, back 2026-12-22) only a sheet over the network's input (a turned one may also be
                # a turned drawing shrunk to it)
                self.assertTrue("big" not in im or max(w, h) > sp.NET_SIDE + 1, (w, h))
                # a window on every sheet, the big ones too (2026-12-22: 34 of 108 big sheets had none)
                self.assertTrue(any(a["image_id"] == im["id"] and sp.CATS[a["category_id"]] == "window"
                                    for a in coco["annotations"]), (im["file_name"], w, h, "no window"))
                walls = []
                for a in coco["annotations"]:
                    if a["image_id"] == im["id"]:
                        p = np.array(a["segmentation"][0]).reshape(-1, 2)
                        self.assertTrue((p >= -0.5).all() and (p[:, 0] <= w + 0.5).all() and (p[:, 1] <= h + 0.5).all())
                        if sp.CATS[a["category_id"]] == "wall":
                            walls.append(min(cv2.minAreaRect(np.float32(p))[1]))
                # the object limits of R28 at the network's input: the median wall not under its minimum (rounding of
                # the resample aside) unless the sheet is at the most the input takes
                net = min(1.0, sp.NET_SIDE / max(w, h))
                self.assertTrue(net < 1.0 or max(w, h) >= sp.NET_SIDE - 1 or
                                net * np.median(walls) >= sp.OBJ_PX["wall"][0] - 0.5, (w, h, np.median(walls)))
            self.assertTrue(any(im.get("turn") for im in coco["images"]), "R91: no turned sheet among six")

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
    """tools/training/generator/common/audit_synth.py runs over a set and reports every check of ADR 0006 (the audit of a built set)"""

    def test_report(self):
        import audit_synth
        with contextlib.redirect_stderr(io.StringIO()):
            report, failed = audit_synth.audit(OUT)
        self.assertEqual(report["plans"], N_PLANS)
        self.assertEqual(set(report["checks"]), set(audit_synth.CHECKS))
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
            w, h = im["width"], im["height"]  # R27: the long side SIZE, the aspect of a cell of the grid (0033)
            self.assertEqual(max(w, h), sp.SIZE)
            self.assertTrue(any(abs(max(w, h) / min(w, h) - max(c) / min(c)) < 0.01 for c in sp.SHEET_CELLS), (w, h))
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
                corners = lambda r: (r[0], r[1], r[0] + r[2], r[1] + r[3])  # noqa: E731  (each corner 1 px off at most)
                self.assertLessEqual(max(abs(u - v) for u, v in zip(corners(a["bbox"]), corners(box))), 1,
                                     (a["bbox"], box))
                self.assertEqual(a["iscrowd"], 0)
                if name == "window":  # its sill box with it: the figure of the box and the gap (2026-12-14); a band
                    # narrower than the wall also its sunk frame's strips in both wall ends (2026-12-15, _band_label())
                    self.assertIn(len(p), (4, 8, 12, 16), "a window: 4 corners, 4 more for its sill box, 8 for its sunk frame")
                elif name in GAP_CLASSES:
                    self.assertEqual(len(p), 4, "a gap is a 4-corner polygon")
                elif name == "wall":  # R55: less the niche of a figured gap at each end, a step or a splay
                    self.assertIn(len(p), range(4, 9), "a wall piece is a polygon of 4 to 8 corners")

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

    def test_no_double_door_class(self):
        """ADR 0101: no label of the class door2 -- every leaf of a pair, a half of a folding door too, is a door;
        door2 and door-f (ADR 0001) stay in CATS for the ids only, and the network is trained on neither"""
        got = {a["category_id"] for a in COCO["annotations"]}
        self.assertNotIn(sp.CATS.index("door2"), got)
        self.assertNotIn(sp.CATS.index("door-f"), got)
        import scenes
        self.assertEqual(scenes.TRAIN_CLASSES, ["wall", "window", "door", "door-s", "opening"])


class TestGluedLookalikes(unittest.TestCase):
    """docs/adr/0006 R50: a window look-alike is glued off a wall face, never in a gap, a wall or a window's label"""

    def test_off_the_wall_and_the_gap(self):
        rnd = random.Random(4)
        drawn = 0
        for i in range(40):
            t = rnd.uniform(4, 20)
            y = 300.0
            wl = sp.Wall((100.0, y), (900.0, y), t, outer=True)
            a = rnd.uniform(250, 600)
            wl.cuts = [(a, a + rnd.uniform(40, 120), "window", 0, 0)]
            wl.win = {(wl.cuts[0][0], wl.cuts[0][1]): sp.window_band(t, sp.window_look(rnd))}
            poly = [(100, y), (900, y), (900, 900), (100, 900)]  # the outside is above the wall
            img = np.full((1024, 1024), 255, np.uint8)
            gap = np.zeros_like(img)
            cv2.fillPoly(gap, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, t + 2, a=wl.cuts[0][0], b=wl.cuts[0][1]))], 255)
            wall = np.zeros_like(img)
            cv2.fillPoly(wall, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, t))], 1)
            img[(wall > 0) & (gap == 0)] = 0
            before = img.copy()
            old = (sp.CW, sp.CH)
            sp.CW = sp.CH = 1024
            try:
                drawn += sp.glued_lookalikes(img, [wl], gap, poly, 0, rnd)
            finally:
                sp.CW, sp.CH = old
            changed = (img != before) & (img < 200)
            core = cv2.erode(wall, np.ones((3, 3), np.uint8))  # the wall less its face pixels
            with self.subTest(i=i, t=round(t, 1)):
                self.assertFalse((changed & (core > 0)).any(), "drawn inside a wall or its gap")
        self.assertGreater(drawn, 20, "hardly any look-alike drawn")


class TestFlushWindow(unittest.TestCase):
    """docs/adr/0006 R52: a flush window ends at the face of a joint, never over it, the rest kept free"""

    def test_ends_at_a_joint_face(self):
        rnd = random.Random(6)
        found = 0
        for i in range(200):
            t, tp = rnd.uniform(4, 20), rnd.uniform(3, 20)
            wl = sp.Wall((0.0, 0.0), (600.0, 0.0), t, outer=True)
            other = [sp.Wall((0.0, 0.0), (0.0, 400.0), tp), sp.Wall((600.0, 0.0), (600.0, 400.0), tp),
                     sp.Wall((rnd.uniform(150, 450), 0.0), (rnd.uniform(150, 450), 300.0), tp)]
            other[2].p1 = (other[2].p0[0], 300.0)
            sp.block_junctions([wl] + other)
            L = rnd.uniform(20, 160)
            got = sp.flush_window(wl, L, rnd)
            if got is None:
                continue
            found += 1
            a, b = got
            faces = [j1 - 2 for _, j1 in wl.blocked] + [j0 + 2 for j0, _ in wl.blocked]
            with self.subTest(i=i):
                self.assertTrue(min(abs(a - f) for f in faces) < 1 or min(abs(b - f) for f in faces) < 1,
                                "no end at a joint's face")
                for j0, j1 in wl.blocked:  # never over a joint (its 2 px of slack aside)
                    self.assertTrue(b <= j0 + 2.5 or a >= j1 - 2.5, f"over the joint {j0:.1f}-{j1:.1f}")
                self.assertLessEqual(b - a, L + 1e-6)
        self.assertGreater(found, 100)


class TestFiguredGaps(unittest.TestCase):
    """docs/adr/0006 R55: the niche of a figured gap is on its side, out of the wall's label and of the window's, keeps
    its distance; a door keeps its swing"""

    def test_niches(self):
        rnd = random.Random(55)
        old = (sp.P_FIG, sp.FIG_GAPS, sp.PX)
        sp.P_FIG, sp.FIG_GAPS, sp.PX = 1.0, 1.0, 1.0
        poly = [(80.0, 500.0), (920.0, 500.0), (920.0, 950.0), (80.0, 950.0)]  # the wall is the top of the outline
        figured = splayed = 0
        try:
            for i in range(60):
                t = rnd.uniform(8, 24)
                wl = sp.Wall((100.0, 500.0), (900.0, 500.0), t, outer=True)
                ends = [sp.Wall((100.0, 500.0), (100.0, 900.0), t), sp.Wall((900.0, 500.0), (900.0, 900.0), t)]
                walls = [wl] + ends
                sp.block_junctions(walls)
                s0, cuts = 40.0, []
                for kind in rnd.sample(["window", "door", "door2", "door-s", "opening", "window"], 6):
                    L = rnd.uniform(30, 90)
                    s0 += rnd.uniform(0, 40)
                    if s0 + L > wl.len - 30:
                        break
                    cuts.append((s0, s0 + L, kind, rnd.choice([-1, 1]), rnd.choice([0, 1])))
                    s0 += L + rnd.uniform(4, 30)
                wl.cuts = cuts
                look = sp.window_look(rnd)
                wl.win = {(c[0], c[1]): sp.window_band(t, look) for c in cuts if c[2] == "window"}
                wl.sill = set()
                sp.figure_gaps(walls, poly, look, rnd)
                anns = [p for k, p, _ in sp.annotate(walls) if k == "wall"]
                labels = np.zeros((1024, 1024), np.uint8)
                for p in anns:
                    cv2.fillPoly(labels, [sp.ipoly(p)], 1)
                keep = max(2.0, sp.FIG_KEEP * t)
                spans = sorted(sp.fig_span(wl, c[0], c[1]) for c in cuts)
                for c in cuts:
                    a, b, kind, side, hinge = c
                    f = wl.fig.get((a, b))
                    if not f:
                        continue
                    figured += 1
                    splayed += f[4]
                    sg, edge, w0, w1, _ = f
                    with self.subTest(i=i, kind=kind):
                        niche = np.zeros_like(labels)
                        q = sg * t / 2  # the niche itself, not the 1 px past the face of the gap mask
                        pts = [(a, edge), (b, edge), (b + w1, q), (a - w0, q)] if f[4] else \
                            [(a - w0, edge), (b + w1, edge), (b + w1, q), (a - w0, q)]
                        cv2.fillPoly(niche, [sp.ipoly([sp.at(wl.p0, wl.p1, u, v) for u, v in pts])], 1)
                        core = cv2.erode(niche, np.ones((3, 3), np.uint8))  # off the rounded edge
                        self.assertEqual(int((core & labels).sum()), 0, "the niche is in a wall label")
                        narrow = abs(edge + sg * t / 2)  # from the other face to the edge
                        self.assertGreaterEqual(narrow, sp.FIG_NARROW[0] * t - 1e-6)
                        self.assertLessEqual(narrow, sp.FIG_NARROW[1] * t + 1e-6)
                        if kind == "window":
                            self.assertEqual(sg, 1, "a window's niche is inside the plan")
                            lab = np.zeros_like(labels)
                            cv2.fillPoly(lab, [sp.ipoly(sp.window_label(wl, a, b))], 1)
                            self.assertEqual(int((cv2.erode(lab, np.ones((3, 3), np.uint8)) & niche).sum()), 0,
                                             "the window's label reaches into the niche")
                        if kind in ("door", "door2"):
                            self.assertEqual(sg, -side, "a door's niche is on the side of its swing")
                        lo, hi = sp.fig_span(wl, a, b)
                        j = spans.index((lo, hi))
                        if j and w0:  # a side not widened keeps the gap as it was
                            self.assertGreaterEqual(lo - spans[j - 1][1], keep - 1e-6, "too close to the gap before")
                        if j + 1 < len(spans) and w1:
                            self.assertGreaterEqual(spans[j + 1][0] - hi, keep - 1e-6, "too close to the gap after")
                        for j0, j1 in wl.blocked:
                            self.assertTrue(hi <= j0 - keep + 1e-6 or lo >= j1 + keep - 1e-6 or (b <= j0 and not w1) or
                                            (a >= j1 and not w0), "over a joint")
                for p in anns:
                    self.assertGreater(cv2.contourArea(np.float32(p)), 0)
                    self.assertIn(len(p), range(4, 9))
        finally:
            sp.P_FIG, sp.FIG_GAPS, sp.PX = old
        self.assertGreater(figured, 100)
        self.assertGreater(splayed, 20)


class TestDoorBrushes(unittest.TestCase):
    """the swing doors by brushes (the author, 2026-12-24): the arc or the stick, a double one folding too; the
    leaf open at random; the doors with no opening never folding; a double door apart in P_DOOR2_APART"""

    @staticmethod
    def brush(hinge, double):
        code, ang, mode = sp.door_code(hinge)
        if double and code == 2:
            return "fold"
        return {2: "arc", 3: "stick"}[mode]

    def test_brushes_alike(self):
        rnd = random.Random(3)
        for double, names in ((False, sp.DOOR1_BRUSHES), (True, sp.DOOR2_BRUSHES)):
            n = 3000
            got = collections.Counter(self.brush(sp.door_brush(rnd, double), double) for _ in range(n))
            with self.subTest(double=double):
                self.assertEqual(set(got), set(names))
                for k, v in got.items():
                    self.assertAlmostEqual(v / n, names.count(k) / len(names), delta=0.03, msg=k)

    def test_the_leaf_open_at_random(self):
        """the author, 2026-12-30: every leaf at random from 30 to 110 degrees, single or double, in the wall or beside
        it, even: no angle is a habit; a leaf whose swing is a straight line from 30 to 60"""
        rnd = random.Random(6)
        self.assertEqual(sp.DOOR_OPEN, (30, 110))
        for name, throw in (("single", lambda: sp.door_brush(rnd, False)), ("double", lambda: sp.door_brush(rnd, True)),
                            ("beside a wall", lambda: sp._nogap_door_kind(rnd)[1])):
            with self.subTest(name):
                angs = [sp.door_code(h)[1] for h in (throw() for _ in range(6000)) if sp.door_code(h)[2] == 2]
                self.assertEqual((min(angs), max(angs)), (30, 110))
                stick = [sp.door_code(h)[1] for h in (throw() for _ in range(3000)) if sp.door_code(h)[2] == 3]
                self.assertEqual((min(stick), max(stick)), (30, 60), "a straight line for the swing: 60 at most")
                n = collections.Counter(min((a - 30) // 9, 8) for a in angs)
                for k in range(9):
                    self.assertAlmostEqual(n[k] / len(angs), 1 / 9, delta=0.03, msg=30 + 9 * k)

    def test_no_fold_without_opening(self):
        rnd = random.Random(4)
        self.assertTrue(all(sp.door_code(sp.door_brush(rnd, True, fold=False))[0] != 2 for _ in range(500)))

    def test_french_pair_by_the_brushes(self):
        """the second of a pair of French doors by a brush too, never with a short arc (the author, 2026-12-27)"""
        import types
        rnd, n = random.Random(5), 0
        with mock.patch.object(sp, "door_ok", lambda *a: True), mock.patch.object(sp, "cap_ok", lambda *a: True):
            for i in range(300):
                wl = sp.Wall((0.0, 100.0), (400.0, 100.0), 10.0)
                cut = (60.0, 140.0, "door2", 1, [0, 304500, 204500][i % 3])
                wl.cuts = [cut]
                sp.french_pair(wl, cut, rnd, types.SimpleNamespace(swings=[]))
                for c in wl.cuts[1:]:
                    n += 1
                    self.assertIn(self.brush(c[4], True), set(sp.DOOR2_BRUSHES) - {"fold"})
        self.assertGreater(n, 200)

    def test_apart_share(self):
        rnd = random.Random(5)
        hs = [sp.door_brush(rnd, True) for _ in range(3000)]
        swing = [h for h in hs if sp.door_code(h)[0] != 2]
        apart = sum(sp.door_apart(h) > 0 for h in swing) / len(swing)
        self.assertAlmostEqual(apart, sp.P_DOOR2_APART, delta=0.03)
        self.assertFalse(any(sp.door_apart(h) for h in hs if sp.door_code(h)[0] == 2), "a folding door apart")
        self.assertFalse(any(sp.door_apart(sp.door_brush(rnd, False)) for _ in range(500)), "a single door apart")


class TestGluedDoors(unittest.TestCase):
    """R51: a swing door look-alike (single or double) is glued off a wall face, never in the wall"""

    def test_off_the_wall(self):
        hair, sp._HAIR = sp._HAIR, 1  # the drawing's hair: a set drawn before leaves the hair of its last sheet
        self.addCleanup(setattr, sp, "_HAIR", hair)
        gap_hair, sp._GAP_HAIR = sp._GAP_HAIR, 1  # the look-alikes draw with the hair of the gaps (R63)
        self.addCleanup(setattr, sp, "_GAP_HAIR", gap_hair)
        hollow = list(sp._DOOR_HOLLOW)  # every other wall with hollow leaves: their white never nicks the wall
        self.addCleanup(sp._DOOR_HOLLOW.__setitem__, slice(None), hollow)
        rnd = random.Random(5)
        drawn = {"door": 0, "door2": 0}
        old = (sp.CW, sp.CH)
        sp.CW = sp.CH = 1024
        try:
            for i in range(40):
                sp._DOOR_HOLLOW[:] = [True] if i % 2 else []
                t = rnd.uniform(4, 20)
                wl = sp.Wall((100.0, 500.0), (900.0, 500.0), t)
                img = np.full((1024, 1024), 255, np.uint8)
                wall = np.zeros_like(img)
                cv2.fillPoly(wall, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, t))], 1)
                img[wall > 0] = 0
                before = img.copy()
                del sp._GLUED[:]
                sp.glued_doors(img, [wl], np.zeros_like(img), 0, 1, rnd)
                for c, _ in sp._GLUED:
                    drawn[c] += 1
                changed = img != before
                core = cv2.erode(wall, np.ones((3, 3), np.uint8))
                with self.subTest(i=i, t=round(t, 1)):
                    self.assertFalse((changed & (core > 0)).any(), "drawn inside the wall")
        finally:
            sp.CW, sp.CH = old
        self.assertGreater(drawn["door"], 10, "hardly any swing door look-alike drawn")
        self.assertGreater(drawn["door2"], 3, "hardly any double swing door look-alike drawn")


class TestFramedWall(unittest.TestCase):
    """docs/adr/0006 R49: a framed outer wall stays inside its wall label, the room side, the jambs and the outer
    face line solid"""

    def setUp(self):
        old = sp.FRAMED_WALLS
        sp.FRAMED_WALLS = 1.0  # every wall that may be framed is
        self.addCleanup(setattr, sp, "FRAMED_WALLS", old)

    def test_runs_keep_off_gaps_and_junctions(self):
        wl = sp.Wall((0.0, 0.0), (400.0, 0.0), 16.0, outer=True)
        wl.cuts = [(100.0, 140.0, "window", 0, 0)]
        wl.blocked = [(250.0, 260.0)]
        self.assertEqual(sp.framed_runs(wl, 20.0), [(160.0, 230.0), (280.0, 380.0)])  # 20..80 is under 4 t (64 px)

    def test_inside_the_wall_and_solid_at_the_gaps(self):
        rnd = random.Random(3)
        for i in range(60):
            t = rnd.uniform(sp.FRAMED_T_MIN, 26)
            y = 200.0
            wl = sp.Wall((100.0, y), (900.0, y), t, outer=True)
            a = rnd.uniform(200, 600)
            wl.cuts = [(a, a + rnd.uniform(30, 120), "window", 0, 0)]
            poly = [(100, y), (900, y), (900, 900), (100, 900)]  # the outside is above the wall
            img = np.full((1024, 1024), 255, np.uint8)
            cv2.fillPoly(img, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, t))], 0)
            before = img.copy()
            sp.framed_walls(img, [wl], poly, 0, rnd)
            lab = np.zeros_like(img)
            cv2.fillPoly(lab, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, t))], 1)
            lab = cv2.dilate(lab, np.ones((3, 3), np.uint8))  # the antialiased face line spills a pixel
            changed = img != before
            with self.subTest(i=i, t=round(t, 1)):
                self.assertTrue(changed.any(), "an 800 px wall drawn without a framed run")
                self.assertFalse((changed & (lab == 0)).any(), "drawn outside the wall")
                ys, xs = np.nonzero(changed)
                face = img[int(y - t / 2):int(y - t / 2) + 2, xs.min():xs.max() + 1]
                self.assertTrue((face.min(axis=0) < 100).all(), "the outer face line is lost")
                self.assertLessEqual(ys.max(), y + t / 2 - 0.25 * t + 2, "the room side is not solid")
                s0, s1 = wl.cuts[0][:2]  # 2 thicknesses at either side of the gap stay as they were
                for u0, u1 in ((s0 - 2 * t + 2, s0), (s1, s1 + 2 * t - 2)):  # 2 px for the antialiasing
                    self.assertFalse(changed[:, int(u0) + 101:int(u1) + 100].any(), "a jamb drawn framed")


class TestWindowBand(unittest.TestCase):
    """spec_simulator_windows: a window is labelled over its whole gap with its sill box and its sunk frame, and
    nothing of it is drawn outside its label"""

    def setUp(self):  # the stand's state: the drawing at the network's input, no grid
        saved = {k: getattr(sp, k) for k in ("_HAIR", "_TSCALE", "_GX", "_GY", "_PALE_SHARE")}
        self.addCleanup(lambda: [setattr(sp, k, v) for k, v in saved.items()])
        sp._HAIR, sp._TSCALE, sp._GX, sp._GY, sp._PALE_SHARE = 1, 1.0, 0.0, 0.0, 0.0

    def test_drawn_inside_the_label(self):
        rnd, kept = random.Random(5), 0
        for i in range(400):
            look = sp.window_look(rnd)
            t, L = rnd.uniform(sp.WIN_EDGES_T, 30), rnd.uniform(20, 150)
            ang = math.radians(rnd.choice([0, 90, rnd.uniform(0, 180)]))
            wl = sp.Wall((256.0, 256.0), (256 + L * math.cos(ang), 256 + L * math.sin(ang)), t)
            band = sp.window_band(t, look)
            if band is None:  # "One look a plan", 3: no window in a wall that cannot hold the look
                continue
            kept += 1
            wl.win = {(0, wl.len): band}
            img = np.full((512, 512), 255, np.uint8)
            sp.draw_window(img, wl, 0, wl.len, 0, rnd, look, band)
            lab = np.zeros_like(img)
            cv2.fillPoly(lab, [sp.ipoly(sp.window_label(wl, 0, wl.len, grow=False))], 1)
            # a line on the label's edge spills half a pixel; on a tilted wall the label's corners are rounded to whole
            # pixels besides (half a pixel more) and the line's edge is soft: two pixels
            lab = cv2.dilate(lab, np.ones((5, 5) if sp.is_tilted(wl.p0, wl.p1) else (3, 3), np.uint8))
            n0, n1, k = wl.win[(0, wl.len)]  # as drawn
            with self.subTest(i=i, look=look, t=round(t, 1)):
                if sp.WIN_COLUMNS and look.get("brush"):  # docs/adr/0069: the real window, flush, face to face, inside its label
                    self.assertFalse(((img < 200) & (lab == 0)).any(), "ink outside the label")
                    self.assertTrue((img < 250).any(), "nothing drawn")  # a real window may be faint
                    self.assertEqual((n0, n1), (-t / 2, t / 2), "the whole gap")
                    continue
                if (0, wl.len) not in wl.sillbox and not sp.wide_wall(t, look) and look["type"] not in (1, 5):  # the label face
                    # to face of the wall (the author, 2026-12-20): a sill box off the face and a box wider than a thin
                    # wall stay outside it; types 1 and 5 label their middle alone, the faces across the gap outside
                    self.assertFalse(((img < 200) & (lab == 0)).any(), "ink outside the label")
                self.assertTrue((img < 200).any(), "nothing drawn")
                if sp.wide_wall(t, look):  # R22, G63: a box wider than the thin wall, out past both faces alike, or
                    # past one face alone, the other flush (the author, 2026-12-21)
                    self.assertGreater(n1 - n0, t)
                    if look.get("wside"):
                        self.assertAlmostEqual(min(abs(n0 + t / 2), abs(n1 - t / 2)), 0.0, delta=1.0)
                    else:
                        self.assertAlmostEqual(n0, -n1, delta=1.0)
                elif look["type"] not in (4, 5) and not look.get("uneven"):  # type 5: the cluster, a band
                    self.assertEqual((n0, n1), (-t / 2, t / 2), "a flush window is the whole gap")
                elif (n0, n1) != (-t / 2, t / 2):  # a band between the faces: a reveal to each
                    self.assertGreaterEqual(min(n0 + t / 2, t / 2 - n1), sp.WIN_STEP_NET - 1.0 - 1e-9)
                    self.assertGreaterEqual(n1 - n0 + 1.0, sp.WIN_BAND_MIN - 1e-9, "a band thinner than 3 px")
        self.assertGreater(kept, 150)

    def test_face_lines_outside_the_band_only(self):
        """the faces drawn across the gap beside a narrower band lie on the faces"""
        rnd = random.Random(8)
        for i in range(200):
            look = dict(sp.window_look(rnd), type=4, k=2, sill=False, sunk=False, ends=False, boss=False, mull=0,
                        rims=True, face=0.0, inset=rnd.uniform(*sp.WIN_INSET_W), wide=0.0)
            look.pop("uneven", None)
            t, L = float(rnd.randint(14, 30)), 100.0
            wl = sp.Wall((100.0, 256.0), (100.0 + L, 256.0), t)
            band = sp.window_band(t, look)
            if band is None:  # "One look a plan", 3
                continue
            img = np.full((512, 512), 255, np.uint8)
            sp.draw_window(img, wl, 0, L, 0, rnd, look, band)
            n0, n1, k = wl.win[(0, L)]
            rows = np.nonzero((img[:, 110:190] < 128).all(axis=1))[0] - 256.0
            with self.subTest(i=i, t=t, band=(n0, n1, k)):
                if (n0, n1) == (-t / 2, t / 2):  # the band and the faces at one step: equal lines flush
                    continue
                out = [r for r in rows if not n0 - 1.0 <= r <= n1 + 1.0]  # past the band and its lines' fringe
                self.assertTrue(any(r < n0 for r in out) and any(r > n1 for r in out), "a face not drawn")
                lo, hi = np.round(256.0 - t / 2) - 256.0, np.round(256.0 + t / 2) - 256.0  # the wall's outer rows
                self.assertEqual((min(out), max(out)), (lo, hi), "the faces on the wall's outer rows")
                for r in out:  # a face thickens inward, in one piece (docs/adr/0026)
                    self.assertTrue(all(q in out for q in np.arange(lo, r)) or all(q in out for q in np.arange(r, hi)),
                                    f"row {r}: a line between a face and the band")

    def test_no_gap_narrower_than_the_real_ones(self):
        """GAP_MIN (the author, 2026-12-22): every gap of a kind measured on the real labels at least its share of the
        wall's thickness and its px long at the network's input"""
        bad, n = [], 0
        for pl in PLANS:
            for wl in pl["walls"]:
                for c in wl.cuts:
                    if c[2] not in sp.GAP_MIN:
                        continue
                    k, px = sp.GAP_MIN[c[2]]
                    if c[2] == "window":
                        k = max(k, sp.WIN_MIN_T)  # R79, the stricter
                    n += 1
                    L = c[1] - c[0]
                    if L < k * wl.t - 1e-6 or L * pl["tscale"] < px - 1e-6:
                        bad.append((c[2], round(L, 1), round(wl.t, 1), round(L * pl["tscale"], 1)))
        self.assertGreater(n, 50)
        self.assertEqual(bad, [], "gaps narrower than the real ones")

    def test_every_big_outer_room_has_a_window(self):
        """the author, 2026-12-22: "no big outer room without windows" -- every room with room for a window on an outer
        wall (room_spans()) has one there, of the plan's look"""
        cells, door = list(sp._CELLS), (sp._DOOR_W, sp.SIZE, sp._DK, sp._WINLOOK)
        try:
            for k, pl in enumerate(PLANS):
                sp._CELLS[:] = pl["cells"]
                sp._DOOR_W, sp.SIZE, sp._DK, sp._WINLOOK = pl["door"]  # the plan's one door and look: type 3's step
                # is one or two of its doors long, the least window of the plan (win_len()) by it
                self.assertTrue(sp.rooms_lit(pl["walls"], pl["rooms"], pl["winlook"]), f"plan {k}: a big room unlit")
                self.assertTrue(any(c[2] == "window" for wl in pl["walls"] for c in wl.cuts), f"plan {k}: no window")
        finally:
            sp._CELLS[:] = cells
            sp._DOOR_W, sp.SIZE, sp._DK, sp._WINLOOK = door

    def test_every_room_reached(self):
        """the author, 2026-12-22: "no room without an entrance, ever" -- every room reached from the outside through
        the gaps that are not windows"""
        for k, pl in enumerate(PLANS):
            self.assertTrue(sp.rooms_reached(pl["walls"]), f"plan {k}: a closed room")

    def test_sills_on_swing_doors_only(self):
        """R46 (the author, 2026-12-22: back as a double line): sills only in the gaps of swing doors"""
        flagged = [sp.CATS[a["category_id"]] for a in COCO["annotations"] if a.get("sill")]
        self.assertTrue(set(flagged) <= {"door", "door2"}, f"a sill elsewhere: {set(flagged)}")

    def test_stray_dashes(self):
        """docs/adr/0108, 0111 (the author): the unlabelled stray lines, dashed and solid, one and two, keep off
        every label but a wall's, and one end stands on a wall at most: a line from wall to wall is an opening's. The one
        across a bay's mouth (docs/adr/0117) alone runs from wall to wall, off every label too"""
        walls, labels = collections.defaultdict(list), collections.defaultdict(list)
        for a in COCO["annotations"]:
            poly = np.float32(a["segmentation"][0]).reshape(-1, 1, 2)
            (walls if sp.CATS[a["category_id"]] == "wall" else labels)[a["image_id"]].append(poly)
        n = collections.Counter()
        for e in COCO["images"]:
            k = min(1.0, sp.NET_SIDE / max(e["width"], e["height"]))
            for s in e.get("stray", []):
                n[s["kind"]] += 1
                n[s["place"]] += 1
                p, q = np.float32(s["axis"]).reshape(2, 2)
                pts = [tuple(map(float, v)) for v in np.linspace(p, q, max(2, int(np.hypot(*(q - p)))))]
                for poly in labels[e["id"]]:
                    d = max(cv2.pointPolygonTest(poly, v, True) for v in pts) * k
                    self.assertLess(d, 0 if s["place"] == "mouth" else -4, f"{e['file_name']}: a stray line at a label")
                on = [max([cv2.pointPolygonTest(w, v, True) * k for w in walls[e["id"]]] or [-99]) > -6
                      for v in (pts[0], pts[-1])]
                self.assertLess(sum(on), 3 if s["place"] == "mouth" else 2, f"{e['file_name']}: a stray line from wall to wall")
        for k in sp.STRAY_KINDS + ("free", "wall", "out"):
            self.assertGreater(n[k], len(COCO["images"]) // 4, k)

    def test_stray_shapes(self):
        """docs/adr/0132 (the author): triangles, diamonds and circles with no label, the three alike in number, in the
        rooms, at the walls and outside, empty and in every style of the walls; off every label, on no wall"""
        labels = collections.defaultdict(list)
        for a in COCO["annotations"]:
            labels[a["image_id"]].append((sp.CATS[a["category_id"]], np.float32(a["segmentation"][0]).reshape(-1, 1, 2)))
        n = collections.Counter()
        for e in COCO["images"]:
            k = min(1.0, sp.NET_SIDE / max(e["width"], e["height"]))
            for s in e.get("shapes", []):
                n.update((s["kind"], s["place"], s["style"]))
                c = np.float32(s["poly"]).reshape(-1, 2)
                pts = np.concatenate([a + (b - a) * t for a, b in zip(c, np.roll(c, -1, 0)) for t in [np.linspace(0, 1, 20)[:, None]]])
                for cls, poly in labels[e["id"]]:
                    d = max(cv2.pointPolygonTest(poly, tuple(map(float, v)), True) for v in pts) * k
                    self.assertLess(d, 1.5 if cls == "wall" else -4, f"{e['file_name']}: a stray shape at a {cls}")
        kinds = [n[k] for k in sp.SHAPE_KINDS]
        self.assertGreater(min(kinds), 0.75 * max(kinds), n)
        for k in sp.SHAPE_PLACES + ("thin",) + tuple(sp.WALL_STYLES):
            self.assertGreater(n[k], len(COCO["images"]) // 4, k)

    def test_dashed_swings_in_a_quarter(self):
        """the author, 2026-12-31: the dashed swings back, in a quarter of the plans (docs/adr/0113)"""
        self.assertEqual(sp.P_ARC_DASH, 0.25)

    def test_no_dashed_sill(self):
        """the author, 2026-12-30: no dashed line across a door's gap -- a plan whose swings are dashed has no sill"""
        wl = sp.Wall((20.0, 60.0), (180.0, 60.0), 12.0)
        self.addCleanup(sp._ARC_DASH.clear)
        for dashed in (False, True):
            sp._ARC_DASH[:] = [True] if dashed else []
            img = np.full((120, 200, 3), 255, np.uint8)
            sp.draw_sill(img, wl, 50.0, 100.0, 1, 0, 1)
            self.assertEqual(bool((img < 255).any()), not dashed, f"dashed swings: {dashed}")

    def test_sill_outside_the_label(self):
        rnd = random.Random(6)
        look = {"k": 3, "inset": None, "face": 0, "ends": False, "boss": False, "sill": True, "sill_d": 0.4,
                "sill_over": 0.2}
        wl = sp.Wall((100.0, 200.0), (300.0, 200.0), 10.0)
        band = sp.window_band(10.0, look)
        img = np.full((400, 400), 255, np.uint8)
        sp.draw_window(img, wl, 20.0, 180.0, 0, rnd, look, band)
        ys = np.nonzero((img < 200).any(1))[0]
        self.assertTrue(ys.min() < 195 or ys.max() > 205, "the sill stands off a face")
        lab = np.zeros_like(img)
        cv2.fillPoly(lab, [sp.ipoly(sp.window_label(wl, 20.0, 180.0, grow=False))], 1)
        self.assertEqual(len(sp.window_label(wl, 20.0, 180.0, grow=False)), 4, "a rectangle (2026-12-17)")
        lab = cv2.dilate(lab, np.ones((3, 3), np.uint8))  # a line on the label's edge spills half a pixel
        out = (img < 200) & (lab == 0)
        ys = np.nonzero(out.any(1))[0]
        self.assertTrue(ys.size == 0 or ((ys < 195) | (ys > 205)).all(),
                        "outside the label only the sill box, off the face (the author, 2026-12-20: face to face)")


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
        """ADR 0001: an empty passage is not labelled, nor one line across a gap, the gate's or an opening's (ADR 0109); every other gap is, once, by its class; every fireplace once"""
        for i, plan in enumerate(PLANS):
            cuts = collections.Counter(sp.cut_class(c[2], c[4] if len(c) > 4 else 0)
                                       for wl in plan["walls"] for c in wl.cuts
                                       if c[2] != "empty" and (c[2] != "door-s" or sp.SLIDE_DRAWN)
                                       and (c[2] != "opening" or sp.OPEN_DRAWN))  # off: no label
            cuts["opening"] -= sum(c[2] == "opening" and sp.OPEN_DRAWN and sp.open_lines(wl, c[0], c[1]) == 1
                                   for wl in plan["walls"] for c in wl.cuts)  # one dashed line: no label (ADR 0109)
            cuts["fireplace"] += sum(len(wl.fires) for wl in plan["walls"])  # the fireplaces' spec: one label each
            # a window one label, its joints inside (the author, 2026-12-21; ~~a label a section~~)
            # a swing double door two single doors (apart: DOOR2_APART_SINGLES, the author, 2026-12-25; its leaves
            # meeting: DOOR2_MEET_SINGLES, 2026-12-29), a folding one too (DOOR2_FOLD_SINGLES)
            for wl in plan["walls"]:
                for c in wl.cuts:
                    if c[2] == "door2" and len(sp.door_labels(wl, *c)) == 2:
                        cuts["door2"] -= 1
                        cuts["door"] += 2
            labels = collections.Counter(sp.CATS[a["category_id"]] for a in ANNS[i] if a["category_id"])
            self.assertEqual(+labels, +cuts, f"plan {i}")  # +: a count of 0 is no count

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

    def test_one_empty_passage_a_wall(self):
        """the walls' recipe (the author, 2026-12-17, docs/adr/0040): one empty passage a wall at most, no wall chopped
        into dashes; the inner walls' balance of as many empty passages as labelled gaps withdrawn"""
        self.assertEqual(sp.EMPTY_A_WALL, 1)
        empty = labelled = 0
        for i, plan in enumerate(PLANS):
            for wl in plan["walls"]:
                if not wl.outer and not wl.pillar:
                    n = sum(c[2] == "empty" for c in wl.cuts)
                    self.assertLessEqual(n, 1, f"plan {i}: an inner wall of {n} empty passages")
                    empty += n
                    labelled += sum(c[2] not in ("empty", "gap") for c in wl.cuts)
        self.assertLess(empty, 0.5 * labelled, f"{empty} empty against {labelled} labelled: the balance is back")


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

    def test_r1_no_solid_stroke(self):  # up to 2026-12-10: the rim of a bath, the leaves of a plant, the tap of a sink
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
