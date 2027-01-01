"""The furniture and the clutter over a FloorML drawing: the plan generator's own steps, called in its order and by its
own shares (render() of tools/training/generator/common/sheet.py, read only). None of it is in the language and none of
it is labelled: the XML says the walls, the rooms and the gaps, a seed says the junk.

under() goes before the walls are drawn (floors, room names, dimension lines, furniture, marks), over() after the
instances (entrance marks, plants and letters on walls, false doors, pieces at windows, the sheet in the air).
"""
import math
import os
import random

import cv2
import numpy as np


DOOR_PX = 40.0  # the furniture is drawn to the scale of the plan's single door: as wide as this where the generator's
# sizes are the real ones (PX = 1, 45 px a metre)
PX = (0.45, 2.6)  # the generator's own range of PX: a dense plan's 0.45-0.7, 1-1.6, a grand one's 1.8-2.6


def texts(sp, rnd):
    """The face of the plan's texts, as render() throws it."""
    fonts = sp.font_files()
    sp.TEXT_FONT = rnd.choice(fonts) if fonts and rnd.random() < sp.P_TTF else None
    sp.TEXT_EAST, sp.TEXT_CYR = None, False
    if sp.P_EAST and rnd.random() < sp.P_EAST:
        script = rnd.choice(sorted(sp.EAST_SCRIPTS))
        faces = sp.east_fonts(script)
        if faces:
            sp.TEXT_EAST, sp.TEXT_FONT, sp.TEXT_EAST_SALT = script, rnd.choice(faces), rnd.getrandbits(32)
    cyr = [f for f in fonts if sp.FONT_CYR.search(os.path.basename(f))]
    if sp.TEXT_EAST is None and cyr and rnd.random() < sp.P_CYR:
        sp.TEXT_CYR, sp.TEXT_FONT = True, rnd.choice(cyr)
    sp.TEXT_SLANT = rnd.uniform(0.18, 0.35) if sp.P_SLANT and rnd.random() < sp.P_SLANT else 0.0


class Junk:
    def __init__(self, sp, scene, sheet, mask, tones, seed):
        self.sp, self.scene, self.mask, self.rnd = sp, scene, mask, random.Random(f"junk:{seed}")
        self.ink, self.rooms = tones[0][1], scene.rooms()
        # ~~never under 1~~ (2026-12-27: the plans on the sheets of the layout by steps have doors of its sizes, the
        # dense ones' too)
        self.scale = min(max(sheet.door * sheet.s / DOOR_PX, PX[0]), PX[1])
        side = mask.shape[0]
        walls, t = scene.walls, [w.t for w in scene.walls if not w.pillar]
        sp._DOOR_W, sp._STRIPES, sp._CLUTTER = sheet.door * sheet.s / side, f"junk:{seed}", True
        sp._JOGS.clear(), sp._CELLS.clear(), sp._LOOK.clear(), sp._GLUED.clear(), sp._NOGAP.clear(), sp._OWN.clear()
        sp.stray_plan(f"{sp._STRIPES}:stray")
        fills = [ink if tone is None else tone for _, ink, tone in dict.fromkeys(tones)]  # the lightest of every fill
        sp._WLOOK = {"tones": fills, "ink": self.ink,
                     "t_med": float(np.median(t)), "t_max": float(max(t))}
        sp._PASS = sp.passage_clearance(walls) > 0
        sp._TEXT = np.zeros((side, side), bool)
        self.gaps, self.wins = np.zeros((2, side, side), np.uint8)
        for wl in walls:
            for a, b, kind, *_ in wl.cuts:
                q = [sp.ipoly(sp.seg_rect(wl.p0, wl.p1, wl.t + 2, a=a, b=b))]
                cv2.fillPoly(self.gaps, q, 255)
                if kind == "window":
                    cv2.fillPoly(self.wins, q, 255)
        self.clean = self.rnd.random() < sp.P_CLEAN
        texts(sp, self.rnd)

    def scaled(self, step):
        """The junk's sizes hold while it is drawn; the brushes of the gaps never see them."""
        self.sp.PX, was = self.scale, self.sp.PX
        try:
            return step()
        finally:
            self.sp.PX = was

    def floors(self, img):
        """The rooms' tones, by floor_fills()' law, but by the rooms' own outlines."""
        sp, rnd = self.sp, self.rnd
        sp.floor_fills(img, self.scene.walls, [], self.scene.poly, rnd)  # the tone of the whole house
        low = max(min(248, max(sp._WLOOK["tones"]) + 40), sp.FLOOR_TONE[0])
        mid, dark = (low + sp.FLOOR_TONE[1]) // 2, rnd.random() < 0.5
        for q in self.scene.shapes:  # a room stands after its parent
            if rnd.random() < 0.25:
                continue
            cv2.fillPoly(img, [q], rnd.randint(low, mid) if dark else rnd.randint(mid, sp.FLOOR_TONE[1]))
            dark = not dark

    def under(self, img):
        self.scaled(lambda: self._under(img))
        img[self.mask > 0] = 255

    def _under(self, img):
        sp, rnd, walls, rooms, poly, gaps = self.sp, self.rnd, self.scene.walls, self.rooms, self.scene.poly, self.gaps
        if not self.clean and rnd.random() < sp.P_FLOOR:
            self.floors(img)
        pre = img.copy()
        img[sp.gaps_paper(walls) > 0] = 255
        sp.slide_floors(img, pre, walls, rnd)
        floor = img.copy()
        sp.decorate(img, rooms, poly, rnd, max(w.t for w in walls if w.outer) / 2, None)
        self.at_win = rnd.random() < sp.P_AT_WIN
        wins = self.wins if self.at_win else None
        sp.distract(img, rooms, poly, gaps, rnd, wins)
        sp.furnish(img, walls, rooms, gaps, rnd, poly, wins)
        if rnd.random() < sp.P_MARKS:
            sp.small_marks(img, walls, rooms, self.mask, gaps, self.ink, rnd, len(self.scene.plan.pillars), floor)
        if rnd.random() < sp.P_INNER_DIM:
            sp.inner_dims(img, walls, rooms, rnd)
        if rnd.random() < sp.P_WALL_STRIP:
            sp.wall_strips(img, walls, gaps, lambda w: w.style, rnd)
        sp.label_doors(img, walls, gaps, poly, rnd)

    def over(self, img):
        return self.scaled(lambda: self._over(img))

    def _over(self, img):
        sp, rnd, walls, poly, gaps, ink = self.sp, self.rnd, self.scene.walls, self.scene.poly, self.gaps, self.ink
        if rnd.random() < sp.P_WIN_BALCONY:
            for wl in walls:
                for a, b, kind, side, hinge in wl.cuts:
                    if wl.outer and kind != "empty" and rnd.random() < sp.BALCONY_GAPS:
                        swing = sp.door_geom(wl, a, b, kind, side, hinge)[0] if kind in ("door", "door2") else None
                        sp.draw_balcony(img, wl, a, b, sp.thin_ink(ink), rnd, poly, self.mask, avoid=swing,
                                        door=kind != "window")
        if rnd.random() < sp.P_FACE_LINE:
            sp.face_lines(img, walls, poly, ink, rnd)
        if rnd.random() < sp.P_WALL_PLANT:
            sp.wall_plants(img, walls, rnd)
        if rnd.random() < sp.P_WALL_LETTERS:
            sp.wall_letters(img, walls, rnd)
        if rnd.random() < sp.P_ENTRY:
            sp.entry_marks(img, walls, gaps, poly, rnd)
        false = [rnd.choice(sp.FALSE_DOOR_PLACES) for _ in range(rnd.randint(*sp.FALSE_DOORS_N))]
        if "wall" in false:
            sp.glued_doors(img, walls, gaps, ink, 1, rnd, false.count("wall"))
        if self.at_win:
            sp.pieces_at_windows(img, walls, gaps, poly, rnd)
        for place in ("corner", "air"):
            if place in false:
                sp.doors_without_opening(img, walls, poly, ink, 1, rnd, false.count(place), air=place == "air")
        sp.stray_dashes(img, walls, poly, gaps, ink)
        if not self.clean and rnd.random() < sp.P_SHEET:
            img = sp.sheet_in_air(img, rnd)
        return img

