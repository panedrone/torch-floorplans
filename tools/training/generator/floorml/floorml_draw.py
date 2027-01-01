"""The drawing of FloorML by the brushes of the plan generator (synth_plans.py). draw() throws no dice and moves nothing: the geometry is the plan's, the look is its <style>. A brush that
asks for dice gets the same ones at every instance, from the style's variant: one drawing, one look. The furniture and
the clutter are not in the language: draw(plan, junk=seed) throws them as the generator does (floorml_junk.py). A
build's plans are not drawn here: the plan generator draws them (docs/adr/0096).

"""
import math
import os
import random
import sys
import xml.etree.ElementTree as ET

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import floorml as F  # noqa: E402
import floorml_junk  # noqa: E402
import floorml_scene  # noqa: E402
import synth_plans as sp  # noqa: E402

SIDE = 1024  # the network's input: the brushes reckon in its pixels
EDGE = 2  # units round the walls in their mask
AROUND = F.AROUND  # paper round the house, for the leaves that open to the street and the pillars of a porch
LONG = [float(SIDE)]  # px: the long side of the sheet once turned, before it is shrunk to SIDE (a sheet of a scene): the
FRAME = [None]  # the scene's sheet (None: the drawing's own): its size, the px of a unit, the outer walls' px, the
# house's corner on it -- {"w", "h", "s", "out", "x", "y"}; None: a square of SIDE the house fills, as the stand draws
PLAIN = "profile"  # <windows brush="profile">: a real window's profile; else a look of the table of windows


class Sheet:
    """A plan on its canvas: whole pixels a unit, every wall whole pixels thick."""

    def __init__(self, plan, style):
        self.door = plan.door
        if FRAME[0]:
            fr = FRAME[0]
            self.s, self.out, self.px, self.py = fr["s"], fr["out"], fr["x"], fr["y"]
            return
        self.s = int(SIDE // (max(plan.w, plan.h) + 2 * AROUND))
        self.out = max(self.s, round(float(style["walls"]["outer"]) * self.s))  # px
        self.px, self.py = (int(SIDE - v * self.s) // 2 for v in (plan.w, plan.h))

    def mask(self, plan, outer=False):
        """The plan's own mask, its corner moved to the corner of the canvas. outer: of it the outer walls alone, an
        inner wall that stands on one ending at its face"""
        pad = EDGE * self.s
        m = F.walls(plan, self.s, pad, out=self.out / self.s)
        if outer:
            house = np.zeros_like(m)
            for f in F.band(plan.house.pts, self.out / self.s):
                F.paint(house, f, self.s, pad, 255)
            m[house == 0] = 0
        big = np.zeros((SIDE, SIDE), np.uint8)
        y, x = self.py - pad, self.px - pad
        m = m[max(0, -y):, max(0, -x):]  # a house by the sheet's edge: the mask's own margin off the canvas
        y, x = max(0, y), max(0, x)
        m = m[:SIDE - y, :SIDE - x]
        big[y:y + m.shape[0], x:x + m.shape[1]] = m
        return big

    def wall(self, g, tones, t=None):
        """The gap's wall for the brushes -> (wall, a, b, side of the swing, hung at the far jamb). An outer wall runs
        so that the street is always on its left hand: one look all round the house. A straight wall and its gaps stand
        on whole pixels, a slanted one as the geometry says. tones: tones_of(), the wall takes those of its kind.
        t: the thickness of a small wall, a pillar or a stub, in units."""
        tones = tones[0 if g.outer else 1]
        t = (self.out if g.outer else self.s) if t is None else max(2, round(t * self.s))
        (x, y), (ux, uy), at, side, end = g.p, g.u, g.at, g.to, g.end
        x, y, a, b = x * self.s + self.px, y * self.s + self.py, at * self.s, (at + g.n) * self.s
        if g.street > 0:  # turned round
            x, y, ux, uy, a, b, side, end = x + ux * b, y + uy * b, -ux, -uy, 0.0, b - a, -side, not end
        if min(abs(ux), abs(uy)) < 1e-9:
            ux, uy = round(ux), round(uy)
            whole = lambda v: math.floor(v + 0.5)
            along, across = (x, y) if ux else (y, x)
            mid, way = whole(across - t / 2) + (t - 1) / 2, ux + uy
            p, q = sorted((along + way * a, along + way * b))
            p, q = whole(p), whole(q) - 1
            zero, far = (0.0, SIDE - 1.0) if way > 0 else (SIDE - 1.0, 0.0)
            a, b = (p, q) if way > 0 else (SIDE - 1.0 - q, SIDE - 1.0 - p)
            wl = sp.Wall((zero, mid), (far, mid), t - 1.0, outer=g.outer) if ux else \
                sp.Wall((mid, zero), (mid, far), t - 1.0, outer=g.outer)
        else:
            x, y = x - 0.5, y - 0.5  # the first pixel's middle is 0
            wl = sp.Wall((x, y), (x + ux * SIDE, y + uy * SIDE), t - 1.0, outer=g.outer)
            a, b = a + 0.5, b - 0.5
        wl.tones = tones
        wl.style = tones[0]
        wl.body = sp.wall_body(wl.t, *tones, None)
        return wl, float(a), float(b), side, end


def tones_of(style):
    """-> [(fill, ink, grey or None) of the outer walls, of the inner ones]: the same where the style gives the inner
    walls no fill of their own. The grey no paler than the generator's own (GREY_MAX, GREY_FRAMED_MAX)."""
    w, out = style["walls"], []
    for fill, tone, whose in (("fill", "tone", "walls"), ("inner-fill", "inner-tone", "inner walls")):
        if fill not in w:
            if tone in w:
                raise F.PlanError(f"a tone of {whose} that have no fill")
            out.append(out[0])
            continue
        if (w[fill] == "solid") != (tone not in w):
            raise F.PlanError(f"grey {whose} have a tone, solid ones none")
        if tone in w and int(w[tone]) > (sp.GREY_MAX if w[fill] == "grey" else sp.GREY_FRAMED_MAX):
            raise F.PlanError(f"{whose} too pale")
        out.append((w[fill], int(w["ink"]), int(w[tone]) if tone in w else None))
    if w.get("inner-fill") == w["fill"]:
        raise F.PlanError("the inner walls' own fill is another than the outer walls'")
    return out


def setup(style):
    """What the brushes ask of the drawing."""
    fr = FRAME[0]
    sp.SIZE, sp.LW, sp.PX = SIDE, 1.0, 1.0
    sp.CW, sp.CH = (fr["w"], fr["h"]) if fr else (SIDE, SIDE)
    net = min(1.0, SIDE / LONG[0])  # a sheet over the network's side shrinks; a turned one's lines are on no pixels
    grid = float(not sp._TURN[0]) if fr else float(LONG[0] <= SIDE)
    sp._HAIR, sp._GAP_HAIR = sp._hair(net), 1
    sp._TSCALE, sp._F, sp._NET_LONG, sp._GX, sp._GY, sp._DK = net, 1.0, float(min(SIDE, LONG[0])), grid, grid, 1.0
    sp._NET_CAP = SIDE / LONG[0]
    sp._PALE_SHARE, sp._MUSH_OK = 0.0, False
    d = style["doors"]
    sp._DOOR_HOLLOW[:] = [True] if d["leaf"] == "hollow" else []
    sp._ARC_DASH[:] = [True] if d["swing"] == "dashed" else []
    sp._SILL_TWO[:] = [True] if d["sill"] == "two" else []
    sp._OPEN_DASH[:] = [float(style["openings"]["dash"]), float(style["openings"]["gap"])]
    p = style["sliders"].get("profile")
    if p is not None and int(p) >= len(sp.slide_leaves()):
        raise F.PlanError(f"no slider profile {p}")
    sp._SLIDE_REAL[:] = [] if p is None else [int(p)]


def slider_brushes(wl):
    """The slider brushes of this wall: its class of thickness, its place, what fits it. "slid" runs its leaf past the
    jamb: the language keeps no room for it yet."""
    wb, where = sp.slide_wall(wl), ("any", "outer" if wl.outer else "inner")
    return [n for n, b in sp.SB.BRUSHES.items() if wb and wb[0] in b["walls"] and b["place"] in where and n != "slid"
            and sp.slide_ways(wl, n)]


def window_look(style, wins):
    """The look of the plan's windows by its header, for the walls it has windows in."""
    w, dice = style["windows"], random.Random(f"{style['variant']}:windows")
    if w["brush"] == PLAIN:
        if not 0 <= int(w.get("profile", -1)) < len(sp.win_columns()):
            raise F.PlanError(f"no window profile {w.get('profile')}")
        look = sp.window_look(dice, sp._table()[0]["t3_k3"])
        look.update(brush=True, cols=int(w["profile"]))
    else:
        if w["brush"] not in sp._table()[0]:
            raise F.PlanError(f"no window brush {w['brush']}")
        fixed, key, rng = sp._table()[0][w["brush"]]
        held = [sp.held_range(wl, w["brush"]) for wl in wins]
        if any(r is None for r in held):
            raise F.PlanError(f"a wall cannot hold windows of {w['brush']}")
        held = [r for r in held if r]
        if key is not None and held:
            rng = max(r[0] for r in held), min(r[1] for r in held)
            if rng[0] > rng[1]:
                raise F.PlanError(f"the walls cannot hold one {w['brush']}")
        look = sp.window_look(dice, (fixed, key, rng))
        inks = [int(v) for v in sp.win_inks()]
        if int(w.get("ink", 0)) not in inks:
            raise F.PlanError(f"a window's ink is one of {inks}")
        look.update(brush=False, ink=inks.index(int(w.get("ink", 0))))
    look.update(pair=False, balcony=False, sill=False, sunk=False)
    return look


def hinge_of(d, g, end):
    """The brushes' word for a door's hinge, angle and arc (door_code() of the generator)."""
    if g.kind not in F.SWING:
        return 0
    name = d["double" if g.kind == "double_door" else "single"]
    ang, mode = {"sector45": (45, 2), "stick45": (45, 3)}.get(name, (90, 0))  # the language's own words, three looks
    return 2 if name == "fold" else int(end) + (0 if ang == 90 else 100 * ang) + 100000 * mode


def draw(plan, junk=None):
    """junk: the seed of the furniture and the clutter, None for the bare plan
    -> (the drawing, grey; [(gap, whether its brush left ink)]; the scene, for labels())"""
    style = plan.style
    setup(style)
    sheet, tones = Sheet(plan, style), tones_of(style)
    mask = sheet.mask(plan)
    img = np.full((SIDE, SIDE), 255, np.uint8)
    done, ink, d = [], tones[0][1], style["doors"]
    scene = floorml_scene.Scene(sp, plan, sheet, tones, lambda g, end: hinge_of(d, g, end))
    for wl in scene.small:  # the pillars and the stubs, as the generator masks a wall
        cv2.fillPoly(mask, [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t, wl.e0))], 255, cv2.LINE_8)
    look = sp._WINLOOK = window_look(style, [q[1] for q in scene.gaps if q[0].kind == "window"])
    for g, wl, a, b, *_ in scene.gaps:
        if g.kind == "window":
            wl.win[a, b] = sp.window_in(wl, look) if not look["brush"] else (-wl.t / 2, wl.t / 2, 3)
            if wl.win[a, b] is None:
                raise F.PlanError(f"a wall cannot hold windows of {style['windows']['brush']}")
    if junk is not None:
        junk = floorml_junk.Junk(sp, scene, sheet, mask, tones, junk)
        junk.under(img)
    parts = [mask]
    if tones[1] != tones[0]:  # the two kinds apart, as wall_parts() of the generator has them
        parts = [sheet.mask(plan, outer=True)]
        parts.append(np.where(parts[0] > 0, 0, mask).astype(np.uint8))
    for part, (fill, _, tone) in zip(parts, tones):
        sp.draw_wall_style(img, part, fill, ink, random.Random(0), (), tone)
    for g, wl, a, b, kind, side, hinge in scene.gaps:
        before, dice = img.copy(), random.Random(f"{style['variant']}:{g.kind}")  # the same at every instance
        if kind == "window":
            sp.draw_window(img, wl, a, b, sp.window_ink(look, *wl.tones), dice, look, wl.win[a, b], solid=ink)
        elif g.kind in F.SWING:
            if (a, b) in wl.sill:
                sp.draw_sill(img, wl, a, b, side, ink, 1)
            sp.draw_door(img, wl, a, b, kind, side, hinge, ink, 1)
        elif kind == "door-s":
            name = style["sliders"]["outer" if wl.outer else "inner"]
            if name not in slider_brushes(wl):
                raise F.PlanError(f"a wall cannot hold sliders of {name}")
            wl.slide = getattr(wl, "slide", {})
            wl.slide[a, b] = sp.draw_sliding(img, wl, a, b, 0, ink, dice, sub=name)
        elif kind == "opening":
            sp.draw_opening(img, wl, a, b, ink, dice, sub="double")
        done.append((g, cv2.norm(img, before, cv2.NORM_INF) > 0))
    if junk is not None:
        img = junk.over(img)
    return img, done, scene


def labels(scene):
    """The labels of a drawn scene by the generator's own rules -> [(class, polygon, what else it says of it)]"""
    out = []
    for kind, poly, more in sp.annotate(scene.walls):
        if not sp.clip_ok(poly):
            raise F.PlanError(f"the label of a {kind} runs off the sheet")
        out.append((kind, np.round(np.array(poly, np.float64), 2), more or {}))
    return out
