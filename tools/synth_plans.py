"""
=== panedrone: procedural synthetic floor plans with exact polygon labels (COCO), for Mask R-CNN training.

A plan: an outer outline with chamfers at 45 and 30/60 degrees and bays, inner walls (straight and 45-degree), wall
styles solid / grey / grey-framed (docs/adr/0006 R42, R43: no hollow and no hatched wall) -- one per plan, or in 40% of the
plans the inner walls in their own style. Cut into the walls:
  - windows of any length (small ones too, on tilted walls too), piers between windows, sidelights right next to
    doors; one window look per plan (2-4 parallel lines, docs/adr/0006 R45; never one line, R56), sometimes lighter than the walls;
  - doors: single "door" and double "door2" swing doors, fully or partially open, with a short arc, no arc, or the
    whole sweep back to the gap centre (a W touching the wall in the middle -- still "door2"); folding
    "door-f" (zigzag W in front of the gap); sliding / pocket "door-s" (thin staggered leaves in the gap);
  - "opening": a single or double DASHED line in a wall gap (docs/adr/0001) -- and empty passages (the wall just
    stops) that are NOT annotated;
  - free-standing pillars and short stubs (walls).
Not annotated noise, so that the model learns what is NOT a wall / door / opening: room names, areas, dimension lines,
dashed look-alikes (ceiling / beam / axis lines, overhead cabinets, a dashed X, porch outlines, titles with an
underline, scale bars), procedural furniture and fixtures (bath, toilet, kitchen, beds, sofas, stairs, plants, TV,
lamps, appliances, ...), notes and dimensions in feet, bold room labels lying over door swings. Text in one face per
plan: OpenCV Hershey or, with Pillow, a real font found on the system (DejaVu, Liberation, Nimbus, Noto, ...;
$SYNTH_FONT_DIR adds a folder).

Labels: walls are cut into pieces by windows and doors, every piece is a 4-corner polygon (rotated for tilted walls);
a window / opening / door-s is the rectangle of its wall gap; a door is the rectangle over the gap and the swing (leaf +
arc). Doors also get "door_kp" (gap ends, hinge, leaf end) for a future "whole door" target; tools/data.py ignores it.

The canvas is SIZE px; absolute sizes are multiplied by a per-plan pixel scale PX in [1, SIZE / 640] (1 == a finely
detailed drawing, SIZE / 640 == a coarse plan blown up); lines stay 1 px.

WHAT is drawn and how often is not decided here: docs/adr/0006 holds the rules and the recipe of the set (every
share), this file reproduces them. The command line only says where to write, how many plans and with which seed --
there is no rule or recipe parameter. To change the set: change the ADR, then the constants and the code here.

    python tools/synth_plans.py data/train --n 10000 --seed 1 [--preview preview --preview-n 24]

Output: <out>/images/*.png, <out>/instances_synth.json (COCO).
"""
import argparse
import glob
import json
import math
import multiprocessing
import os
import random
import re
import time
import zlib

import cv2
import numpy as np

from progress import progress

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # no Pillow: Hershey fonts only
    Image = None

# ... the recipe: every share below mirrors docs/adr/0006 ("The recipe of the set"); nothing is set from the command
# line. "0 == off" in the notes below is the history of a share, not a switch .....................................
SIZE = 1024  # canvas side
PAR_MIN_PLANS = 50  # generate(): a pool of processes only from this many plans a process (a test set is drawn here)
PX = 1.0  # per-plan pixel scale of the absolute sizes (line widths stay 1 px): random in
#            [1, SIZE / 640] -- 1 == a finely detailed drawing, SIZE / 640 == a 640 plan blown up
MIX_STYLES = 0.4  # share of plans whose inner walls have their own style
# docs/adr/0006 R44: a black wall with a faint pattern inside is a black wall. Share of the wall groups drawn solid
# whose ink carries the pattern; its kinds, equally; how much lighter than the ink it gets at most (levels, per group)
P_FAINT_FILL = 0.4
FAINT_KINDS = ["hatch", "grain", "mottle"]
FAINT_DEPTH = (10, 40)
# docs/adr/0006 R45: a window is the band of its parallel lines, one look of the windows a plan
WIN_LINES = (2, 3, 4)  # parallel lines of a window ...
WIN_LINES_W = (0.3, 0.45, 0.25)  # ... and how often
P_WIN_INSET = 0.5  # the band thinner than the wall ...
WIN_INSET_W = (0.15, 1.0)  # ... this share of the thickness (any width, R45) ...
P_WIN_TO_FACE = 0.4  # ... pressed to one face in this share of those (a sill, no outer reveal), else anywhere between
P_WIN_RIMS = 0.5  # the faces drawn across the gap as lines, in this share of the plans with an inset band (unlabelled)
P_WIN_ENDS = 0.5  # lines across the band at its ends
P_WIN_BOSS = 0.3  # ink blocks of the frame at the ends of an inset band
P_WIN_SUNK = 0.25  # R66: plans whose inset windows are sunk into the wall ends
WIN_SUNK_DEPTH = (0.5, 1.0)  # R66: how far a sunk window runs into each wall end, share of the thickness
P_WIN_SILL = 0.25  # a sill line off one face, a little longer than the gap, unlabelled
WIN_MARGIN = 1.0  # the label: the band plus this a side (px), never past the faces
WIN_BAND_MIN = 3.0  # an inset band is this wide (px) at least: never one thin line at the edge (a garage door)
WIN_FACE_MIN = (5.0, 0.2)  # R56: a band pressed to a face is this wide at least (px, share of the thickness)
SLIDE_N_W = (0.5, 0.2, 0.3)  # R61: 2, 3 or 4 leaves of a sliding door that is no wardrobe
SLIDE_OVER = (0.06, 0.15)  # R61: each leaf overlaps the next by this share of a leaf
SLIDE_TRACK3 = 0.3  # R61: three tracks (a triple snake) in this share of the doors of 3 leaves or more
SLIDE_TEX_W = (0.25, 0.25, 0.1, 0.25, 0.15)  # R61: outline, outline grey, the ink, one hair line, two hair lines
SLIDE_STILE = 0.3  # R61: of the hair-line doors (no wardrobe) one line jamb to jamb with a stile box in the middle
SLIDE_BOX = (0.25, 0.45)  # R61: the stile and the jamb boxes, share of the thickness across (3 px at least)
SLIDE_JAMB_BOX = 0.5  # R61: white squares at the jambs of a sliding door (any texture, no wardrobe)
SLIDE_JAMB_SIZE = (0.6, 1.0)  # R61: the side of a jamb square, share of the thickness
INK_CONTRAST = 60  # R62: a labelled line in a gap is at least this many levels darker than the paper under it
SLIDE_FRAME = 0.35  # R61: both faces drawn across the gap around the snake, pale only (the dark frame withdrawn)
SLIDE_FRAME_PALE = (25, 60)  # R61: the frame's lines, levels under the paper of the gap
SLIDE_FRAME_GAP = 40  # R61: the frame at least this many levels lighter than the snake's lightest line
P_WIN_MULLION = 0.5  # docs/adr/0006 R48: plans whose windows are split by mullions ...
WIN_MULLIONS_W = (0.6, 0.3, 0.1)  # ... 1, 2 or 3 of them, as many as leave sections of 6 px ...
P_MULLION_BOX = 0.5  # ... a small box across the band, else two close lines; inside the window's label
MULLION_BOX_FILL = 0.5  # R48: of the plans with boxes, the box filled with the window's ink
P_WIN_BALCONY = 0.3  # docs/adr/0006 R47: plans with balcony outlines off the outer face ...
BALCONY_GAPS = 0.5  # ... at this share of the windows and doors of their outer walls ...
P_BALCONY_CROSS = 0.5  # ... with a cross in this share of them; unlabelled
P_FRAMED_WALL = 0.25  # docs/adr/0006 R49: plans with framed outer walls ...
FRAMED_WALLS = 0.6  # ... this share of their outer walls ...
FRAMED_T_MIN = 8.0  # ... this thick (px) or more ...
FRAMED_STRIP_W = (0.5, 0.75)  # ... a paper strip this share of the thickness along the outer face ...
FRAMED_RIB_STEP = (2.0, 5.0)  # ... crossed by pairs of ribs this many thicknesses apart ...
FRAMED_RUN_MIN = 4.0  # ... on runs of solid wall this many thicknesses long or more; labelled wall
P_WIN_GLUED = 0.5  # docs/adr/0006 R50: plans with window look-alikes glued to a wall face ...
GLUED_N = (1, 4)  # ... this many tried a plan ...
GLUED_AT_WINDOW = 0.5  # ... this share in front of a window, on its outer face ...
GLUED_DEPTH = (0.4, 1.2)  # ... this many wall thicknesses deep; unlabelled
P_DOOR_GLUED = 0.5  # docs/adr/0006 R51: plans with door look-alikes glued to a wall face ...
GLUED_DOORS_N = (1, 3)  # ... this many tried a plan ...
GLUED_DOOR_F = 0.5  # ... this share folding (a zigzag on the face), the rest sliding; unlabelled
P_DOOR_SILL = 0.5  # docs/adr/0006 R46: plans with sills in door gaps, drawn as the plan's windows ...
DOOR_SILL_GAPS = 0.6  # ... in this share of the gaps of their swing doors
P_DOOR_TEXT = 0.6  # share of plans with room labels lying over door swings (each door then 0.35)
P_TTF = 0.65  # share of plans whose text is drawn with a real (TrueType / OpenType) font instead of OpenCV Hershey
P_SIDELIGHT = 0.3  # share of outer doors with narrow windows right next to them (sidelights)
CLEAR_DEPTH = 0.6  # docs/adr/0006 R54: the clearance before a passage, this share of its length deep ...
CLEAR_MIN = 1.6  # ... at least this many wall thicknesses ...
CLEAR_MAX = 0.05  # ... at most this share of the sheet
P_ENTRY = 0.5  # docs/adr/0006 R68: plans with the mark of an entrance (a step, an arrow in) at an outer gap ...
ENTRY_TWO = 0.3  # ... two marks in this share of them, else one ...
ENTRY_STEP_ALONG = (1.0, 1.6)  # ... the step this many gap lengths along the face ...
ENTRY_STEP_DEPTH = (0.3, 0.8)  # ... this many gap lengths deep (a wall thickness at least) ...
ENTRY_AT_DOOR = 0.4  # ... this share of the marks at an outer swing door (labelled as ever), the rest at an empty gap
P_AT_WIN = 0.5  # docs/adr/0006 R53: plans whose windows have no zone: anything may stand right at one, either side
AT_WIN_OUT = 0.3  # ... and this share of the windows of the outer walls a piece pressed to the outer face ...
AT_WIN_OUT_ALONG = (0.6, 1.4)  # ... this many window lengths long
AT_WIN_SMALL = 0.045  # ... a window this share of the sheet long or shorter is small ...
AT_WIN_TOILET = 0.6  # ... and this share of the small ones a toilet right against it, inside ...
AT_WIN_TOILET_BIG = 0.2  # ... and this share of the larger ones, a toilet of its own size anywhere along it
AT_WIN_KINDS = ["table", "sofa", "armchair", "plant", "counter", "stairs", "coffee", "rug", "bin", "desk"]
P_WIN_FLUSH = 0.25  # docs/adr/0006 R52: windows of the outer walls tried with one end at the face of a joint
P_WIN_DOOR = 0.15  # R52: windows of the outer walls with a balcony door on one side ...
WIN_DOOR_POST = (0.15, 0.6)  # ... through a post of this many thicknesses
P_FIG = 0.3  # docs/adr/0006 R55: plans with figured gaps ...
FIG_GAPS = 0.6  # ... this share of the gaps of their walls ...
FIG_T_MIN = 8.0  # ... this thick (px, x PX) or more ...
FIG_NARROW = (0.25, 0.6)  # ... the narrow part (the frame) this share of the thickness from one face ...
FIG_WIDEN = (0.3, 1.2)  # ... the niche in the rest this many thicknesses wider a side ...
FIG_KEEP = 0.5  # ... this share of the thickness of solid wall kept around it ...
FIG_SPLAY = 0.5  # ... splayed in this share of the plans, else stepped
P_DOOR2_SWEEP = 0.5  # share of partially open double doors drawn with the whole sweep back to the gap centre
P_TIGHT = 0.6  # v19: share of plans drawn over (almost) the whole frame, as real plans are cropped (real labels:
# the plan spans 87% of the frame side in the median, over 90% in 41% of the images; v18 synthetic: 70%, 1%) --
# without them the model never sees a wall as long as the frame and cuts long real walls short
# v26: the margins as on real plans (sides 0-4% / 4-10% / 10-20% / >20% of the long side: real 33 / 27 / 32 / 8%,
# v25 16 / 27 / 36 / 21%, v26 32 / 28 / 29 / 11: real plans hug the frame more, and long walls near the edge came
# out short). P_TIGHT 0.55 -> 0.6, the tight margin 1-5% -> 1-2.5%, short side 0.6-1 -> 0.85-1, loose sides 0.6-1 -> 0.7-1
TIGHT_MARGIN = (0.01, 0.025)  # margin of a tight plan, share of the frame
TIGHT_SHORT = (0.85, 1.0)  # the short side of a tight plan, share of the frame
LOOSE_MARGIN = (0.06, 0.16)  # margin of the other plans, share of the frame
LOOSE_SIDE = (0.7, 1.0)  # their sides, share of the frame inside the margins
P_THICK = 0.2  # v24: share of plans with thick outer walls, 14..26 px x PX (up to 0.04 of the side); real labels: p99
# thickness 0.035 of the side and 0.55% thick AND long walls, synthetic v20: p99 0.020 and none -- such walls got cut
ROBE_TEXT = ["ROBE", "LINEN", "W.I.R.", "CUPBOARD", "CL", "WARDROBE", "PANTRY", "BIR", "ROBE/LINEN", "LIN"]
# v27 (docs/adr/0001): real furniture / fixtures cut from hand-labelled real plans (tools/stamps_furniture.py), pasted as
# unlabelled background instead of a procedural symbol in P_FURN_STAMP of the pieces; a folder that is not there (a
# clone without the internal sets) is skipped with one line of warning: procedural pieces only
FURN_DIR = "stamps_furniture_internal"
P_FURN_STAMP = 0.0  # docs/adr/0006 R29: the pieces came from an old hand-labelled set -- none
# v42 (docs/adr/0006 R22): share of the armchairs turned by an angle, the angle (degrees, either way), and the share of
# the turned ones that stand in a room's corner (the rest off the walls, close to them); up to v41 never
P_TILT = 0.4
TILT_DEG = (30, 60)
TILT_CORNER = 0.6
P_NEAR_GAP = 0.3  # R22 amended: the share of the empty gaps that try a turned armchair at the end of the wall
# docs/adr/0006 R23: an arc is a door only at a wall's opening -- the share of the rooms that try one arc that is no
# door: a curved stair, a free arc (a railing, a round landing), a swing with no opening; equally
P_ARC = 0.2
# docs/adr/0006 R24: there is no door without an opening -- the share of the plans that get 2-6 tries of an unlabelled
# door drawn as their real doors, in the air, on a blank wall or in a corner (equally)
P_NOGAP_DOOR = 1.0  # R35: every plan (was 0.5); 2-6 doors a plan, up to 10 tries each
ARC_KINDS = ("stair-arc", "arc-free", "arc-swing")
FURN_SCALE = (1.2, 1.9)  # stamps come from 640 px plans, the canvas is 1024 (x PX): about 1.6 x
_FURN = None
# v25: share of the outline corners cut by a chamfer (0.45 and at least one per plan up to v24: 19% of the walls and
# windows were tilted, while real plans are drawn along the axes and the model learnt the right-angle corner poorly)
P_CHAMFER = 0.15
# v29: share of plans with a short corridor ending in an empty passage between two door swings (add_hall_passage);
# 0 == off, the output then is byte-identical to v28
P_HALL = 0.35
# v29: share of plans with technical-drawing dimensions (dimensions(): chains in tiers, extension lines, axis bubbles,
# leaders); 0 == the single top / right dimension line of v28 and before
P_DIMS = 1.0  # docs/adr/0006 R35: every plan (was 0.6)
# docs/adr/0006 R26: large-scale plans -- share of the normal plans, their pixel scale, outer wall, inner / outer
P_GRAND = 0.15
# docs/adr/0006 R27: the share of square sheets; the others have the long side SIZE and this aspect, either way
P_SQUARE = 0.33
ASPECT = (1.2, 1.8)
# docs/adr/0006 R28: the sheet resampled to a short side in this range (log-uniform), its long side at most LONG_MAX
SHEET_SHORT = (320, 2048)
# docs/adr/0006 R28: the size of the objects in the sheet's pixels after the resample, (min, max) of the plan's median:
# the thickness of a wall, the width of a door (its longer side). The resolution is drawn inside the scales that keep
# both, never blind to the detail
OBJ_PX = {"wall": (3.0, 40.0), "door": (12.0, 240.0)}
LONG_MAX = 2560
GRAND_PX = (1.8, 2.6)
GRAND_T_OUT = (25, 45)
GRAND_T_IN = (0.3, 0.6)
P_INNER_DIM = 1.0  # R35: every plan (was 0.3); R25: dimension chains inside rooms along a wall's face
# v29: share of plans whose rooms have their own floor tones (floor_fills(): the tone changes in the door gaps)
P_FLOOR = 1.0  # docs/adr/0006 R35: every plan (was 0.4)
# v30: share of the outer walls with an empty (unlabelled) gap, as inner walls have; 0 == none, as up to v29
P_EMPTY_OUTER = 0.0
# v41 (docs/adr/0006 R16): share of plans with a row of free-standing pillars -- equal filled squares on one line with
# nothing between them, each a wall of its own; v40d2 put a wall between two such pillars of a real carport
P_PILLAR_ROW = 0.35
CLOSET_CLEAR = 2.5  # docs/adr/0006 R25: a closet strip's depth face to face, in thicknesses of the thicker wall
# v41 (docs/adr/0006 R18): share of plans with unlabelled outlined strips glued along the face of a filled wall (a
# shelf, a counter, a closet rod): an empty outline pressed to a filled wall is never a wall
P_WALL_STRIP = 1.0  # docs/adr/0006 R35: every plan (was 0.4)
# v41 (docs/adr/0006 R19): share of plans drawn as a sheet that does not fill the frame -- its edge, its shadow and
# the clips on it against a background; v40d2 found walls along the edges of photographed and scanned sheets
P_SHEET = 0.3
# v41 (docs/adr/0006 R20): share of plans drawn as a small picture blown up -- a Gaussian blur of 1..2.5 px or a
# downscale to 0.3..0.5 with JPEG and back. v40d2 lost a quarter of the windows there, a wall over half of the lost
P_SOFT = 0.0  # R59: withdrawn (0014: a small sheet is no longer blown up)
# docs/adr/0006 R30, docs/adr/0010: share of plans drawn in colour -- every pixel keeps its grey level and gets the
# hue of its role; in P_ZONES of them the rooms are painted by zone (a light tint on the empty floor)
P_COLOUR = 0.0  # withdrawn 2026-12-05 (docs/adr/0010): no colour plan
P_ZONES = 0.4
COLOUR_SAT = (0.25, 1.0)  # the saturation of a role that gets a hue (2/3 of them)
ROLES = ("other", "floor", "decor", "furniture", "labels", "walls", "openings", "background")
# docs/adr/0006 R32: share of plans with lone piers at junctions -- doorless passages (dashed or empty) coming up to a
# junction from two or more of its arms, so the junction stands alone; JPIER_N junctions a plan, the stub left on an
# arm JPIER_STUB wall thicknesses beyond the face of the crossing wall, JPIER_DASHED of the passages dashed
P_JPIER = 0.8
JPIER_N = (2, 5)
JPIER_STUB = (0.3, 1.5)
JPIER_DASHED = 0.75
# R32 amended: JPIER_THICK of the T junctions whose three arms all open become a pier JPIER_THICK_T times the
# thicker of its walls (2.jpeg: about 3), its stubs then JPIER_STUB pier thicknesses
JPIER_THICK = 0.7
JPIER_THICK_T = (1.6, 3.2)
# R32 amended (the author, 2026-12-05: "a corner may be two small walls"): JPIER_L of the T piers lose one run of the
# crossing wall at the joining wall's face -- an L of two short walls, each ending at a passage
JPIER_L = 0.6
# R32 amended (the author, 2026-12-05: "any asymmetry"): JPIER_LONG of the stubs JPIER_LONG_STUB thicknesses long;
# the joining piece of a thick pier in half of them JPIER_THICK_TJ times the thicker wall (else as the crossing
# piece); each piece in JPIER_SHIFT of the piers off its wall's axis, up to flush with one face of the thin wall
JPIER_LONG = 0.25
JPIER_LONG_STUB = (1.5, 5.0)
JPIER_THICK_TJ = (1.0, 3.2)
JPIER_SHIFT = 0.5
# v38 (docs/adr/0006): share of plans with tiled floors -- a grey grid on a white / light floor right up to the walls
# (wet rooms, kitchens, dining), as on example5 of the viewer pool, where the tiles cost 4-7 walls; 0 == none
P_TILES = 0.3
# docs/adr/0006 R36: share of the clean white plans -- no floor tones, tiles, parquet or sheet in the air
P_CLEAN = 0.5
# docs/adr/0006 R33: share of the plans without tiles that get parquet floors (unlabelled), the cell size (x PX)
P_PARQUET = 0.25
PARQUET_CELL = (10, 30)
# docs/adr/0006 R34: share of the plans with small marks (unlabelled: sockets, lamps, seats), share of the square /
# rectangle / diamond groups with a light fill, share of the filled groups with a soft outline (10-60 under the fill)
P_MARKS = 1.0  # every plan; its first group is light-filled squares (the office, docs/adr/0006 R34)
MARK_LIGHT = 0.6
MARK_FLOOR = 170  # the lightest a mark's fill starts at (and 40 over every wall tone of the plan, R14)
MARK_SOFT = 0.5
MARK_GREY_CIRCLE = 0.6  # R34 amended: share of the circle / oval groups not filled with the ink with a grey fill, 60-245
MARK_TEXTURE = 0.8  # R39: share of the mark groups (every shape) with a texture inside
MARK_INK_SQUARE = 0.25  # R39: share of the square groups after the first filled with the ink, textured in white
GREY_FREE_PILLAR_MAX = 150  # R41: the lightest grey of a wall group that holds a free-standing pillar (else 190)
MARK_NO_OUTLINE = 0.3  # R41: share of the light-filled square groups drawn with no outline at all
MARK_PLAIN_FIRST = 0.5  # R41: share of the plans whose first group of marks (light squares) has no texture inside
# R39: the textures inside a mark and their weights, the thin crosses the most often
# anything that is not the walls' own fill: a wall has only the ink or one grey tone inside (R43)
MARK_TEXTURES = (("cross", 3), ("diag", 3), ("plus", 2), ("dot", 1), ("dots", 1), ("line", 1), ("ring", 1),
                 ("circle", 1), ("ticks", 1), ("grid", 1), ("crosshatch", 1), ("zigzag", 1), ("scribble", 1),
                 ("half", 1))
# v38 (docs/adr/0006): share of plans whose door jambs are drawn as small outlined WHITE blocks across the wall line
# (door frames, as on example4 of the viewer pool); 0 == none
P_JAMBS = 0.3
# v38 (docs/adr/0006): share of plans with clutter pressed to the walls -- room names set against a wall face
# (touching it, cut by the wall), furniture flush in rooms down to closet size (example4: the word "Closet" on the
# closet wall costs the closet door and wall, the bath fixtures the bath wall); 0 == as up to v37
P_CLUTTER = 1.0  # docs/adr/0006 R35: every plan (was 0.3)
# v39 (docs/adr/0006): share of NORMAL (not dense) plans with closets -- a strip 18..45 px (x PX) deep cut off a room
# by an inner wall of the plan's own thickness, split into 1..3 cells (closet, bath, storage), each cell with a door in
# its front mostly; up to v38 only the dense plans (thin walls) had small rooms; 0 == none
P_CLOSETS = 0.5
# v40 (docs/adr/0006): furniture drawn by the rules of real drawings (furnish()): one-pixel lines at any scale, real
# pieces thinned to one pixel; a closed outline that no wall and no door zone cuts; at a wall it stands at the wall's
# FACE; where it stands follows its kind; never narrower than two wall thicknesses; a fill is rare, light and
# outlined, lighter than the walls; floors lighter than the walls. The walls' look is chosen before anything is drawn
# under them (the filled furniture of v30..v39, any tone up to wall-dark, is gone)
_WLOOK = None  # the walls' look of the current plan -- fill tones, ink, median and largest thickness
# v30: as many empty unlabelled gaps as labelled ones (balance_empty()); False == as up to v29
GAP_BALANCE = True
# v30 (docs/adr/0007): look-alikes -- unlabelled drawings that resemble a class -- counted per plan (_LOOK, filled by
# every place that draws one; counting draws no random numbers) and, with LOOK_BALANCE, topped up to the number of
# labelled objects of that class (balance_lookalikes())
LOOK_BALANCE = True
# v32: share of plans with a garage front (add_garage_front()); 0 == none, as up to v31
P_GARAGE = 0.35
GARAGE_T = 7  # px (x PX): the thinnest wall on which a line along a face is not a line along the axis
# docs/adr/0006 R56: thin lines at the edge of a gap are no window
P_LOGGIA = 0.35  # plans with a loggia: a long empty gap of an outer wall with an edge ...
LOGGIA_WALLS = (1, 2)  # ... in this many outer walls ...
LOGGIA_LEN = (0.4, 0.9)  # ... this share of the longest run free of junctions and gaps
EDGE_T_MIN = 7  # px (x PX, never under 7 px: the dense plans' PX is below 1): only walls this thick get an edge
EDGE_GAPS = 0.3  # share of the other empty gaps of such outer walls given an edge, in the plans with a loggia
EDGE_STICK_K = (1, 3)  # the stick: 1-3 hair lines 1 px apart along a face, unlabelled ...
EDGE_SOLID = 0.35  # ... or, in this share, a solid stroke of the walls' ink along the face, labelled wall ...
EDGE_SOLID_W = (0.25, 0.5)  # ... this share of the thickness ...
EDGE_SOLID_MIN = 4.0  # ... this wide (px) at least
# v34: share of plans with a solid thin patio / porch outline outside the plan (distract()); 0 == none
P_PATIO = 1.0  # docs/adr/0006 R35: every plan (was 0.3)
# v36 (docs/adr/0006): share of DENSE plans -- many small rooms (subdivide(): 8..30 instead of up to 4), thin walls
# (outer 4..9 px, inner from 2.5), openings scaled down by _DK; 0 == none, the output then is as up to v35
P_DENSE = 0.4
_CLUTTER = False  # the current plan has clutter against the walls (P_CLUTTER)
_GRAND = False  # the current plan is large-scale (docs/adr/0006 R26)
_HAIR = 1  # docs/adr/0006 R63: the width of a thin line of the gap kind, round(1 / f) when the sheet shrinks
CW, CH = SIZE, SIZE  # the frame of the current plan (docs/adr/0006 R27): the image is cut to it
_DK = 1.0  # scale of the opening lengths of the current plan: 1 == as ever, 0.45..0.7 on a dense plan
_LOOK = {}
_OFFGAP = []  # R65: (class, gap rectangle) of the objects drawn unlabelled off the openings, for tools/audit_synth.py
_GLUED = []  # R50, R51: (class, outline) of the look-alikes glued to walls in the current plan, for tools/eval_glued.py


def _look(cls, n=1):
    _LOOK[cls] = _LOOK.get(cls, 0) + n


# v30: negative pieces (tools/neg_review.py cut) pasted in P_NEG of the plans; a folder that is not there is skipped
NEG_DIR = "negatives_internal/pool_v28s3/pieces"
# v35 (docs/adr/0007): classes whose negative pieces are left out ("wall": the pieces a checkpoint took for a wall are
# mostly pairs of thin lines -- which is also how a thin partition is drawn)
NEG_SKIP = ("wall",)
P_NEG = 0.0  # docs/adr/0006 R29: the pieces came from an old hand-labelled set -- none
_NEG = None
P_BOUNDARY = 0.0  # open-plan dashed boundaries as "opening" -- off (not decided whether they are openings)
CATS = ["wall", "window", "door", "door2", "opening", "door-s", "door-f"]
# wall fills, one per plan (inner walls their own in MIX_STYLES of the plans); every wall label carries its "style"
# (docs/adr/0001: "grey" without an outline is new in v27, "grey-framed" is the "grey" of v26 and before)
WALL_STYLES = ["solid", "grey", "grey-framed"]  # docs/adr/0006 R42, R43: no wall is an empty outline, none is hatched
ROOM_NAMES = ["Kitchen", "Living room", "Bedroom", "Bath", "WC", "Hall", "Dining", "Store", "Closet", "Office",
              "Foyer", "Laundry", "Master bedroom", "Bedroom 2", "Entry", "Pantry", "Garage", "Study"]


# ... geometry ..........................................................................................

def unit(v):
    n = math.hypot(v[0], v[1])
    return (v[0] / n, v[1] / n) if n else (0.0, 0.0)


def seg_rect(p0, p1, t, e0=0.0, e1=0.0, a=None, b=None, n0=None, n1=None):
    """4 corners of the rectangle along p0->p1: along-axis [a, b] (default: [-e0, len + e1]),
    normal-axis [n0, n1] (default: [-t/2, t/2])"""
    u = unit((p1[0] - p0[0], p1[1] - p0[1]))
    n = (-u[1], u[0])
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    a = -e0 if a is None else a
    b = ln + e1 if b is None else b
    n0 = -t / 2 if n0 is None else n0
    n1 = t / 2 if n1 is None else n1
    pts = []
    for s, q in ((a, n0), (b, n0), (b, n1), (a, n1)):
        pts.append((p0[0] + u[0] * s + n[0] * q, p0[1] + u[1] * s + n[1] * q))
    return pts


def at(p0, p1, s, q=0.0):
    u = unit((p1[0] - p0[0], p1[1] - p0[1]))
    return p0[0] + u[0] * s - u[1] * q, p0[1] + u[1] * s + u[0] * q


def is_tilted(p0, p1):
    return abs(p1[0] - p0[0]) > 1 and abs(p1[1] - p0[1]) > 1


class Wall:
    def __init__(self, p0, p1, t, e0=0.0, e1=0.0, outer=False):
        self.p0, self.p1, self.t, self.e0, self.e1, self.outer = p0, p1, t, e0, e1, outer
        self.len = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        self.cuts = []  # (a, b, kind, side, hinge) along the wall, kind in window/door/door2
        self.blocked = []  # (a, b): junctions with other walls, no opening there
        self.pillar = False

    def free(self, a, b, margin):
        if a < margin or b > self.len - margin:
            return False
        return all(b + margin <= c[0] or a >= c[1] + margin for c in self.cuts + self.blocked)

    def free_edges(self, a, b, edge, gap):
        """like free(), but the distance to other cuts may be as small as gap (piers between openings)"""
        if a < edge or b > self.len - edge:
            return False
        return all(b + gap <= c[0] or a >= c[1] + gap for c in self.cuts) and \
            all(b + edge <= c[0] or a >= c[1] + edge for c in self.blocked)

    def project(self, p):
        """-> (along, distance) of point p to this wall's axis"""
        u = unit((self.p1[0] - self.p0[0], self.p1[1] - self.p0[1]))
        dx, dy = p[0] - self.p0[0], p[1] - self.p0[1]
        return dx * u[0] + dy * u[1], abs(-dx * u[1] + dy * u[0])


def flush_window(wl, L, rnd):
    """R52: a window of length L with one end at the face of a wall meeting wl (a joint of wl.blocked: a corner or a
    joined partition), the other end and the rest kept as Wall.free() keeps them -> (a, b) or None"""
    m = wl.t + 3
    spots = []
    for j0, j1 in wl.blocked:
        spots += [(j1 - 1.5, 1), (j0 + 1.5, -1)]  # the faces of the joint (block_junctions() adds 2 px a side)
    rnd.shuffle(spots)
    for f, d in spots:
        a, b = (f, f + L) if d > 0 else (f - L, f)
        if a < -0.5 or b > wl.len + 0.5 or (d > 0 and b > wl.len - m) or (d < 0 and a < m):
            continue
        if all(b + m <= c[0] or a >= c[1] + m for c in wl.cuts) and all(
                (d > 0 and abs(c[1] - 2 - f) < 1) or (d < 0 and abs(c[0] + 2 - f) < 1) or b + m <= c[0] or
                a >= c[1] + m for c in wl.blocked):
            return max(a, 0.0), min(b, wl.len)
    return None


def block_junctions(walls):
    """an opening never sits on the spot where another wall joins (as on real plans)"""
    for wl in walls:
        for other in walls:
            if other is wl:
                continue
            for p in (other.p0, other.p1):
                s, d = wl.project(p)
                if d < wl.t / 2 + other.t and -other.t <= s <= wl.len + other.t:
                    wl.blocked.append((s - other.t / 2 - 2, s + other.t / 2 + 2))


# ... plan layout ........................................................................................

def outer_polygon(x0, y0, x1, y1, rnd):
    """clockwise polygon (image coords) of a rectangle with chamfered corners and an optional bay;
    returns the points and the "straight" spans of every side usable for inner walls"""
    w, h = x1 - x0, y1 - y0
    ch = {}
    for corner in ("tl", "tr", "br", "bl"):
        if rnd.random() < P_CHAMFER:
            big = rnd.random() < 0.3
            c = rnd.uniform(0.25, 0.45) * min(w, h) if big else rnd.uniform(0.08, 0.2) * min(w, h)
            ang = rnd.choice([45, 45, 45, 30, 60])
            ch[corner] = (c, c * math.tan(math.radians(ang)))  # (along x, along y)
    for k, (cx, cy) in list(ch.items()):  # keep the polygon valid
        ch[k] = (min(cx, w * 0.45), min(cy, h * 0.45))
    g = lambda k: ch.get(k, (0.0, 0.0))  # noqa: E731
    top = [(x0 + g("tl")[0], y0), (x1 - g("tr")[0], y0)]
    right = [(x1, y0 + g("tr")[1]), (x1, y1 - g("br")[1])]
    bottom = [(x1 - g("br")[0], y1), (x0 + g("bl")[0], y1)]
    left = [(x0, y1 - g("bl")[1]), (x0, y0 + g("tl")[1])]
    sides = {"top": top, "right": right, "bottom": bottom, "left": left}
    bay = None
    if rnd.random() < 0.4:  # bay: a trapezoid sticking out of the middle of one side
        side = rnd.choice(list(sides))
        a, b = sides[side]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        if ln > 120:
            bw = rnd.uniform(0.3, 0.6) * ln
            s0 = rnd.uniform(0.15 * ln, ln - bw - 0.15 * ln)
            depth = rnd.uniform(0.25, 0.45) * bw
            ang = math.radians(rnd.choice([45, 45, 60]))
            k = depth / math.tan(ang)
            # clockwise polygon in image coords: at()'s positive normal points inside, so outside is -depth
            pa, pb = at(a, b, s0), at(a, b, s0 + bw)
            qa, qb = at(a, b, s0 + k, -depth), at(a, b, s0 + bw - k, -depth)
            bay = (side, s0, s0 + bw)
            sides[side] = [a, pa, qa, qb, pb, b]
    pts = []
    for side in ("top", "right", "bottom", "left"):
        pts += sides[side]
    clean = [pts[0]]  # drop duplicates (zero chamfer)
    for p in pts[1:] + [pts[0]]:
        if math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) > 1.5:
            clean.append(p)
    if math.hypot(clean[-1][0] - clean[0][0], clean[-1][1] - clean[0][1]) < 1.5:
        clean.pop()
    straight = {"top": (top[0][0], top[1][0]), "bottom": (bottom[1][0], bottom[0][0]),
                "left": (left[1][1], left[0][1]), "right": (right[0][1], right[1][1])}
    if bay:  # inner walls must not end in the bay opening
        side, s0, s1 = bay
        a = sides[side][0]
        if side in ("top", "bottom"):
            lo, hi = sorted((at(sides[side][0], sides[side][-1], s0)[0], at(sides[side][0], sides[side][-1], s1)[0]))
            straight[side] = (straight[side], (lo, hi))
        else:
            lo, hi = sorted((at(sides[side][0], sides[side][-1], s0)[1], at(sides[side][0], sides[side][-1], s1)[1]))
            straight[side] = (straight[side], (lo, hi))
    return clean, straight


def _span(v):
    """straight span of a side, optionally with a forbidden (bay) interval"""
    if isinstance(v[0], tuple):
        return v[0], v[1]
    return v, None


def pick_coord(span_a, span_b, margin, rnd, tries=20):
    (a0, a1), bad_a = _span(span_a)
    (b0, b1), bad_b = _span(span_b)
    lo, hi = max(a0, b0) + margin, min(a1, b1) - margin
    for _ in range(tries):
        if hi <= lo:
            return None
        v = rnd.uniform(lo, hi)
        if any(bad and bad[0] - margin < v < bad[1] + margin for bad in (bad_a, bad_b)):
            continue
        return v
    return None


def miter_ext(prev_p, p, next_p, t):
    """extension of both walls at vertex p so that their outer corners meet (miter)"""
    u0 = unit((p[0] - prev_p[0], p[1] - prev_p[1]))
    u1 = unit((next_p[0] - p[0], next_p[1] - p[1]))
    cos = max(-1.0, min(1.0, u0[0] * u1[0] + u0[1] * u1[1]))
    phi = math.acos(cos)  # turn angle
    return t / 2 * math.tan(phi / 2)


def subdivide(rooms, walls, poly, box, t_in, t_out, rnd):
    """v36: split the rooms further, the biggest first, until there are 8..30 of them or nothing splits: a wall
    across a room, T-joined at both ends; 1 in 5 is a stub from one side only (the room stays one). A wall ending
    on the plan's bounding box must end on the outline itself (not in a chamfer, not across a bay)."""
    x0, y0, x1, y1 = box
    target, side_min = rnd.randint(8, 30), rnd.uniform(26, 44)
    dead = set()

    def end_ok(q):
        on_box = min(abs(q[0] - x0), abs(q[0] - x1), abs(q[1] - y0), abs(q[1] - y1)) < 1e-6
        d = cv2.pointPolygonTest(np.array(poly, np.float32), (float(q[0]), float(q[1])), True)
        return abs(d) <= 1.5 if on_box else d > 1.5

    def ext(q):  # how far a wall end reaches into the wall it joins
        on_box = min(abs(q[0] - x0), abs(q[0] - x1), abs(q[1] - y0), abs(q[1] - y1)) < 1e-6
        return (t_out if on_box else t_in) / 2

    for _ in range(300):
        live = [r for r in rooms if r not in dead]
        if len(rooms) >= target or not live:
            break
        live.sort(key=lambda r: -(r[2] - r[0]) * (r[3] - r[1]))
        r = live[0] if rnd.random() < 0.6 else rnd.choice(live[:3])
        rx0, ry0, rx1, ry1 = r
        rw, rh = rx1 - rx0, ry1 - ry0
        vert = rw > rh * rnd.uniform(0.8, 1.25)  # a wall across the longer side, mostly
        span = rw if vert else rh
        if span < 2 * side_min:
            dead.add(r)
            continue
        for _try in range(6):  # a wall that would end in a chamfer or across a bay: another place
            c = (rx0 if vert else ry0) + rnd.uniform(side_min, span - side_min)
            a, b = ((c, ry0), (c, ry1)) if vert else ((rx0, c), (rx1, c))
            if end_ok(a) and end_ok(b):
                break
        else:
            dead.add(r)
            continue
        # a stub: the wall stops in the room, which stays one -- only in a room already small (a stub across the
        # biggest room would end its splitting and leave a hall with all the small rooms in one corner)
        if rw * rh < 9 * side_min * side_min and rnd.random() < 0.3:
            k = rnd.uniform(0.25, 0.6)
            if rnd.random() < 0.5:
                b = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
                walls.append(Wall(a, b, t_in, ext(a), 0.0))
            else:
                a = (b[0] + (a[0] - b[0]) * k, b[1] + (a[1] - b[1]) * k)
                walls.append(Wall(a, b, t_in, 0.0, ext(b)))
            dead.add(r)
            continue
        walls.append(Wall(a, b, t_in, ext(a), ext(b)))
        rooms.remove(r)
        rooms += [(rx0, ry0, c, ry1), (c, ry0, rx1, ry1)] if vert else [(rx0, ry0, rx1, c), (rx0, c, rx1, ry1)]


def make_plan(rnd, dense=False):
    if rnd.random() < P_TIGHT:  # the long side spans 0.9..0.98 of the frame
        m = rnd.uniform(*TIGHT_MARGIN) * min(CW, CH)
        k_long, k_short = rnd.uniform(0.92, 1.0), rnd.uniform(*TIGHT_SHORT)
        kw, kh = (k_long, k_short) if rnd.random() < 0.5 else (k_short, k_long)
        w, h = kw * (CW - 2 * m), kh * (CH - 2 * m)
    else:
        m = rnd.uniform(*LOOSE_MARGIN) * min(CW, CH)
        w = rnd.uniform(*LOOSE_SIDE) * (CW - 2 * m)
        h = rnd.uniform(*LOOSE_SIDE) * (CH - 2 * m)
    x0 = rnd.uniform(m, CW - m - w)
    y0 = rnd.uniform(m, CH - m - h)
    x1, y1 = x0 + w, y0 + h
    if dense:  # thin walls all over: a big drawing of a whole floor, seen small
        t_out = rnd.uniform(4, 9)  # in canvas pixels: PX is below 1 on a dense plan
        t_in = max(2.5, t_out * rnd.uniform(0.5, 0.8))
    elif _GRAND:  # R26: a large-scale plan, its walls in canvas pixels
        t_out = rnd.uniform(*GRAND_T_OUT)
        t_in = max(10.0, t_out * rnd.uniform(*GRAND_T_IN))
    elif rnd.random() < P_THICK:  # thick outer walls, inner ones much thinner (as on real plans)
        t_out = rnd.uniform(14, 26) * PX
        t_in = max(3.0 * PX, t_out * rnd.uniform(0.25, 0.6))
    else:
        t_out = rnd.uniform(4, 13) * PX
        t_in = max(3.0 * PX, t_out * rnd.uniform(0.45, 0.8))
    poly, straight = outer_polygon(x0, y0, x1, y1, rnd)
    walls = []
    n = len(poly)
    for i in range(n):
        p_prev, p, q, q_next = poly[i - 1], poly[i], poly[(i + 1) % n], poly[(i + 2) % n]
        walls.append(Wall(p, q, t_out, miter_ext(p_prev, p, q, t_out), miter_ext(p, q, q_next, t_out), outer=True))
    # inner walls: one full-height vertical, then partial horizontals on both sides
    rooms = []
    keep = (CLOSET_CLEAR + 1) * max(t_in, t_out)  # R25: an inner wall never glued to a parallel outer one
    vx = pick_coord(straight["top"], straight["bottom"], max(0.25 * w * 0.5 + 20, keep), rnd)
    if vx is not None and rnd.random() < 0.9:
        walls.append(Wall((vx, y0), (vx, y1), t_in, t_out / 2, t_out / 2))
        for xa, xb, side in ((x0, vx, "left"), (vx, x1, "right")):
            if rnd.random() < 0.75:
                hy = pick_coord(straight[side], straight[side], max(40, keep), rnd)
                if hy is not None:
                    if side == "left":
                        walls.append(Wall((xa, hy), (xb, hy), t_in, t_out / 2, t_in / 2))
                    else:
                        walls.append(Wall((xa, hy), (xb, hy), t_in, t_in / 2, t_out / 2))
                    rooms += [(xa, y0, xb, hy), (xa, hy, xb, y1)]
                    continue
            rooms.append((xa, y0, xb, y1))
    else:
        rooms.append((x0, y0, x1, y1))
    if dense:
        subdivide(rooms, walls, poly, (x0, y0, x1, y1), t_in, t_out, rnd)
    elif P_CLOSETS and rnd.random() < P_CLOSETS:  # no random number drawn when off
        add_closets(rooms, walls, poly, (x0, y0, x1, y1), t_in, t_out, rnd)
    # inner 45-degree corner walls (closets, cut corners) inside a room: 135-degree junctions with straight walls
    for (rx0, ry0, rx1, ry1) in list(rooms):
        if rnd.random() < 0.3 and min(rx1 - rx0, ry1 - ry0) > 120:
            c = rnd.uniform(0.2, 0.4) * min(rx1 - rx0, ry1 - ry0)
            cx, cy = rnd.choice([(rx0, ry0, ), (rx1, ry0), (rx1, ry1), (rx0, ry1)])
            sx = 1 if cx == rx0 else -1
            sy = 1 if cy == ry0 else -1
            p, q = (cx + sx * c, cy), (cx, cy + sy * c)
            if inside(poly, p, 3) and inside(poly, q, 3):
                walls.append(Wall(p, q, t_in, t_in / 2, t_in / 2))
    return poly, walls, rooms, t_out


def add_closets(rooms, walls, poly, box, t_in, t_out, rnd):
    """v39 (docs/adr/0006): closets in a normal plan -- in 1..2 rooms a strip along one side, 18..45 px (x PX) deep,
    cut off by a full wall of the inner thickness (T-joined at both ends), split by 0..2 short walls into cells; every
    cell becomes a room. A door, sliding door or double door is put into a cell's front wall in 85% of the cells
    (place_openings() then goes around it). A wall ending on the plan's bounding box must end on the outline itself."""
    x0, y0, x1, y1 = box
    pg = np.array(poly, np.float32)

    def end_ok(q):
        on_box = min(abs(q[0] - x0), abs(q[0] - x1), abs(q[1] - y0), abs(q[1] - y1)) < 1e-6
        d = cv2.pointPolygonTest(pg, (float(q[0]), float(q[1])), True)
        return abs(d) <= 1.5 if on_box else d > 1.5

    def ext(q):
        on_box = min(abs(q[0] - x0), abs(q[0] - x1), abs(q[1] - y0), abs(q[1] - y1)) < 1e-6
        return (t_out if on_box else t_in) / 2

    S = SIZE * _DK
    cand = list(rooms)
    rnd.shuffle(cand)
    n_made, n_want = 0, rnd.choice([1, 1, 2])
    for r in cand:
        if n_made >= n_want:
            break
        rx0, ry0, rx1, ry1 = r
        side = rnd.choice(["top", "bottom", "left", "right"])
        vert = side in ("left", "right")  # the front wall runs vertically
        span, across = (ry1 - ry0, rx1 - rx0) if vert else (rx1 - rx0, ry1 - ry0)
        # R25: at least 2.5 thicknesses of the thicker wall face to face -- two labelled walls never run glued
        d_min = CLOSET_CLEAR * max(t_in, t_out) + (t_in + t_out) / 2
        d = rnd.uniform(max(18 * PX, d_min), max(45 * PX, 1.25 * d_min))
        if span < 50 * PX or across < d + max(60 * PX, d_min):  # R25: the rest of the room clear too
            continue
        c = {"left": rx0 + d, "right": rx1 - d, "top": ry0 + d, "bottom": ry1 - d}[side]
        a, b = ((c, ry0), (c, ry1)) if vert else ((rx0, c), (rx1, c))
        if not (end_ok(a) and end_ok(b)):
            continue
        front = Wall(a, b, t_in, ext(a), ext(b))
        # the cells: 1..3 along the strip, each at least 25 px (x PX) long
        k = rnd.choice([1, 2, 2, 3])
        keep_end = max(25 * PX, d_min)  # R25: a divider never glued to a wall across the strip's ends
        while k > 1 and (span / k < 25 * PX or span < 2 * keep_end):
            k -= 1
        cuts = sorted(rnd.uniform(0.25, 0.75) * span / k + i * span / k for i in range(1, k)) if k > 1 else []
        cuts = [min(max(v, keep_end), span - keep_end) for v in cuts]
        edge = {"left": rx0, "right": rx1, "top": ry0, "bottom": ry1}[side]
        lo = ry0 if vert else rx0
        bounds = [0.0] + cuts + [span]
        for v in cuts:  # a divider from the room side to the front wall
            q0, q1 = ((edge, lo + v), (c, lo + v)) if vert else ((lo + v, edge), (lo + v, c))
            if not end_ok(q0):
                continue
            walls.append(Wall(q0, q1, t_in, ext(q0), t_in / 2))
        rooms.remove(r)
        rest = {"left": (c, ry0, rx1, ry1), "right": (rx0, ry0, c, ry1),
                "top": (rx0, c, rx1, ry1), "bottom": (rx0, ry0, rx1, c)}[side]
        rooms.append(rest)
        cl, ch = min(edge, c), max(edge, c)
        for s0, s1 in zip(bounds, bounds[1:]):
            rooms.append((cl, lo + s0, ch, lo + s1) if vert else (lo + s0, cl, lo + s1, ch))
            if rnd.random() < 0.85:  # the cell's door, inside the cell, clear of the junctions
                m = t_in + 3
                kind = rnd.choices(["door", "door-s", "door2"], [0.6, 0.25, 0.15])[0]
                L = min(rnd.uniform(0.025, 0.06) * S * (1.6 if kind != "door" else 1.0), s1 - s0 - 2 * m)
                if L >= 10 * PX:
                    at = rnd.uniform(s0 + m, s1 - m - L)
                    if kind == "door-s":
                        front.cuts.append((at, at + L, kind, 0, 0))
                    else:
                        front.cuts.append((at, at + L, kind, rnd.choice([-1, 1]), rnd.choice([0, 1])))
        walls.append(front)
        n_made += 1


def inside(poly, p, margin):
    return cv2.pointPolygonTest(np.array(poly, np.float32), (float(p[0]), float(p[1])), True) > margin


# ... openings ...........................................................................................

def junction_piers(walls, rnd, S):
    """docs/adr/0006 R32: a junction left alone between doorless passages. At JPIER_N junctions of inner walls, two
    or more of the junction's arms get a passage (dashed "opening" or unlabelled "empty") that starts a short stub
    beyond the face of the crossing wall; the junction stands as a lone pier. Its labels are the walls' own pieces,
    one rectangle a wall (annotate()), never a cross-shaped polygon. Runs right after block_junctions(), so the other
    openings go around these."""
    junctions = []
    for wl in walls:
        if wl.pillar or wl.outer:
            continue
        for other in walls:
            if other is wl or other.pillar or other.outer:
                continue
            for end, p in enumerate((other.p0, other.p1)):
                s, d = wl.project(p)
                if not (d < wl.t / 2 + other.t and -other.t <= s <= wl.len + other.t):
                    continue
                arms = [(other, 0.0 if end == 0 else other.len, 1 if end == 0 else -1, wl.t)]
                for dr in (-1, 1):  # the crossing wall's arms that run on from the junction
                    if (wl.len - s if dr > 0 else s) > 3 * wl.t + 12:
                        arms.append((wl, s, dr, other.t))
                if len(arms) >= 2:
                    junctions.append(arms)
    rnd.shuffle(junctions)
    for arms in junctions[:rnd.randint(*JPIER_N)]:
        if not all(any(x is W for x in walls) for W, *_ in arms):
            continue  # a wall of it was split by a thick pier already
        joining, crossing = arms[0][0], arms[-1][0]
        p_j = joining.p0 if arms[0][2] > 0 else joining.p1
        # a thick pier: a T whose three arms all open, no other wall ending there (a + of two T's stays thin)
        thick = (len(arms) == 3 and rnd.random() < JPIER_THICK and not any(
            x is not joining and not x.pillar and min(math.hypot(q[0] - p_j[0], q[1] - p_j[1]) for q in (x.p0, x.p1))
            < 2 * max(joining.t, crossing.t) for x in walls))
        base = max(joining.t, crossing.t)
        Pc = Pj = dj = dc = 0.0
        if thick:  # the crossing piece and the joining piece: thicknesses of their own, each off its wall's axis
            Pc = base * rnd.uniform(*JPIER_THICK_T)
            Pj = Pc if rnd.random() < 0.5 else base * rnd.uniform(*JPIER_THICK_TJ)
            for which, P_, t_ in (("j", Pj, joining.t), ("c", Pc, crossing.t)):
                d = 0.0
                if rnd.random() < JPIER_SHIFT:  # half of the shifts flush with one face of the thin wall
                    d = (P_ - t_) / 2 * (rnd.choice([-1, 1]) if rnd.random() < 0.5 else rnd.uniform(-1, 1))
                if which == "j":
                    dj = d
                else:
                    dc = d
        # a corner of two short walls: one run of the crossing wall opens right at the joining wall's face
        bare = rnd.choice(arms[1:]) if len(arms) == 3 and rnd.random() < JPIER_L else None
        arms = arms[:]
        rnd.shuffle(arms)
        k = len(arms) if thick or bare else rnd.randint(2, len(arms))
        added = []
        for arm in arms:
            W, s0, dr, jt = arm
            if len(added) == k:
                break
            m = W.t + 3
            for _ in range(6):
                L = rnd.uniform(0.035, 0.13) * S
                u = rnd.uniform(*(JPIER_LONG_STUB if rnd.random() < JPIER_LONG else JPIER_STUB))
                if W is joining:  # past the near face of the crossing piece (shifted by dc towards the arm)
                    near, own = ((Pc / 2 + dc) if thick else jt / 2), (Pj if thick else W.t)
                else:  # past the side of the joining piece (shifted by dj along the crossing wall)
                    near, own = ((Pj / 2 + dj * dr) if thick else jt / 2), (Pc if thick else W.t)
                stub = near + 1 if arm is bare else near + u * own  # 1 px: the gap does not eat the joining side
                a, b = (s0 + stub, s0 + stub + L) if dr > 0 else (s0 - stub - L, s0 - stub)
                if a < (0.0 if dr > 0 else m) or b > (W.len if dr < 0 else W.len - m):
                    continue
                if not all(b + m <= c[0] or a >= c[1] + m for c in W.cuts):
                    continue
                jz = max(jt, Pc, Pj)
                if not all(b + m <= c0 or a >= c1 + m for c0, c1 in W.blocked if c1 < s0 - jz or c0 > s0 + jz):
                    continue
                cut = (a, b, "opening" if rnd.random() < JPIER_DASHED else "empty", 0, 0)
                W.cuts.append(cut)
                added.append((W, cut, s0, dr))
                break
        if len(added) < (k if thick or bare else 2):  # one passage alone leaves no lone pier: taken back
            for W, cut, *_ in added:
                W.cuts.remove(cut)
            continue
        for W, *_ in added:
            W.cuts.sort()  # annotate() walks the cuts in order; a short wall is not sorted by place_openings()
        if thick:
            saved = walls[:]
            piers = _thicken_pier(walls, added, joining, crossing, Pc, Pj, dc, dj)
            if any(_glued_pier(walls, pw) for pw in piers):  # R25 holds for a pier too: taken back whole
                walls[:] = saved
                for W, cut, *_ in added:
                    W.cuts.remove(cut)


def _glued_pier(walls, pw):
    """docs/adr/0006 R25 for a pier piece: no labelled wall parallel to it, face to face closer than CLOSET_CLEAR
    thicknesses of the thicker, along more than two thicknesses (a piece under two of its thicknesses long is a
    pillar to the audit and is left alone)"""
    c, u, L, t = _frame(pw)
    if L < 2 * t:
        return False
    n = np.float64([-u[1], u[0]])
    for x in walls:
        if x is pw or (x.pillar and x.blocked != [(-1e9, 1e9)]):
            continue
        cx, ux, lx, tx = _frame(x)
        if lx < 2 * tx or abs(float(u @ ux)) < 0.996:
            continue
        d = cx - c
        along, across = float(d @ u), abs(float(d @ n))
        T = max(t, tx)
        overlap = min(L / 2, along + lx / 2) - max(-L / 2, along - lx / 2)
        if overlap > 2 * T and across > 0.5 * min(t, tx) and across - (t + tx) / 2 < CLOSET_CLEAR * T:
            return True
    return False


def _split_wall(walls, W, cuts_at):
    """W replaced by its pieces between the along-positions cuts_at (each at the edge of a cut of W): every piece a
    Wall of its own with its cuts and blocked spans shifted; the first keeps e0, the last e1"""
    u = unit((W.p1[0] - W.p0[0], W.p1[1] - W.p0[1]))
    bounds = [0.0] + sorted(cuts_at) + [W.len]
    pieces = []
    for i, (s, e) in enumerate(zip(bounds, bounds[1:])):
        p = (W.p0[0] + u[0] * s, W.p0[1] + u[1] * s)
        q = (W.p0[0] + u[0] * e, W.p0[1] + u[1] * e)
        w = Wall(p, q, W.t, W.e0 if i == 0 else 0.0, W.e1 if i == len(bounds) - 2 else 0.0, W.outer)
        w.cuts = [(c[0] - s, c[1] - s) + tuple(c[2:]) for c in W.cuts if c[0] >= s - 1e-6 and c[1] <= e + 1e-6]
        w.blocked = [(c0 - s, c1 - s) for c0, c1 in W.blocked]
        pieces.append(w)
    k = next(i for i, x in enumerate(walls) if x is W)
    walls[k:k + 1] = pieces
    return pieces, bounds


def _shifted(w, d):
    w.p0, w.p1 = (w.p0[0] + d[0], w.p0[1] + d[1]), (w.p1[0] + d[0], w.p1[1] + d[1])


def _thicken_pier(walls, added, joining, crossing, Pc, Pj, dc, dj):
    """docs/adr/0006 R32: the pieces of a lone T between its three passages become a pier -- the crossing wall's
    piece between its two passages, Pc thick and moved dc off its axis towards the joining arm, and the joining
    wall's piece from its passage to the far face of the crossing piece, Pj thick and moved dj along the crossing
    wall; each stays one rectangle labelled as a wall, as every junction is labelled (the joining one to the far
    face)"""
    cj, dr_j = next((c, dr) for W, c, _, dr in added if W is joining)
    uj = unit((joining.p1[0] - joining.p0[0], joining.p1[1] - joining.p0[1]))
    v = uj if dr_j > 0 else (-uj[0], -uj[1])  # from the junction along the joining arm
    uc = unit((crossing.p1[0] - crossing.p0[0], crossing.p1[1] - crossing.p0[1]))
    at_start = dr_j > 0  # the joining wall's arm runs from p0: the pier is at its start
    pieces, _ = _split_wall(walls, joining, [cj[0]] if at_start else [cj[1]])
    jp = pieces[0] if at_start else pieces[-1]
    if at_start:
        jp.e0 = Pc / 2 - dc
    else:
        jp.e1 = Pc / 2 - dc
    _shifted(jp, (uc[0] * dj, uc[1] * dj))
    cc = sorted(c for W, c, *_ in added if W is crossing)
    pieces, _ = _split_wall(walls, crossing, [cc[0][1], cc[1][0]])
    cp = pieces[1]
    _shifted(cp, (v[0] * dc, v[1] * dc))
    for pw, P_ in ((jp, Pj), (cp, Pc)):
        pw.t, pw.pillar, pw.blocked = P_, True, [(-1e9, 1e9)]
    return jp, cp


def place_openings(walls, rnd):
    block_junctions(walls)
    S = SIZE * _DK  # the lengths of the openings: shares of the frame, smaller on a dense plan (v36)
    if P_JPIER and rnd.random() < P_JPIER:  # R32; no random number drawn when off
        junction_piers(walls, rnd, S)
    for wl in walls:
        if wl.len < 3 * wl.t + 12:
            continue
        tilted = is_tilted(wl.p0, wl.p1)
        tries = 0
        n_win = 0
        if wl.outer:
            n_win = rnd.choice([0, 1, 1, 2, 3]) if not tilted else rnd.choice([0, 1, 1, 2])
        for _ in range(n_win):
            flush = bool(P_WIN_FLUSH) and rnd.random() < P_WIN_FLUSH  # R52: one end at a joint's face, every try
            for tries in range(10):
                # small windows (6..22 px) more often, on tilted walls too
                L = rnd.uniform(0.035, 0.17) * S if rnd.random() < 0.75 else rnd.uniform(6, 22) * PX
                a = rnd.uniform(0, wl.len - L)
                fl = flush_window(wl, L, rnd) if flush else None  # R52
                if fl:
                    a, L = fl[0], fl[1] - fl[0]
                if fl or wl.free(a, a + L, wl.t + 3):
                    wl.cuts.append((a, a + L, "window"))
                    if P_WIN_DOOR and rnd.random() < P_WIN_DOOR:  # R52: a balcony door by the window
                        post = max(1.5, rnd.uniform(*WIN_DOOR_POST) * wl.t)
                        Ld = rnd.uniform(0.025, 0.045) * S if rnd.random() < 0.3 else rnd.uniform(0.045, 0.08) * S
                        for sgn in rnd.sample([-1, 1], 2):
                            s0 = a - post - Ld if sgn < 0 else a + L + post
                            if wl.free_edges(s0, s0 + Ld, wl.t + 3, gap=post * 0.9):
                                wl.cuts.append((s0, s0 + Ld, "door", rnd.choice([-1, 1]), rnd.choice([0, 1])))
                                break
                    # pier -- a short, almost square piece of wall between two windows
                    if rnd.random() < 0.35:
                        pier = rnd.uniform(0.7, 1.8) * wl.t
                        L2 = rnd.uniform(0.035, 0.12) * S if rnd.random() < 0.6 else rnd.uniform(6, 22) * PX
                        a2 = a + L + pier
                        if wl.free_edges(a2, a2 + L2, wl.t + 3, gap=pier * 0.9):
                            wl.cuts.append((a2, a2 + L2, "window"))
                    break
        p_door = 0.15 if wl.outer else 0.75
        if tilted and wl.outer:
            p_door *= 1.5
        elif tilted:  # short inner corner walls: a door would eat almost all of the wall
            p_door = 0.25 if wl.len > 0.2 * S else 0.0
        if rnd.random() < p_door:
            # door2 often and small too, 40% of them bi-fold
            # (hinge field == 2); 30% of single doors small (16..29 px)
            double = rnd.random() < 0.35
            for tries in range(10):
                if double:
                    L = rnd.uniform(0.055, 0.15) * S
                    hinge = 2 if rnd.random() < 0.25 else 0
                else:
                    L = rnd.uniform(0.025, 0.045) * S if rnd.random() < 0.3 else rnd.uniform(0.045, 0.08) * S
                    hinge = rnd.choice([0, 1])
                # partially open swing doors (single 35%, double 50%): the opening angle (20..70
                # degrees) and "no arc" (30%) are packed into the hinge field, see door_code()
                if hinge != 2 and rnd.random() < (0.5 if double else 0.35):
                    mode = 1 if rnd.random() < 0.3 else 0
                    if double and mode == 0 and rnd.random() < P_DOOR2_SWEEP:
                        mode = rnd.choice([2, 3])
                    hinge += 100 * rnd.randint(20, 70) + 10000 * mode
                if wl.len - L <= 0:
                    continue
                a = rnd.uniform(0, wl.len - L)
                if wl.free(a, a + L, wl.t + 3):
                    kind = "door2" if double else "door"
                    side = rnd.choice([-1, 1])
                    wl.cuts.append((a, a + L, kind, side, hinge))
                    # sidelights: narrow windows right next to an (entry) door, through a narrow pier
                    if (wl.outer or rnd.random() < 0.1) and rnd.random() < P_SIDELIGHT:
                        pier = rnd.uniform(0.3, 1.0) * wl.t
                        lw_ = max(6 * PX, rnd.uniform(0.25, 0.5) * L)
                        sides = [-1, 1] if rnd.random() < 0.6 else [rnd.choice([-1, 1])]
                        for sgn in sides:
                            s0 = a - pier - lw_ if sgn < 0 else a + L + pier
                            if wl.free_edges(s0, s0 + lw_, wl.t + 3, gap=pier * 0.9):
                                wl.cuts.append((s0, s0 + lw_, "window"))
                    # a second double door through a narrow pier (French doors in a row): a
                    # partially open door2 next to another one is still two door2, not a folding door
                    if double and hinge != 2 and rnd.random() < 0.4:
                        pier = rnd.uniform(0.6, 1.6) * wl.t
                        a2 = a + L + pier
                        h2 = hinge if hinge >= 100 else hinge + 100 * rnd.randint(25, 60)
                        if wl.free_edges(a2, a2 + L, wl.t + 3, gap=pier * 0.9):
                            wl.cuts.append((a2, a2 + L, "door2", side, h2))
                    break
        # opening = dashed doorless passage, mostly in inner walls
        # an EMPTY passage -- the wall just stops, nothing is drawn in the gap, NOT annotated (docs/adr/0001: only a
        # dashed line in a gap is "opening"). Placed before the dashed openings so the inner walls still have room.
        # v30 (d0a981...jpg): an empty gap in an OUTER wall was never drawn, so every outer gap was a window or a door
        p_empty = P_EMPTY_OUTER if wl.outer else (0.45 if not tilted else 0.15)
        if rnd.random() < p_empty:
            for tries in range(10):
                L = rnd.uniform(0.045, 0.2) * S
                if wl.len - L <= 0:
                    continue
                a = rnd.uniform(0, wl.len - L)
                if wl.free(a, a + L, wl.t + 3):
                    wl.cuts.append((a, a + L, "empty", 0, 0))
                    break
        p_open = 0.15 if wl.outer else (0.75 if not tilted else 0.35)
        for k in range(2):  # a second opening on the same wall sometimes
            if rnd.random() >= (p_open if k == 0 else 0.3 * p_open):
                break
            for tries in range(10):
                L = rnd.uniform(0.035, 0.13) * S
                if wl.len - L <= 0:
                    continue
                a = rnd.uniform(0, wl.len - L)
                if wl.free(a, a + L, wl.t + 3):
                    wl.cuts.append((a, a + L, "opening", 0, 0))
                    break
        # door-s (sliding / pocket), mostly in inner walls (closets, robes), sometimes outer (patio
        # doors -- exactly where the model confuses them with windows); hinge field = drawing style 0/1/2
        # v18: ~3x more often (real labels: 1 door-s per 9 windows; v17 synthetic: 1 per 26); inner walls get long
        # wardrobe / linen sliders (style 3: 2..4 leaves + a ROBE / LINEN label next to them)
        p_slide = 0.2 if wl.outer else (0.45 if not tilted else 0.1)
        if rnd.random() < p_slide:
            robe = not wl.outer and not tilted and rnd.random() < 0.45
            for tries in range(10):
                L = rnd.uniform(0.1, 0.3) * S if robe else rnd.uniform(0.055, 0.2) * S
                if wl.len - L <= 0:
                    continue
                a = rnd.uniform(0, wl.len - L)
                if wl.free(a, a + L, wl.t + 3):
                    wl.cuts.append((a, a + L, "door-s", 0, 3 if robe else 0))
                    break
        wl.cuts = [c if len(c) == 5 else c + (0, 0) for c in wl.cuts]
        wl.cuts.sort()
    # open-plan boundaries -- an inner straight wall without other openings and without walls
    # joining it in the middle becomes a dashed line across the room (hinge field 1 = boundary style), annotated as
    # "opening" over its whole length between the walls it joins
    n_open = 0
    for wl in walls:
        if n_open >= 2 or wl.outer or wl.pillar or is_tilted(wl.p0, wl.p1) or wl.cuts or wl.len < 0.15 * S:
            continue
        a, b = wl.t * 0.6, wl.len - wl.t * 0.6
        if any(c0 < b and c1 > a for c0, c1 in wl.blocked if c0 > wl.t * 1.5 and c1 < wl.len - wl.t * 1.5):
            continue
        # OFF by default (P_BOUNDARY = 0): not decided whether an open-plan boundary is an "opening".
        if rnd.random() < P_BOUNDARY:
            wl.cuts = [(a, b, "opening", 0, 1)]
            n_open += 1


def add_garage_front(walls, rnd):
    """v32 (docs/adr/0006, 2.jpeg): a garage front -- 1..3 wide bays in an outer wall with short piers between them,
    in each bay one thin line along a wall face (the overhead door), or nothing. NOT annotated: v31s3m found windows
    there. Told from a window by the shape: a bay is wider than any window (>= 0.18 of the side against <= 0.17), its
    line runs along a face, a window's single line along the axis. Runs before place_openings(), so the windows and
    doors go around it. The hinge field of the "empty" cut: 2 / 3 = the door line on the +/- face, 0 = no line."""
    block_junctions(walls)  # no bay over the spot where an inner wall joins
    # v34: thick walls only, bays from 0.08 of the side. The real bays (2.jpeg, 3.jpeg) are 0.09-0.12 wide -- window
    # size -- so the width cannot tell them from a window; the line on a FACE can, against a window's line on the axis,
    # and only where the wall is thick enough to show which of the two it is
    cand = [w for w in walls if w.outer and not is_tilted(w.p0, w.p1) and w.len > 0.25 * SIZE and w.t >= GARAGE_T * PX]
    rnd.shuffle(cand)
    done = False
    for wl in cand:
        for tries in range(8):
            n = rnd.choice([1, 2, 2, 3])
            L = rnd.uniform(0.08, 0.3) * SIZE
            pier = rnd.uniform(0.6, 2.5) * wl.t
            total = n * L + (n - 1) * pier
            if total > wl.len - 2 * (wl.t + 6):
                continue
            a = rnd.uniform(wl.t + 6, wl.len - total - wl.t - 6)
            if not wl.free(a, a + total, wl.t + 3):
                continue
            line = rnd.choice([2, 2, 3, 3, 2, 3, 0])  # one look for the whole front
            for k in range(n):
                a0 = a + k * (L + pier)
                wl.cuts.append((a0, a0 + L, "empty", 0, line))
            done = True
            break
        if done:
            break
    for w in walls:  # place_openings() finds the junctions itself
        w.blocked = []
    return done


def edge_spec(wl, rnd):
    """R56: the edge of an empty gap of wl -> (side, hinge) fields of its cut: (k, 4 | 5) a stick of k hair lines on
    the +/- face, unlabelled; (w, 6 | 7) a solid stroke w px wide on the +/- face, labelled wall"""
    f = rnd.choice([0, 1])
    if rnd.random() < EDGE_SOLID:
        w = max(EDGE_SOLID_MIN, rnd.uniform(*EDGE_SOLID_W) * wl.t)
        if w <= wl.t - 2:
            return round(w, 2), 6 + f
    return rnd.randint(*EDGE_STICK_K), 4 + f


def edge_band(wl, side, hinge):
    """R56: (n0, n1) of the solid stroke of an empty cut with hinge 6 / 7 across wl"""
    h = wl.t / 2
    return (h - side, h) if hinge == 6 else (-h, -h + side)


def add_loggias(walls, rnd):
    """R56: a loggia -- in LOGGIA_WALLS outer walls EDGE_T_MIN thick or more one long empty gap, LOGGIA_LEN of the
    longest run free of junctions and other gaps (the margin of Wall.free()), with an edge (edge_spec()). Runs before
    place_openings(), after the garage front -> how many were cut"""
    block_junctions(walls)
    cand = [w for w in walls if w.outer and not w.pillar and not is_tilted(w.p0, w.p1)
            and w.t >= EDGE_T_MIN * max(1.0, PX)
            and w.len > 0.15 * SIZE]
    rnd.shuffle(cand)
    need, done = rnd.randint(*LOGGIA_WALLS), 0
    for wl in cand:
        if done >= need:
            break
        m = wl.t + 3
        stops = sorted([(c[0], c[1]) for c in wl.cuts] + list(wl.blocked))
        runs, s = [], m
        for c0, c1 in stops:
            runs.append((s, c0 - m))
            s = max(s, c1 + m)
        runs.append((s, wl.len - m))
        s0, s1 = max(runs, key=lambda r: r[1] - r[0])
        if s1 - s0 < 0.08 * SIZE:
            continue
        L = rnd.uniform(*LOGGIA_LEN) * (s1 - s0)
        a = rnd.uniform(s0, s1 - L)
        side, hinge = edge_spec(wl, rnd)
        wl.cuts.append((a, a + L, "empty", side, hinge))
        wl.cuts.sort(key=lambda c: c[0])
        done += 1
    for w in walls:  # place_openings() finds the junctions itself
        w.blocked = []
    return done


def balance_empty(walls, rnd, edges=False):
    """v30 (docs/adr/0007): as many EMPTY (unlabelled) gaps as labelled ones, outer and inner walls apart -- up to v29
    one empty gap per ~20 labelled, none in outer walls, so any gap read as a window or a door. Their lengths are
    drawn from the labelled gaps of the same group; they get no symbol, only what the floor tones and thresholds give
    them (floor_fills: an inner empty gap may get a threshold line, an outer one never -- a line in an outer gap is
    a window)."""
    for outer in (True, False):
        group = [w for w in walls if w.outer == outer and not w.pillar and w.len >= 3 * w.t + 12]
        lens = [c[1] - c[0] for w in group for c in w.cuts if c[2] != "empty"]
        need = len(lens) - sum(1 for w in group for c in w.cuts if c[2] == "empty")
        for _ in range(max(0, need) * 6):
            if need <= 0 or not group:
                break
            wl = rnd.choice(group)
            L = rnd.choice(lens) * rnd.uniform(0.8, 1.2)
            if wl.len - L <= 2 * (wl.t + 3):
                continue
            a = rnd.uniform(0, wl.len - L)
            if wl.free(a, a + L, wl.t + 3):
                # v34 (docs/adr/0006): with garage fronts on, 3 in 10 of the empty gaps of thick outer walls carry the
                # door line on a face too -- the bays of a front alone were a handful against thousands of windows
                side, line = 0, 0
                if P_GARAGE and outer and wl.t >= GARAGE_T * PX and rnd.random() < 0.3:
                    line = rnd.choice([2, 3])
                elif edges and outer and wl.t >= EDGE_T_MIN * max(1.0, PX) and rnd.random() < EDGE_GAPS:  # R56
                    side, line = edge_spec(wl, rnd)
                wl.cuts.append((a, a + L, "empty", side, line))
                wl.cuts.sort()
                need -= 1


def _ray_hit(p, d, wl):
    """-> distance along unit direction d from p to the axis of wall wl (extended by its thickness), or None"""
    q, r = wl.p0, (wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1])
    den = d[0] * r[1] - d[1] * r[0]
    if abs(den) < 1e-9:
        return None
    w = (q[0] - p[0], q[1] - p[1])
    t = (w[0] * r[1] - w[1] * r[0]) / den
    s = (w[0] * d[1] - w[1] * d[0]) / den * wl.len
    return t if t > 1 and -wl.t <= s <= wl.len + wl.t else None


def add_hall_passage(walls, poly, rnd):
    """v29 (docs/adr/0001, avito4): a short corridor ending in an EMPTY passage (not annotated), with door swings right
    at its jambs. Two new walls run from an inner wall to the next parallel wall; the gap between them in the first wall
    stays open; each corridor wall carries a door next to the passage, swinging into the corridor. Without it a gap
    between two swings never occurs (0 of 1 511 empty passages in 2 000 plans) and the model puts a door there."""
    cand = [w for w in walls if not w.outer and not w.pillar and not is_tilted(w.p0, w.p1) and w.len > 0.25 * SIZE]
    rnd.shuffle(cand)
    for W in cand:
        for tries in range(6):
            L = rnd.uniform(0.07, 0.14) * SIZE  # the passage = the corridor width between the wall faces
            tj = W.t
            a = rnd.uniform(tj, W.len - L - tj)
            if not W.free(a - tj, a + L + tj, W.t + 3):
                continue
            sgn = rnd.choice([-1, 1])  # corridor side of W
            u = unit((W.p1[0] - W.p0[0], W.p1[1] - W.p0[1]))
            d = (-u[1] * sgn, u[0] * sgn)
            ends = []
            for s in (a - tj / 2, a + L + tj / 2):
                base = at(W.p0, W.p1, s)
                hits = [(t, X) for X in walls if X is not W and not X.pillar for t in [_ray_hit(base, d, X)] if t]
                if not hits:
                    break
                t, X = min(hits, key=lambda h: h[0])
                ends.append((base, t, X))
            if len(ends) < 2 or ends[0][2] is not ends[1][2]:
                continue
            X = ends[0][2]
            uX = unit((X.p1[0] - X.p0[0], X.p1[1] - X.p0[1]))
            D = min(e[1] for e in ends)
            if abs(uX[0] * u[0] + uX[1] * u[1]) < 0.99 or not (1.3 * L < D < 0.7 * SIZE):
                continue
            sx = [X.project(at(W.p0, W.p1, s, sgn * D))[0] for s in (a - tj / 2, a + L + tj / 2)]
            if not all(X.free(s - tj, s + tj, 0) for s in sx):  # never land on a gap of X
                continue
            # nothing else in the corridor: other walls (not W, not X) and every gap / swing
            busy = np.zeros((SIZE, SIZE), np.uint8)
            for wl in walls:
                if wl is not W and wl is not X:
                    cv2.fillPoly(busy, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
                for c0, c1, kind, side, hinge in wl.cuts:
                    pp = door_geom(wl, c0, c1, kind, side, hinge)[0] if kind in ("door", "door2") else \
                        seg_rect(wl.p0, wl.p1, wl.t, a=c0, b=c1)
                    cv2.fillPoly(busy, [ipoly(pp)], 1)
            n0, n1 = sorted((sgn * (W.t / 2 + 2), sgn * (D - X.t / 2 - 2)))
            corridor = seg_rect(W.p0, W.p1, 0, a=a - tj - 2, b=a + L + tj + 2, n0=n0, n1=n1)
            m = np.zeros_like(busy)
            cv2.fillPoly(m, [ipoly(corridor)], 1)
            if (m & busy).any() or not all(inside(poly, p, 2) for p in corridor):
                continue
            # R25: a corridor wall never runs glued to a wall outside the corridor -- CLOSET_CLEAR thicknesses clear
            others = np.zeros_like(busy)
            for wl in walls:
                if wl is not W and wl is not X:
                    cv2.fillPoly(others, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
            clear = CLOSET_CLEAR * max([tj] + [wl.t for wl in walls if not wl.pillar])
            band = np.zeros_like(busy)
            for base, _, _ in ends:
                cv2.fillPoly(band, [ipoly(seg_rect(base, (base[0] + d[0] * D, base[1] + d[1] * D), tj + 2 * clear,
                                                   a=W.t / 2 + 2, b=D - X.t / 2 - 2))], 1)
            if (band & others).any():
                continue
            with_door = [rnd.random() < 0.85, rnd.random() < 0.85]
            if not any(with_door):
                with_door[rnd.randint(0, 1)] = True
            js = []
            for k, (base, t, _) in enumerate(ends):
                j = Wall(base, (base[0] + d[0] * D, base[1] + d[1] * D), tj, W.t / 2, X.t / 2)
                # the door: next to the passage, swinging into the corridor (towards +u from the first wall, -u from
                # the second); at most 0.48 of the corridor deep, so two facing swings never overlap
                Ld = rnd.uniform(0.35, 0.48) * L
                c0 = W.t / 2 + rnd.uniform(0.3, 1.2) * tj
                if with_door[k] and c0 + Ld < D - X.t / 2 - tj:
                    j.cuts.append((c0, c0 + Ld, "door", -sgn if k == 0 else sgn, rnd.choice([0, 1])))
                js.append(j)
            if not any(j.cuts for j in js):
                continue
            W.cuts.append((a, a + L, "empty", 0, 0))
            W.cuts.sort()
            walls.extend(js)
            return True
    return False


def add_small_walls(walls, rooms, poly, rnd):
    """tiny wall pieces: free-standing pillars (squares, sometimes turned) and
    short stubs sticking out of walls. Added after the openings, never on a door swing or an opening."""
    busy = np.zeros((SIZE, SIZE), np.uint8)
    for wl in walls:
        for a, b, kind, side, hinge in wl.cuts:
            if kind in ("door", "door2"):
                pp, _, _ = door_geom(wl, a, b, kind, side, hinge)
            else:
                pp = seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b)
            cv2.fillPoly(busy, [ipoly(pp)], 1)
    for wl in walls:  # other walls: a pillar or a stub must not touch them (a stub only grows from its parent)
        cv2.fillPoly(busy, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
    t_ref = max(w.t for w in walls)
    k = 2 * int(round(max(4, 1.5 * t_ref))) + 1  # R25: a stub or a pillar never runs glued to another wall
    busy = cv2.dilate(busy, np.ones((k, k), np.uint8))

    def ok(rect):
        m = np.zeros_like(busy)
        cv2.fillPoly(m, [ipoly(rect)], 1)
        return not (m & busy).any() and all(inside(poly, p, 2) for p in rect)

    def mark(rect):
        cv2.fillPoly(busy, [ipoly(rect)], 1)

    # pillars: in a row or alone, inside rooms, away from the walls
    if rnd.random() < 0.45:
        size = rnd.uniform(max(5.0 * PX, 0.6 * t_ref), max(8.0 * PX, 2.2 * t_ref))
        ang = rnd.choice([0, 0, 0, 45, 30, 60])
        u = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
        for _ in range(rnd.randint(1, 5)):
            rx0, ry0, rx1, ry1 = rnd.choice(rooms)
            if rx1 - rx0 < 4 * size + 40 * PX or ry1 - ry0 < 4 * size + 40 * PX:
                continue
            c = (rnd.uniform(rx0 + 20 * PX + size, rx1 - 20 * PX - size), rnd.uniform(ry0 + 20 * PX + size, ry1 - 20 * PX - size))
            p0 = (c[0] - u[0] * size / 2, c[1] - u[1] * size / 2)
            p1 = (c[0] + u[0] * size / 2, c[1] + u[1] * size / 2)
            pl = Wall(p0, p1, size)
            pl.pillar = True
            rect = seg_rect(p0, p1, size)
            if ok(rect):
                walls.append(pl)
                mark(rect)
    # v41 (docs/adr/0006 R16): a row of 2..5 equal pillars on a horizontal or a vertical line, 5..20 sizes apart, the
    # strip between them free of walls and openings; inside the outline or outside it (a porch, a carport)
    if rnd.random() < P_PILLAR_ROW:
        size = rnd.uniform(max(5.0 * PX, 0.6 * t_ref), max(8.0 * PX, 1.6 * t_ref))
        edge = 12 + size
        for _ in range(20):
            n = rnd.randint(2, 5)
            step = rnd.uniform(5, 20) * size
            span = (n - 1) * step
            horiz = rnd.random() < 0.5
            la, lb = (CW, CH) if horiz else (CH, CW)  # R27: inside the frame
            if span > la - 2 * edge:
                continue
            a, b = rnd.uniform(edge, la - edge - span), rnd.uniform(edge, lb - edge)
            cs = [(a + k * step, b) if horiz else (b, a + k * step) for k in range(n)]
            u = (1, 0) if horiz else (0, 1)
            ends = [((c[0] - u[0] * size / 2, c[1] - u[1] * size / 2), (c[0] + u[0] * size / 2, c[1] + u[1] * size / 2))
                    for c in cs]
            strip = np.zeros_like(busy)
            cv2.fillPoly(strip, [ipoly(seg_rect(ends[0][0], ends[-1][1], size))], 1)
            if (strip & busy).any() or len({inside(poly, c, 0) for c in cs}) != 1:
                continue
            for p0, p1 in ends:
                pl = Wall(p0, p1, size)
                pl.pillar = True
                walls.append(pl)
                mark(seg_rect(p0, p1, size))
            break
    # stubs: a short piece of wall (1..3.5 thicknesses) sticking out of a wall into the room
    for _ in range(rnd.randint(0, 4)):
        parent = rnd.choice(walls)
        if parent.len < 4 * parent.t + 20 * PX:
            continue
        s = rnd.uniform(parent.t * 2, parent.len - parent.t * 2)
        t = max(3.0 * PX, parent.t * rnd.uniform(0.5, 1.0))
        if not parent.free(s - t, s + t, 0):
            continue
        ln = max(9.0 * PX, rnd.uniform(1.0, 3.5) * t)
        for sgn in (1, -1) if rnd.random() < 0.5 else (-1, 1):
            base = at(parent.p0, parent.p1, s, sgn * parent.t / 2)
            tip = at(parent.p0, parent.p1, s, sgn * (parent.t / 2 + ln))
            rect = seg_rect(base, tip, t)
            if ok(seg_rect(base, tip, t, a=6)):  # the part off the parent wall (its dilated mask is busy)
                walls.append(Wall(base, tip, t, e0=parent.t / 2))
                mark(rect)
                break


# ... drawing ............................................................................................

def ipoly(pts):
    return np.round(np.array(pts, np.float64)).astype(np.int32)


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


def _east_letters(script):
    ranges, _ = EAST_SCRIPTS[script]
    return [chr(c) for lo, hi in ranges for c in range(lo, hi + 1)]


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
            tofu = bytes(f.getmask("􏿽"))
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


# ... furniture stamps: real pieces cut by the hand labels (tools/stamps_furniture.py, docs/adr/0001) ..................

def furniture_stamps():
    """[grey image] of the furniture stamps not rejected by eye"""
    global _FURN
    if _FURN is None:
        _FURN = []
        for d in (FURN_DIR or "").split(","):
            if not os.path.isfile(os.path.join(d, "index.json")):
                continue
            for e in json.load(open(os.path.join(d, "index.json"))):
                if e.get("ok") is False:
                    continue
                im = cv2.imread(os.path.join(d, e["file"]), cv2.IMREAD_GRAYSCALE)
                if im is not None:
                    _FURN.append(im)
                    _FURN_CLS.append(e.get("class"))
    return _FURN


_FURN_CLS = []  # the class of every stamp of furniture_stamps(), same order


def _thin(ink):
    """a boolean ink mask thinned to lines one pixel wide (Zhang-Suen): docs/adr/0006 R1 -- a real piece scaled to
    the canvas has lines of two or three pixels and solid bars, real furniture is drawn in one"""
    im = np.pad(ink.astype(np.uint8), 1)
    while True:
        changed = False
        for step in (0, 1):
            p2, p3, p4, p5 = im[:-2, 1:-1], im[:-2, 2:], im[1:-1, 2:], im[2:, 2:]
            p6, p7, p8, p9 = im[2:, 1:-1], im[2:, :-2], im[1:-1, :-2], im[:-2, :-2]
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            b = sum(n.astype(np.int16) for n in nb)
            a = sum(((nb[i] == 0) & (nb[(i + 1) % 8] == 1)).astype(np.int16) for i in range(8))
            if step == 0:
                c = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else:
                c = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            kill = (im[1:-1, 1:-1] == 1) & (b >= 2) & (b <= 6) & (a == 1) & c
            if kill.any():
                im[1:-1, 1:-1][kill] = 0
                changed = True
        if not changed:
            return im[1:-1, 1:-1] > 0


def furniture_stamp(rnd, ink):
    """docs/adr/0006 R1: a random real piece in any of the 8 orientations, scaled to the canvas, then brought to
    one-pixel lines in the plan's furniture ink; returns it with its class (where a piece stands follows its kind,
    R8)"""
    i = rnd.randrange(len(furniture_stamps()))
    im = np.rot90(_FURN[i], rnd.randint(0, 3))
    if rnd.random() < 0.5:
        im = im[:, ::-1]
    sc = rnd.uniform(*FURN_SCALE) * PX
    h, w = im.shape
    im = cv2.resize(np.ascontiguousarray(im), (max(2, round(w * sc)), max(2, round(h * sc))),
                    interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
    P = np.full(im.shape, 255, np.uint8)
    P[_thin(_line_art(im, sc))] = ink
    return P, _FURN_CLS[i]


def _line_art(im, sc):
    """the lines of a scaled real piece as a mask, for _thin(): what is about as dark as its darkest lines (a lighter
    fill and the scan's texture drop out); of a solid area as dark as the lines (a filled sofa) only the rim stays,
    so that it thins to its outline and not to a scribble; specks go"""
    dark = im[im < 200]
    if dark.size < 8:
        return np.zeros(im.shape, bool)
    ink = (im < min(200.0, float(np.percentile(dark, 10)) + (90 if sc < 1 else 60))).astype(np.uint8)
    k = int(round(max(1.0, sc))) + 2
    solid = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    n, cc, st, _ = cv2.connectedComponentsWithStats(solid, 8)
    for j in range(1, n):
        if min(st[j][2], st[j][3]) >= 4 * k:  # an area, not a bar: a bar thins to one line
            ink[cv2.erode((cc == j).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = 0
    n, cc, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    for j in range(1, n):
        if st[j][4] < 6:
            ink[cc == j] = 0
    return ink > 0


def _wall_weight(im, t):
    """docs/adr/0006: does a pasted piece carry a solid stroke in the weight of the plan's walls (as thick as 0.6 of the
    median wall, two thicknesses long)? Such a piece is a wall drawn unlabelled"""
    k = max(3, int(round(0.6 * t)))
    solid = cv2.morphologyEx((im < 215).astype(np.uint8), cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    n, _, st, _ = cv2.connectedComponentsWithStats(solid, 8)
    return any(max(st[j][2], st[j][3]) >= 2 * t and st[j][4] >= 2 * t * t for j in range(1, n))


def negative_pieces():
    """[grey image] of the negative pieces (tools/neg_review.py cut): real drawing fragments a checkpoint mistook for
    a wall / window / door, confirmed by eye"""
    global _NEG
    if _NEG is None:
        _NEG = []
        for d in (NEG_DIR or "").split(","):
            if os.path.isfile(os.path.join(d, "index.json")):
                for e in json.load(open(os.path.join(d, "index.json"), encoding="utf-8")):
                    im = cv2.imread(os.path.join(d, e["file"]), cv2.IMREAD_GRAYSCALE)
                    seen = "door2" if e["seen_as"] == "door-f" else e["seen_as"]
                    if im is not None and seen not in NEG_SKIP:
                        _NEG.append((im, seen))
    return _NEG


def _wall_zone(walls):
    wm = np.zeros((SIZE, SIZE), np.uint8)
    for wl in walls:
        cv2.fillPoly(wm, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
    # 12 px (x PX) clear of every wall: at 4 px (up to v32) the lines of a pasted piece read as the wall going on
    # (v31s3m e050: walls found on them)
    k = 2 * int(round(12 * PX)) + 1
    return cv2.dilate(wm, np.ones((k, k), np.uint8)) > 0


def paste_negatives(lay, walls, rnd, n=None, cls=None, wm=None):
    """v30 (docs/adr/0007): 1..8 negative pieces (n of class cls) anywhere in the frame, unlabelled, turned by 0 / 90
    / 180 / 270 degrees, never touching a wall (a line running on from a wall end would read as an unlabelled wall)"""
    wm = _wall_zone(walls) if wm is None else wm
    pool = [e for e in negative_pieces() if cls is None or e[1] == cls]
    if not pool:
        return 0
    done = 0
    for _ in range(rnd.randint(1, 8) if n is None else n):
        im, seen = rnd.choice(pool)
        im = np.rot90(im, rnd.randint(0, 3))  # never mirrored: mirrored text does not exist on drawings
        sc = rnd.uniform(0.7, 1.5)
        h, w = im.shape
        im = cv2.resize(np.ascontiguousarray(im), (max(2, round(w * sc)), max(2, round(h * sc))),
                        interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
        h, w = im.shape
        if h >= SIZE or w >= SIZE:
            continue
        if _wall_weight(im, _WLOOK["t_med"]):  # v40 (docs/adr/0006 R15): no unlabelled stroke of a wall's weight
            continue
        for _ in range(10):
            x, y = rnd.randint(0, SIZE - w), rnd.randint(0, SIZE - h)
            ink_ = im < 200  # never on a wall, never on another piece or a piece of furniture
            if not (wm[y:y + h, x:x + w] & ink_).any() and not (cv2.dilate(ink_.astype(np.uint8), np.ones(
                    (9, 9), np.uint8)).astype(bool) & (lay[y:y + h, x:x + w] < 200)).any():
                np.minimum(lay[y:y + h, x:x + w], im, out=lay[y:y + h, x:x + w])
                _look(seen)
                done += 1
                break
    return done


PHANTOM_LEN = {"window": (0.035, 0.17), "door": (0.025, 0.08), "door2": (0.055, 0.15), "door-s": (0.055, 0.2),
               "opening": (0.035, 0.13)}


def phantom(lay, walls, rooms, cls, ink, rnd, wm):
    """a symbol of class cls drawn by its own function on an invisible wall inside a room: a swing, a window frame,
    sliding leaves, a dashed line -- with no wall gap it is not the object (a door or a window is a gap in a wall)"""
    t = rnd.choice([w.t for w in walls if not w.pillar])
    for _ in range(10):
        x0, y0, x1, y1 = rnd.choice(rooms)
        L = rnd.uniform(*PHANTOM_LEN[cls]) * SIZE
        mg = 20 * PX + t
        if rnd.random() < 0.5:
            if x1 - x0 < L + 2 * mg or y1 - y0 < 2 * mg + L:
                continue
            x, y = rnd.uniform(x0 + mg, x1 - mg - L), rnd.uniform(y0 + mg + L, y1 - mg - L)
            p0, p1 = (x, y), (x + L, y)
        else:
            if y1 - y0 < L + 2 * mg or x1 - x0 < 2 * mg + L:
                continue
            x, y = rnd.uniform(x0 + mg + L, x1 - mg - L), rnd.uniform(y0 + mg, y1 - mg - L)
            p0, p1 = (x, y), (x, y + L)
        wl = Wall(p0, p1, t)
        side = rnd.choice([-1, 1])
        hinge = 2 if cls == "door2" and rnd.random() < 0.25 else rnd.choice([0, 1]) if cls == "door" else 0
        foot = door_geom(wl, 0, L, cls, side, hinge)[0] if cls in ("door", "door2") else seg_rect(p0, p1, t)
        m = np.zeros(lay.shape, np.uint8)
        cv2.fillPoly(m, [ipoly(foot)], 1)
        if (m.astype(bool) & wm).any():
            continue
        if cls == "window":
            look = window_look(rnd)
            draw_window(lay, wl, 0, L, ink, rnd, look, window_band(t, look))
        elif cls == "door-s":
            draw_sliding(lay, wl, 0, L, 0, ink, rnd)
        elif cls == "opening":
            draw_opening(lay, wl, 0, L, ink, rnd)
        else:
            draw_door(lay, wl, 0, L, cls, side, hinge, ink, 1)
        _look(cls)
        return True
    return False


def balance_lookalikes(lay, walls, rooms, ink, rnd):
    """v30 (docs/adr/0007): every class gets as many look-alikes as it has labelled objects in the plan: walls from
    the negative pieces seen as walls, the gap classes half from their pieces, half as phantom symbols (phantom())"""
    pos = {}
    for kind, _, _ in annotate(walls):
        k = "door2" if kind == "door-f" else kind
        pos[k] = pos.get(k, 0) + 1
    wm = _wall_zone(walls)
    for cls in CATS:
        if cls == "door-f":
            continue
        need = pos.get(cls, 0) - _LOOK.get(cls, 0)
        if need <= 0:
            continue
        if cls == "wall":
            if P_NEG and NEG_DIR:
                paste_negatives(lay, walls, rnd, min(need, 40), "wall", wm)
            continue
        k = paste_negatives(lay, walls, rnd, need // 2, cls, wm) if P_NEG and NEG_DIR else 0
        for _ in range(need - k):
            if not rooms or not phantom(lay, walls, rooms, cls, ink, rnd, wm):
                break


def _nogap_door_kind(rnd):
    """a door as label_doors-time doors are drawn (the same kinds and shares as the real ones): -> kind, hinge field"""
    double = rnd.random() < 0.35
    hinge = (2 if rnd.random() < 0.25 else 0) if double else rnd.choice([0, 1])
    if hinge != 2 and rnd.random() < (0.5 if double else 0.35):
        mode = 1 if rnd.random() < 0.3 else 0
        if double and mode == 0 and rnd.random() < P_DOOR2_SWEEP:
            mode = rnd.choice([2, 3])
        hinge += 100 * rnd.randint(20, 70) + 10000 * mode
    return ("door2" if double else "door"), hinge


def doors_without_opening(img, walls, rooms, poly, ink, lw, rnd, win_ink, win_look):
    """docs/adr/0006 R24: unlabelled doors drawn exactly as the plan's real doors (the walls' ink, the same weight),
    where no wall has a gap: in the air, in a corner or outside the outline, equally (no longer on a blank wall); as many
    as the plan's labelled swing doors, at least two. Never over a labelled object, a drawn thing or text; outside the
    outline only in the third place."""
    wall_px = np.zeros(img.shape, np.uint8)
    for wl in walls:
        cv2.fillPoly(wall_px, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
    lab = np.zeros(img.shape, np.uint8)
    for kind, pp, _ in annotate(walls):
        if kind != "wall":
            cv2.fillPoly(lab, [ipoly(pp)], 1)
    n_swing = sum(kind in ("door", "door2") for kind, _, _ in annotate(walls))
    lab = cv2.dilate(lab, np.ones((3, 3), np.uint8), iterations=max(2, round(3 * PX))) > 0
    near_wall = _wall_zone(walls)
    straight = [w for w in walls if not w.pillar and w.len > 40 * PX]
    goal, done = max(2, n_swing), 0
    for _ in range(20 * goal):  # up to 20 tries a door
        if done >= goal:
            break
        kind, hinge = _nogap_door_kind(rnd)
        place = rnd.choice(("air", "corner", "outside"))  # R24: no longer on a blank wall (it taught walls through doors)
        L = rnd.uniform(*PHANTOM_LEN[kind]) * SIZE
        side = rnd.choice([-1, 1])
        if place == "air":
            if not rooms:
                continue
            x0, y0, x1, y1 = rnd.choice(rooms)
            t = rnd.choice([w.t for w in straight] or [6 * PX])
            mg = 20 * PX + t
            if rnd.random() < 0.5:
                if x1 - x0 < L + 2 * mg or y1 - y0 < 2 * mg + L:
                    continue
                x, y = rnd.uniform(x0 + mg, x1 - mg - L), rnd.uniform(y0 + mg + L, y1 - mg - L)
                wl, a = Wall((x, y), (x + L, y), t), 0.0
            else:
                if y1 - y0 < L + 2 * mg or x1 - x0 < 2 * mg + L:
                    continue
                x, y = rnd.uniform(x0 + mg + L, x1 - mg - L), rnd.uniform(y0 + mg, y1 - mg - L)
                wl, a = Wall((x, y), (x, y + L), t), 0.0
        elif place == "outside":  # on the free paper around the plan
            if CW < 3 * L or CH < 3 * L:
                continue
            t = rnd.choice([w.t for w in straight] or [6 * PX])
            x, y = rnd.uniform(L, CW - 2 * L), rnd.uniform(L, CH - 2 * L)
            wl, a = (Wall((x, y), (x + L, y), t) if rnd.random() < 0.5 else Wall((x, y), (x, y + L), t)), 0.0
        else:
            if not straight:
                continue
            wl = rnd.choice(straight)
            if wl.len < L + 4 * wl.t:
                continue
            # the hinge at an end of the wall, in its corner with the next wall
            e = max(w.t for w in straight) / 2 + rnd.uniform(1, 4)
            if rnd.random() < 0.5:
                a = e
                if kind == "door":
                    hinge = hinge - hinge % 100  # hinge side 0: at a
            else:
                a = wl.len - e - L
                if kind == "door":
                    hinge = hinge - hinge % 100 + 1  # hinge side 1: at b
            m_ = wl.t + 3
            if any(not (a + L + m_ <= c[0] or a >= c[1] + m_) for c in wl.cuts):
                continue
        foot = np.zeros(img.shape, np.uint8)
        cv2.fillPoly(foot, [ipoly(door_geom(wl, a, a + L, kind, side, hinge)[0])], 1)
        own = np.zeros(img.shape, np.uint8)
        if place == "corner":
            cv2.fillPoly(own, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1)
        out = (foot > 0) & (own == 0)  # the sweep, off its own wall
        if not out.any():
            continue
        if place != "corner" and (out & near_wall).any():
            continue
        others = cv2.dilate(wall_px * (own == 0), np.ones((3, 3), np.uint8)) > 0
        if place == "corner" and (out & others).any():
            continue  # the sweep would cross another wall (or the wall goes on through a junction)
        if (out & lab).any() or (img[out] < np.median(img[out]) - 40).mean() > 0.01:  # a floor tone is no thing
            continue
        ys, xs = np.nonzero(out)
        corners = ((xs.min(), ys.min()), (xs.max(), ys.min()), (xs.min(), ys.max()), (xs.max(), ys.max()))
        if place == "outside":
            if xs.min() < 2 or ys.min() < 2 or xs.max() >= CW - 2 or ys.max() >= CH - 2:
                continue  # the sheet is cut to the frame (R27)
            if poly is not None and any(inside(poly, c, -2 * PX) for c in corners):
                continue
        elif poly is not None and not all(inside(poly, c, 2 * PX) for c in corners):
            continue
        draw_door(img, wl, a, a + L, kind, side, hinge, ink, lw)
        _look("door2" if kind == "door2" else "door")
        _OFFGAP.append((kind, np.array(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=a + L), np.float32)))
        done += 1
    gap_objects_without_opening(img, walls, poly, ink, lw, rnd, win_ink, win_look, lab, near_wall, straight)


def gap_objects_without_opening(img, walls, poly, ink, lw, rnd, win_ink, win_look, lab, near_wall, straight):
    """docs/adr/0006 R65 (and R24 for the snakes): every gap class but the swing doors drawn unlabelled, exactly as
    the plan's labelled ones (draw_sliding(), draw_window(), draw_opening(), a bi-fold draw_door()), on an invisible
    wall of the plan's thickness, in the air or outside the outline equally, clear of every wall; per class as many as
    the plan's labelled objects of it, at least one, the lengths of the plan's own cuts"""
    def is_fold(c):
        return c[2] == "door2" and door_code(c[4])[0] == 2
    cuts = [c for w in walls for c in w.cuts]
    lens = {"door-s": [c[1] - c[0] for c in cuts if c[2] == "door-s"],
            "window": [c[1] - c[0] for c in cuts if c[2] == "window"],
            "opening": [c[1] - c[0] for c in cuts if c[2] == "opening"],
            "door-f": [c[1] - c[0] for c in cuts if is_fold(c)]}
    span = {"door-s": "door-s", "window": "window", "opening": "window", "door-f": "door2"}
    for cls in ("door-s", "window", "opening", "door-f"):
        goal, done = max(1, len(lens[cls])), 0
        for _ in range(20 * goal):  # up to 20 tries an object
            if done >= goal:
                break
            L = rnd.choice(lens[cls]) if lens[cls] else rnd.uniform(*PHANTOM_LEN[span[cls]]) * SIZE
            t = rnd.choice([w.t for w in straight] or [6 * PX])
            place = rnd.choice(("air", "outside"))
            m_ = 0.25 * L + 2 * t
            if CW < L + 2 * m_ or CH < L + 2 * m_:
                continue
            x, y = rnd.uniform(m_, CW - m_ - L), rnd.uniform(m_, CH - m_ - L)
            wl = Wall((x, y), (x + L, y), t) if rnd.random() < 0.5 else Wall((x, y), (x, y + L), t)
            side = rnd.choice([-1, 1])
            foot = np.zeros(img.shape, np.uint8)
            if cls == "door-f":
                cv2.fillPoly(foot, [ipoly(door_geom(wl, 0, L, "door2", side, 2)[0])], 1)
            cv2.fillPoly(foot, [ipoly(seg_rect(wl.p0, wl.p1, t + 4))], 1)
            out = foot > 0
            if (out & near_wall).any() or (out & lab).any() or (img[out] < np.median(img[out]) - 40).mean() > 0.01:
                continue
            ys, xs = np.nonzero(out)
            corners = ((xs.min(), ys.min()), (xs.max(), ys.min()), (xs.min(), ys.max()), (xs.max(), ys.max()))
            if poly is not None:
                if place == "air" and not all(inside(poly, c, 2 * PX) for c in corners):
                    continue
                if place == "outside" and any(inside(poly, c, -2 * PX) for c in corners):
                    continue
            if cls == "door-s":
                draw_sliding(img, wl, 0, L, 0, ink, rnd, win_ink)
            elif cls == "window":
                draw_window(img, wl, 0, L, win_ink, rnd, dict(win_look, sill=False), window_band(t, win_look))
            elif cls == "opening":
                draw_opening(img, wl, 0, L, ink, rnd)
            else:
                draw_door(img, wl, 0, L, "door2", side, 2, ink, lw)
            _look("door2" if cls == "door-f" else cls)
            _OFFGAP.append(("door2" if cls == "door-f" else cls,  # ADR 0001: a folding door is labelled door2
                            np.array(seg_rect(wl.p0, wl.p1, t, a=0, b=L), np.float32)))
            lab |= out
            done += 1


def cut_class(kind, hinge):
    """the label of a cut. Up to v31 a bi-fold door2 (hinge field 2) was "door-f"; since docs/adr/0001 (2026-12-03) it
    is a door2 like the others -- the drawing stays, the class is one"""
    return kind


def render(walls, rooms, poly, rnd):
    global TEXT_FONT
    fonts = font_files()
    TEXT_FONT = rnd.choice(fonts) if fonts and rnd.random() < P_TTF else None
    global TEXT_SLANT, TEXT_CYR, TEXT_EAST, TEXT_EAST_SALT
    TEXT_EAST, TEXT_CYR = None, False
    if P_EAST and rnd.random() < P_EAST:  # R21: every text in one Eastern script, in a face that draws it
        script = rnd.choice(sorted(EAST_SCRIPTS))
        faces = east_fonts(script)
        if faces:
            TEXT_EAST, TEXT_FONT, TEXT_EAST_SALT = script, rnd.choice(faces), rnd.getrandbits(32)
    if TEXT_EAST is None:
        TEXT_CYR = bool(P_CYR) and rnd.random() < P_CYR and any(FONT_CYR.search(os.path.basename(f)) for f in fonts)
    if TEXT_CYR:  # Hershey has no Cyrillic: a TrueType face that has it
        TEXT_FONT = rnd.choice([f for f in fonts if FONT_CYR.search(os.path.basename(f))])
    TEXT_SLANT = rnd.uniform(0.18, 0.35) if P_SLANT and rnd.random() < P_SLANT else 0.0
    img = np.full((SIZE, SIZE), 255, np.uint8)
    _LOOK.clear()
    _GLUED.clear()
    _OFFGAP.clear()
    win_look = window_look(rnd)  # R45: before anything asks annotate() for a window's label
    for wl in walls:
        wl.win = {(c[0], c[1]): window_band(wl.t, win_look) for c in wl.cuts if c[2] == "window"}
    sills = bool(P_DOOR_SILL) and rnd.random() < P_DOOR_SILL  # R46; no random number drawn when off
    for wl in walls:
        wl.sill = {(c[0], c[1]) for c in wl.cuts
                   if sills and c[2] in ("door", "door2") and rnd.random() < DOOR_SILL_GAPS}
    figure_gaps(walls, poly, win_look, rnd)  # R55
    for wl in walls:  # empty gaps: outer ones look like windows, inner ones like doors
        for c in wl.cuts:
            if c[2] == "empty":
                _look("window" if wl.outer else "door")
    wall_mask = np.zeros((SIZE, SIZE), np.uint8)
    gap_mask = np.zeros((SIZE, SIZE), np.uint8)
    for wl in walls:
        cv2.fillPoly(wall_mask, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 255, cv2.LINE_8)
        for a, b, *_ in wl.cuts:
            cv2.fillPoly(gap_mask, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 2, a=a, b=b))], 255, cv2.LINE_8)
            if (a, b) in wl.fig:  # R55: the niche is part of the gap
                cv2.fillPoly(gap_mask, [ipoly(fig_poly(wl, a, b))], 255, cv2.LINE_8)
    wall_mask[gap_mask > 0] = 0
    # v40 (docs/adr/0006 R7): the walls' look is chosen before anything is drawn under them. Wall styles equally
    # likely; piers, stubs and pillars are walls too and get the style of their wall group. In MIX_STYLES of the plans
    # the inner walls (incl. stubs and pillars) get their own style
    global _WLOOK
    style, ink, in_style, parts = _pick_wall_look(wall_mask, walls, rnd)
    def grey_max(k):  # R41: a group with a free-standing pillar is never lighter than GREY_FREE_PILLAR_MAX
        outer = None if len(parts) == 1 else k == 0
        free = any(w.pillar and w.blocked != [(-1e9, 1e9)] and (outer is None or w.outer == outer) for w in walls)
        return GREY_FREE_PILLAR_MAX if free else 190

    tones = [rnd.randint(110, grey_max(k)) if st in ("grey", "grey-framed") else None
             for k, (_, st) in enumerate(parts)]
    # R44: a solid group may carry a faint pattern -- (kind, depth) or None, chosen here with the look
    faint = [(rnd.choice(FAINT_KINDS), rnd.randint(*FAINT_DEPTH)) if st == "solid" and rnd.random() < P_FAINT_FILL
             else None for _, st in parts]
    fills = [(ink + (f[1] if f else 0)) if t is None else t  # the lightest tone of every fill (R14's margins)
             for (m, st), t, f in zip(parts, tones, faint) if m.any()]
    if any(w.pillar for w in walls):
        fills.append(ink)
    ts = [w.t for w in walls if not w.pillar]
    _WLOOK = {"tones": fills, "ink": ink, "t_med": float(np.median(ts)), "t_max": float(max(ts))}
    roles = np.zeros((SIZE, SIZE), np.uint8)  # R30: what every pixel belongs to, for the colour plans
    snap = img.copy()

    def mark(role):  # the pixels changed since the last mark belong to role
        nonlocal snap
        roles[snap != img] = ROLES.index(role)
        snap = img.copy()

    clean = rnd.random() < P_CLEAN  # R36
    if not clean and P_FLOOR and rnd.random() < P_FLOOR:
        floor_fills(img, walls, rooms, poly, rnd)
    if not clean:
        if P_TILES and rnd.random() < P_TILES:  # no random draw while off: plans up to v37 unchanged
            tile_floors(img, rooms, poly, rnd)
        elif P_PARQUET and rnd.random() < P_PARQUET:  # R33: a plan has tiles or parquet, not both
            parquet_floors(img, rooms, poly, rnd)
    mark("floor")
    floor = img.copy()  # R37: the marks keep off what is drawn on the floor, not off the floor's own pattern
    decorate(img, rooms, poly, rnd, max(w.t for w in walls if w.outer) / 2)
    mark("decor")
    at_win = bool(P_AT_WIN) and rnd.random() < P_AT_WIN  # R53; no random number drawn when off
    win_gaps = np.zeros_like(gap_mask)  # R53: the window gaps, kept free when nothing else is kept from them
    if at_win:
        for wl in walls:
            for a, b, kind, *_ in wl.cuts:
                if kind == "window":
                    cv2.fillPoly(win_gaps, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 2, a=a, b=b))], 255, cv2.LINE_8)
    distract(img, rooms, poly, gap_mask, rnd, win_gaps if at_win else None)
    furnish(img, walls, rooms, gap_mask, rnd, poly, win_gaps if at_win else None)
    mark("furniture")
    if P_MARKS and rnd.random() < P_MARKS:  # R34
        _look("pillar", small_marks(img, walls, rooms, wall_mask, gap_mask, ink, rnd,
                                    sum(1 for wl in walls if wl.pillar), floor))
    mark("furniture")
    if P_INNER_DIM and rnd.random() < P_INNER_DIM:  # R25
        inner_dims(img, walls, rooms, rnd)
    mark("decor")
    if rnd.random() < P_WALL_STRIP:
        wall_strips(img, walls, gap_mask, lambda w: style if w.outer else in_style, rnd)
    mark("furniture")
    label_doors(img, walls, gap_mask, poly, rnd)
    mark("labels")
    for wl in walls:  # the fill of every wall, written into its labels (wall subclasses, docs/adr/0001)
        wl.style = style if wl.outer else in_style
        f = faint[0 if len(parts) == 1 or wl.outer else 1]
        wl.faint = f[0] if f else None  # R44, written into the labels too
    img[wall_mask > 0] = 255  # decoration never shows through walls
    for (mask, st), tone, f in zip(parts, tones, faint):
        draw_wall_style(img, mask, st, ink, rnd, walls, tone)
        if f:
            faint_fill(img, mask, ink, f[0], f[1], rnd)
    if P_JAMBS and rnd.random() < P_JAMBS:  # no random draw while off: plans up to v37 unchanged
        hollow_jambs(img, walls, ink, rnd)
    if P_FRAMED_WALL and rnd.random() < P_FRAMED_WALL:  # R49; no random number drawn when off
        framed_walls(img, walls, poly, ink, rnd)
    mark("walls")
    roles[wall_mask > 0] = ROLES.index("walls")
    # the window look is chosen at the start (R45); in 30% of the plans the windows are drawn lighter than the walls
    # (light grey thin lines in a dark wall)
    win_ink = rnd.randint(110, 190) if rnd.random() < 0.3 else ink
    lw = 1
    for wl in walls:
        for a, b, kind, side, hinge in wl.cuts:
            if kind == "window":
                draw_window(img, wl, a, b, win_ink, rnd, win_look, wl.win[(a, b)])
                if win_look["balcony"] and wl.outer and rnd.random() < BALCONY_GAPS:  # R47
                    draw_balcony(img, wl, a, b, win_ink, rnd, poly, wall_mask)
            elif kind == "opening":
                if hinge == 1:  # open-plan boundary
                    draw_boundary(img, wl, a, b, ink, rnd)
                else:
                    draw_opening(img, wl, a, b, ink, rnd)
            elif kind == "door-s":
                wl.slide = getattr(wl, "slide", {})
                wl.slide[(a, b)] = draw_sliding(img, wl, a, b, hinge, ink, rnd, win_ink)  # R67: its label
                if win_look["balcony"] and wl.outer and rnd.random() < BALCONY_GAPS:  # R47: a door out to it
                    draw_balcony(img, wl, a, b, win_ink, rnd, poly, wall_mask)
            elif kind == "empty":  # nothing drawn in the gap -- but for the door line of a garage bay
                if hinge in (2, 3):
                    q = (wl.t / 2 - 0.5) * (1 if hinge == 2 else -1)
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, a, q)])[0], ipoly([at(wl.p0, wl.p1, b, q)])[0], ink, _HAIR,
                             cv2.LINE_AA)
                elif hinge in (4, 5):  # R56: the stick, hair lines at a face (unlabelled)
                    for j in range(int(side)):
                        q = (wl.t / 2 - 0.5 - j * _HAIR) * (1 if hinge == 4 else -1)
                        cv2.line(img, ipoly([at(wl.p0, wl.p1, a, q)])[0], ipoly([at(wl.p0, wl.p1, b, q)])[0],
                                 win_ink, _HAIR, cv2.LINE_AA)
                elif hinge in (6, 7):  # R56: the solid stroke at a face (labelled wall)
                    n0, n1 = edge_band(wl, side, hinge)
                    cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=n0, n1=n1))], ink,
                                 cv2.LINE_AA)
            else:
                if (a, b) in wl.sill:  # R46: a sill drawn as the windows of the plan, under the leaf
                    draw_window(img, wl, a, b, win_ink, rnd, dict(win_look, sill=False), window_band(wl.t, win_look))
                draw_door(img, wl, a, b, kind, side, hinge, ink, lw)
                if win_look["balcony"] and wl.outer and rnd.random() < BALCONY_GAPS:  # R47: a door out to it
                    draw_balcony(img, wl, a, b, win_ink, rnd, poly, wall_mask,
                                 avoid=door_geom(wl, a, b, kind, side, hinge)[0])
    if P_ENTRY and rnd.random() < P_ENTRY:  # R68; no random number drawn when off
        entry_marks(img, walls, gap_mask, poly, rnd)
    if P_WIN_GLUED and rnd.random() < P_WIN_GLUED:  # R50; no random number drawn when off
        glued_lookalikes(img, walls, gap_mask, poly, win_ink, rnd)
    if P_DOOR_GLUED and rnd.random() < P_DOOR_GLUED:  # R51; no random number drawn when off
        glued_doors(img, walls, gap_mask, ink, lw, rnd)
    if at_win:  # R53: outside too
        pieces_at_windows(img, walls, gap_mask, poly, rnd)
    if P_NOGAP_DOOR and rnd.random() < P_NOGAP_DOOR:  # R24
        doors_without_opening(img, walls, rooms, poly, ink, lw, rnd, win_ink, win_look)
    mark("openings")
    if not clean and rnd.random() < P_SHEET:
        img = sheet_in_air(img, rnd)
        mark("background")
    if rnd.random() < P_SOFT:  # R20; the strength is held back on thin walls: a wall stays 1.5 px or more
        t_med = _WLOOK["t_med"]
        if rnd.random() < 0.5:
            img = cv2.GaussianBlur(img, (0, 0), rnd.uniform(1.0, min(2.5, 1.0 + 0.25 * t_med)))
        else:
            k = rnd.uniform(max(0.3, min(0.5, 1.5 / t_med)), 0.5)
            small = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
            small = cv2.imdecode(cv2.imencode(".jpg", small, [cv2.IMWRITE_JPEG_QUALITY, rnd.randint(40, 75)])[1], 0)
            img = cv2.resize(small, (SIZE, SIZE), interpolation=rnd.choice([cv2.INTER_LINEAR, cv2.INTER_CUBIC]))
    elif rnd.random() < 0.5:
        img = cv2.GaussianBlur(img, (3, 3), rnd.uniform(0.3, 0.8))
    if P_COLOUR and rnd.random() < P_COLOUR:  # R30, the last step: the blur and the JPEG above stay grey
        img = colourize(img, roles, rooms, poly, rnd)
    return img


# BT.601, the weights of cv2's BGR -> grey: a colour along a direction of zero brightness keeps the grey level (R30)
_LUMA = np.float32([0.114, 0.587, 0.299])  # B, G, R


def _hue_dir(rnd):
    """a BGR direction of zero brightness, of length 1 in its largest channel, for a random hue"""
    h = rnd.random()
    rgb = np.float32([max(0.0, min(1.0, abs((h * 6 + k) % 6 - 3) - 1)) for k in (0, 4, 2)])  # pure hue, R G B
    d = rgb[::-1] - float(rgb[::-1] @ _LUMA)
    return d / max(1e-6, float(np.abs(d).max()))


def _tint(g, d, sat):
    """grey levels g (float32) -> BGR with the hue d at saturation sat, the grey level kept: the shift is scaled by
    the room between g and black or white, so that black and white stay as they are"""
    room = np.minimum(g, 255.0 - g)[..., None]
    return g[..., None] + sat * room * d[None, None, :]


def colourize(img, roles, rooms, poly, rnd):
    """R30 (docs/adr/0010): the grey plan -> a colour plan of the same brightness. Every role of ROLES gets a hue and
    a saturation (none in a third of the cases); the paper a slight warm or cool cast; rooms painted by zone in P_ZONES
    of the plans: a light tint (215..245) on their empty floor, which is the one change of brightness, at the level of
    the floor fills of R14"""
    g = img.astype(np.float32)
    zone = zoned = None
    if P_ZONES and rnd.random() < P_ZONES:
        plan = np.zeros(img.shape, np.uint8)
        cv2.fillPoly(plan, [ipoly(poly)], 1)
        empty = (plan > 0) & (img >= 250) & np.isin(roles, (ROLES.index("other"), ROLES.index("floor")))
        zone = np.zeros(img.shape, np.uint8)
        for k, (x0, y0, x1, y1) in enumerate(rooms):
            if rnd.random() < 0.8:
                cv2.rectangle(zone, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), k + 1, -1)
        zoned = empty & (zone > 0)
        for k in np.unique(zone[zoned]):
            g[zoned & (zone == k)] = rnd.randint(215, 245)
    out = np.empty(img.shape + (3,), np.float32)
    for r in range(len(ROLES)):
        m = roles == r
        if not m.any():
            continue
        sat = 0.0 if rnd.random() < 1 / 3 else rnd.uniform(*COLOUR_SAT)
        out[m] = _tint(g[m][None], _hue_dir(rnd), sat)[0]
    if zoned is not None:  # a hue per zone, over the hue of its role
        for k in np.unique(zone[zoned]):
            m = zoned & (zone == k)
            out[m] = _tint(g[m][None], _hue_dir(rnd), rnd.uniform(0.3, 1.0))[0]
    paper = rnd.random()
    if paper < 0.5:  # a warm or cool cast on the light pixels, a few levels
        cast = np.float32([rnd.uniform(-6, 0), rnd.uniform(-3, 0), rnd.uniform(-1, 0)])
        if rnd.random() < 0.5:
            cast = cast[::-1]
        out += cast[None, None, :] * (g[..., None] / 255.0)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def sheet_in_air(img, rnd):
    """v41 (docs/adr/0006 R19): the drawing as a sheet that does not fill the frame, NOT annotated. The sheet is the
    box of everything drawn plus 6..60 px a side, turned by up to 1.5 degrees; outside it lies a background -- dark
    (a scanner bed, a table), mid-grey, or almost white -- with a slow gradient; a soft shadow of the sheet falls on
    it (always on the almost white one: there the shadow alone shows the sheet). Sometimes dark clips sit on the
    sheet's edge. The long straight edge, the shadow and the clips are what the net took for walls."""
    ys, xs = np.nonzero(img < 250)
    if not len(xs):
        return img
    x0, x1 = xs.min() - rnd.uniform(6, 60), xs.max() + rnd.uniform(6, 60)
    y0, y1 = ys.min() - rnd.uniform(6, 60), ys.max() + rnd.uniform(6, 60)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def mask(deg):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        pts = [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c)
               for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        m = np.zeros(img.shape, np.uint8)
        cv2.fillPoly(m, [ipoly(pts)], 1, cv2.LINE_8)
        return m, pts

    sheet, pts = mask(rnd.uniform(-1.5, 1.5))
    if (img[sheet == 0] < 250).any():  # the turned sheet would cut the drawing
        sheet, pts = mask(0.0)
    if sheet.all():
        return img
    kind = rnd.choice(["dark", "mid", "light"])
    tone = {"dark": rnd.randint(0, 90), "mid": rnd.randint(110, 200), "light": rnd.randint(232, 250)}[kind]
    g = np.linspace(-1.0, 1.0, SIZE, dtype=np.float32)
    bg = tone + rnd.uniform(-12, 12) * g[None, :] + rnd.uniform(-12, 12) * g[:, None]
    if kind == "light" or rnd.random() < 0.5:
        m = np.float32([[1, 0, rnd.uniform(-12, 12)], [0, 1, rnd.uniform(2, 12)]])
        sh = cv2.warpAffine(sheet * 255, m, (SIZE, SIZE), flags=cv2.INTER_LINEAR, borderValue=0)
        sh = cv2.GaussianBlur(sh, (0, 0), rnd.uniform(4, 14)).astype(np.float32) / 255
        bg = bg * (1 - rnd.uniform(0.15, 0.5) * sh)
    out = np.where(sheet > 0, img, np.clip(bg, 0, 255).astype(np.uint8))
    if rnd.random() < 0.25:  # clips holding the sheet
        for _ in range(rnd.randint(1, 4)):
            k = rnd.randrange(4)
            p, q = pts[k], pts[(k + 1) % 4]
            s = rnd.uniform(0.1, 0.9)
            ex, ey = p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s
            w, h = (rnd.uniform(30, 90), rnd.uniform(18, 50)) if k % 2 == 0 else (rnd.uniform(18, 50), rnd.uniform(30, 90))
            r0, r1 = (int(ex - w / 2), int(ey - h / 2)), (int(ex + w / 2), int(ey + h / 2))
            clip = np.zeros(img.shape, np.uint8)
            cv2.rectangle(clip, r0, r1, 1, -1)
            if (img[(clip > 0) & (sheet > 0)] < 250).any():
                continue
            cv2.rectangle(out, r0, r1, rnd.randint(0, 45), -1)
    _look("wall")
    return out


def _pick_wall_look(wall_mask, walls, rnd):
    """the walls' look of a plan: (style of the outer walls, ink, style of the inner walls, [(mask, style)])"""
    ink = rnd.randint(0, 60)
    mix = rnd.random() < MIX_STYLES
    style = rnd.choice(WALL_STYLES)
    in_style = style
    if mix:
        in_style = rnd.choice([s for s in WALL_STYLES if s != style])
        outer_mask = np.zeros_like(wall_mask)
        for wl in walls:
            if wl.outer:
                cv2.fillPoly(outer_mask, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 255, cv2.LINE_8)
        outer_mask[wall_mask == 0] = 0
        inner_mask = wall_mask.copy()
        inner_mask[outer_mask > 0] = 0
        return style, ink, in_style, [(outer_mask, style), (inner_mask, in_style)]
    return style, ink, in_style, [(wall_mask, style)]


def figure_gaps(walls, poly, look, rnd):
    """docs/adr/0006 R55: in P_FIG of the plans FIG_GAPS of the gaps of the walls FIG_T_MIN px thick or more get a
    niche on one side -> wl.fig[(a, b)] = (side, the narrow part's inner edge across the wall, widening before a,
    widening after b, splayed); every wall gets its wl.fig ({} when none). The window band of a figured window moves
    into the narrow part; a figured door loses its sill (R46)"""
    for wl in walls:
        wl.fig = {}
    if not (P_FIG and rnd.random() < P_FIG):  # no random number drawn when off
        return
    splay = rnd.random() < FIG_SPLAY
    pg = np.array(poly, np.float32)
    for wl in walls:
        if wl.pillar or wl.t < FIG_T_MIN * PX:
            continue
        h, keep = wl.t / 2, max(2.0, FIG_KEEP * wl.t)
        others = [w for w in walls if w is not wl]
        cuts = sorted(wl.cuts)
        last = -wl.e0  # what came before along the wall ends here
        for i, (a, b, kind, side, hinge) in enumerate(cuts):
            nxt = cuts[i + 1][0] if i + 1 < len(cuts) else wl.len + wl.e1
            if (kind == "empty" and hinge >= 2) or (kind == "opening" and hinge == 1) or \
                    rnd.random() >= FIG_GAPS:
                last = b
                continue
            if kind == "window":  # the niche inside the plan's outline
                mid = (a + b) / 2
                sg = -1 if cv2.pointPolygonTest(pg, tuple(float(v) for v in at(wl.p0, wl.p1, mid, -(h + 3))),
                                                False) >= 0 else 1
            elif kind in ("door", "door2"):  # away from the swing
                sg = -side if side else rnd.choice([-1, 1])
            else:
                sg = rnd.choice([-1, 1])
            narrow = rnd.uniform(*FIG_NARROW) * wl.t
            edge = sg * (h - (wl.t - narrow))  # the narrow part spans -sg*h .. edge
            e = rnd.uniform(*FIG_WIDEN) * wl.t
            room0, room1 = a - (last + keep), (nxt - keep) - b
            for j0, j1 in wl.blocked:
                if j1 <= a:
                    room0 = min(room0, a - (j1 + keep))
                elif j0 >= b:
                    room1 = min(room1, j0 - keep - b)
            w0, w1 = max(0.0, min(e, room0)), max(0.0, min(e, room1))

            def hits(s0, s1):  # the niche's rectangle reaches into another wall
                return any(_inside(o, at(wl.p0, wl.p1, s, q)) for o in others
                           for s in np.linspace(s0, s1, 6) for q in np.linspace(edge, sg * h, 3))
            if w0 >= 1.5 and hits(a - w0, a):
                w0 = 0.0
            if w1 >= 1.5 and hits(b, b + w1):
                w1 = 0.0
            w0, w1 = (w0 if w0 >= 1.5 else 0.0), (w1 if w1 >= 1.5 else 0.0)
            if not (w0 or w1):
                last = b
                continue
            wl.fig[(a, b)] = (sg, edge, w0, w1, splay)
            last = b + w1
            if kind == "window" and (a, b) in getattr(wl, "win", {}):  # the band in the narrow part
                n0, n1, k = window_band(narrow, look)
                c = -sg * (h - narrow / 2)
                wl.win[(a, b)] = (n0 + c, n1 + c, k)
            getattr(wl, "sill", set()).discard((a, b))


def fig_span(wl, a, b):
    """R55: the cut [a, b] with its niche, along the wall"""
    f = getattr(wl, "fig", {}).get((a, b))
    return (a - f[2], b + f[3]) if f else (a, b)


def fig_poly(wl, a, b):
    """R55: the outline of the niche of the cut [a, b] (1 px past the face, as the gap mask)"""
    sg, edge, w0, w1, splay = wl.fig[(a, b)]
    out = sg * (wl.t / 2 + 1)
    pts = [(a, edge), (b, edge), (b + w1, out), (a - w0, out)] if splay else \
        [(a - w0, edge), (b + w1, edge), (b + w1, out), (a - w0, out)]
    return [at(wl.p0, wl.p1, s, q) for s, q in pts]


def wall_piece(wl, s, e, n_s=None, n_e=None):
    """the label of the wall piece [s, e]: its rectangle, less the niche (R55) of the gap before it (n_s) and after it
    (n_e), each (side, edge, width, splayed) or None"""
    h = wl.t / 2
    pts = []
    if n_s and n_s[0] < 0:  # the corner (s, -h)
        _, q, w, sp = n_s
        pts += ([(s, q)] if sp else [(s, q), (s + w, q)]) + [(s + w, -h)]
    else:
        pts.append((s, -h))
    if n_e and n_e[0] < 0:  # (e, -h)
        _, q, w, sp = n_e
        pts += [(e - w, -h)] + ([(e, q)] if sp else [(e - w, q), (e, q)])
    else:
        pts.append((e, -h))
    if n_e and n_e[0] > 0:  # (e, h)
        _, q, w, sp = n_e
        pts += ([(e, q)] if sp else [(e, q), (e - w, q)]) + [(e - w, h)]
    else:
        pts.append((e, h))
    if n_s and n_s[0] > 0:  # (s, h)
        _, q, w, sp = n_s
        pts += [(s + w, h)] + ([(s, q)] if sp else [(s + w, q), (s, q)])
    else:
        pts.append((s, h))
    return [at(wl.p0, wl.p1, u, v) for u, v in pts]


def hollow_jambs(img, walls, ink, rnd):
    """v38 (docs/adr/0006): door frames -- at both ends of every door / door2 / door-s gap a block 0.8..1.5 wall
    thicknesses along the wall and 1.0..2.6 across it (centred on the axis, so it may stick out of the wall on both
    sides), white with a 1-px outline in the wall ink, over the wall. One size per plan. The labels stay as they are:
    the wall rectangle is the wall, the parts that stick out are not labelled (they are the door's frame)."""
    k_along, k_across = rnd.uniform(0.8, 1.5), rnd.uniform(1.0, 2.6)
    for wl in walls:
        for a, b, kind, side, hinge in wl.cuts:
            if kind not in ("door", "door2", "door-s") or (a, b) in getattr(wl, "fig", {}):  # R55: no frame there
                continue
            L, W = max(3.0, wl.t * k_along), max(wl.t, 3.0) * k_across
            for s0, s1 in ((a - L, a), (b, b + L)):
                s0, s1 = max(-wl.e0, s0), min(wl.len + wl.e1, s1)
                if s1 - s0 < 2:
                    continue
                pp = ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1, n0=-W / 2, n1=W / 2))
                cv2.fillPoly(img, [pp], 255, cv2.LINE_8)
                cv2.polylines(img, [pp], True, ink, 1, cv2.LINE_8)


def framed_runs(wl, margin):
    """R49: the runs (a, b) along wall wl where it may be drawn framed -- between its gaps, its junctions and its ends,
    margin off each, FRAMED_RUN_MIN thicknesses long or more"""
    runs, s = [], margin
    for a, b in sorted([fig_span(wl, c[0], c[1]) for c in wl.cuts] + [tuple(x) for x in wl.blocked]):
        if a - margin > s:
            runs.append((s, a - margin))
        s = max(s, b + margin)
    if wl.len - margin > s:
        runs.append((s, wl.len - margin))
    return [(a, b) for a, b in runs if b - a >= FRAMED_RUN_MIN * wl.t]


def framed_walls(img, walls, poly, ink, rnd):
    """R49: FRAMED_WALLS of the outer walls FRAMED_T_MIN px thick or more get, on their runs (framed_runs()), a paper
    strip along the outer face (the face line kept) crossed by pairs of ribs; the labels do not change"""
    pg = np.array(poly, np.float32)
    for wl in walls:
        if not wl.outer or wl.pillar or wl.t < FRAMED_T_MIN or rnd.random() >= FRAMED_WALLS:
            continue
        t, h = wl.t, wl.t / 2
        out = [s for s in (-1, 1) if cv2.pointPolygonTest(
            pg, tuple(float(v) for v in at(wl.p0, wl.p1, wl.len / 2, s * (h + 3))), False) < 0]
        if not out:
            continue
        s = out[0]
        n0, n1 = sorted((s * (h - rnd.uniform(*FRAMED_STRIP_W) * t), s * (h - 1.0)))
        step, gap = rnd.uniform(*FRAMED_RIB_STEP) * t, rnd.uniform(1.5, 3.0)
        for a, b in framed_runs(wl, 2 * t):
            cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, t, a=a, b=b, n0=n0, n1=n1))], 255, cv2.LINE_AA)
            face = s * (h - 0.5)  # the face line, whole again where the paper's antialiased edge touched it
            cv2.line(img, ipoly([at(wl.p0, wl.p1, a, face)])[0], ipoly([at(wl.p0, wl.p1, b, face)])[0], ink, 1,
                     cv2.LINE_AA)
            k = max(1, int((b - a) // step))
            for j in range(1, k):
                u = a + (b - a) * j / k
                for v in (u - gap / 2, u + gap / 2):
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, v, n0)])[0], ipoly([at(wl.p0, wl.p1, v, n1)])[0], ink, 1,
                             cv2.LINE_AA)


def draw_wall_style(img, mask, style, ink, rnd, walls=(), tone=None):
    """one wall style on one wall mask; tone: the grey of a grey wall, chosen beforehand (render())"""
    inner = mask > 0
    edge = (cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0) & inner
    if style == "solid":
        img[inner] = ink
    elif style == "grey":  # grey fill, no outline (v27, docs/adr/0001)
        img[inner] = rnd.randint(110, 190) if tone is None else tone
    elif style == "grey-framed":  # grey fill with a dark outline ("grey" up to v26)
        img[inner] = rnd.randint(110, 190) if tone is None else tone
        img[edge] = ink
    else:
        raise ValueError(f"no such wall style: {style}")  # docs/adr/0006 R42, R43: neither hollow nor hatched


def faint_fill(img, mask, ink, kind, depth, rnd):
    """R44: a faint pattern in the ink fill of one wall mask, never lighter than ink + depth. "hatch": lines one way
    at 45 degrees, 1 px, 3..6 px apart, the outline left in the ink; "grain": every pixel its own; "mottle": soft
    blotches of 4..24 px"""
    inner = mask > 0
    h, w = mask.shape
    if kind == "hatch":
        step = rnd.randint(3, 6)
        yy, xx = np.mgrid[0:h, 0:w]
        lines = ((xx + (yy if rnd.random() < 0.5 else -yy)) % step) == 0
        edge = cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
        img[inner & lines & ~edge] = ink + depth
        return
    rng = np.random.default_rng(rnd.getrandbits(32))
    if kind == "grain":
        f = rng.random((h, w), dtype=np.float32)
    else:
        cell = rnd.randint(4, 24)
        f = rng.random((max(2, h // cell), max(2, w // cell)), dtype=np.float32)
        f = np.clip(cv2.resize(f, (w, h), interpolation=cv2.INTER_CUBIC), 0, 1)
    img[inner] = np.round(ink + depth * f[inner]).astype(np.uint8)


DOOR_TEXT = ["MUD RM.", "PWD. 2", "PWD.", "STOR.", "BATH", "W.I.C.", "LAUNDRY", "HALL", "FOYER", "CL.", "LINEN",
             "ENS.", "MSTR. BED", "BED 2", "DEN", "GAR.", "PANTRY", "KIT.", "DIN.", "LIV. RM.", "OFFICE", "UTIL."]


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
    for kind, pp, _ in annotate(walls):
        if kind not in ("door", "door2", "door-f") or rnd.random() >= 0.35:
            continue
        txt = rnd.choice(DOOR_TEXT) if rnd.random() < 0.75 else \
            f"{rnd.randint(4, 24)}'{rnd.randint(0, 11)} x {rnd.randint(4, 24)}'{rnd.randint(0, 11)}"
        sc = rnd.uniform(0.35, 0.65) * PX
        th_px = rnd.choice([1, 1, 2, 2, 3]) if PX > 1.3 else rnd.choice([1, 1, 2])
        (tw, th), _ = text_size(txt, font, sc, th_px)
        x, y, w, h = cv2.boundingRect(ipoly(pp))
        # anchor: some point of the door rectangle; the text starts left of it, so only part of it covers the door
        ax, ay = x + rnd.uniform(0.1, 0.9) * w, y + rnd.uniform(0.2, 1.0) * h
        tx = ax - rnd.uniform(0.3, 1.0) * tw
        if poly is not None and not (inside(poly, (tx, ay - th), 0) and inside(poly, (tx + tw, ay), 0)):
            continue
        put_text(lay, txt, (int(tx), int(ay)), font, sc, ink, th_px, cv2.LINE_AA)
    keep = cv2.dilate(gap_mask, np.ones((3, 3), np.uint8), iterations=max(1, round(2 * PX))) > 0
    lay[keep] = 255
    np.minimum(img, lay, out=img)


def window_look(rnd):
    """docs/adr/0006 R45: the look of the windows of a plan"""
    k = rnd.choices(WIN_LINES, WIN_LINES_W)[0]  # R56: never one line
    inset = rnd.uniform(*WIN_INSET_W) if rnd.random() < P_WIN_INSET else None
    face = 0  # where the band stands across the wall: -1 / 1 pressed to a face, between: anywhere, never past one
    if inset is not None:
        face = rnd.choice([-1, 1]) if rnd.random() < P_WIN_TO_FACE else rnd.uniform(-1.0, 1.0)
    rims = inset is not None and rnd.random() < P_WIN_RIMS  # a narrow sill and reveal: the faces over the gap
    look = {"k": k, "inset": inset, "face": face, "rims": rims, "ends": rnd.random() < P_WIN_ENDS,
            "boss": rnd.random() < P_WIN_BOSS, "sill": rnd.random() < P_WIN_SILL,
            "balcony": rnd.random() < P_WIN_BALCONY,  # R47
            "sunk": inset is not None and rnd.random() < P_WIN_SUNK}  # R66
    mull = rnd.random() < P_WIN_MULLION  # R48
    look["mull"] = rnd.choices((1, 2, 3), WIN_MULLIONS_W)[0] if mull else 0
    look["mbox"] = mull and rnd.random() < P_MULLION_BOX
    look["mfill"] = look["mbox"] and rnd.random() < MULLION_BOX_FILL  # R48
    return look


def window_mullions(L, look, band):
    """R48: the mullions a window of length L takes -- the look's count, as many as leave sections of 6 px; none on
    a one-line window"""
    if band[2] < 2:
        return 0
    return max(0, min(look.get("mull", 0), int(L // 6) - 1))


def window_band(t, look):
    """R45: (n0, n1, k) -- the band across a wall of thickness t where the k lines of a window run. The lines stay
    2 px apart at least (fewer of them on a thin wall); an inset band that would leave no 1 px of reveal is flush"""
    k = max(1, min(look["k"], 1 + int(t // (2 * _HAIR))))  # R63: 2 hair widths apart
    if k == 1:
        return 0.0, 0.0, 1
    w = t if look["inset"] is None else max(2.0 * _HAIR * (k - 1), WIN_BAND_MIN, look["inset"] * t)
    if look["inset"] is not None and abs(look["face"]) == 1:  # R56: at a face, no stick
        w = max(w, WIN_FACE_MIN[0], WIN_FACE_MIN[1] * t)
    if w > t - 2:
        w = t
    c = look["face"] * (t - w) / 2
    return max(-t / 2, c - w / 2), min(t / 2, c + w / 2), k


def window_label(wl, a, b):
    """R45: the label of the window cut [a, b] -- its band plus WIN_MARGIN a side, never past the faces; the whole
    gap while no band is chosen yet (before render())"""
    band = getattr(wl, "win", {}).get((a, b))
    if band is None:
        return seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b)
    lo, hi = -wl.t / 2, wl.t / 2
    f = getattr(wl, "fig", {}).get((a, b))
    if f:  # R55: never into the niche
        lo, hi = (lo, f[1]) if f[0] > 0 else (f[1], hi)
    return seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=max(lo, band[0] - WIN_MARGIN), n1=min(hi, band[1] + WIN_MARGIN))


def draw_balcony(img, wl, a, b, ink, rnd, poly, walls_mask, avoid=None):
    """R47: a balcony outline off the outer face of a window or a door (the face whose point 3 px off it is outside
    the plan's outline), about as long as the gap, 0.3-1 of its length deep, a cross in P_BALCONY_CROSS of them; not
    drawn over another wall, over avoid (the label of a door that swings out) or off the canvas. Unlabelled"""
    L, t = b - a, wl.t
    pg = np.array(poly, np.float32)
    mid = (a + b) / 2
    out = [s for s in (-1, 1)
           if cv2.pointPolygonTest(pg, tuple(float(v) for v in at(wl.p0, wl.p1, mid, s * (t / 2 + 3))), False) < 0]
    if not out:
        return
    s = out[0]
    depth = max(6.0, rnd.uniform(0.3, 1.0) * L)
    e0, e1 = rnd.uniform(-0.1, 0.15) * L, rnd.uniform(-0.1, 0.15) * L
    q0, q1 = sorted((s * t / 2, s * (t / 2 + depth)))
    r = seg_rect(wl.p0, wl.p1, t, a=a - e0, b=b + e1, n0=q0, n1=q1)
    inner = seg_rect(wl.p0, wl.p1, t, a=a - e0 + 1, b=b + e1 - 1, n0=q0 + (1.5 if s > 0 else 0),
                     n1=q1 - (0 if s > 0 else 1.5))
    m = np.zeros(walls_mask.shape, np.uint8)
    cv2.fillPoly(m, [ipoly(inner)], 1)
    if avoid is not None:
        sw = np.zeros_like(m)
        cv2.fillPoly(sw, [ipoly(avoid)], 1)
        if (m.astype(bool) & (sw > 0)).any():
            return
    if (m.astype(bool) & (walls_mask > 0)).any() or not np.all((np.float32(r) >= 0) & (np.float32(r) < SIZE)):
        return
    p = ipoly(r)
    cv2.polylines(img, [p], True, ink, 1, cv2.LINE_AA)
    if rnd.random() < P_BALCONY_CROSS:
        cv2.line(img, tuple(int(v) for v in p[0]), tuple(int(v) for v in p[2]), ink, 1, cv2.LINE_AA)
        cv2.line(img, tuple(int(v) for v in p[1]), tuple(int(v) for v in p[3]), ink, 1, cv2.LINE_AA)


def seen_ink(img, wl, a, b, ink):
    """R62: the ink of the lines in the gap [a, b] of wl, darkened where needed to stay INK_CONTRAST levels under
    the median of the paper there (a floor tone, a tile)"""
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b))], 1)
    px = img[m > 0]
    if px.size == 0:
        return ink
    paper = int(np.median(px if px.ndim == 1 else px.mean(axis=1)))
    return int(min(ink, max(0, paper - INK_CONTRAST)))


def draw_window(img, wl, a, b, ink, rnd, look, band):
    """R45: k parallel lines along the band (n0, n1) from jamb to jamb; by the look, lines across the band at its
    ends, ink blocks of the frame at the ends of an inset band, the faces of the wall over the gap where the band
    leaves them paper, a sill line off one face (the last two outside the label). The jambs belong to the wall."""
    t, (n0, n1, k) = wl.t, band
    h = t / 2 - 0.5  # a line on a face is drawn just inside the gap
    ink = seen_ink(img, wl, a, b, ink)  # R62

    def line(s0, q0, s1, q1):
        cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, q0)])[0], ipoly([at(wl.p0, wl.p1, s1, q1)])[0], ink, _HAIR, cv2.LINE_AA)

    qs = [0.0] if k == 1 else [min(h, max(-h, n0 + (n1 - n0) * j / (k - 1))) for j in range(k)]
    for q in qs:
        line(a, q, b, q)
    fig = getattr(wl, "fig", {}).get((a, b))
    if look.get("sunk") and k > 1 and n1 - n0 < t and not fig:  # R66: sunk into both wall ends
        e = rnd.uniform(*WIN_SUNK_DEPTH) * t
        ends = [c for c in wl.cuts if c[:2] != (a, b)]
        left = a - max([c[1] for c in ends if c[1] <= a] + [0.0])
        right = min([c[0] for c in ends if c[0] >= b] + [wl.len]) - b
        if min(left, right) >= e + t:
            bw = n1 - n0
            sb = 0.5 * bw
            for s0, s1, sq, bx in ((a - e, a, (a - e, a - e + bw), (a - e + bw, a - e + bw + sb)),
                                   (b, b + e, (b + e - bw, b + e), (b + e - bw - sb, b + e - bw))):
                cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, t, a=s0, b=s1, n0=n0, n1=n1))], 255, cv2.LINE_AA)
                cv2.polylines(img, [ipoly(seg_rect(wl.p0, wl.p1, t, a=sq[0], b=sq[1], n0=n0, n1=n1))], True, ink,
                              _HAIR, cv2.LINE_AA)
                m_ = (n0 + n1) / 2
                cv2.polylines(img, [ipoly(seg_rect(wl.p0, wl.p1, t, a=bx[0], b=bx[1], n0=m_ - sb / 2, n1=m_ + sb / 2))],
                              True, ink, _HAIR, cv2.LINE_AA)
            for q in qs:
                line(a - e + bw + sb, q, a, q)
                line(b, q, b + e - bw - sb, q)
    if look.get("rims") and k > 1:  # the sill and the reveal: the faces run on across the gap, outside the label
        for f in (-h, h):
            if min(abs(f - q) for q in qs) >= 1.5:
                if fig and (f > 0) == (fig[0] > 0):  # R55: the niche's face, its whole width (the wide sill)
                    line(a - fig[2], f, b + fig[3], f)
                else:
                    line(a, f, b, f)
    if k > 1 and look["ends"]:
        for s in (a, b):
            line(s, qs[0], s, qs[-1])
    if k > 1 and look["boss"] and n1 - n0 < t:  # on a flush band a block would be the wall going on
        bl = min(0.15 * (b - a), max(1.5, 0.6 * (n1 - n0)))
        for s0, s1 in ((a, a + bl), (b - bl, b)):
            cv2.fillPoly(img, [ipoly(seg_rect(wl.p0, wl.p1, t, a=s0, b=s1, n0=qs[0], n1=qs[-1]))], ink, cv2.LINE_AA)
    m = window_mullions(b - a, look, band)  # R48: across the band, inside the label
    if m:
        sec = (b - a) / (m + 1)
        for j in range(1, m + 1):
            s = a + j * sec + rnd.uniform(-0.05, 0.05) * sec
            if look["mbox"]:
                g = rnd.uniform(2.0, 5.0)
                r = ipoly(seg_rect(wl.p0, wl.p1, t, a=s - g / 2, b=s + g / 2, n0=qs[0], n1=qs[-1]))
                if look.get("mfill"):  # R48: the box filled
                    cv2.fillPoly(img, [r], ink, cv2.LINE_AA)
                cv2.polylines(img, [r], True, ink, _HAIR, cv2.LINE_AA)
            else:
                g = rnd.uniform(1.5, 3.0)
                for u in (s - g / 2, s + g / 2):
                    line(u, qs[0], u, qs[-1])
    if look["sill"]:
        q = rnd.choice([-1, 1]) * (t / 2 + rnd.uniform(1.5, 3.0))
        e = rnd.uniform(1.0, 3.0)
        line(a - e, q, b + e, q)


def glued_lookalikes(img, walls, gap_mask, poly, ink, rnd):
    """R50: GLUED_N window look-alikes glued along a wall face, unlabelled -- a band of 2-4 parallel lines or an
    outline of 2-4 cells, GLUED_DEPTH thicknesses deep; GLUED_AT_WINDOW of them in front of a window of an outer wall
    (its outer face), the rest along any wall. Only on free paper: never in a gap, over a wall, a label of a door or
    an opening, or anything drawn. -> how many were drawn"""
    cand = [w for w in walls if not w.pillar and w.len >= 6 * w.t]
    if not cand:
        return 0
    forbid = _glued_forbid(walls, gap_mask)
    pg = np.array(poly, np.float32)
    wins = [(wl, c) for wl in walls if wl.outer for c in wl.cuts if c[2] == "window"]
    lens = [c[1] - c[0] for _, c in wins] or [0.06 * SIZE]
    need, drawn = rnd.randint(*GLUED_N), 0

    def line(wl, s0, q0, s1, q1):
        cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, q0)])[0], ipoly([at(wl.p0, wl.p1, s1, q1)])[0], ink, _HAIR,
                 cv2.LINE_AA)

    for _ in range(need * 10):
        if drawn >= need:
            break
        if wins and rnd.random() < GLUED_AT_WINDOW:  # a window box: in front of a window, outside
            wl, c = rnd.choice(wins)
            h, mid = wl.t / 2, (c[0] + c[1]) / 2
            out = [s for s in (-1, 1) if cv2.pointPolygonTest(
                pg, tuple(float(v) for v in at(wl.p0, wl.p1, mid, s * (h + 3))), False) < 0]
            if not out:
                continue
            sgn, L = out[0], (c[1] - c[0]) * rnd.uniform(0.9, 1.3)
            a = mid - L / 2
        else:
            wl = rnd.choice(cand)
            L = rnd.choice(lens) * rnd.uniform(0.8, 1.2)
            if L > wl.len - 2 * wl.t:
                continue
            a, sgn = rnd.uniform(wl.t, wl.len - wl.t - L), rnd.choice([-1, 1])
        t, h = wl.t, wl.t / 2
        d = max(3.0, rnd.uniform(*GLUED_DEPTH) * t)
        n0, n1 = sorted((sgn * h, sgn * (h + d)))
        rect = ipoly(seg_rect(wl.p0, wl.p1, t, a=a, b=a + L, n0=n0, n1=n1))
        if rect.min() < 2 or rect[:, 0].max() > CW - 3 or rect[:, 1].max() > CH - 3:
            continue
        m = _glued_place(img, forbid, wl, a, L, sgn, d)
        if m is None:
            continue
        if rnd.random() < 0.5:  # a band of parallel lines, as a window's
            k = rnd.choice([2, 3, 4])
            for j in range(k):
                q = n0 + (n1 - n0) * j / (k - 1)
                line(wl, a, q, a + L, q)
            if rnd.random() < 0.5:
                line(wl, a, n0, a, n1)
                line(wl, a + L, n0, a + L, n1)
        else:  # an outline of cells, as a window with mullions
            cv2.polylines(img, [rect], True, ink, _HAIR, cv2.LINE_AA)
            cells = rnd.randint(2, 4)
            for j in range(1, cells):
                s = a + L * j / cells
                line(wl, s, n0, s, n1)
        forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
        _look("window")
        _GLUED.append(("window", np.array(seg_rect(wl.p0, wl.p1, t, a=a, b=a + L, n0=n0, n1=n1), np.float32)))
        drawn += 1
    return drawn


def pieces_at_windows(img, walls, gap_mask, poly, rnd):
    """R53: AT_WIN_TOILET of the small windows of the outer walls (axis-aligned) get a toilet right against them inside,
    0-2 px off the face, AT_WIN_TOILET_BIG of the larger ones a toilet of its own size anywhere along them; of the rest AT_WIN_OUT a furniture symbol pressed to the outer face, 0-4 px off it,
    AT_WIN_OUT_ALONG of the window long. On free paper only (as R50), unlabelled -> how many drawn"""
    forbid = _glued_forbid(walls, gap_mask)
    pg = np.array(poly, np.float32)
    ink = rnd.randint(max(60, _WLOOK["ink"] + 40), 170) if rnd.random() < 0.7 else _WLOOK["ink"]
    drawn = 0
    for wl in walls:
        if not wl.outer or wl.pillar or is_tilted(wl.p0, wl.p1):
            continue
        for a, b, kind, *_ in wl.cuts:
            if kind != "window":
                continue
            h, mid = wl.t / 2, (a + b) / 2
            out = [s for s in (-1, 1) if cv2.pointPolygonTest(
                pg, tuple(float(v) for v in at(wl.p0, wl.p1, mid, s * (h + 3))), False) < 0]
            if len(out) != 1:
                continue
            if b - a <= AT_WIN_SMALL * SIZE and rnd.random() < AT_WIN_TOILET:  # a toilet under a small window
                sgn, what = -out[0], "toilet"
                along = max(8.0, (b - a) * rnd.uniform(0.6, 1.1))
                depth = along * rnd.uniform(1.4, 1.9)
                gap = rnd.choice([0, 0, 1, 2])
                s0 = mid - along / 2 + rnd.uniform(-0.15, 0.15) * (b - a)
            elif b - a > AT_WIN_SMALL * SIZE and rnd.random() < AT_WIN_TOILET_BIG:  # a toilet at a larger window
                sgn, what = -out[0], "toilet"
                along = _FURN_SIZE["toilet"][0] * PX * rnd.uniform(0.9, 1.2)
                depth = along * rnd.uniform(1.4, 1.9)
                gap = rnd.choice([0, 0, 1, 2])
                s0 = rnd.uniform(a, max(a, b - along))
            elif rnd.random() < AT_WIN_OUT:  # a piece outside, at the outer face
                sgn, what = out[0], rnd.choice(AT_WIN_KINDS)
                along = (b - a) * rnd.uniform(*AT_WIN_OUT_ALONG)
                depth = max(8.0, along * rnd.uniform(0.3, 0.8))
                gap = rnd.choice([0, 0, 1, 2, 3, 4])
                s0 = mid - along / 2 + rnd.uniform(-0.2, 0.2) * (b - a)
            else:
                continue
            short = max(8.0, 2 * _WLOOK["t_med"])  # R10: the short side two median thicknesses at least
            s0 -= (max(along, short) - along) / 2  # widened about the same middle
            along, depth = max(along, short), max(depth, short)
            # checked from 5 px off the face: a window's sill line and its face lines (R45) lie closer, and a piece
            # stands over them as it stands over the sill of a real window
            m = _glued_place(img, forbid, wl, s0, along, sgn, depth + gap + 1, start=5.0)
            if m is None:
                continue
            P = _symbol(what, along, depth, ink, rnd)  # the back at the top, against the wall
            nx, ny = (lambda p, q: (p[0] - q[0], p[1] - q[1]))(at(wl.p0, wl.p1, mid, sgn), at(wl.p0, wl.p1, mid))
            P = np.rot90(P, 2 if ny < -0.5 else 0 if ny > 0.5 else 1 if nx > 0.5 else 3)
            c0 = at(wl.p0, wl.p1, s0, sgn * (h + gap))
            c1 = at(wl.p0, wl.p1, s0 + along, sgn * (h + gap + depth))
            X, Y = int(round(min(c0[0], c1[0]))), int(round(min(c0[1], c1[1])))
            ph, pw = P.shape
            if X < 2 or Y < 2 or X + pw > CW - 2 or Y + ph > CH - 2:
                continue
            np.minimum(img[Y:Y + ph, X:X + pw], P, out=img[Y:Y + ph, X:X + pw])
            forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
            _look("wall")
            drawn += 1
    return drawn


def entry_marks(img, walls, gap_mask, poly, rnd):
    """R68: the mark of an entrance on the outer face of a gap of an outer wall -- the step (a rectangle along the gap,
    open to the wall when it stands on the face), the arrow pointing in, or both; at an empty gap from a door's width
    to a double door's, or (ENTRY_AT_DOOR) at an outer swing door. Unlabelled, on free paper only -> how many drawn"""
    forbid = (gap_mask > 0).astype(np.uint8)
    for wl in walls:
        cv2.fillPoly(forbid, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
    for kind, pp, _ in annotate(walls):
        if kind != "wall":
            cv2.fillPoly(forbid, [ipoly(pp)], 1, cv2.LINE_8)
    forbid = cv2.dilate(forbid, np.ones((3, 3), np.uint8))
    pg = np.array(poly, np.float32)
    S = SIZE * _DK
    empty, doors = [], []
    for wl in walls:
        if not wl.outer or wl.pillar:
            continue
        for a, b, kind, side, hinge in wl.cuts:
            if kind == "empty" and hinge == 0 and 0.025 * S <= b - a <= 0.15 * S:
                empty.append((wl, a, b, kind))
            elif kind in ("door", "door2"):
                doors.append((wl, a, b, kind))
    rnd.shuffle(empty)
    rnd.shuffle(doors)
    ink = _WLOOK["ink"] if rnd.random() < 0.5 else rnd.randint(max(60, _WLOOK["ink"] + 40), 170)
    drawn = 0
    for _ in range(2 if rnd.random() < ENTRY_TWO else 1):
        pool = doors if rnd.random() < ENTRY_AT_DOOR else empty
        while pool:
            wl, a, b, kind = pool.pop()
            h, L, mid = wl.t / 2, b - a, (a + b) / 2
            out = [s for s in (-1, 1) if cv2.pointPolygonTest(
                pg, tuple(float(v) for v in at(wl.p0, wl.p1, mid, s * (h + 3))), False) < 0]
            if len(out) != 1:
                continue
            sgn = out[0]
            what = rnd.choice(("step", "arrow", "both"))
            sl = L * rnd.uniform(*ENTRY_STEP_ALONG)
            s0 = mid - sl / 2 + rnd.uniform(-0.1, 0.1) * L
            depth = max(wl.t, L * rnd.uniform(*ENTRY_STEP_DEPTH))
            off = rnd.choice((0.0, 0.0, rnd.uniform(2, 4) * _HAIR))  # 0: the step's side is the face itself
            am = mid + rnd.uniform(-0.15, 0.15) * L  # the arrow
            if what == "both":
                tail = off + depth * rnd.uniform(0.7, 0.95)
            else:
                tail = max(2 * wl.t, 8.0, L * rnd.uniform(0.4, 0.9))
            tip = h if kind != "empty" or rnd.random() < 0.5 else h * rnd.uniform(0.2, 1.0)  # at the face or in the gap
            head = max(3.0 * _HAIR + 2, 0.3 * (tail + h - tip))
            hw = head * np.tan(np.radians(rnd.uniform(20, 35)))
            lo = min(s0, am - hw) if what != "arrow" else am - hw
            hi = max(s0 + sl, am + hw) if what != "arrow" else am + hw
            reach = max(off + depth if what != "arrow" else 0.0, tail)
            if _glued_place(img, forbid, wl, lo - 2, hi - lo + 4, sgn, reach + 2, start=5.0) is None:
                continue

            def P(s, q):  # wall coordinates, q off the axis on the outer side
                return ipoly([at(wl.p0, wl.p1, s, sgn * q)])[0]

            if what != "arrow":
                q0, q1 = h + off, h + off + depth
                pts = [P(s0, q0), P(s0, q1), P(s0 + sl, q1), P(s0 + sl, q0)]
                cv2.polylines(img, [np.array(pts)], off > 0, ink, _HAIR, cv2.LINE_AA)
            if what != "step":
                style = rnd.choice(("open", "filled", "head"))
                t0, base = P(am, tip), tip + head
                hl, hr = P(am - hw, base), P(am + hw, base)
                if style != "head":
                    cv2.line(img, P(am, h + tail), t0 if style == "open" else P(am, base), ink, _HAIR, cv2.LINE_AA)
                if style == "open" or (style == "head" and rnd.random() < 0.5):
                    cv2.polylines(img, [np.array([hl, t0, hr])], False, ink, _HAIR, cv2.LINE_AA)
                else:
                    cv2.fillPoly(img, [np.array([hl, t0, hr])], ink, cv2.LINE_AA)
            m = np.zeros_like(forbid)
            cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=lo - 2, b=hi + 2, n0=min(sgn * h, sgn * (h + reach)),
                                            n1=max(sgn * h, sgn * (h + reach))))], 1, cv2.LINE_8)
            forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
            drawn += 1
            break
    return drawn


def passage_clearance(walls):
    """R54: the clearance before every sliding door, opening and empty passage, on both faces of its wall -- as long
    as the gap, CLEAR_DEPTH of its length deep (at least CLEAR_MIN thicknesses, at most CLEAR_MAX of the sheet) -> mask"""
    m = np.zeros((SIZE, SIZE), np.uint8)
    for wl in walls:
        for a, b, kind, *_ in wl.cuts:
            if kind in ("door-s", "opening", "empty"):
                d = wl.t / 2 + min(max(CLEAR_MIN * wl.t, CLEAR_DEPTH * (b - a)), CLEAR_MAX * SIZE)
                cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=-d, n1=d))], 1, cv2.LINE_8)
    return m


def _glued_forbid(walls, gap_mask):
    """R50, R51, R53: where a piece glued to a wall may not stand -- the walls, the gaps, the labels of the doors and
    the openings (their swings included), the clearances of the passages (R54), dilated"""
    forbid = (gap_mask > 0).astype(np.uint8) | passage_clearance(walls)
    for wl in walls:
        cv2.fillPoly(forbid, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
    for kind, pp, _ in annotate(walls):
        if kind != "wall":
            cv2.fillPoly(forbid, [ipoly(pp)], 1, cv2.LINE_8)
    return cv2.dilate(forbid, np.ones((3, 3), np.uint8))


def _glued_place(img, forbid, wl, a, L, sgn, d, start=2.0):
    """R50, R51: the place off the face of wl (side sgn) from a to a+L, d deep -> its mask if it is free paper (inside
    the frame, off every forbidden pixel, a flat tone; checked from `start` px off the face), else None"""
    h = wl.t / 2
    rect = ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=a + L, n0=min(sgn * h, sgn * (h + d)),
                          n1=max(sgn * h, sgn * (h + d))))
    if rect.min() < 2 or rect[:, 0].max() > CW - 3 or rect[:, 1].max() > CH - 3:
        return None
    m = np.zeros_like(forbid)
    q0, q1 = sorted((sgn * (h + start), sgn * (h + d + 1)))
    cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a - 1, b=a + L + 1, n0=q0, n1=q1))], 1, cv2.LINE_8)
    v = img[m > 0]
    if (m & forbid).any() or v.size == 0 or int(v.max()) - int(v.min()) > 25:
        return None
    return m


def _free_runs(forbid, wl, sgn, d):
    """R51: the stretches along wall wl (side sgn) where a strip d deep off the face is clear of the forbidden
    pixels, sampled every pixel along the wall at three depths -> [(s0, s1)] in wall coordinates"""
    h = wl.t / 2
    s = np.arange(wl.t, wl.len - wl.t, 1.0)
    if s.size == 0:
        return []
    ok = np.ones(s.size, bool)
    for q in (h + 2, h + (d + 2) / 2, h + d + 1):
        pts = np.array([at(wl.p0, wl.p1, v, sgn * q) for v in s])
        x, y = np.round(pts[:, 0]).astype(int), np.round(pts[:, 1]).astype(int)
        inside = (x >= 0) & (y >= 0) & (x < forbid.shape[1]) & (y < forbid.shape[0])
        ok &= inside
        ok[inside] &= forbid[y[inside], x[inside]] == 0
    runs, start = [], None
    for i, v in enumerate(np.append(ok, False)):
        if v and start is None:
            start = i
        elif not v and start is not None:
            runs.append((float(s[start]), float(s[i - 1])))
            start = None
    return runs


def glued_doors(img, walls, gap_mask, ink, lw, rnd):
    """R51: GLUED_DOORS_N door look-alikes glued along a wall face, unlabelled -- GLUED_DOOR_F of them the zigzag of a
    bi-fold door standing on the face of the whole wall, the rest the staggered leaves of a sliding door in a strip a
    wall thick laid against the face. As long as a door of that kind; only on free paper, as R50. -> how many drawn"""
    cand = [w for w in walls if not w.pillar and w.len >= 6 * w.t]
    if not cand:
        return 0
    forbid = _glued_forbid(walls, gap_mask)
    lens = {"door-s": [c[1] - c[0] for w in walls for c in w.cuts if c[2] == "door-s"],
            "door-f": [c[1] - c[0] for w in walls for c in w.cuts if c[2] == "door2" and door_code(c[4])[0] == 2]}
    need, drawn = rnd.randint(*GLUED_DOORS_N), 0
    for _ in range(need * 10):
        if drawn >= need:
            break
        cls = "door-f" if rnd.random() < GLUED_DOOR_F else "door-s"
        wl = rnd.choice(cand)
        t, h = wl.t, wl.t / 2
        L = rnd.choice(lens[cls]) if lens[cls] else rnd.uniform(*PHANTOM_LEN["door2" if cls == "door-f" else cls]) * SIZE
        if L > wl.len - 2 * t:
            continue
        sgn = rnd.choice([-1, 1])
        d = 0.18 * L if cls == "door-f" else max(4.0, t)
        runs = [(s0, s1) for s0, s1 in _free_runs(forbid, wl, sgn, d + 3) if s1 - s0 >= L + 2]
        if not runs:
            continue
        s0, s1 = rnd.choice(runs)
        a = rnd.uniform(s0 + 1, s1 - 1 - L)
        m = _glued_place(img, forbid, wl, a, L, sgn, d + 3)
        if m is None:
            continue
        if cls == "door-f":  # the bi-fold zigzag on the face, the wall whole behind it
            draw_door(img, wl, a, a + L, "door2", sgn, 2, ink, lw)
            _look("door2")
        else:  # sliding leaves in a strip d thick laid against the face
            q = sgn * (h + 1 + d / 2)  # 1 px off the face: the grey leaves antialiased stay off the wall
            vw = Wall(at(wl.p0, wl.p1, a, q), at(wl.p0, wl.p1, a + L, q), d)
            draw_sliding(img, vw, 0, L, 0, ink, rnd)
            _look("door-s")
        n0, n1 = sorted((sgn * h, sgn * (h + d)))
        _GLUED.append((cls, np.array(seg_rect(wl.p0, wl.p1, t, a=a, b=a + L, n0=n0, n1=n1), np.float32)))
        forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
        drawn += 1
    return drawn


def draw_sliding(img, wl, a, b, style, ink, rnd, hair_ink=None):
    """door-s as on real plans, docs/adr/0006 R61 -- the snake: n leaves of equal length along the gap, each
    overlapping the next, every leaf on the next track across the wall (two tracks, or three: 0, 1, 2, 1, 0 ...).
    style 0: 2-4 leaves (SLIDE_N_W); style 3: a wardrobe slider, 2-4 leaves along a long gap and a ROBE / LINEN label
    beside it. The texture, one a door (SLIDE_TEX_W): outline, outline filled grey, the ink, one hair line, two hair
    lines; a hair-line door that is no wardrobe is in SLIDE_STILE one line from jamb to jamb with a stile box in the
    middle; any door but a wardrobe has white jamb squares in SLIDE_JAMB_BOX (SLIDE_JAMB_SIZE); the jamb lines across the wall otherwise in 0.6; the faces drawn
    across the gap (the frame, unlabelled) in SLIDE_FRAME, pale only (SLIDE_FRAME_PALE, SLIDE_FRAME_GAP). No one-bar pocket
    door (R60). -> (j0, j1, lo, hi): the snake's rectangle, along between the jamb squares, across the outer edges of
    the outer tracks (the stile's box on a one-line door) -- the label (R67)"""
    t, L = wl.t, b - a
    hair_ink = seen_ink(img, wl, a, b, ink if hair_ink is None else hair_ink)  # R62
    paper = seen_ink(img, wl, a, b, 255) + INK_CONTRAST  # the paper of the gap before the snake (R61, the frame)
    n = rnd.choice([2, 3, 4]) if style == 3 else rnd.choices([2, 3, 4], SLIDE_N_W)[0]
    tex = rnd.choices(range(5), SLIDE_TEX_W)[0]
    hair = tex >= 3
    lt = (float(_HAIR) if tex == 3 else rnd.uniform(2.0, 4.0) * _HAIR if tex == 4
          else max(1.5 * PX, t * rnd.uniform(0.15, 0.45)))
    m = 3 if n >= 3 and rnd.random() < SLIDE_TRACK3 else 2
    if m == 3 and 3 * min(lt, 2.0) + 2 > t - 2:  # three tracks do not fit: two
        m = 2
    lt = max(float(_HAIR), min(lt, (t - 2 - (m - 1) * _HAIR) / m))  # the tracks never merge into one bar (R60)
    if tex == 4 and lt < 2.0 * _HAIR:  # two hair lines need paper between them
        tex, lt = 3, float(_HAIR)
    room = max(0.0, t / 2 - lt / 2 - 1)  # the outer tracks stay off the faces
    Q = max((lt + _HAIR) / 2 * (m - 1), room * rnd.uniform(0.6, 1.0))  # past the faces only on a wall too thin
    qs = [-Q + 2 * Q * j / (m - 1) for j in range(m)]
    order = [k % (2 * m - 2) for k in range(n)]
    order = [o if o < m else 2 * m - 2 - o for o in order]
    if rnd.random() < 0.5:
        qs = qs[::-1]
    box = max(3.0, rnd.uniform(*SLIDE_BOX) * t)
    box = min(box, max(1.0, t - 2))
    if style == 3:
        robe_label(img, wl, a, b, rnd)
    jbox = style != 3 and rnd.random() < SLIDE_JAMB_BOX
    jb = min(max(3.0, rnd.uniform(*SLIDE_JAMB_SIZE) * t), max(1.0, t - 1)) if jbox else 0.0
    q0 = rnd.uniform(-0.15, 0.15) * t * 0.5 if hair else 0.0
    j0, j1 = (a + jb, b - jb) if jbox else (a, b)
    if hair and style != 3 and rnd.random() < SLIDE_STILE:  # one line, the meeting stile in the middle
        mid = (a + b) / 2
        cv2.line(img, ipoly([at(wl.p0, wl.p1, j0, q0)])[0], ipoly([at(wl.p0, wl.p1, j1, q0)])[0], hair_ink, _HAIR,
                 cv2.LINE_AA)
        r = seg_rect(wl.p0, wl.p1, box, a=mid - box / 2, b=mid + box / 2, n0=q0 - box / 2, n1=q0 + box / 2)
        cv2.fillPoly(img, [ipoly(r)], 255, cv2.LINE_AA)
        cv2.polylines(img, [ipoly(r)], True, hair_ink, _HAIR, cv2.LINE_AA)
        lo, hi = q0 - box / 2, q0 + box / 2
    else:
        qq = [q0 + qs[o] for o in order]
        e = lt / 2 + (_HAIR / 2 if tex in (3, 4) else 0)  # a hair line stands half its width past its axis
        lo, hi = min(qq) - e, max(qq) + e
        ov = rnd.uniform(*SLIDE_OVER)
        w_ = (j1 - j0) / (n - (n - 1) * ov)
        fill = rnd.randint(140, 215) if tex == 1 else ink if tex == 2 else None
        for k in range(n):
            s0 = j0 + k * w_ * (1 - ov)
            s1 = j1 if k == n - 1 else s0 + w_
            q = q0 + qs[order[k]]
            if tex == 3:
                cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, q)])[0], ipoly([at(wl.p0, wl.p1, s1, q)])[0], hair_ink, _HAIR,
                         cv2.LINE_AA)
            elif tex == 4:
                for e in (-lt / 2, lt / 2):
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, q + e)])[0], ipoly([at(wl.p0, wl.p1, s1, q + e)])[0],
                             hair_ink, _HAIR, cv2.LINE_AA)
            else:
                r = seg_rect(wl.p0, wl.p1, lt, a=s0, b=s1, n0=q - lt / 2, n1=q + lt / 2)
                if fill is not None:
                    cv2.fillPoly(img, [ipoly(r)], fill, cv2.LINE_AA)
                cv2.polylines(img, [ipoly(r)], True, ink, _HAIR, cv2.LINE_AA)
    if jbox:  # white squares at the jambs, the snake between them
        for s in (a, b - jb):
            r = seg_rect(wl.p0, wl.p1, jb, a=s, b=s + jb, n0=-jb / 2, n1=jb / 2)
            cv2.fillPoly(img, [ipoly(r)], 255, cv2.LINE_AA)
            cv2.polylines(img, [ipoly(r)], True, hair_ink if hair else ink, _HAIR, cv2.LINE_AA)
    elif rnd.random() < 0.6:
        for s in (a, b):
            cv2.line(img, ipoly([at(wl.p0, wl.p1, s, -t / 2)])[0], ipoly([at(wl.p0, wl.p1, s, t / 2)])[0], ink, _HAIR,
                     cv2.LINE_AA)
    if SLIDE_FRAME and rnd.random() < SLIDE_FRAME:  # R61: the pale frame around the snake, the faces across the gap
        tone = paper - rnd.randint(*SLIDE_FRAME_PALE)
        if tone >= max(ink, hair_ink) + SLIDE_FRAME_GAP:  # else the snake is too light for a pale frame: none
            for e in (-t / 2 + 0.5, t / 2 - 0.5):
                cv2.line(img, ipoly([at(wl.p0, wl.p1, a, e)])[0], ipoly([at(wl.p0, wl.p1, b, e)])[0], tone, _HAIR,
                         cv2.LINE_AA)
    return j0, j1, max(-t / 2, lo), min(t / 2, hi)


def robe_label(img, wl, a, b, rnd):
    """ROBE / LINEN / W.I.R. written along the wall next to a wardrobe slider, on one side, off the gap"""
    txt = rnd.choice(ROBE_TEXT)
    font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_PLAIN, cv2.FONT_HERSHEY_COMPLEX_SMALL])
    sc = rnd.uniform(0.3, 0.5) * PX
    (tw, th), base = text_size(txt, font, sc, 1)
    if tw > (b - a) * 1.2 or tw < 2:
        return
    patch = np.full((th + base + 4, tw + 4), 255, np.uint8)
    put_text(patch, txt, (2, th + 2), font, sc, rnd.randint(0, 110), 1, cv2.LINE_AA)
    vertical = abs(wl.p1[0] - wl.p0[0]) < abs(wl.p1[1] - wl.p0[1])
    if vertical:
        patch = np.rot90(patch, rnd.choice([1, 3]))
    side = rnd.choice([-1, 1])
    off = wl.t / 2 + rnd.uniform(3, 9) * PX + (patch.shape[1] if vertical else patch.shape[0]) / 2
    cx, cy = at(wl.p0, wl.p1, (a + b) / 2, side * off)
    ph, pw = patch.shape
    x0, y0 = int(cx - pw / 2), int(cy - ph / 2)
    if 0 <= x0 and 0 <= y0 and x0 + pw < SIZE and y0 + ph < SIZE:
        np.minimum(img[y0:y0 + ph, x0:x0 + pw], patch, out=img[y0:y0 + ph, x0:x0 + pw])


def draw_boundary(img, wl, a, b, ink, rnd):
    """open-plan boundary as on real plans -- a dashed (or dash-dot) line along the wall axis, or two
    dashed lines along its faces; no wall fill"""
    t = wl.t
    dash, gap = rnd.uniform(4, 9) * PX * _HAIR, rnd.uniform(3, 5) * PX * _HAIR  # R63: the gaps survive the shrink
    dot = rnd.random() < 0.3
    qs = [0.0] if rnd.random() < 0.6 else [-t / 2, t / 2]
    for q in qs:
        s = a
        while s < b:
            e = min(s + dash, b)
            cv2.line(img, ipoly([at(wl.p0, wl.p1, s, q)])[0], ipoly([at(wl.p0, wl.p1, e, q)])[0], ink, _HAIR,
                     cv2.LINE_AA)
            if dot and e + gap / 2 < b:
                pt = ipoly([at(wl.p0, wl.p1, e + gap / 2, q)])[0]
                cv2.circle(img, (int(pt[0]), int(pt[1])), 0, ink, -1)
            s = e + gap


def draw_opening(img, wl, a, b, ink, rnd):
    """doorless passage (docs/adr/0001: a single or double dashed line in a wall gap is an opening, nothing else): ONLY
    dashed -- one dashed line along the wall axis or two along its faces; no solid
    lines (solid lines in a gap are a window), no hatching, no end ticks"""
    t = wl.t
    dash, gap = rnd.uniform(3, 7) * PX * _HAIR, rnd.uniform(2, 4) * PX * _HAIR  # R63: the gaps survive the shrink
    qs = [0.0] if rnd.random() < 0.4 else [-t / 2, t / 2]
    for q in qs:
        s = a + rnd.uniform(0, gap)
        while s < b:
            e = min(s + dash, b)
            cv2.line(img, ipoly([at(wl.p0, wl.p1, s, q)])[0], ipoly([at(wl.p0, wl.p1, e, q)])[0], ink, _HAIR,
                     cv2.LINE_AA)
            s = e + gap


def door_code(hinge):
    """hinge field -> (hinge side or door2 style, opening angle in degrees (90 = fully open), arc mode)
    arc mode: 0 short arc at the leaf tip (the whole sweep when fully open), 1 no arc, 2 the whole sweep back to the
    closed position (a partially open double door then looks like a W touching the wall in the middle), 3 a straight
    line from the leaf tip back to the closed position"""
    ang = (hinge % 10000) // 100
    return hinge % 100, (ang or 90), hinge // 10000


def door_geom(wl, a, b, kind, side, hinge):
    """-> annotation polygon, keypoints, leaves [(hinge point, leaf end, arc points)] (side: +1/-1 = swing normal)"""
    t, L = wl.t, b - a
    leaves = []
    hinge, ang, _ = door_code(hinge)
    th = math.radians(ang)
    if kind == "door2" and hinge == 2:  # bi-fold -- a zigzag W in front of the gap, no arcs
        depth = t / 2 + 0.18 * L  # shallower, as real folding doors
        n0, n1 = (-t / 2, depth) if side > 0 else (-depth, t / 2)
        poly = seg_rect(wl.p0, wl.p1, t, a=a, b=b, n0=n0, n1=n1)
        kp = {"gap": [at(wl.p0, wl.p1, a), at(wl.p0, wl.p1, b)],
              "hinge": [at(wl.p0, wl.p1, a, side * t / 2), at(wl.p0, wl.p1, b, side * t / 2)],
              "leaf_end": [at(wl.p0, wl.p1, (a + b) / 2, side * t / 2)]}
        return poly, kp, []
    hinges = [(a, b)] if kind == "door" and hinge == 0 else [(b, a)] if kind == "door" else [(a, a + L / 2),
                                                                                             (b, b - L / 2)]
    for hs, es in hinges:
        r = abs(es - hs)
        h = at(wl.p0, wl.p1, hs, side * t / 2)
        # f = 0: the leaf at 90 degrees, f = pi/2: closed (along the wall); a partially open leaf stops at pi/2 - th
        tip = at(wl.p0, wl.p1, hs + (es - hs) * math.cos(th), side * (t / 2 + r * math.sin(th)))
        arc = [at(wl.p0, wl.p1, hs + (es - hs) * math.sin(f), side * (t / 2 + r * math.cos(f)))
               for f in np.linspace(math.pi / 2 - th, math.pi / 2, 24)]
        leaves.append((h, tip, arc))
    depth = t / 2 + (L if kind == "door" else L / 2) * math.sin(th)
    n0, n1 = (-t / 2, depth) if side > 0 else (-depth, t / 2)
    poly = seg_rect(wl.p0, wl.p1, t, a=a, b=b, n0=n0, n1=n1)
    kp = {"gap": [at(wl.p0, wl.p1, a), at(wl.p0, wl.p1, b)],
          "hinge": [lf[0] for lf in leaves], "leaf_end": [lf[1] for lf in leaves]}
    return poly, kp, leaves


def fold_points(wl, a, b, side):
    """the five points of the zigzag W of a folding door in front of the gap [a, b]"""
    t, L = wl.t, b - a
    d = 0.18 * L
    # the middle of the W stays off the wall line (folded panels meet in front of the gap), so that a
    # folding door is never "two V's touching the wall" -- that is how two partially open double doors look
    mid = d * (0.45 if (a + b) % 2 < 1 else 0.6)
    depth_k = [0, d, mid, d, 0]
    return [at(wl.p0, wl.p1, a + L * k / 4, side * (t / 2 + depth_k[k])) for k in range(5)]


def door_label(wl, a, b, kind, side, hinge):
    """docs/adr/0006 R57: the label of a swing or a folding door as it is drawn -- the gap across the wall and in
    front of it the swing of every leaf (from the leaf closed along the wall round the arc to its tip, back along the
    leaf to the hinge; the chord where the arc is drawn as a straight line, arc mode 3), or the zigzag of a folding
    door; not the box of them (door_geom()'s polygon, kept for every other use)"""
    t = wl.t

    def far(u):
        return at(wl.p0, wl.p1, u, -side * t / 2)

    code, _, mode = door_code(hinge)
    if kind == "door2" and code == 2:
        return [far(a), far(b), *reversed(fold_points(wl, a, b, side))]
    leaves = door_geom(wl, a, b, kind, side, hinge)[2]

    def swing(lf):  # the closed position, round to the tip, the hinge
        h, tip, arc = lf
        return [arc[-1], tip, h] if mode == 3 else [*reversed(arc), h]

    if kind == "door":
        hs, es = (a, b) if code == 0 else (b, a)
        return [far(hs), far(es), *swing(leaves[0])]
    return [far(a), far(b), *reversed(swing(leaves[1])), *swing(leaves[0])]


def draw_door(img, wl, a, b, kind, side, hinge, ink, lw):
    if kind == "door2" and door_code(hinge)[0] == 2:  # bi-fold zigzag
        pts = fold_points(wl, a, b, side)
        cv2.polylines(img, [ipoly(pts)], False, ink, lw, cv2.LINE_AA)  # thin, as on the real plans
        if (a * 7) % 10 < 5:  # small hinge knobs at the folds on about half of them (real ones often have them)
            for k in (1, 3):
                cv2.circle(img, tuple(int(round(v)) for v in pts[k]), max(1, int(wl.t * 0.15)), ink, -1, cv2.LINE_AA)
        return
    _, _, leaves = door_geom(wl, a, b, kind, side, hinge)
    _, ang, mode = door_code(hinge)
    for h, tip, arc in leaves:
        cv2.line(img, ipoly([h])[0], ipoly([tip])[0], ink, lw + 1, cv2.LINE_AA)
        if mode == 0:
            # a partially open leaf gets a short arc at its tip (as on real plans), not the whole sweep
            cv2.polylines(img, [ipoly(arc if ang == 90 else arc[:max(4, len(arc) // 3)])], False, ink, lw,
                          cv2.LINE_AA)
        elif mode == 2:
            cv2.polylines(img, [ipoly(arc)], False, ink, lw, cv2.LINE_AA)
        elif mode == 3:
            cv2.line(img, ipoly([tip])[0], ipoly([arc[-1]])[0], ink, lw, cv2.LINE_AA)


def _dashed(img, p, q, ink, dash, gap, rnd, dot=False):
    L = math.dist(p, q)
    if L < 1:
        return
    u = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    s = rnd.uniform(0, gap)
    while s < L:
        e = min(s + dash, L)
        cv2.line(img, (int(round(p[0] + u[0] * s)), int(round(p[1] + u[1] * s))),
                 (int(round(p[0] + u[0] * e)), int(round(p[1] + u[1] * e))), ink, 1, cv2.LINE_AA)
        s = e + gap
        if dot and s < L:  # dash-dot (centre / axis line)
            c = p[0] + u[0] * (s + gap / 2), p[1] + u[1] * (s + gap / 2)
            cv2.circle(img, (int(round(c[0])), int(round(c[1]))), 0, ink, -1)
            s += gap


TITLES = ["GROUND FLOOR PLAN", "FIRST FLOOR PLAN", "FLOOR PLAN", "LEVEL 1", "PLAN 1:100", "UPPER FLOOR",
          "Ground Floor", "Floor Plan", "BASEMENT", "Second Floor"]


def distract(img, rooms, poly, gap_mask, rnd, win_gaps=None):
    """NOT annotated look-alikes, so that not every dashed line is an opening and not every long line a wall. In rooms: ceiling / beam / axis lines (dashed,
    sometimes double or dash-dot), overhead cabinets (dashed line along a wall), a dashed X; outside the plan: a dashed
    porch / deck outline, a title with a solid underline, a scale bar. Drawn on their own layer and erased in and
    around the wall gaps, so a dashed line never crosses a gap (a dashed line in a gap IS an opening)."""
    lay = np.full_like(img, 255)
    ink = rnd.randint(0, 110)

    def dsh():
        return rnd.uniform(3, 9) * PX, rnd.uniform(2, 5) * PX

    for (x0, y0, x1, y1) in rooms:
        w, h = x1 - x0, y1 - y0
        if w < 30 * PX or h < 30 * PX:
            continue
        m = rnd.uniform(1, 4) * PX
        if rnd.random() < 0.3:  # ceiling / beam / axis line across the room
            d, g = dsh()
            dot = rnd.random() < 0.3
            k = rnd.uniform(0.15, 0.85)
            off = [0.0] if rnd.random() < 0.6 else [0.0, rnd.uniform(3, 9) * PX]
            for o in off:
                if rnd.random() < 0.5:
                    y = y0 + k * h + o
                    _dashed(lay, (x0 + m, y), (x1 - m, y), ink, d, g, rnd, dot)
                else:
                    x = x0 + k * w + o
                    _dashed(lay, (x, y0 + m), (x, y1 - m), ink, d, g, rnd, dot)
            _look("opening", len(off))
        if rnd.random() < 0.2:  # overhead cabinets: a dashed line along one wall at cabinet depth, closed at the ends
            d, g = dsh()
            side = rnd.randint(0, 3)
            dep = rnd.uniform(0.08, 0.18) * (h if side < 2 else w)
            f0, f1 = sorted((rnd.uniform(0.0, 0.4), rnd.uniform(0.6, 1.0)))
            if side < 2:
                y = y0 + dep if side == 0 else y1 - dep
                yw = y0 + m if side == 0 else y1 - m
                xa, xb = x0 + f0 * w, x0 + f1 * w
                for p, q in (((xa, y), (xb, y)), ((xa, yw), (xa, y)), ((xb, yw), (xb, y))):
                    _dashed(lay, p, q, ink, d, g, rnd)
                _look("opening")
            else:
                x = x0 + dep if side == 2 else x1 - dep
                xw = x0 + m if side == 2 else x1 - m
                ya, yb = y0 + f0 * h, y0 + f1 * h
                for p, q in (((x, ya), (x, yb)), ((xw, ya), (x, ya)), ((xw, yb), (x, yb))):
                    _dashed(lay, p, q, ink, d, g, rnd)
            _look("opening")
        if rnd.random() < 0.06:  # dashed X (ceiling feature, void, skylight)
            d, g = dsh()
            ix, iy = rnd.uniform(0.05, 0.3) * w, rnd.uniform(0.05, 0.3) * h
            _dashed(lay, (x0 + ix, y0 + iy), (x1 - ix, y1 - iy), ink, d, g, rnd)
            _dashed(lay, (x1 - ix, y0 + iy), (x0 + ix, y1 - iy), ink, d, g, rnd)
            _look("opening", 2)
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)

    def outside(pts):
        return all(4 < x < SIZE - 4 and 4 < y < SIZE - 4 and not inside(poly, (x, y), -3 * PX) for x, y in pts)

    if rnd.random() < 0.25:  # dashed porch / deck / patio outline outside the plan
        d, g = dsh()
        side = rnd.randint(0, 3)
        dep = rnd.uniform(0.04, 0.1) * SIZE
        if side < 2:
            f0, f1 = sorted((rnd.uniform(bx0, bx1), rnd.uniform(bx0, bx1)))
            y = by0 - dep if side == 0 else by1 + dep
            yb = by0 if side == 0 else by1
            pts = [(f0, yb), (f0, y), (f1, y), (f1, yb)]
        else:
            f0, f1 = sorted((rnd.uniform(by0, by1), rnd.uniform(by0, by1)))
            x = bx0 - dep if side == 2 else bx1 + dep
            xb = bx0 if side == 2 else bx1
            pts = [(xb, f0), (x, f0), (x, f1), (xb, f1)]
        if math.dist(pts[0], pts[3]) > 25 * PX and outside(pts[1:3]):
            for p, q in zip(pts[:-1], pts[1:]):
                _dashed(lay, p, q, ink, d, g, rnd)
            _look("opening")
    if P_PATIO and rnd.random() < P_PATIO:
        # v34 (docs/adr/0006, 2-Bed plan): a patio / porch / terrace outline -- three sides of a rectangle outside the
        # plan in one thin SOLID line, often faint, NOT annotated; next to one of its sides sometimes a second, shorter
        # line a few px away, joined to nothing (the leaf of an outer door lying along it). Two thin parallel lines
        # are how a hollow wall is drawn, but a hollow wall is a closed rectangle: its lines are as long as each other
        # and joined at the ends. v33s3 e040 called such a pair wall-hollow (0.67)
        for tries in range(8):  # a tight plan has room on few sides
            side = rnd.randint(0, 3)
            dep = rnd.uniform(0.04, 0.16) * SIZE
            tone = rnd.randint(150, 238) if rnd.random() < 0.6 else ink
            if side < 2:
                f0, f1 = sorted((rnd.uniform(bx0, bx1), rnd.uniform(bx0, bx1)))
                y, yb = (by0 - dep, by0) if side == 0 else (by1 + dep, by1)
                pts = [(f0, yb), (f0, y), (f1, y), (f1, yb)]
            else:
                f0, f1 = sorted((rnd.uniform(by0, by1), rnd.uniform(by0, by1)))
                x, xb = (bx0 - dep, bx0) if side == 2 else (bx1 + dep, bx1)
                pts = [(xb, f0), (x, f0), (x, f1), (xb, f1)]
            if not (math.dist(pts[0], pts[3]) > 30 * PX and outside(pts[1:3])):
                continue
            if True:
                for p_, q_ in zip(pts[:-1], pts[1:]):
                    cv2.line(lay, ipoly([p_])[0], ipoly([q_])[0], tone, 1, cv2.LINE_AA)
                _look("wall")
                if rnd.random() < 0.5:  # the loose parallel line, inside the outline, along one of its three sides
                    k = rnd.randint(0, 2)
                    (ax, ay), (bx, by) = pts[k], pts[k + 1]
                    ln = math.dist((ax, ay), (bx, by))
                    ux, uy = (bx - ax) / ln, (by - ay) / ln
                    cx, cy = (pts[0][0] + pts[3][0] + pts[1][0] + pts[2][0]) / 4, (pts[0][1] + pts[3][1] + pts[1][1] +
                                                                                  pts[2][1]) / 4
                    nx, ny = -uy, ux
                    if (cx - ax) * nx + (cy - ay) * ny < 0:
                        nx, ny = -nx, -ny
                    gap = rnd.uniform(4, 11) * PX
                    t0 = rnd.uniform(0.0, 0.5) * ln
                    t1 = t0 + rnd.uniform(0.25, 0.6) * ln
                    if t1 < ln - 3 * PX and gap < 0.5 * dep:
                        a_ = (ax + ux * t0 + nx * gap, ay + uy * t0 + ny * gap)
                        b_ = (ax + ux * t1 + nx * gap, ay + uy * t1 + ny * gap)
                        cv2.line(lay, ipoly([a_])[0], ipoly([b_])[0], tone if rnd.random() < 0.5 else ink, 1,
                                 cv2.LINE_AA)
            break
    if rnd.random() < 0.35:  # title with a solid underline (single or double), above or below the plan
        font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_COMPLEX])
        sc = rnd.uniform(0.45, 0.8) * PX
        txt = rnd.choice(TITLES)
        (tw, th), _ = text_size(txt, font, sc, 1)
        x = rnd.uniform(4, max(5, SIZE - tw - 8))
        below = rnd.random() < 0.6
        y = by1 + th + rnd.uniform(8, 30) * PX if below else by0 - rnd.uniform(10, 30) * PX
        u = y + rnd.uniform(3, 6) * PX
        ext = rnd.uniform(0, 30) * PX
        if outside([(x, y - th), (x + tw, y - th), (x - ext, u + 4 * PX), (x + tw + ext, u + 4 * PX)]):
            put_text(lay, txt, (int(x), int(y)), font, sc, ink, 1 + (rnd.random() < 0.3), cv2.LINE_AA)
            for k in range(1 if rnd.random() < 0.7 else 2):
                yy = int(round(u + k * 3 * PX))
                cv2.line(lay, (int(x - ext), yy), (int(x + tw + ext), yy), ink, 1 + (rnd.random() < 0.3), cv2.LINE_AA)
                _look("wall")
    if rnd.random() < 0.15:  # scale bar: a long thin line with ticks and numbers
        L = rnd.uniform(0.15, 0.35) * SIZE
        x, y = rnd.uniform(8, SIZE - L - 8), (by1 + rnd.uniform(15, 50) * PX) if rnd.random() < 0.5 else \
            (by0 - rnd.uniform(15, 50) * PX)
        if outside([(x, y - 8 * PX), (x + L, y + 8 * PX)]):
            cv2.line(lay, (int(x), int(y)), (int(x + L), int(y)), ink, 1, cv2.LINE_AA)
            _look("wall")
            n = rnd.randint(2, 5)
            for k in range(n + 1):
                xx = int(x + L * k / n)
                cv2.line(lay, (xx, int(y - 4 * PX)), (xx, int(y)), ink, 1, cv2.LINE_AA)
                put_text(lay, str(k * rnd.choice([1, 2, 5])), (xx - 3, int(y + 12 * PX)), cv2.FONT_HERSHEY_PLAIN,
                            0.7 * PX, ink, 1, cv2.LINE_AA)
    gm = gap_mask
    if win_gaps is not None:  # R53: the lines run up to a window's gap, not into it
        gm = gap_mask.copy()
        gm[win_gaps > 0] = 0
    keep_out = cv2.dilate(gm, np.ones((3, 3), np.uint8), iterations=max(2, round(3 * PX))) > 0
    if win_gaps is not None:
        keep_out |= cv2.dilate(win_gaps, np.ones((3, 3), np.uint8)) > 0
    lay[keep_out] = 255
    np.minimum(img, lay, out=img)


# ... furniture, fixtures, stairs, text ............................................................

FURN = ["bath", "toilet", "sink", "shower", "stove", "counter", "bed", "wardrobe", "sofa", "table", "stairs",
        "fireplace", "washer", "desk",
        # things people keep at home for no particular reason
        "plant", "tv", "lamp", "fridge", "appliance", "armchair", "nightstand", "coffee", "rug", "piano", "bin"]
FURN_W = [1.0, 1.2, 1.2, 0.8, 0.8, 1.0, 1.0, 1.0, 0.9, 1.0, 0.5, 0.3, 0.5, 0.6,
          1.3, 0.9, 1.0, 0.8, 1.0, 0.9, 0.8, 0.6, 0.4, 0.2, 0.5]
NOTES = ["CL", "W/D", "REF", "DW", "UP", "DN", "WIC", "PANTRY", "LINEN", "A/C", "W/H", "OPEN TO BELOW", "LAUNDRY",
         "STOR", "BENCH", "DESK", "F.P.", "COATS", "OVEN", "MW"]


def _symbol(kind, w, h, ink, rnd):
    """canonical patch h x w (back of the object at the top, against the wall), white 255, lines in ink"""
    P = np.full((max(3, int(h)), max(3, int(w))), 255, np.uint8)
    h, w = P.shape
    lw = 1

    def R(x0, y0, x1, y1):
        cv2.rectangle(P, (int(x0), int(y0)), (int(x1), int(y1)), ink, lw, cv2.LINE_AA)

    def E(cx, cy, rx, ry):
        cv2.ellipse(P, (int(cx), int(cy)), (max(1, int(rx)), max(1, int(ry))), 0, 0, 360, ink, lw, cv2.LINE_AA)

    def Ln(x0, y0, x1, y1):
        cv2.line(P, (int(x0), int(y0)), (int(x1), int(y1)), ink, lw, cv2.LINE_AA)

    if kind == "bath":
        R(0, 0, w - 1, h - 1)
        i = 0.12 * min(w, h)
        if rnd.random() < 0.5:
            R(i, i, w - 1 - i, h - 1 - i)
        else:
            E(w / 2, h / 2, w / 2 - i, h / 2 - i)
        cv2.circle(P, (int(w * 0.15), int(h / 2)), max(1, int(0.05 * min(w, h))), ink, lw, cv2.LINE_AA)
    elif kind == "toilet":
        R(0.15 * w, 0, 0.85 * w, 0.28 * h)
        E(w / 2, 0.62 * h, 0.36 * w, 0.36 * h)
    elif kind == "sink":
        R(0, 0, w - 1, h - 1)
        E(w / 2, h / 2 + 1, 0.35 * w, 0.32 * h)
        cv2.circle(P, (int(w / 2), int(0.12 * h)), 1, ink, -1)
    elif kind == "shower":
        R(0, 0, w - 1, h - 1)
        if rnd.random() < 0.5:
            Ln(0, 0, w - 1, h - 1)
            Ln(w - 1, 0, 0, h - 1)
        cv2.circle(P, (int(w / 2), int(h / 2)), max(1, int(0.08 * min(w, h))), ink, lw, cv2.LINE_AA)
    elif kind == "stove":
        R(0, 0, w - 1, h - 1)
        for fx in (0.28, 0.72):
            for fy in (0.3, 0.72):
                cv2.circle(P, (int(fx * w), int(fy * h)), max(1, int(0.15 * min(w, h))), ink, lw, cv2.LINE_AA)
    elif kind == "counter":
        R(0, 0, w - 1, h - 1)
        if rnd.random() < 0.6:  # a sink in the counter
            sw = min(0.3 * w, 2.2 * h)
            x0 = rnd.uniform(0.1 * w, w - sw - 0.1 * w)
            R(x0, 0.15 * h, x0 + sw, 0.85 * h)
            if rnd.random() < 0.5:
                Ln(x0 + sw / 2, 0.15 * h, x0 + sw / 2, 0.85 * h)
    elif kind == "bed":
        R(0, 0, w - 1, h - 1)
        n = 1 if w < 0.75 * h else 2
        for k in range(n):
            px0 = w * (0.08 + k * 0.5) if n == 2 else 0.15 * w
            R(px0, 0.05 * h, px0 + (0.34 * w if n == 2 else 0.7 * w), 0.2 * h)
        Ln(0, 0.32 * h, w - 1, 0.32 * h)
        if rnd.random() < 0.5:
            Ln(0, 0.32 * h, w - 1, 0.6 * h)
    elif kind == "wardrobe":
        R(0, 0, w - 1, h - 1)
        Ln(0, h / 2, w - 1, h / 2)
        for k in range(rnd.randint(3, 8)):
            x = w * (k + 1) / 10
            Ln(x - 0.05 * h, h * 0.3, x + 0.05 * h, h * 0.7)
    elif kind == "sofa":
        R(0, 0, w - 1, h - 1)
        Ln(0, 0.3 * h, w - 1, 0.3 * h)
        Ln(0.15 * w, 0.3 * h, 0.15 * w, h - 1)
        Ln(0.85 * w, 0.3 * h, 0.85 * w, h - 1)
        for k in (1, 2):
            Ln(0.15 * w + k * 0.7 * w / 3, 0.3 * h, 0.15 * w + k * 0.7 * w / 3, h - 1)
    elif kind == "table":
        cw, chh = 0.18 * w, 0.18 * h
        if rnd.random() < 0.5:
            R(0.22 * w, 0.22 * h, 0.78 * w, 0.78 * h)
        else:
            E(w / 2, h / 2, 0.28 * w, 0.28 * h)
        for cx, cy in ((0.5, 0.08), (0.5, 0.92), (0.08, 0.5), (0.92, 0.5)):
            R(cx * w - cw / 2, cy * h - chh / 2, cx * w + cw / 2, cy * h + chh / 2)
    elif kind == "stairs":
        R(0, 0, w - 1, h - 1)
        n = rnd.randint(7, 15)
        for k in range(1, n):
            Ln(0, h * k / n, w - 1, h * k / n)
        Ln(w / 2, 0.9 * h, w / 2, 0.15 * h)
        Ln(w / 2, 0.15 * h, w / 2 - 0.12 * w, 0.28 * h)
        Ln(w / 2, 0.15 * h, w / 2 + 0.12 * w, 0.28 * h)
        if rnd.random() < 0.4:  # cut line of the flight
            Ln(0, 0.55 * h, w - 1, 0.45 * h)
    elif kind == "fireplace":
        R(0, 0, w - 1, h - 1)
        cv2.polylines(P, [np.array([[0.2 * w, 0], [0.3 * w, 0.7 * h], [0.7 * w, 0.7 * h], [0.8 * w, 0]],
                                   np.int32)], False, ink, lw, cv2.LINE_AA)
    elif kind == "washer":
        R(0, 0, w - 1, h - 1)
        cv2.circle(P, (int(w / 2), int(h / 2)), max(1, int(0.32 * min(w, h))), ink, lw, cv2.LINE_AA)
    elif kind == "desk":
        R(0, 0, w - 1, h - 1)
        R(0.35 * w, 0.75 * h, 0.65 * w, h - 1)
    elif kind == "plant":  # ficus in a pot: a pot circle and leaves around it
        c, r = (w / 2, h / 2), 0.45 * min(w, h)
        cv2.circle(P, (int(c[0]), int(c[1])), max(1, int(0.35 * r)), ink, lw, cv2.LINE_AA)
        for k in range(rnd.randint(5, 9)):
            a = 2 * math.pi * k / 9 + rnd.uniform(-0.3, 0.3)
            tip = (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
            mid = (c[0] + 0.6 * r * math.cos(a + 0.25), c[1] + 0.6 * r * math.sin(a + 0.25))
            cv2.polylines(P, [np.array([c, mid, tip], np.int32)], False, ink, lw, cv2.LINE_AA)
            cv2.ellipse(P, (int(tip[0]), int(tip[1])), (max(1, int(0.18 * r)), max(1, int(0.08 * r))),
                        math.degrees(a), 0, 360, ink, lw, cv2.LINE_AA)
    elif kind == "tv":  # a thin screen on a low cabinet
        R(0, 0.45 * h, w - 1, h - 1)
        R(0.15 * w, 0.05 * h, 0.85 * w, 0.3 * h)
    elif kind == "lamp":  # floor lamp: concentric circles, sometimes a cross
        c = (int(w / 2), int(h / 2))
        cv2.circle(P, c, max(1, int(0.45 * min(w, h))), ink, lw, cv2.LINE_AA)
        cv2.circle(P, c, max(1, int(0.15 * min(w, h))), ink, lw, cv2.LINE_AA)
        if rnd.random() < 0.5:
            Ln(0.1 * w, h / 2, 0.9 * w, h / 2)
            Ln(w / 2, 0.1 * h, w / 2, 0.9 * h)
    elif kind == "fridge":
        R(0, 0, w - 1, h - 1)
        if rnd.random() < 0.5:
            Ln(0, 0, w - 1, h - 1)
        else:
            Ln(0, 0.85 * h, w - 1, 0.85 * h)
    elif kind == "appliance":  # dishwasher / microwave / oven / coffee machine: a box with a mark
        R(0, 0, w - 1, h - 1)
        m = rnd.randint(0, 2)
        if m == 0:
            Ln(0, 0, w - 1, h - 1)
            Ln(w - 1, 0, 0, h - 1)
        elif m == 1:
            R(0.2 * w, 0.25 * h, 0.8 * w, 0.75 * h)
        else:
            cv2.circle(P, (int(w / 2), int(h / 2)), max(1, int(0.25 * min(w, h))), ink, lw, cv2.LINE_AA)
    elif kind == "armchair":
        R(0, 0, w - 1, h - 1)
        Ln(0, 0.3 * h, w - 1, 0.3 * h)
        Ln(0.2 * w, 0.3 * h, 0.2 * w, h - 1)
        Ln(0.8 * w, 0.3 * h, 0.8 * w, h - 1)
    elif kind == "nightstand":
        R(0, 0, w - 1, h - 1)
        if rnd.random() < 0.6:
            cv2.circle(P, (int(w / 2), int(h / 2)), max(1, int(0.3 * min(w, h))), ink, lw, cv2.LINE_AA)
    elif kind == "coffee":  # coffee table, round or square
        if rnd.random() < 0.5:
            E(w / 2, h / 2, 0.45 * w, 0.45 * h)
        else:
            R(0.05 * w, 0.05 * h, 0.95 * w, 0.95 * h)
    elif kind == "rug":
        R(0, 0, w - 1, h - 1)
        if rnd.random() < 0.5:
            R(0.08 * w, 0.08 * h, 0.92 * w, 0.92 * h)
    elif kind == "piano":
        R(0, 0, w - 1, h - 1)
        for k in range(1, 12):
            Ln(w * k / 12, 0.65 * h, w * k / 12, h - 1)
    elif kind == "bin":
        cv2.circle(P, (int(w / 2), int(h / 2)), max(1, int(0.45 * min(w, h))), ink, lw, cv2.LINE_AA)
    elif kind in ARC_KINDS:  # R23
        _arc_symbol(P, kind, ink, rnd)
    return P


def _arc_symbol(P, kind, ink, rnd):
    """docs/adr/0006 R23: arcs that are no door, on the canvas P (back at the top), one-pixel lines"""
    h, w = P.shape

    def A(c, r, a0, a1):
        cv2.ellipse(P, (int(c[0]), int(c[1])), (max(1, int(r)), max(1, int(r))), 0, a0, a1, ink, 1, cv2.LINE_AA)

    def Ln(p, q):
        cv2.line(P, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), ink, 1, cv2.LINE_AA)

    def ray(c, r, a):
        return c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))

    if kind == "stair-arc":
        m = rnd.randint(0, 2)
        if m == 2:  # a straight flight ending in a half-round landing
            R = (w - 1) / 2
            top = max(2, h - 1 - R)
            c = (w / 2, top)
            Ln((0, 0), (0, top))
            Ln((w - 1, 0), (w - 1, top))
            A(c, R, 0, 180)
            n = rnd.randint(5, 12)
            for k in range(n + 1):
                Ln((0, top * k / n), (w - 1, top * k / n))
            return
        if m == 0:  # a half ring, its centre on the wall at the back
            c, R, a0, a1 = (w / 2, 0), min(w / 2, h) - 1, 0, 180
        else:  # a quarter ring, its centre in the corner
            c, R, a0, a1 = (0, 0), min(w, h) - 1, 0, 90
        r = R * rnd.uniform(0.2, 0.45)
        A(c, R, a0, a1)
        A(c, r, a0, a1)
        n = rnd.randint(8, 16)
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            Ln(ray(c, r, a), ray(c, R, a))
    elif kind == "arc-free":
        c, R = (w / 2, h / 2), min(w, h) / 2 - 2
        span = rnd.uniform(90, 200)
        a0 = rnd.uniform(0, 360)
        A(c, R, a0, a0 + span)
        if rnd.random() < 0.5:  # a railing: two close lines
            A(c, R - rnd.randint(3, 5), a0, a0 + span)
        if rnd.random() < 0.4:  # running on into a straight line, along the tangent at its end
            a = a0 + span
            p = ray(c, R, a)
            t = math.radians(a + 90)
            L = rnd.uniform(0.3, 0.8) * R
            Ln(p, (p[0] + L * math.cos(t), p[1] + L * math.sin(t)))
    else:  # arc-swing: a quarter arc and the leaf from its centre, the look of a door with no gap anywhere
        R = min(w, h) - 2
        c = (1, 1)
        A(c, R, 0, 90)
        if rnd.random() < 0.5:
            Ln(c, (1, 1 + R))
        else:  # a leaf of some thickness
            t = rnd.randint(2, 3)
            cv2.rectangle(P, (1, 1), (1 + t, 1 + R), ink, 1, cv2.LINE_AA)


_FURN_SIZE = {  # (along the wall, depth) in plan pixels at PX = 1 (a 640 plan, ~45 px per 1 m)
    "bath": (75, 34), "toilet": (20, 30), "sink": (24, 20), "shower": (40, 40), "stove": (30, 28),
    "counter": (120, 28), "bed": (70, 90), "wardrobe": (80, 26), "sofa": (95, 38), "table": (70, 70),
    "stairs": (45, 130), "fireplace": (40, 20), "washer": (28, 28), "desk": (60, 30),
    "plant": (22, 22), "tv": (60, 14), "lamp": (16, 16), "fridge": (32, 30), "appliance": (26, 24),
    "armchair": (34, 34), "nightstand": (18, 18), "coffee": (40, 26), "rug": (110, 75), "piano": (60, 26),
    "bin": (10, 10),
    "stair-arc": (90, 75), "arc-free": (70, 70), "arc-swing": (40, 40)}


# docs/adr/0006 R8: where a piece stands follows its kind -- the shares measured on the labelled real plans. Off every
# wall (the rest stand with the back on a wall); and, of those on a wall, in a corner
_OFF_WALL = {"armchair": 0.82, "sofa": 0.67, "l-sofa": 0.40, "bed": 0.22, "bed1": 0.10, "toilet": 0.27, "stove": 0.17,
             "basin": 0.66, "sink": 0.05, "bath": 0.07, "shower": 0.02, "stairs": 0.06, "table": 0.6, "plant": 0.3,
             "lamp": 0.6, "coffee": 0.8, "rug": 0.8, "bin": 0.3, "desk": 0.3, "piano": 0.3,
             "stair-arc": 0.06, "arc-free": 0.9, "arc-swing": 0.5}
_CORNER = {"bath": 0.80, "shower": 0.87, "sink": 0.38, "bed1": 0.50, "stairs": 0.69, "l-sofa": 0.17, "toilet": 0.10,
           "wardrobe": 0.30, "fridge": 0.30, "stair-arc": 0.69}
_STAMP_KIND = {"sofa1": "armchair", "sofa2": "sofa", "sofa3": "sofa", "l-sofa": "l-sofa", "bed": "bed1", "bed2": "bed",
               "toilet": "toilet", "stove": "stove", "sink": "basin", "vanity": "sink", "bathtub": "bath",
               "shower": "shower", "stair": "stairs"}


def _off_walls(wz, X, Y, pw, ph, side, reach):
    """docs/adr/0006 R4: the nearest place of a patch that no wall covers -- away from the wall at its back first, then
    along it (a corner); None when there is none within reach px"""
    H, W = wz.shape
    nx, ny = ((0, 1), (0, -1), (1, 0), (-1, 0))[side]
    tx, ty = (1, 0) if side < 2 else (0, 1)
    for da in sorted(range(-reach, reach + 1), key=abs):
        for dn in range(reach + 1):
            x, y = X + nx * dn + tx * da, Y + ny * dn + ty * da
            if x < 0 or y < 0 or x + pw > W or y + ph > H:
                continue
            if not wz[y:y + ph, x:x + pw].any():
                return x, y
    return None


def _tilt(P, ang, ink):
    """docs/adr/0006 R22: a piece turned by ang degrees on a canvas that holds it whole, its lines back in the ink"""
    h, w = P.shape
    m = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
    c, s = abs(m[0, 0]), abs(m[0, 1])
    W, H = int(h * s + w * c) + 2, int(h * c + w * s) + 2
    m[0, 2] += W / 2 - w / 2
    m[1, 2] += H / 2 - h / 2
    R = cv2.warpAffine(P, m, (W, H), flags=cv2.INTER_LINEAR, borderValue=255)
    return np.where(R < 200, ink, 255).astype(np.uint8)


def _armchairs_at_empty_gaps(lay, walls, gap_mask, swings, busy, wz, t_med, t_max, ink, rnd, poly):
    """docs/adr/0006 R22 (amended 2026-12-05): a turned armchair at the end of a wall beside an EMPTY gap, by one face
    of the wall, mostly along it and up to a quarter in front of the gap; never in the zone of a labelled door, window
    or door frame. Draws into lay; returns the mask of what it drew (the empty gaps' zone must not erase it)."""
    near = np.zeros(lay.shape, bool)
    lab = np.zeros(lay.shape, np.uint8)  # the gaps that are labelled
    for wl in walls:
        for a, b, kind, *_ in wl.cuts:
            if kind != "empty":
                cv2.fillPoly(lab, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 2, a=a, b=b))], 255, cv2.LINE_8)
    for kind_, pp, _ in annotate(walls):
        if kind_ != "wall":
            cv2.fillPoly(lab, [ipoly(pp)], 255, cv2.LINE_8)
    k = 2 * int(round(1.6 * t_max)) + 1
    zone = (cv2.dilate(lab, np.ones((k, k), np.uint8)) > 0) | (swings > 0)
    for wl in walls:
        dx, dy = wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1]
        L = math.hypot(dx, dy)
        if L < 1 or min(abs(dx), abs(dy)) > 0.01 * L:  # straight walls only
            continue
        ux, uy = dx / L, dy / L
        for a, b, kind, *_ in wl.cuts:
            if kind != "empty" or rnd.random() >= P_NEAR_GAP:
                continue
            if P_FURN_STAMP and FURN_DIR and furniture_stamps() and rnd.random() < P_FURN_STAMP:
                P, cls = furniture_stamp(rnd, ink)
                if _STAMP_KIND.get(cls) != "armchair":
                    P = None
            else:
                P = None
            if P is None:
                along, depth = _FURN_SIZE["armchair"]
                sc = PX * rnd.uniform(0.75, 1.3)
                P = _symbol("armchair", along * sc, depth * sc, ink, rnd)
            if min(P.shape) < max(8, 2 * t_med):  # R10
                continue
            P = _tilt(P, rnd.choice([-1, 1]) * rnd.uniform(*TILT_DEG), ink)
            ph, pw = P.shape
            end, d = (a, 1) if rnd.random() < 0.5 else (b, -1)  # the wall's end; d points into the gap
            ex, ey = wl.p0[0] + ux * end, wl.p0[1] + uy * end
            s_ = rnd.choice([-1, 1])  # which face
            nx, ny = -uy * s_, ux * s_
            l_al, l_ac = (pw, ph) if abs(ux) > 0.5 else (ph, pw)
            c_al = rnd.uniform(-0.5 * l_al, 0.25 * l_al)  # the centre: mostly along the wall, a little in front of the gap
            c_ac = wl.t / 2 + rnd.randint(1, 4) + l_ac / 2
            cx = ex + d * ux * c_al + nx * c_ac
            cy = ey + d * uy * c_al + ny * c_ac
            X, Y = int(round(cx - pw / 2)), int(round(cy - ph / 2))
            if X < 0 or Y < 0 or X + pw > SIZE or Y + ph > SIZE:
                continue
            ink_px = P < 200
            if busy[Y:Y + ph, X:X + pw].any() or (zone[Y:Y + ph, X:X + pw] & ink_px).any() \
                    or (wz[Y:Y + ph, X:X + pw] & ink_px).any():
                continue
            if poly is not None and not all(inside(poly, c, 2 * PX) for c in
                                            ((X, Y), (X + pw, Y), (X, Y + ph), (X + pw, Y + ph))):
                continue
            busy[max(0, Y - 3):Y + ph + 3, max(0, X - 3):X + pw + 3] = 1
            np.minimum(lay[Y:Y + ph, X:X + pw], P, out=lay[Y:Y + ph, X:X + pw])
            near[Y:Y + ph, X:X + pw] |= ink_px
            _look("wall")
    return near


def furnish(img, walls, rooms, gap_mask, rnd, poly=None, win_gaps=None):
    """v40 (docs/adr/0006): furniture and fixtures by the rules of real drawings, NOT annotated.
    R1 lines of one pixel at any scale (a real piece is thinned to one pixel after scaling); R2 a fill is rare (a
    quarter of the plans, under half of their pieces), light, lighter than every wall tone by 40 levels, under the
    piece's own dark lines; R3 / R12 a piece is a closed outline that nothing cuts: one that would reach into the zone
    of a door, a window or a door frame is not placed; R4 no wall is painted over a piece: at a wall it stands at the
    wall's FACE, 0..4 px off it (R9); R8 where it stands follows its kind (_OFF_WALL, _CORNER); R10 its short side is
    at least two median wall thicknesses of the plan; R11 its ink is lighter than the walls' ink in 70% of the plans
    and the walls' ink otherwise. With them, unlabelled as well: notes (CL, W/D, REF, dimensions in feet), the negative
    pieces and the look-alikes of every class."""
    lay = np.full_like(img, 255)
    w_ink, tones, t_med, t_max = _WLOOK["ink"], _WLOOK["tones"], _WLOOK["t_med"], _WLOOK["t_max"]
    ink = rnd.randint(max(60, w_ink + 40), 170) if rnd.random() < 0.7 else w_ink
    fill_lo = max([130, ink + 40] + [t + 40 for t in tones])
    fill_tone = rnd.randint(fill_lo, 235) if fill_lo <= 235 and rnd.random() < 0.25 else None
    fill = np.zeros(img.shape, bool)
    busy = np.zeros(img.shape, np.uint8)
    dens = rnd.choice([0.0, 0.8, 1.4, 2.2, 3.0])
    wz = np.zeros(img.shape, np.uint8)  # everything a wall is painted over
    for wl in walls:
        cv2.fillPoly(wz, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
    wz = cv2.dilate(wz, np.ones((3, 3), np.uint8))
    swings = np.zeros(img.shape, np.uint8)
    # R53: with win_gaps (render() rolled P_AT_WIN) the windows have no zone -- only their gaps are kept free
    at_win = win_gaps is not None
    gm = gap_mask
    if at_win:
        gm = gap_mask.copy()
        gm[win_gaps > 0] = 0
        for wl in walls:  # a door gap sharing an edge with a window (R52) stays whole
            for a, b, kind, *_ in wl.cuts:
                if kind not in ("window", "empty"):
                    cv2.fillPoly(gm, [ipoly(seg_rect(wl.p0, wl.p1, wl.t + 2, a=a, b=b))], 255, cv2.LINE_8)
    keep = gm.copy()
    for kind, pp, _ in annotate(walls):
        if kind in ("door", "door2", "door-f", "door-s", "opening"):
            cv2.fillPoly(swings, [ipoly(pp)], 1, cv2.LINE_8)
        if kind != "wall" and not (at_win and kind == "window"):
            cv2.fillPoly(keep, [ipoly(pp)], 255, cv2.LINE_8)
    swings = cv2.dilate(swings, np.ones((3, 3), np.uint8), iterations=max(1, round(2 * PX)))
    keep = (cv2.dilate(keep, np.ones((3, 3), np.uint8), iterations=max(2, round(3 * PX))) > 0) | (swings > 0)
    if at_win:
        keep |= cv2.dilate(win_gaps, np.ones((3, 3), np.uint8)) > 0  # R53: the window's gap itself stays free
    k = 2 * int(round(1.6 * t_max)) + 1  # a door frame (hollow_jambs()) sticks out of the wall by up to 1.3 thicknesses
    zone = keep | (cv2.dilate(gm, np.ones((k, k), np.uint8)) > 0) | (passage_clearance(walls) > 0)  # R54
    reach = int(t_max) + 3
    arc_done = False
    for (x0, y0, x1, y1) in rooms:
        rw, rh = x1 - x0, y1 - y0
        if rw < (14 if _CLUTTER else 30) * PX or rh < (14 if _CLUTTER else 30) * PX:
            continue
        arc = not arc_done or rnd.random() < P_ARC  # R23; R35: the first furnished room always
        arc_done = True
        for i in range(int(dens * rnd.uniform(1, 4)) + arc):
            if arc and i == 0:
                kind = rnd.choice(ARC_KINDS)
                along, depth = _FURN_SIZE[kind]
                sc = PX * rnd.uniform(0.75, 1.3)
                along, depth = along * sc, depth * sc
                P = None
            elif P_FURN_STAMP and FURN_DIR and furniture_stamps() and rnd.random() < P_FURN_STAMP:
                P, cls = furniture_stamp(rnd, ink)
                kind = _STAMP_KIND.get(cls, "table")
                depth, along = P.shape
            else:
                kind = rnd.choices(FURN, FURN_W)[0]
                along, depth = _FURN_SIZE[kind]
                sc = PX * rnd.uniform(0.75, 1.3)
                along, depth = along * sc * rnd.uniform(0.85, 1.15), depth * sc
                P = None
            if min(along, depth) < max(8, 2 * t_med):  # R10
                continue
            side = rnd.randint(0, 3)  # back against: 0 top, 1 bottom, 2 left, 3 right wall
            span, room_depth = (rw, rh) if side < 2 else (rh, rw)
            if along > 0.9 * span or depth > 0.6 * room_depth:
                continue
            off_wall = rnd.random() < _OFF_WALL.get(kind, 0.1)
            corner = not off_wall and rnd.random() < _CORNER.get(kind, 0.05)
            tilt = kind == "armchair" and rnd.random() < P_TILT  # R22
            if P is None:
                P = _symbol(kind, along, depth, ink, rnd)
            P = {0: P, 1: np.rot90(P, 2), 2: np.rot90(P, 1), 3: np.rot90(P, 3)}[side]
            if tilt:  # turned on a canvas that holds it whole: along / depth are the canvas's from here on
                P = _tilt(P, rnd.choice([-1, 1]) * rnd.uniform(*TILT_DEG), ink)
                along, depth = (P.shape[1], P.shape[0]) if side < 2 else (P.shape[0], P.shape[1])
                if along > 0.9 * span or depth > 0.6 * room_depth:
                    continue
                corner = rnd.random() < TILT_CORNER
                off_wall = not corner
            pos = rnd.choice([0.0, span - along]) if corner else rnd.uniform(0, span - along)
            k_off = rnd.uniform(0.02, 0.15) if tilt else rnd.uniform(0.15, 0.6)  # a turned one stays close
            off = k_off * (room_depth - depth) if off_wall else 0.0
            gap = 0 if off_wall else (rnd.randint(1, 4) if tilt else rnd.choice([0, 0, 1, 1, 1, 2, 3, 4]))
            ph, pw = P.shape
            X, Y = {0: (x0 + pos, y0 + off), 1: (x0 + pos, y1 - off - ph), 2: (x0 + off, y0 + pos),
                    3: (x1 - off - pw, y0 + pos)}[side]
            at_ = _off_walls(wz, int(X), int(Y), pw, ph, side, reach)  # R4
            if at_ is None:
                continue
            nx, ny = ((0, 1), (0, -1), (1, 0), (-1, 0))[side]
            X, Y = at_[0] + nx * gap, at_[1] + ny * gap
            if X < 0 or Y < 0 or X + pw > SIZE or Y + ph > SIZE or busy[Y:Y + ph, X:X + pw].any():
                continue
            if zone[Y:Y + ph, X:X + pw].any() or wz[Y:Y + ph, X:X + pw].any():  # R3, R12
                continue
            if poly is not None and not all(inside(poly, c, 2 * PX) for c in
                                            ((X, Y), (X + pw, Y), (X, Y + ph), (X + pw, Y + ph))):
                continue
            busy[max(0, Y - 3):Y + ph + 3, max(0, X - 3):X + pw + 3] = 1
            np.minimum(lay[Y:Y + ph, X:X + pw], P, out=lay[Y:Y + ph, X:X + pw])
            _look("wall")
            if fill_tone is not None and rnd.random() < 0.45:  # R2: the silhouette, under the piece's own lines
                sil = np.zeros(P.shape, np.uint8)
                cs, _ = cv2.findContours((P < 200).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                cv2.drawContours(sil, cs, -1, 1, -1)
                inner = cv2.erode(sil, np.ones((5, 5), np.uint8)) > 0
                if (inner & (P < 200)).sum() > 0.03 * max(1, inner.sum()):  # no inner lines: filled, it is a pillar
                    fill[Y:Y + ph, X:X + pw] |= sil > 0
        if rnd.random() < 0.5 * dens:  # notes / dimensions in feet
            font = rnd.choice([cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_PLAIN, cv2.FONT_HERSHEY_COMPLEX_SMALL])
            txt = rnd.choice(NOTES) if rnd.random() < 0.6 else \
                f"{rnd.randint(6, 24)}'{rnd.randint(0, 11)}\" x {rnd.randint(6, 24)}'{rnd.randint(0, 11)}\""
            sc = rnd.uniform(0.3, 0.5) * PX
            (tw, th), _ = text_size(txt, font, sc, 1)
            inset = 9 * PX
            if tw < rw - 2 * inset:
                tx = x0 + inset + rnd.uniform(0, rw - 2 * inset - tw)
                ty = y0 + inset + th + rnd.uniform(0, max(1, rh - 2 * inset - th))
                if poly is not None and not (inside(poly, (tx, ty - th), 0) and inside(poly, (tx + tw, ty), 0)):
                    continue
                put_text(lay, txt, (int(tx), int(ty)), font, sc, ink, 1, cv2.LINE_AA)
    near = _armchairs_at_empty_gaps(lay, walls, gap_mask, swings, busy, wz, t_med, t_max, ink, rnd, poly)
    if P_NEG and NEG_DIR and negative_pieces() and rnd.random() < P_NEG:
        paste_negatives(lay, walls, rnd)
    if LOOK_BALANCE:
        balance_lookalikes(lay, walls, rooms, ink, rnd)
    lay[keep & ~near] = 255
    if fill_tone is not None:
        img[fill & ~keep] = fill_tone
    np.minimum(img, lay, out=img)


def wall_strips(img, walls, gap_mask, style_of, rnd):
    """v41 (docs/adr/0006 R18): 1..4 outlined strips, NOT annotated, each glued along one face of a filled wall: 0.8..2
    wall thicknesses deep, 3..12 depths long, empty, with a cross in every cell (shelves) or with a line along the
    middle (a rod). Never over a gap, a door swing, another wall or anything already drawn. The wall, drawn later,
    covers the side that lies on its face."""
    cand = [w for w in walls if not w.pillar and not is_tilted(w.p0, w.p1) and w.len >= 40 * PX]
    if not cand:
        return
    forbid = (gap_mask > 0).astype(np.uint8)
    for wl in walls:
        cv2.fillPoly(forbid, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 1, cv2.LINE_8)
    for kind, pp, _ in annotate(walls):
        if kind in ("door", "door2", "door-f", "door-s", "opening"):
            cv2.fillPoly(forbid, [ipoly(pp)], 1, cv2.LINE_8)
    forbid = cv2.dilate(forbid, np.ones((3, 3), np.uint8))
    col = rnd.randint(_WLOOK["ink"], 170)
    need = rnd.randint(1, 4)
    for _ in range(need * 8):
        if need <= 0:
            break
        wl = rnd.choice(cand)
        d = max(4.0, rnd.uniform(0.8, 2.0) * wl.t)
        ln = rnd.uniform(3, 12) * d
        if ln > wl.len - 2 * wl.t:
            continue
        a = rnd.uniform(wl.t, wl.len - wl.t - ln)
        sgn = rnd.choice([1, -1])
        h = wl.t / 2
        n0, n1 = sorted((sgn * h, sgn * (h + d)))
        t0, t1 = sorted((sgn * (h + 2), sgn * (h + d)))
        rect = ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=a + ln, n0=n0, n1=n1))
        if rect.min() < 2 or rect.max() > SIZE - 3:
            continue
        m = np.zeros_like(forbid)
        cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=a + ln, n0=t0, n1=t1))], 1, cv2.LINE_8)
        v = img[m > 0]
        if (m & forbid).any() or v.size == 0 or int(v.max()) - int(v.min()) > 25:
            continue
        cv2.polylines(img, [rect], True, col, 1, cv2.LINE_AA)
        inner = rnd.choice(["empty", "cross", "rod"])
        if inner == "rod":
            q = sgn * (h + d / 2)
            cv2.line(img, ipoly([at(wl.p0, wl.p1, a, q)])[0], ipoly([at(wl.p0, wl.p1, a + ln, q)])[0], col, 1,
                     cv2.LINE_AA)
        elif inner == "cross":
            k = max(1, round(ln / d))
            for i in range(k):
                s0, s1 = a + ln * i / k, a + ln * (i + 1) / k
                for qa, qb in ((n0, n1), (n1, n0)):
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, qa)])[0], ipoly([at(wl.p0, wl.p1, s1, qb)])[0], col, 1,
                             cv2.LINE_AA)
                if i:
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, n0)])[0], ipoly([at(wl.p0, wl.p1, s0, n1)])[0], col, 1,
                             cv2.LINE_AA)
        forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
        _look("wall")
        need -= 1


def tile_floors(img, rooms, poly, rnd):
    """v38 (docs/adr/0006): tiled floors, NOT annotated -- in 30..70% of the rooms (at least one) a grid of 1-px grey
    lines, 6..16 px apart (x PX), on a white or light floor, from wall to wall: the walls are drawn later, on top, so
    the grid ends right at them. The grid tone 150..220 reaches the grey of the "grey" walls (110..190) -- the
    confusion example5 shows. One grid per plan; some rooms get a diagonal one."""
    plan = np.zeros_like(img)
    cv2.fillPoly(plan, [ipoly(poly)], 1)
    st = rnd.uniform(6, 16) * PX
    ink = rnd.randint(150, 220)
    share = rnd.uniform(0.3, 0.7)
    picked = [r for r in rooms if rnd.random() < share] or [rnd.choice(rooms)]
    for (x0, y0, x1, y1) in picked:
        m = np.zeros_like(img)
        cv2.rectangle(m, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), 1, -1)
        m &= plan
        floor = rnd.randint(238, 255)
        img[m > 0] = np.maximum(img[m > 0], floor) if rnd.random() < 0.5 else floor
        grid = np.zeros_like(img)
        if rnd.random() < 0.8:
            for x in np.arange(x0 + rnd.uniform(0, st), x1, st):
                cv2.line(grid, (int(x), int(y0)), (int(x), int(y1)), 1, 1)
            for y in np.arange(y0 + rnd.uniform(0, st), y1, st):
                cv2.line(grid, (int(x0), int(y)), (int(x1), int(y)), 1, 1)
        else:  # diagonal tiles
            d = st * 1.41
            for c in np.arange(x0 - (y1 - y0), x1, d):
                cv2.line(grid, (int(c), int(y0)), (int(c + (y1 - y0)), int(y1)), 1, 1)
                cv2.line(grid, (int(c), int(y1)), (int(c + (y1 - y0)), int(y0)), 1, 1)
        img[(grid > 0) & (m > 0)] = ink


def parquet_floors(img, rooms, poly, rnd):
    """docs/adr/0006 R33: parquet floors, NOT annotated -- in some rooms square cells PARQUET_CELL px (x PX) with
    hatch lines inside, alternating in direction cell by cell (basketweave) or all the same way, the cell borders
    drawn or not, square to the room or turned by 45 degrees; thin lines from the walls' ink to light grey, drawn
    before the walls, so the pattern ends under them. One pattern per plan."""
    plan = np.zeros_like(img)
    cv2.fillPoly(plan, [ipoly(poly)], 1)
    c = max(12.0, rnd.uniform(*PARQUET_CELL) * PX)
    s = max(3.0, c / rnd.randint(3, 6))  # the hatch pitch: 3..6 lines a cell, never under 3 px (no moire)
    ink = rnd.randint(0, 200)
    alternate = rnd.random() < 0.6
    borders = not alternate or rnd.random() < 0.6  # one hatch without borders is no parquet, only a hatched floor
    ang = math.radians(45 if rnd.random() < 0.6 else 0)
    ca, sa = math.cos(ang), math.sin(ang)
    share = rnd.uniform(0.3, 1.0)
    picked = [r for r in rooms if rnd.random() < share] or [rnd.choice(rooms)]
    ox, oy = rnd.uniform(0, c), rnd.uniform(0, c)
    for (x0, y0, x1, y1) in picked:
        xa, ya = max(0, int(x0)), max(0, int(y0))
        xb, yb = min(img.shape[1], int(math.ceil(x1)) + 1), min(img.shape[0], int(math.ceil(y1)) + 1)
        if xb - xa < 2 or yb - ya < 2:
            continue
        yy, xx = np.mgrid[ya:yb, xa:xb].astype(np.float32)
        u = xx * ca + yy * sa + ox
        v = -xx * sa + yy * ca + oy
        i, j = np.floor(u / c), np.floor(v / c)
        du, dv = u - i * c, v - j * c  # inside the cell
        across = ((i + j) % 2 == 1) if alternate else np.zeros_like(u, bool)
        t = np.where(across, du, dv)  # the hatch runs along u in one cell, along v in the next
        line = (t % s) < 1.0
        if borders:
            line |= (du < 1.0) | (dv < 1.0)
        m = line & (plan[ya:yb, xa:xb] > 0)
        img[ya:yb, xa:xb][m] = ink


def small_marks(img, walls, rooms, wall_mask, gap_mask, ink, rnd, n, floor):
    """docs/adr/0006 R34: small marks, NOT annotated, in the sizes of the free pillars: round, triangular or six-sided
    ones filled with the ink or outlined, square / rectangular / diamond ones outlined with a light fill or none
    (a pillar is drawn in the walls' fill, never so); in a grid, a row or scattered in a room, away from the walls,
    the gaps, the door swings and anything drawn. R37: n marks, as many as the labelled pillars of the plan, in groups
    until they are all placed (or no room is left) -> the number drawn"""
    t_ref = max(w.t for w in walls)
    drawn = 0
    busy = (wall_mask > 0) | (gap_mask > 0) | (img != floor)  # floor: the image before anything stood on it
    busy = busy.astype(np.uint8)
    for wl in walls:
        for a, b, kind, side, hinge in wl.cuts:
            if kind in ("door", "door2"):
                pp, _, _ = door_geom(wl, a, b, kind, side, hinge)
                cv2.fillPoly(busy, [ipoly(pp)], 1)
    k = 2 * int(round(max(3, 0.5 * _WLOOK["t_med"]))) + 1  # clear of a wall by half a wall, as furniture stands
    busy = cv2.dilate(busy, np.ones((k, k), np.uint8))
    lo = min(245, max(MARK_FLOOR, max(_WLOOK["tones"] + [0]) + 40))  # R14's margin over every wall
    h, w = img.shape
    def free(cx, cy, hw, hh, x1, y1):
        """-> the box of a mark when nothing is in its way (a flat floor only), else None"""
        bx0, by0 = int(cx - hw) - 2, int(cy - hh) - 2
        bx1, by1 = int(math.ceil(cx + hw)) + 3, int(math.ceil(cy + hh)) + 3
        if bx0 < 0 or by0 < 0 or bx1 > w or by1 > h or cx + hw > x1 or cy + hh > y1:
            return None
        if busy[by0:by1, bx0:bx1].any():
            return None  # never on a wall, a gap, a door swing, another mark or anything drawn (a tiled floor may)
        return bx0, by0, bx1, by1

    plain_first = rnd.random() < MARK_PLAIN_FIRST  # R41: the light squares of the first group with nothing inside
    for group in range(40):  # three groups, then single marks where a group no longer fits (R37: all n placed)
        if drawn >= n:
            break
        good = []
        for _try in range(10):  # a group is placed where at least half of it fits, two marks at least (one if one is left)
            x0, y0, x1, y1 = rnd.choice(rooms)
            t = t_ref if group < 3 else _WLOOK["t_med"]  # a single mark: the size of a pillar of the median wall
            s = rnd.uniform(max(5.0 * PX, 0.6 * t), max(8.0 * PX, 2.2 * t))
            if x1 - x0 < (4 if group < 3 else 2) * s or y1 - y0 < (4 if group < 3 else 2) * s:
                continue
            shape = rnd.choice(["square", "rect", "diamond"] if group == 0 else
                               ["circle", "oval", "triangle", "hexagon", "square", "rect", "diamond"])
            aspect = rnd.uniform(1.2, 2.0) if shape in ("rect", "oval") else 1.0
            tall = rnd.random() < 0.5
            layout = rnd.choices(["grid", "row", "scatter"], [0.4, 0.3, 0.3])[0] if group < 3 else "single"
            if layout == "single":
                cs = [(rnd.uniform(x0 + s, x1 - s), rnd.uniform(y0 + s, y1 - s))]
            elif layout == "scatter":
                cs = [(rnd.uniform(x0 + s, x1 - s), rnd.uniform(y0 + s, y1 - s)) for _ in range(rnd.randint(3, 12))]
            else:
                rows, cols = (rnd.randint(1, 3), rnd.randint(2, 8)) if layout == "grid" else (1, rnd.randint(2, 8))
                pitch = rnd.uniform(3, 8) * s
                if rnd.random() < 0.5:
                    rows, cols = cols, rows
                cols = max(1, min(cols, int((x1 - x0 - 2 * s) // pitch) + 1))
                rows = max(1, min(rows, int((y1 - y0 - 2 * s) // pitch) + 1))
                ax = rnd.uniform(x0 + s, max(x0 + s, x1 - s - (cols - 1) * pitch))
                ay = rnd.uniform(y0 + s, max(y0 + s, y1 - s - (rows - 1) * pitch))
                cs = [(ax + i * pitch, ay + j * pitch) for j in range(rows) for i in range(cols)]
            hw, hh = (s / 2, s * aspect / 2) if tall else (s * aspect / 2, s / 2)
            good = [(cx, cy, bb) for cx, cy in cs for bb in [free(cx, cy, hw, hh, x1, y1)] if bb]
            if len(good) >= min(n - drawn, len(cs), max(2, len(cs) // 2)):
                break
            good = []
        good = good[:n - drawn]
        if not good:
            continue
        square = shape in ("square", "rect", "diamond")
        ink_square = square and group > 0 and rnd.random() < MARK_INK_SQUARE  # R39: the pillar's twin, crossed
        filled = (not square and rnd.random() < 0.5) or ink_square
        fill = (rnd.randint(lo, 245) if square and not ink_square and (group == 0 or rnd.random() < MARK_LIGHT)
                else None)
        if shape in ("circle", "oval") and not filled and rnd.random() < MARK_GREY_CIRCLE:
            fill = rnd.randint(60, 245)  # a grey circle or oval of any tone: never a pillar
        detail = (rnd.choices([k for k, _ in MARK_TEXTURES], [q for _, q in MARK_TEXTURES])[0]
                  if ink_square or rnd.random() < MARK_TEXTURE else None)  # R39: a texture inside is background
        if group == 0 and plain_first:
            detail = None  # R41
        no_outline = square and fill is not None and rnd.random() < MARK_NO_OUTLINE  # R41: a flat light square
        line_ink = min(200, ink + rnd.randint(0, 120))
        det_ink = line_ink
        if fill is not None and rnd.random() < MARK_SOFT:  # a soft edge: the mark is a light grey blob (the office)
            line_ink = max(0, fill - rnd.randint(10, 60))
            det_ink = rnd.randint(min(ink, 150), 150)
        if filled:
            det_ink = 255  # a texture on the ink in the paper's white (R39)
        for cx, cy, (bx0, by0, bx1, by1) in good:
            if busy[by0:by1, bx0:bx1].any():  # two scattered marks of the group would touch
                continue
            r = s / 2
            if shape == "oval":
                pts = None
                ax = (max(2, int(round(hw))), max(2, int(round(hh))))
                if filled:
                    cv2.ellipse(img, (int(round(cx)), int(round(cy))), ax, 0, 0, 360, ink, -1, cv2.LINE_AA)
                elif fill is not None:
                    cv2.ellipse(img, (int(round(cx)), int(round(cy))), ax, 0, 0, 360, fill, -1, cv2.LINE_AA)
                cv2.ellipse(img, (int(round(cx)), int(round(cy))), ax, 0, 0, 360, ink if filled else line_ink, 1,
                            cv2.LINE_AA)
            elif shape == "circle":
                pts = None
            elif shape == "triangle":
                pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (-90, 30, 150)]
            elif shape == "hexagon":
                pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(0, 360, 60)]
            elif shape == "diamond":
                pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
            else:
                pts = [(cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw, cy + hh), (cx - hw, cy + hh)]
            c = (int(round(cx)), int(round(cy)))
            if shape == "oval":
                pass  # drawn above
            elif pts is None:
                rad = max(2, int(round(r)))
                if filled:
                    cv2.circle(img, c, rad, ink, -1, cv2.LINE_AA)
                elif fill is not None:
                    cv2.circle(img, c, rad, fill, -1, cv2.LINE_AA)
                cv2.circle(img, c, rad, ink if filled else line_ink, 1, cv2.LINE_AA)
            else:
                q = np.round(np.array(pts)).astype(np.int32)
                if filled:
                    cv2.fillPoly(img, [q], ink, cv2.LINE_AA)
                elif fill is not None:
                    cv2.fillPoly(img, [q], fill, cv2.LINE_AA)
                if not no_outline:
                    cv2.polylines(img, [q], True, ink if filled else line_ink, 1, cv2.LINE_AA)
            if detail in ("cross", "diag"):  # a small x, or the diagonals corner to corner (a shaft, a void)
                k = 0.6 if detail == "cross" or shape not in ("square", "rect") else 1.0
                cv2.line(img, (int(round(cx - hw * k)), int(round(cy - hh * k))),
                         (int(round(cx + hw * k)), int(round(cy + hh * k))), det_ink, 1, cv2.LINE_AA)
                cv2.line(img, (int(round(cx - hw * k)), int(round(cy + hh * k))),
                         (int(round(cx + hw * k)), int(round(cy - hh * k))), det_ink, 1, cv2.LINE_AA)
            elif detail == "dots":
                for f in (-0.45, 0.0, 0.45):
                    cv2.circle(img, (int(round(cx + f * hw)), int(round(cy + f * hh))), 1, det_ink, -1, cv2.LINE_AA)
            elif detail == "circle":
                cv2.circle(img, c, max(1, int(round(0.6 * min(hw, hh)))), det_ink, 1, cv2.LINE_AA)
            elif detail == "grid":  # a mesh of two lines each way
                for f in (-1 / 3, 1 / 3):
                    cv2.line(img, (int(round(cx - hw * 0.7)), int(round(cy + f * hh))),
                             (int(round(cx + hw * 0.7)), int(round(cy + f * hh))), det_ink, 1, cv2.LINE_AA)
                    cv2.line(img, (int(round(cx + f * hw)), int(round(cy - hh * 0.7))),
                             (int(round(cx + f * hw)), int(round(cy + hh * 0.7))), det_ink, 1, cv2.LINE_AA)
            elif detail == "crosshatch":  # hatching both ways
                for f in (-0.35, 0.35):
                    for sg in (1, -1):
                        cv2.line(img, (int(round(cx + (f - 0.35) * hw)), int(round(cy - sg * (f + 0.35) * hh))),
                                 (int(round(cx + (f + 0.35) * hw)), int(round(cy - sg * (f - 0.35) * hh))),
                                 det_ink, 1, cv2.LINE_AA)
            elif detail == "zigzag":
                q = [(cx + hw * (-0.6 + 0.3 * i), cy + hh * (0.25 if i % 2 else -0.25)) for i in range(5)]
                cv2.polylines(img, [np.round(np.array(q)).astype(np.int32)], False, det_ink, 1, cv2.LINE_AA)
            elif detail == "scribble":  # a few random strokes: a symbol of something
                q = [(cx + hw * rnd.uniform(-0.6, 0.6), cy + hh * rnd.uniform(-0.6, 0.6))
                     for _ in range(rnd.randint(3, 5))]
                cv2.polylines(img, [np.round(np.array(q)).astype(np.int32)], False, det_ink, 1, cv2.LINE_AA)
            elif detail == "half":  # one half filled, as the switch and the outlet symbols are
                q = [(cx - hw * 0.6, cy - hh * 0.6), (cx + hw * 0.6, cy - hh * 0.6), (cx - hw * 0.6, cy + hh * 0.6)]
                cv2.fillPoly(img, [np.round(np.array(q)).astype(np.int32)], det_ink, cv2.LINE_AA)
            elif detail == "plus":
                cv2.line(img, (int(cx - hw * 0.6), c[1]), (int(cx + hw * 0.6), c[1]), det_ink, 1, cv2.LINE_AA)
                cv2.line(img, (c[0], int(cy - hh * 0.6)), (c[0], int(cy + hh * 0.6)), det_ink, 1, cv2.LINE_AA)
            elif detail == "dot":
                cv2.circle(img, c, 1, det_ink, -1, cv2.LINE_AA)
            elif detail == "line":
                cv2.line(img, (int(cx - hw * 0.6), c[1]), (int(cx + hw * 0.6), c[1]), det_ink, 1, cv2.LINE_AA)
            elif detail == "ring":
                cv2.circle(img, c, max(1, int(round(0.35 * min(hw, hh)))), det_ink, 1, cv2.LINE_AA)
            elif detail == "ticks":  # short strokes on the corners, along the diagonals
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    cv2.line(img, (int(round(cx + sx * hw * 0.7)), int(round(cy + sy * hh * 0.7))),
                             (int(round(cx + sx * (hw + 1.5))), int(round(cy + sy * (hh + 1.5)))), det_ink, 1, cv2.LINE_AA)
            busy[by0:by1, bx0:bx1] = 1
            drawn += 1
    return drawn


def floor_fills(img, walls, rooms, poly, rnd):
    """v29 (docs/adr/0001, plan9_): room floors in their own light tones, NOT annotated. The rooms run along the wall
    axes, so the tone changes right in the door gaps, on the wall axis -- one edge along the gap, exactly the "one line"
    window look; v28 (no real plans) found windows at every such threshold. Some rooms get a faint tile grid, some door
    gaps a drawn threshold line along the axis (both belong to the door: its label covers the gap)."""
    plan = np.zeros_like(img)
    cv2.fillPoly(plan, [ipoly(poly)], 1)
    # v40 (docs/adr/0006 R14): a floor is lighter than every wall tone of its plan by 40 levels
    lo = min(248, max(_WLOOK["tones"] + [0]) + 40)
    if rnd.random() < 0.4:  # the whole plan on a tone, the rooms on others
        img[plan > 0] = rnd.randint(max(228, lo), 250)
    for (x0, y0, x1, y1) in rooms:
        if rnd.random() < 0.25:
            continue
        m = np.zeros_like(img)
        cv2.rectangle(m, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), 1, -1)
        m &= plan
        tone = rnd.randint(max(185, lo), 248)
        img[m > 0] = tone
        if rnd.random() < 0.2:  # tiles: a faint grid a little darker than the floor
            st, ink = rnd.uniform(7, 16) * PX, max(0, tone - rnd.randint(12, 40))
            grid = np.zeros_like(img)
            for x in np.arange(x0, x1, st):
                cv2.line(grid, (int(x), int(y0)), (int(x), int(y1)), 1, 1)
            for y in np.arange(y0, y1, st):
                cv2.line(grid, (int(x0), int(y)), (int(x1), int(y)), 1, 1)
            img[(grid > 0) & (m > 0)] = ink
    if rnd.random() < 0.3:  # threshold lines along the axis of door gaps
        ink = rnd.randint(90, 200)
        for wl in walls:
            for a, b, kind, side, hinge in wl.cuts:
                gap = kind in ("door", "door2") or GAP_BALANCE and kind == "empty" and not wl.outer
                if gap and rnd.random() < 0.6:
                    cv2.line(img, ipoly([at(wl.p0, wl.p1, a)])[0], ipoly([at(wl.p0, wl.p1, b)])[0], ink, 1, cv2.LINE_AA)
                    _look("window")


def decorate(img, rooms, poly, rnd, face=0.0):
    """not annotated: room names, areas, furniture, dimension lines"""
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
            put_text(img, txt, (int(cx - tw / 2), int(cy)), font, sc, g, 1, cv2.LINE_AA)
            if not at_wall and rnd.random() < 0.6:
                put_text(img, f"{rnd.uniform(2, 30):.1f}" + rnd.choice([" m2", "", " sq.m"]),
                            (int(cx - tw / 2), int(cy + th + 6 * PX)), font, sc * 0.8, g, 1, cv2.LINE_AA)
        for _ in range(rnd.randint(0, 3)):  # furniture: boxes and circles away from the walls
            fw, fh = rnd.uniform(12, 50) * PX, rnd.uniform(12, 50) * PX
            if x1 - x0 < fw + 30 * PX or y1 - y0 < fh + 30 * PX:
                continue
            fx, fy = rnd.uniform(x0 + 15 * PX, x1 - 15 * PX - fw), rnd.uniform(y0 + 15 * PX, y1 - 15 * PX - fh)
            if not (inside(poly, (fx, fy), 15 * PX) and inside(poly, (fx + fw, fy + fh), 15 * PX)):
                continue
            col = rnd.randint(60, 170)
            if rnd.random() < 0.7:
                cv2.rectangle(img, (int(fx), int(fy)), (int(fx + fw), int(fy + fh)), col, 1, cv2.LINE_AA)
                _look("wall")
                if rnd.random() < 0.5:
                    cv2.line(img, (int(fx), int(fy)), (int(fx + fw), int(fy + fh)), col, 1, cv2.LINE_AA)
            else:
                cv2.circle(img, (int(fx + fw / 2), int(fy + fh / 2)), int(min(fw, fh) / 2), col, 1, cv2.LINE_AA)
    if P_DIMS:
        if rnd.random() < P_DIMS:
            dimensions(img, poly, g, rnd, face)
    elif rnd.random() < 0.5:  # dimension lines along the bounding box (up to v28)
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
        off = rnd.uniform(14, 28) * PX
        for p, q in (((bx0, by0 - off), (bx1, by0 - off)), ((bx1 + off, by0), (bx1 + off, by1))):
            if 2 < p[0] < SIZE - 2 and 2 < p[1] < SIZE - 2 and 2 < q[0] < SIZE - 2 and 2 < q[1] < SIZE - 2:
                cv2.line(img, ipoly([p])[0], ipoly([q])[0], g, 1, cv2.LINE_AA)
                _look("wall")
                for e in (p, q):
                    k = 4 * PX
                    cv2.line(img, (int(e[0] - k), int(e[1] + k)), (int(e[0] + k), int(e[1] - k)), g, 1, cv2.LINE_AA)
                mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                put_text(img, f"{rnd.uniform(3, 15):.2f}", (int(mid[0] - 12 * PX), int(mid[1] - 3 * PX)),
                            cv2.FONT_HERSHEY_PLAIN, 0.8 * PX, g, 1, cv2.LINE_AA)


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
    for kind, pp, _ in annotate(walls):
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
        cv2.line(layer, ipoly([pt(a0)])[0], ipoly([pt(a1)])[0], ink, 1, cv2.LINE_AA)
        for a in (a0, a1):
            c = pt(a)
            if tick == "slash":
                cv2.line(layer, (int(c[0] - q), int(c[1] + q)), (int(c[0] + q), int(c[1] - q)), ink, 1, cv2.LINE_AA)
            elif tick == "dot":
                cv2.circle(layer, ipoly([c])[0], max(1, int(1.6 * PX)), ink, -1, cv2.LINE_AA)
            elif tick == "bar":
                cv2.line(layer, ipoly([pt(a, -q)])[0], ipoly([pt(a, q)])[0], ink, 1, cv2.LINE_AA)
            else:
                sg = 1 if a == a0 else -1
                for sn in (-0.6, 0.6):
                    cv2.line(layer, ipoly([c])[0], ipoly([pt(a + sg * 2 * q, sn * q)])[0], ink, 1, cv2.LINE_AA)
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
        if (drawn & lab).any() or (img[drawn] < np.median(img[drawn]) - 40).mean() > 0.01:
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
        far = off + step * (len(tiers) - 1)
        for ti, ts in enumerate(tiers):
            n = off + step * ti
            over = rnd.uniform(3, 8) * PX if run_on else 0
            cv2.line(img, ipoly([pt(ts[0] - over, n)])[0], ipoly([pt(ts[-1] + over, n)])[0], ink, 1, cv2.LINE_AA)
            _look("wall")
            for a in ts:
                c = pt(a, n)
                if tick == "slash":
                    cv2.line(img, (int(c[0] - q), int(c[1] + q)), (int(c[0] + q), int(c[1] - q)), ink,
                             2 if PX > 1.3 else 1, cv2.LINE_AA)
                elif tick == "dot":
                    cv2.circle(img, ipoly([c])[0], max(1, int(1.6 * PX)), ink, -1, cv2.LINE_AA)
                elif tick == "bar":
                    cv2.line(img, ipoly([pt(a, n - q)])[0], ipoly([pt(a, n + q)])[0], ink, 1, cv2.LINE_AA)
                else:  # arrows both ways
                    for sg in (-1, 1):
                        for sn in (-0.6, 0.6):
                            cv2.line(img, ipoly([c])[0], ipoly([pt(a + sg * 2 * q, n + sn * q)])[0], ink, 1,
                                     cv2.LINE_AA)
                if ext and (ti == len(tiers) - 1 or a in (ts[0], ts[-1])):
                    g0 = face + rnd.uniform(2, 8) * PX
                    cv2.line(img, ipoly([pt(a, g0)])[0], ipoly([pt(a, n + 3 * PX)])[0], ink, 1,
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
                cv2.putText(t, txt, (1, th + 1), font, fsc, 0, 1, cv2.LINE_AA)
                t = np.maximum(cv2.rotate(t, cv2.ROTATE_90_COUNTERCLOCKWISE), ink).astype(np.uint8)
                x, y = int(base + out * n - 3 * PX - t.shape[1]), int(m - t.shape[0] / 2)
                if x >= 0 and y >= 0 and x + t.shape[1] < SIZE and y + t.shape[0] < SIZE:
                    reg = img[y:y + t.shape[0], x:x + t.shape[1]]
                    np.minimum(reg, t, out=reg)
        if rnd.random() < 0.35:  # axis lines with bubbles beyond the chains
            r = rnd.uniform(7, 12) * PX
            labels = "ABCDEFGH" if rnd.random() < 0.5 else "12345678"
            picked = [a for a in inner if rnd.random() < 0.7][:len(labels)]
            for i, a in enumerate(picked):
                e = far + rnd.uniform(8, 20) * PX
                p0, p1 = pt(a, face + rnd.uniform(2, 6) * PX), pt(a, e)
                if rnd.random() < 0.5:
                    _dashed(img, p0, p1, ink, 9 * PX, 3 * PX, rnd, dot=True)
                    _look("opening")
                else:
                    cv2.line(img, ipoly([p0])[0], ipoly([p1])[0], ink, 1, cv2.LINE_AA)
                    _look("wall")
                c = pt(a, e + r)
                cv2.circle(img, ipoly([c])[0], int(r), ink, 1, cv2.LINE_AA)
                (tw, th), _ = cv2.getTextSize(labels[i], font, fsc * 1.2, 1)
                cv2.putText(img, labels[i], (int(c[0] - tw / 2), int(c[1] + th / 2)), font, fsc * 1.2, ink, 1,
                            cv2.LINE_AA)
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
        cv2.line(img, ipoly([p0])[0], ipoly([p1])[0], ink, 1, cv2.LINE_AA)
        _look("wall")
        if rnd.random() < 0.5:
            cv2.circle(img, ipoly([p0])[0], max(1, int(1.5 * PX)), ink, -1, cv2.LINE_AA)
        notes = [" ".join(rnd.choice(NOTE_WORDS) for _ in range(rnd.randint(3, 7))) for _ in range(rnd.randint(1, 3))]
        sc = fsc * rnd.uniform(0.7, 1.0)
        tw = max(text_size(t, font, sc, 1)[0][0] for t in notes) + int(TEXT_SLANT * 12 * PX)
        th = text_size("Ag", font, sc, 1)[0][1] + 3 * PX
        x = int(p1[0] if dx > 0 else p1[0] - tw)
        cv2.line(img, ipoly([p1])[0], (int(p1[0] + (tw if dx > 0 else -tw)), int(p1[1])), ink, 1, cv2.LINE_AA)
        for i, t in enumerate(notes):
            put_text(img, t, (x, int(p1[1] - 3 * PX - (len(notes) - 1 - i) * th)), font, sc, ink, 1)


# ... annotation .........................................................................................

def sheet_scale(walls, rnd):
    """R28: the factor of the resample. The scales allowed by the sheet (short side in SHEET_SHORT, long side at most
    LONG_MAX) are cut to those that keep the plan's median wall thickness and median door width inside OBJ_PX; the
    factor is log-uniform in what is left. Where nothing is left the detail wins: the smallest factor that keeps
    the minimum, the long side still at most LONG_MAX"""
    sizes = {"wall": [], "door": []}
    for kind, pp, _ in annotate(walls):
        (_, _), (w, h), _ = cv2.minAreaRect(np.float32(pp).reshape(-1, 2))
        if kind == "wall":
            sizes["wall"].append(min(w, h))
        elif kind.startswith("door"):
            sizes["door"].append(max(w, h))
    cap = LONG_MAX / max(CW, CH)
    lo, hi = SHEET_SHORT[0] / min(CW, CH), min(SHEET_SHORT[1] / min(CW, CH), cap)
    for k, (a, b) in OBJ_PX.items():
        if sizes[k]:
            m = float(np.median(sizes[k]))
            lo, hi = max(lo, a / m), min(hi, b / m)
    if lo >= hi:
        return min(lo, cap)
    return math.exp(rnd.uniform(math.log(lo), math.log(hi)))


def _frame(wl):
    """-> (centre, unit axis, length with the extensions, thickness) of a wall"""
    u = np.float64(unit((wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1])))
    p0 = np.float64(wl.p0) - u * wl.e0
    L = wl.len + wl.e0 + wl.e1
    return p0 + u * L / 2, u, L, wl.t


def _inside(wl, pt):
    """pt inside the rectangle of wall wl (its extensions included)"""
    c, u, L, t = _frame(wl)
    d = np.float64(pt) - c
    return abs(d @ u) <= L / 2 and abs(d @ np.float64([-u[1], u[0]])) <= t / 2


def unglue(walls):
    """docs/adr/0006 R25: of two labelled parallel walls closer than CLOSET_CLEAR thicknesses of the thicker, face to
    face, along more than two thicknesses -- not on the two sides of a crossing wall -- the shorter one that is not an
    outer wall is left out with its openings; two outer walls stay. Pillars are left alone"""
    changed = True
    while changed:
        changed = False
        live = [w for w in walls if not w.pillar]
        fr = [_frame(w) for w in live]
        for i in range(len(live)):
            ci, ui, li, ti = fr[i]
            for j in range(i + 1, len(live)):
                cj, uj, lj, tj = fr[j]
                if abs(float(ui @ uj)) < 0.996:
                    continue
                n = np.float64([-ui[1], ui[0]])
                d = cj - ci
                along, off = float(d @ ui), float(d @ n)
                across = abs(off)
                t = max(ti, tj)
                if across < 0.5 * min(ti, tj):  # one line: pieces of a wall, a wall going on
                    continue
                s0, s1 = max(-li / 2, along - lj / 2), min(li / 2, along + lj / 2)
                if s1 - s0 <= 2 * t or across - (ti + tj) / 2 >= CLOSET_CLEAR * t:  # two thicknesses: no joint of two
                    continue
                mid = ci + n * (off / 2)  # the strip between them: across a crossing wall it is wall
                pts = [mid + ui * s for s in np.linspace(s0, s1, 12)]
                others = [w for w in walls if w is not live[i] and w is not live[j]]
                if sum(any(_inside(w, pt) for w in others) for pt in pts) > len(pts) / 2:
                    continue
                cand = [w for w in (live[i], live[j]) if not w.outer]
                if not cand:
                    continue
                walls.remove(min(cand, key=lambda w: w.len))
                changed = True
                break
            if changed:
                break


def clear_sweeps(walls):
    """docs/adr/0006 R31: a door whose box covers another wall beyond its own jambs (more than 4 px and a twentieth of
    the box) is not drawn -- its cut is taken back, the wall stays whole"""
    for wl in walls:
        keep = []
        for c in wl.cuts:
            a, b, kind, side, hinge = c
            if kind in ("window", "opening", "door-s", "empty"):
                keep.append(c)
                continue
            box = np.float32(door_geom(wl, a, b, kind, side, hinge)[0]).reshape(-1, 2)
            x0, y0 = np.floor(box.min(0)).astype(int) - 1
            x1, y1 = np.ceil(box.max(0)).astype(int) + 1
            w_, h_ = x1 - x0 + 1, y1 - y0 + 1
            off = np.float32([x0, y0])
            m_box = np.zeros((h_, w_), np.uint8)
            cv2.fillPoly(m_box, [np.round(box - off).astype(np.int32)], 1)
            own = np.zeros_like(m_box)
            cv2.fillPoly(own, [np.round(np.float32(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1)) - off).astype(np.int32)], 1)
            other = np.zeros_like(m_box)
            for o in walls:
                if o is not wl:
                    cv2.fillPoly(other, [np.round(np.float32(seg_rect(o.p0, o.p1, o.t, o.e0, o.e1)) - off).astype(np.int32)], 1)
            hit = int(((m_box > 0) & (other > 0) & (own == 0)).sum())
            if hit > max(4, 0.05 * int(m_box.sum())):
                continue
            keep.append(c)
        wl.cuts = keep


def annotate(walls):
    anns = []
    for wl in walls:
        fig = getattr(wl, "fig", {})
        pieces, s, ns = [], -wl.e0, None
        for a, b, *_ in wl.cuts:
            f = fig.get((a, b))  # R55: (side, edge, before, after, splayed)
            pieces.append((s, a, ns, (f[0], f[1], f[2], f[4]) if f and f[2] else None))
            s, ns = b, ((f[0], f[1], f[3], f[4]) if f and f[3] else None)
        pieces.append((s, wl.len + wl.e1, ns, None))
        for a, b, n0, n1 in pieces:
            if b - a > 3:
                anns.append(("wall", wall_piece(wl, a, b, n0, n1),
                             {"style": getattr(wl, "style", None), "pillar": wl.pillar,
                              "faint": getattr(wl, "faint", None)}))
        for a, b, kind, side, hinge in wl.cuts:
            if kind == "empty":  # an empty passage is not annotated -- but for the solid stroke at its edge (R56)
                if hinge in (6, 7):
                    n0, n1 = edge_band(wl, side, hinge)
                    anns.append(("wall", seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=n0, n1=n1),
                                 {"style": getattr(wl, "style", None), "pillar": False,
                                  "faint": getattr(wl, "faint", None)}))
                continue
            if kind == "window":  # R45: the band of its lines
                anns.append((kind, window_label(wl, a, b), None))
            elif kind == "door-s":  # R67: the snake's band, the whole gap while nothing is drawn yet
                sl = getattr(wl, "slide", {}).get((a, b))
                if sl is None:
                    anns.append((kind, seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b), None))
                else:
                    j0, j1, lo, hi = sl
                    anns.append((kind, seg_rect(wl.p0, wl.p1, wl.t, a=j0, b=j1, n0=max(-wl.t / 2, lo - WIN_MARGIN),
                                                n1=min(wl.t / 2, hi + WIN_MARGIN)), None))
            elif kind == "opening":  # the wall gap (R64)
                anns.append((kind, seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b), None))
            else:
                _, kp, _ = door_geom(wl, a, b, kind, side, hinge)
                poly = door_label(wl, a, b, kind, side, hinge)  # R57: as drawn, not the box
                if (a, b) in getattr(wl, "sill", ()):  # R46: the door says it carries a sill
                    kp = dict(kp, sill=True)
                # a bi-fold "door2" (hinge field 2) is annotated as "door-f"
                anns.append((cut_class(kind, hinge), poly, kp))
    return anns


def clip_ok(poly):
    p = np.array(poly)
    return (p >= 0).all() and (p[:, 0] <= CW - 1).all() and (p[:, 1] <= CH - 1).all()  # R27: inside the frame


def _one_plan(job):
    """plan i of the set of the given seed -> (image entry, labels without ids, tilted walls/windows). Every plan has
    its own random stream, seeded by (seed, i): the plans are drawn in any order and in any process, the set stays
    the same"""
    out, seed, i = job
    global PX, _DK, _CLUTTER, _GRAND, CW, CH, _HAIR
    rnd = random.Random(f"{seed}:{i}")
    if rnd.random() < P_SQUARE:  # R27
        CW = CH = SIZE
    else:
        short = int(round(SIZE / rnd.uniform(*ASPECT)))
        CW, CH = (SIZE, short) if rnd.random() < 0.5 else (short, SIZE)
    PX = rnd.uniform(1.0, SIZE / 640)
    dense = bool(P_DENSE) and rnd.random() < P_DENSE  # no random number drawn when off
    _DK = rnd.uniform(0.45, 0.7) if dense else 1.0
    if dense:
        PX = _DK  # the absolute sizes (furniture, pillars, text) shrink with the rooms
    _GRAND = not dense and rnd.random() < P_GRAND  # R26
    if _GRAND:
        PX = rnd.uniform(*GRAND_PX)
    _CLUTTER = bool(P_CLUTTER) and rnd.random() < P_CLUTTER  # no random number drawn when off
    while True:  # a plan sticking out of the image would be drawn but not annotated: draw another one
        poly, walls, rooms, _ = make_plan(rnd, dense)
        if P_GARAGE and rnd.random() < P_GARAGE:
            add_garage_front(walls, rnd)
        loggia = bool(P_LOGGIA) and rnd.random() < P_LOGGIA  # R56; no random number drawn when off
        if loggia:
            add_loggias(walls, rnd)
        place_openings(walls, rnd)
        if GAP_BALANCE:
            balance_empty(walls, rnd, edges=loggia)
        if P_HALL and rnd.random() < P_HALL:
            add_hall_passage(walls, poly, rnd)
        add_small_walls(walls, rooms, poly, rnd)
        unglue(walls)  # R25
        clear_sweeps(walls)  # R31
        if all(clip_ok(pp) for _, pp, _ in annotate(walls)):
            break
    # R28: any resolution -- the short side log-uniform in SHEET_SHORT, the long side at most LONG_MAX; R63: the
    # factor is drawn before the plan is drawn, a shrink widens the thin lines of the gaps
    f = sheet_scale(walls, rnd) if SHEET_SHORT else 1.0  # None: the drawing scale kept (the tests: its pixels)
    _HAIR = max(1, round(1 / f)) if f < 1 else 1
    img = render(walls, rooms, poly, rnd)[:CH, :CW]  # R27: the sheet cut to the frame
    W, H = max(1, int(round(CW * f))), max(1, int(round(CH * f)))
    fx, fy = W / CW, H / CH
    interp = rnd.choice([cv2.INTER_AREA, cv2.INTER_LINEAR, cv2.INTER_CUBIC] if f < 1 else
                        [cv2.INTER_LINEAR, cv2.INTER_CUBIC])
    img = cv2.resize(img, (W, H), interpolation=interp)
    fn = f"synth_{seed}_{i:05d}.png"
    cv2.imwrite(f"{out}/images/{fn}", img)
    entry = {"id": i, "file_name": fn, "width": W, "height": H, **({"tags": ["grand"]} if _GRAND else {}),
             "marks": _LOOK.get("pillar", 0)}  # R37: the unlabelled irregular pillars drawn (small_marks())
    # R45: the gaps drawn with the garage door's one line at a face (unlabelled), for tools/eval_garage.py
    garage = [[round(float(v), 2) for v in (np.array(seg_rect(wl.p0, wl.p1, wl.t, a=c[0], b=c[1]), np.float32)
                                            * np.array([fx, fy], np.float32)).reshape(-1)]
              for wl in walls for c in wl.cuts if c[2] == "empty" and c[4] in (2, 3)]
    if garage:
        entry["garage"] = garage
    if _OFFGAP:  # R65: the gap objects drawn unlabelled off the openings, for tools/audit_synth.py
        entry["offgap"] = [{"cls": c, "poly": [round(float(v), 2) for v in (r * np.array([fx, fy], np.float32)).reshape(-1)]}
                           for c, r in _OFFGAP]
    if _GLUED:  # R50, R51: the look-alikes glued to walls (unlabelled), for tools/eval_glued.py
        entry["glued"] = [{"cls": c, "poly": [round(float(v), 2) for v in (r * np.array([fx, fy], np.float32)).reshape(-1)]}
                          for c, r in _GLUED]
    anns, n_tilted = [], 0
    for kind, pp, kp in annotate(walls):
        if not clip_ok(pp):
            continue
        arr = np.array(pp, np.float32) * np.array([fx, fy], np.float32)  # R28: with the sheet's resolution
        arr = np.round(arr, 2).astype(np.float32)  # as written: the audit measures the stored polygon
        if cv2.contourArea(arr) < 4:  # R28: a sliver left by the resample is not labelled
            continue
        x, y, w, h = cv2.boundingRect(np.round(arr).astype(np.int32))
        a = {"image_id": i, "category_id": CATS.index(kind),
             "segmentation": [[round(float(v), 2) for v in arr.reshape(-1)]], "bbox": [x, y, w, h],
             "area": float(cv2.contourArea(arr)), "iscrowd": 0}
        if kind == "wall":
            a["style"] = kp["style"]
            if kp["pillar"]:  # R37: the audit balances the pillars against the marks
                a["pillar"] = True
            if kp["faint"]:  # R44: the kind of the faint pattern in a solid fill
                a["faint"] = kp["faint"]
        elif kp:
            kp = dict(kp)
            if kp.pop("sill", False):  # R46
                a["sill"] = True
            a["door_kp"] = {k: [[round(pt[0] * fx, 2), round(pt[1] * fy, 2)] for pt in v] for k, v in kp.items()}
        anns.append(a)
        ang = cv2.minAreaRect(arr)[2] % 90
        n_tilted += kind in ("wall", "window") and min(ang, 90 - ang) > 5
    return entry, anns, n_tilted


def generate(out, n, seed, preview=None, preview_n=24):
    """n plans into out. On a big set the plans are drawn by a pool of processes (one per core but two); a small one
    (the tests) is drawn here, in this process, where a test may have changed a constant. Both give the same set"""
    os.makedirs(f"{out}/images", exist_ok=True)
    coco = {"images": [], "annotations": [], "categories": [{"id": i, "name": c} for i, c in enumerate(CATS)]}
    n_tilted = 0
    for d, what, share in ((FURN_DIR, "real furniture pieces", P_FURN_STAMP), (NEG_DIR, "negative pieces", P_NEG)):
        if share and not os.path.isfile(os.path.join(d, "index.json")):
            print(f"warning: {d} is not there -- the set is drawn without the {what}, not by the recipe of docs/adr/0006")
    t0 = time.time()
    jobs = [(out, seed, i) for i in range(n)]
    workers = min(max(1, (os.cpu_count() or 1) - 2), n // PAR_MIN_PLANS)
    pool = multiprocessing.get_context("spawn").Pool(workers) if workers > 1 else None
    try:
        results = pool.imap(_one_plan, jobs, chunksize=4) if pool else map(_one_plan, jobs)
        for i, (entry, anns, tilted) in enumerate(results):
            coco["images"].append(entry)
            for a in anns:
                coco["annotations"].append({"id": len(coco["annotations"]), **a})
            n_tilted += tilted
            progress(i, n, t0, "plans")
    finally:
        if pool:
            pool.close()
            pool.join()
    json.dump(coco, open(f"{out}/instances_synth.json", "w"))
    print(f"{n} plans, {len(coco['annotations'])} objects ({n_tilted} tilted walls/windows) -> {out}")
    if preview:
        write_preview(out, coco, preview, preview_n)


COL = {"wall": (255, 120, 0), "window": (255, 0, 255), "door": (0, 200, 255), "door2": (0, 0, 255),
       "opening": (0, 200, 0), "door-s": (0, 160, 0), "door-f": (160, 0, 160)}


def write_preview(out, coco, pdir, k):
    """image | the same with filled annotations (class colours), door hinges as red dots"""
    os.makedirs(pdir, exist_ok=True)
    by = {}
    for a in coco["annotations"]:
        by.setdefault(a["image_id"], []).append(a)
    for im in coco["images"][:k]:
        g = cv2.imread(f"{out}/images/{im['file_name']}", cv2.IMREAD_COLOR)
        ov = g.copy()
        for a in by.get(im["id"], []):
            name = CATS[a["category_id"]]
            p = np.round(np.array(a["segmentation"][0]).reshape(-1, 2)).astype(np.int32)
            cv2.fillPoly(ov, [p], COL[name])
        mix = cv2.addWeighted(g, 0.4, ov, 0.6, 0)
        for a in by.get(im["id"], []):
            for h in a.get("door_kp", {}).get("hinge", []):
                cv2.circle(mix, (int(h[0]), int(h[1])), 3, (0, 0, 220), -1)
        cv2.imwrite(f"{pdir}/{os.path.splitext(im['file_name'])[0]}.jpg", np.hstack([g, mix]),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(f"preview: {min(k, len(coco['images']))} -> {pdir}")


def main():
    ap = argparse.ArgumentParser(description="synthetic floor plans by the rules and the recipe of docs/adr/0006; "
                                             "there is no rule or recipe parameter")
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=400)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--preview")
    ap.add_argument("--preview-n", type=int, default=24)
    a = ap.parse_args()
    generate(a.out, a.n, a.seed, a.preview, a.preview_n)


if __name__ == "__main__":
    main()
