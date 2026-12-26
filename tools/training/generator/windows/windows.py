"""
=== panedrone: part of the synthetic plan generator (tools/training/generator/common/synth_plans.py) -- the windows: the look of a plan's windows, their lines reckoned at the network's input before anything is drawn, the drawing, the label, pale and mush windows; and what stands at a window and is none (balconies, a line along the face, the pieces).

Not a module of its own: tools/training/generator/common/synth_plans.py runs every part of tools/training/generator/ in its own namespace, in the order of
its PARTS, so the parts see one another's names as the single file did, and `synth_plans.NAME` is what each of them
sees. What is drawn and how often is decided by docs/specs/simulator/spec_simulator_windows_from_pictures.md; every constant here
mirrors a number of that spec (its recipe, its Details), and nothing is drawn by a number the spec does not give:
what the spec leaves open follows from the lines as reckoned (their width, their step, the band).

How a window comes to be ("One look a plan, reckoned before it is drawn"):
  window_look()   the look of the plan's windows, thrown once; no dice after it
  window_band()   whether a wall holds the look at the sheet's scale, and the band its lines take; None: no window
  plan_windows()  before anything is drawn: every window gap its band, the gaps that cannot hold the look dropped
  draw_window()   the lines of _reckon(), drawn as reckoned; nothing measured after, nothing drawn again
  window_label()  the label, from the band and what the drawing recorded (a sill box, a sunk frame)
"""
# flake8: noqa: F821

# ... the recipe: the look of a plan's windows ("window types (R45)") ......................................
WIN_TYPES = (1, 2, 3, 4, 5)  # 1 the faces and a middle that differs (the bar: ~~type 3 since 2026-12-21~~, back
# in type 1 the same day, the author; labelled face to face), 2 two lines at the faces, 3 lines flush with the
# gap or a band between the faces drawn across it, 4 a band sunk into the gap, 5 a cluster between the faces drawn
# across it (spec_simulator_windows_from_pictures, back on 2026-12-20) ...
WIN_TYPES_W = (0.10, 0.3, 0.4, 0.15, 0.05)  # ... the plans of each look; the cluster (the key 5) is type 1 with a
# cluster for its middle since 2026-12-20 (the author: "type five moved into type one", the exotic drawn less): type 1
# 0.15 -- its bar and knots 0.10, its cluster 0.05 --, type 2 0.3, type 3 0.4, type 4 0.15 (the shares not from the
# author); ~~0.2 each~~ (2026-12-20, "every type equally"), was 0.08, 0.05, 0.44, 0.43
WIN5_LINES_W = (0.5, 0.5)  # type 5: a cluster of 3 or 4 lines (the author, 2026-12-20: its outline and the glass inside;
# ~~2 or 3 in 0.7, 0.3~~ -- two lines are no cluster and teach the network harm, spec_simulator_harmful; the halves not
# from the author)
P_WIN5_MUSH = 0.0  # ~~0.5~~ (2026-12-22, the author: no forced grey fill in a window at all) # ... made mush in any wall, this share of the clusters of a plan (the author, 2026-12-20: "mush always
# mixed in"; the share not from the author)
WIN5_STEP = 3.0  # ... from line to line at most at the network's input: two plainly separate lines are never a cluster
WIN5_PAPER = 0.4  # ... the cluster this share of its wall's thickness wide at most: much thinner than a thick wall
P_WIN5_BOSS = 0.5  # ... frame blocks at its ends by the reveals (R06, G24, G02; the author, 2026-12-20: back for type 5)
P_WIN_JOINTS = 0.0  # ~~0.5~~ (the author, 2026-12-24: "stop drawing these grilles as brushes -- ours is to draw
# single windows with no fancies; the inference, meeting such a grille in reality, decides whether to label it")
# types 3 and 4: joints across the window (R18, R42, A24, R24, G26; A17, A18, R03, R13; the author,
# 2026-12-20) in this share of their plans, ~~cutting it into sections, each labelled on its own~~ (the author,
# 2026-12-21: "the sections inside a span do not work, always label the whole span as one section") ...
WIN_JOINTS = (1, 3)  # ... this many a window, at random places: sections of any widths ...
WIN_JOINT_JITTER = 0.1  # ... the sections about equal: each within this share of the mean ...
WIN_JOINT_KINDS = ("line", "ticks")  # ... type 3: a line across face to face (R18, R42), short ticks across the inner
# lines (A24, R24), one kind a plan; none in type 4 (the author, 2026-12-20)
P_WIN3_SQ = 1 / 3  # type 3: small squares on its inner lines, never touching the two outer ones -- no joint, no
# section (the author, 2026-12-20, his crop) -- in this share of its plans ...
WIN3_SQ_STEP = (1.5, 2.5)  # ... about this many wall thicknesses apart along a section, one a plan ...
WIN3_SQ_MIN = 16.0  # ... and this many px at the network's input at least (a thin wall: the author's crop, four
# squares along a window some seventy px long)
P_WIN5_GLASS = 0.5  # ... grey glass between its lines (R06, G24, G02; the author, 2026-12-20: at random) ...
WIN5_GLASS = (0.35, 0.7)  # ... its tone this share of the way from the lines' ink to the paper
# ~~P_WIN5_POST = 0.5: posts across it, outlined boxes as long as the cluster is wide (A20, A19, G02), WIN5_POSTS (1, 4)~~
# (the author, 2026-12-21: a joint drawn like a pier of the wall is not drawn -- nothing inside a span may look like a
# wall brush; we pretend not to know of such windows)
WIN1_MID_W = (1.0, 0.0, 0.0)  # type 1: the middle a bar (R01, R15; back 2026-12-20, ~~not drawn since 2026-12-10~~), ~~a
# hair line with knots~~ (out 2026-12-20, ~~0.33, 0.67~~: the author -- its lines equal, it is type 3 with its dots,
# A9 moved there), ~~a dashed line~~ (out: the author, 2026-12-18)
P_WIN1_KENDS = 0.0  # ... of those with knots, the knots at the ends only, by the reveals (A6); else along the line (A9);
# ~~0.5~~ 0 since 2026-12-20: A6 moved to type 3 (the author: no plain cluster in its middle), the look left with no crop
WIN1_BAR = 2.0  # ... the bar this many of the window's line widths thick (the author, 2026-12-21: "do not draw
# wall-like middle lines" -- thicker and darker than the faces, never a wall brush; ~~1 / 3 of the wall's thickness,
# R01, R15: "about a third"~~)
WIN1_BAR_SQ = 3.0  # ... its squares this many of its widths (the author, 2026-12-21, his crop: small knots)
WIN_DASH = (0.6, 0.3)  # type 1: a dash and the gap after it, shares of the thickness (G14)
WIN3_LINES_W = (0.56, 0.33, 0.11)  # type 3: 3, 4 or 5 ~~equal~~ lines
# type 3's step (the author, 2026-12-23, his crops of a narrow window and of a toilet's): always in its frame, the two
# faces drawn across the gap; the middle line no line but a step -- one half of the gap by a third of the wall from
# one face, the other half by a third from the other, a small dark square where they meet across, a block of the
# same at each jamb between its half and the face it keeps to ...
WIN3_STEP = False  # docs/adr/0071 (the author, 2026-12-25): the step off -- one label over the whole step is wrong,
# the step is two windows (P_WIN_PAIR); the code kept
WIN3_STEP_LEN = (lambda door: door, lambda door: 2 * door)  # ... the gap one of two lengths, of the plan's one single
# door's (_DOOR_W): one door, two doors -- no other window of the plan ...
WIN3_STEP_T_MAX = 12  # ... and never in a thick wall: this many px at the network's input at most (not the author's
# number: the walls of his crops thin, the thick outer walls of P_THICK from 14 px up)
WIN3_SPREAD_MIN = 0.5  # type 3 flush: the paper between its lines at random, one draw a plan (the author, 2026-12-21:
# "full random of the distances between the inner lines, but no clusters") -- each step this share of the even step
# at least, so that no two lines press together into a cluster
WIN4_LINES_W = (0.65, 0.35)  # the band look: a band of 2 or 3 lines ...
WIN_INSET_W = (0.2, 0.6)  # ... this share of the thickness wide, never past the room between the faces ...
P_WIN_TO_FACE = 0.4  # ... pressed to a face in this share of the plans, else anywhere between the faces ...
WIN_FACE_MIN = (5.0, 0.2)  # ... a pressed band this wide at least: px at the network's input, share of the thickness ...
P_WIN_RIMS = 0.75  # ... the faces drawn across the gap in this share of the plans (type 3; without them type 4)
P_WIN_ENDS = 0.5  # types 3 and 4, and type 2's box of a thin wall (2026-12-21): lines across the ends
WIN_SUNK_BAND = False  # off again (the author, 2026-12-23: the back of 2026-12-22 was a crutch) -- ~~True, back (the author, 2026-12-22: a band in the middle of a 40 px wall, nothing at the faces, read as
# a slider in a vertical wall, as a window turned)~~ -- ~~False, SUSPENDED (the author, 2026-12-21)~~: a band sunk into the gap with nothing across at the faces
# (type 1 and type 2, a sunk band; the looks t4_* without _rims) not drawn at all -- "we pretend we never guessed at such
# madness"; the band with the faces drawn across it (type 3) and a frame sunk into the wall ends (R66) stay
P_WIN_BOSS = 0.0  # the band look: frame blocks at the ends of the band ... (0.3 before; out, the author, 2026-12-18: blocks by the wall ends merge with the wall)
WIN_BOSS_HOLLOW = 0.5  # ... outlined boxes, paper inside, in this share of those plans
P_WIN3_UNEVEN = 0.07  # type 3 with the wide paper at the faces (A25, G50): this share of its plans ...
WIN3_INNER_W = (0.5, 0.5)  # ... 2 or 3 inner lines ...
WIN3_GAP = (2.0, 3.0)  # ... the paper at each face this many of their steps wide
WIN4_EQUAL = 1.5  # a band between drawn faces whose lines, the faces included, stand within this of each other: equal lines flush
P_WIN3_WIDE = 0.5  # "windows wider than their thin wall" (R22, G63): plans of type 3 whose thin walls take ...
WIN3_WIDE_T = (1.5, 2.2)  # ... a box this many thicknesses wide, out past both faces alike
P_WIN_SUNK = 0.15  # "windows sunk into the wall" (R66): band plans whose frame runs into the wall ends ...
WIN_SUNK_DEPTH = (0.5, 1.0)  # ... this share of the thickness into each
P_WIN_SILL = 0.2  # "a sill off a face" (R45): band plans with the faces drawn, a box of hair lines off the face ...
WIN_SILL_DEPTH = (0.2, 0.6)  # ... this share of the thickness deep ...
WIN_SILL_OVER = 0.3  # ... past each jamb by up to this share of the thickness
WIN_THICK_T = 10  # "type 1's middle bar and knots" (R75): the knotted line in walls this many px thick at the network's input ...
WIN_THICK_KNOT_STEP = (1.5, 2.5)  # ... its knots: equal sections this many wall thicknesses long

# ... the recipe: the lines against their wall, the paper and the network's input ...........................
WIN_EDGES_T = 4.0  # "window lines against their wall and paper": a window only in a wall this many px thick at least ...
WIN_BG_OVER = 95  # ~~120~~ (the author, 2026-12-24: a line of 160 is well seen on white) ... its lines this many levels
# under the paper of the gap at least, as drawn ...
WIN_LIGHT_OVER = 40  # Details, "the whole opening lighter than the wall": its light part this many levels over the wall's
WIN_MIN_T = 1.0  # ... its gap this many thicknesses of its own wall long at least, a square (the author, 2026-12-24;
# ~~2.0~~: 13% of the 3216 real windows are under 2, 7% under 1.5, in thick walls down to 1.0) ...
WIN_STEP = 2  # ... the lines this many hair widths apart (one of paper between) ...
HAIR_SEEN = 0.9  # ... a hair this many px at the network's input at least
WIN2_PAPER_MAX = 15.0  # type 2: the paper between its two lines this many px at the network's input at most -- the widest
# of 527 real windows of two lines, in walls up to 23 px (the author, 2026-12-22: measured on the real drawings, a
# picture over 1024 shrunk to 1024); a wall that leaves more holds no type 2
WIN3_PAPER_MAX = 17.0  # three lines (type 3, t3_k3, t3_k3_free): the paper between neighbours this many px at most --
# the widest of 683 real windows of three lines, in walls up to 35 px (the author, 2026-12-22, as above)
WIN_GAP_MAX = 3.0  # "the paper between a window's lines" (docs/adr/0026): at most this many times its thickest line;
# not for the three symmetric lines of type 3 (the author, 2026-12-22: hairs, the paper as wide as the wall leaves)
WIN_THIN_T = 6.0  # "windows by the thickness of their wall": a wall under this many px at the network's input is thin ...
P_WIN_THIN = 0.08  # ... of the windows placed there this share is kept ...
_NET_LONG = 0.0  # the picture's long side at the network's input, set by _one_plan() before the walls (WINDOW_TABLES)


WIN_STEP_NET = 2.0  # ... the lines this many px from line to line at the network's input at least, on its pixels ...
WIN_STEP_NET_FREE = 3.0  # ... and this many where they stand on no grid of pixels: two px of paper that stay white
# between hair lines smeared over two pixels each, as in every picture of the spec (the author, 2026-12-17,
# docs/adr/0040: at 2.0 the one px of paper was greyed to 145 by the lines, a window drawn as a dark bar; a mush window
# keeps WIN_STEP_NET, grey through by its own rule, M02)
WIN_BAND_MIN = 3.0  # Details: a narrow band is this many px wide at least (two lines pressed together read as one)
WIN_PAPER_TONE = 255.0  # "the background of a window": the sheet's paper from face to face
WIN_INK_TONES = (0.0, 32.0, 64.0, 96.0, 128.0, 160.0)  # "the windows' lines against their wall (R78)": the tone of a
# plan's window lines, one of six alike by the coin, 160 the lightest (the author, 2026-12-24: "160 is well seen on
# white, the most; a step of 32 from 0 to 160"; ~~0, 60, 120~~; ~~one of ten offsets a plan over the darkest
# of a solid / a grey wall, WIN_INK_SOLID -20..145, WIN_INK_GREY -30..105~~)
P_WIN_PALE = 0.0  # ~~0.15~~ (the author, 2026-12-24: no line lighter than 120, WIN_INK_TONES) "pale windows": plans whose
# windows, every one, are pale ...
WIN_PALE_UNDER = (90.0, 120.0)  # ~~(40.0, 80.0)~~ ... their lines this many levels under the paper of the gap, one
# depth a plan (the author, 2026-12-22: 90-120; at 40-80 after the blur of the sheet 38 of 141 windows' lines stood
# under WIN_LINES_SEEN, at 90 14, at 120 8 -- as many as the plain windows) ...
WIN_LINES_SEEN = 38.0  # ... and at the network's input never less (a hair line thinner than a px is greyed by its
# share): the palest real windows whose lines are still seen (the 47 windows of the real test set, 2026-12-22: under
# ~38 levels between a line and the paper by it the window is a flat grey band; the author: "the sign of a window is
# its structure")
WIN_MUSH_TIGHT = 1.0  # "mush windows" (the author, 2026-12-20: not thrown, made): a window of type 3 or 5 in a grey
# wall whose lines stand so close that this many px of paper at the network's input or less is left between two of
# them -- ~~P_WIN_MUSH 0.5 of the plans with grey walls, P_WIN_MUSH_SOLID 0.1 with black walls alone~~ ...
WIN_MUSH_POW = 2.0  # ... the degree a plan, 0 light to 1 heavy: a uniform to this power ...
WIN_MUSH_BLUR = (0.3, 1.2)  # ... the strip blurred by this many px at the network's input, by the degree ...
WIN_MUSH_LINES = (90.0, 20.0)  # ... its lines this many levels under the paper between them after the blur ...
WIN_MUSH_WAY = (0.2, 0.85)  # ... the gap this share of the way from its walls' fill to the tone round it ...
WIN_MUSH_WAY_SOLID = (0.6, 0.85)  # ... by black walls ...
WIN_MUSH_RING = 4  # ... the tone round it: the median of a ring this many px wide ...
WIN_MUSH_ROUND = 20  # ... the wall left out: this many levels over its fill at least

# ... the recipe: where windows stand (read by the plan: tools/training/generator/common/plan.py, order.py) ..........................
WIN_MAX_T = ((5.0, 23.4), (7.0, 18.4), (9.0, 13.1), (11.5, 12.1), (15.0, 8.7), (19.5, 6.9), (30.0, 5.1))  # "window
# lengths (R84)", the author, 2026-12-24: a window from one thickness of its own wall (a square) up to the most for that
# thickness, even between, no table of shares -- the most the 95th percentile of the 3216 real windows (their labels'
# boxes, px at the network's input): its own wall px -> thicknesses, straight between, the ends kept past them
WIN_LEN_T = (2.0, 2.4, 3.1, 3.7, 4.2, 4.7, 5.3, 5.9, 8.0, 10.0, 20.0)  # ~~"window lengths (R84)": the real deciles,
# thicknesses~~ (the author, 2026-12-24: WIN_MAX_T), kept for the record
P_WIN_ROW = 0.4  # "rows of small windows (R86)": of the windows followed by a pier, those that go on to a row ...
WIN_ROW_N = (3, 4)  # ... of this many windows
PIER_WIN = 0.5  # "piers between windows (R69)": the windows followed by a short pier and another window ...
PIER_WIN_LEN = (0.5, 3.0)  # ... the pier this many thicknesses long
P_WIN_POSTS = 0.4  # "windows through posts": of the windows followed by a pier, a row through posts instead ...
WIN_POSTS_N = (2, 4)  # ... of this many windows of one length ...
WIN_POST_LEN = (0.4, 1.2)  # ... the posts this many thicknesses long ...
WIN_POST_MIN = 4.0  # ... and this many px at least
P_WIN_FLUSH = 0.25  # "windows with ends of their own (R52)": windows of the outer walls flush with a joint at one end ...
P_WIN_DOOR = 0.15  # ... with a balcony door on one side ...
WIN_DOOR_POST = (0.15, 0.6)  # ... through a post of this many thicknesses

# ... the recipe: what stands at a window and is none ...........................................................
P_WIN_BALCONY = 0.3  # "balconies (R47)": plans with balcony outlines off the outer face ...
BALCONY_GAPS = 0.5  # ... at this share of the windows and doors of their outer walls ...
P_BALCONY_CROSS = 0.5  # ... a cross in this share of them ...
P_BALCONY_DOUBLE = 0.5  # ... a double outline in this share
P_FACE_LINE = 0.3  # "a line along the outer face (R69)": plans with it ...
FACE_LINE_WALLS = (1, 2)  # ... on this many outer walls with two windows or more
P_SIDELIGHT = 0.3  # the doors' spec: outer doors with narrow windows right next to them
P_AT_WIN = 1.0  # the furniture's spec, "anything right against a window" (R53): plans whose windows have no zone ...
AT_WIN_OUT = 0.3  # ... this share of the windows of the outer walls a piece pressed to the outer face ...
AT_WIN_OUT_ALONG = (0.6, 1.4)  # ... this many window lengths long ...
AT_WIN_SMALL = 0.045  # ... a window this share of the sheet long or shorter is small ...
AT_WIN_TOILET = 0.6  # ... this share of the small ones a toilet right against it, inside ...
AT_WIN_TOILET_BIG = 0.2  # ... and this share of the larger ones
AT_WIN_KINDS = ["table", "sofa", "armchair", "plant", "counter", "stairs", "coffee", "rug", "bin", "desk"]
AT_WIN_FLUSH = 0.3  # ... besides (the author, 2026-12-17): of the windows of the outer walls, on each side apart, inside
# and outside, this share a piece of any furniture right against the face, no paper between ...
AT_WIN_FLUSH_ALONG = (0.9, 1.4)  # ... this many window lengths long ...
AT_WIN_CLOSET = 0.25  # ... and of the windows, inside, this share built-in cabinets in a row along the face, a few px
# off it (ADR 0063, the author's drawing: a column of cabinets by the window, 2026-12-24; not the author's number) ...
AT_WIN_CLOSET_ALONG = (1.0, 1.6)  # ... this many window lengths long ...
AT_WIN_CLOSET_DEPTH = (0.35, 0.8)  # ... this many of the plan's single doors deep
AT_WIN_FLUSH_TRIES = 8  # ... thrown again, a new piece, length and place, this many times at most where it finds no room

# ... not the windows' own: read by the doors (tools/training/generator/doors/doors.py) ......................................................
WIN_MARGIN = 1.0  # the sliding doors' label: px past its lines
INK_CONTRAST = 60  # R62: a labelled line in a door's gap this many levels darker than the paper under it

# ... the sheet's scale, set by _one_plan() before each drawing (tools/training/generator/common/stand.py: its fresh state) .....................
_NET_CAP = 0.0  # the factor that brings the sheet's long side to the network's input
_GX = _GY = 0.0  # drawing px -> px at the network's input along x and y; 0: no grid (a turned sheet, a big one)
_TSCALE = 1.0  # the factor from the drawing to the network's input
_PALE_SHARE = 0.0  # 1.0: the plan's windows are pale


def hair_of(f):
    """R63, R81: the width of a hair line in drawing px for a sheet factor f -- the least whole number that is
    HAIR_SEEN px at the network's input"""
    return _hair(win_net(f))


def _hair(g):
    """a hair line in drawing px where the drawing comes to the network's input by the factor g"""
    return max(1, math.ceil(HAIR_SEEN / g - 1e-9)) if g < 1 else 1


def win_net(f):
    """the factor from the drawing to the network's input at the sheet's factor f (a big sheet shrunk to it, a small
    one as it is)"""
    return min(f, _NET_CAP) if _NET_CAP else f


def pale_wall(t):
    """pale windows: whether the plan draws its windows pale -- every window of a pale plan, whatever its wall (t)"""
    return _PALE_SHARE > 0.0


# ... the look of a plan ..........................................................................................

def window_look(rnd, want=None):
    """"One look a plan", 1: the look of the plan's windows, thrown once -- the type, the number of lines, the band, the
    frame, the sill, the joints, how pale its lines are if the plan is pale. Every window of the plan is drawn by it and
    no dice are thrown after it. Keys: type; k (lines: of the gap, of the band, of the inner group); thick, knots, dash
    (type 1's middle), knot (its sections, thicknesses); uneven, r (type 3 with the wide paper at the faces: the paper
    in inner steps); wide (the box of a thin wall, thicknesses); inset, face, rims (the band: its share of the
    thickness, where between the faces -1..1, the faces across the gap); ends; boss, bhollow (frame blocks, outlined);
    sunk, sunk_d (the frame into the wall ends, share of the thickness); sill, sill_d, sill_over (the sill box off
    the face its band stands at: its depth and how far past the jambs, shares of the thickness); pale (levels under the paper, where the plan is pale); ink (R78: which of
    the offsets of its lines over the darkest of their wall); balcony.
    want: a look of the table of window looks (tools/training/generator/windows/window_brushes.py: its fixed keys, and its continuous key with
    the range to throw it in) -- the type and its lines taken from it, the plan's other dice thrown as always; None:
    everything thrown (the same dice, in the same order, as before the table)"""
    if want is None:  # the author's four types a quarter each, within a type every brush alike (2026-12-21,
        # WB.weights(); ~~every brush of the table alike~~, ~~the types by WIN_TYPES_W~~)
        looks = _table()[0]
        groups = sorted({WB.author_type(n) for n in looks})
        g = rnd.choice(groups)
        want = looks[rnd.choice(sorted(n for n in looks if WB.author_type(n) == g))]
    fixed, ckey, rng = want
    typ = fixed["type"]
    look = {"type": typ, "k": 3, "inset": None, "face": 0, "rims": True, "ends": False, "boss": False,
            "bhollow": False, "sill": False, "sill_d": 0.0, "sill_over": 0.0, "sunk": False, "sunk_d": 0.0,
            "thick": False, "knots": False, "dash": False, "knot": 0.0, "wide": 0.0,
            "pale": rnd.uniform(*WIN_PALE_UNDER), "balcony": rnd.random() < P_WIN_BALCONY,  # R47
            "ink": rnd.randrange(len(win_inks()))}  # R78: which of the tones (2026-12-24)
    if typ == 1:  # the faces and a middle of another make: a dark bar (R01, R15), a hair line with knots along it (A9)
        # or at its ends (A6) (spec_simulator_windows_from_pictures, 2026-12-20)
        mid = ("knots" if fixed["knots"] else "bar" if fixed["thick"] else "dash") if want else rnd.choices(
            ("bar", "knots", "dash"), WIN1_MID_W)[0]
        look.update(thick=mid in ("knots", "bar"), knots=mid == "knots", dash=mid == "dash")
        if mid == "bar":  # type 1 (~~type 3~~ 2026-12-21, back the same day): type 3's small squares on the bar
            # too (the author, his crop of a bar with knots along it), the same share and sizes
            look["sq"] = rnd.uniform(*WIN3_SQ_STEP) if rnd.random() < P_WIN3_SQ else 0.0
            look["sqk"] = rnd.random() ** 2
        if mid == "knots":
            look["knot"] = rnd.uniform(*WIN_THICK_KNOT_STEP)
            look["kends"] = fixed.get("kends", False) if want else rnd.random() < P_WIN1_KENDS
    elif typ == 2:  # the two faces alone
        look["k"] = 2
        if ckey == "wide":  # in a thin wall a box wider than it, out past both faces alike or past one alone, either
            # (the author, 2026-12-21)
            look["wide"] = rnd.uniform(*rng)
            look["wside"] = rnd.choice((-1, 1)) if fixed.get("wside") else 0
            look["ends"] = rnd.random() < P_WIN_ENDS  # the box closed by a frame: a line across at each end (the
            # author, 2026-12-21, his crop)
    elif typ == 3 and (fixed.get("uneven") if want else rnd.random() < P_WIN3_UNEVEN):  # the faces and an inner
        # group, wide paper at each face
        look.update(k=fixed["k"] if want else rnd.choices((2, 3), WIN3_INNER_W)[0],
                    r=rnd.uniform(*(rng if want else WIN3_GAP)), inset=0.0, uneven=True)
    elif typ == 3:  # equal lines, flush
        look["k"] = fixed["k"] if want else rnd.choices((3, 4, 5), WIN3_LINES_W)[0]
        if (ckey == "wide") if want else rnd.random() < P_WIN3_WIDE:  # R22, G63: in a thin wall a box wider than it
            look["wide"] = rnd.uniform(*(rng if want else WIN3_WIDE_T))
    elif typ == 5:  # a cluster in the middle, the faces drawn across the gap; a sill box off a face may stand there
        look.update(k=fixed["k"] if want else rnd.choices((3, 4), WIN5_LINES_W)[0], rims=True, inset=0.0,
                    face=rnd.uniform(-1.0, 1.0))  # anywhere between the faces (the author, 2026-12-20: not bound to the middle)
        look["boss"] = rnd.random() < P_WIN5_BOSS
        look["bhollow"] = look["boss"] and rnd.random() < WIN_BOSS_HOLLOW
        look["glass"] = rnd.uniform(*WIN5_GLASS) if rnd.random() < P_WIN5_GLASS else 0.0
        if rnd.random() < P_WIN_SILL:  # R45: the sill box, outside the label
            look.update(sill=True, sill_d=rnd.uniform(*WIN_SILL_DEPTH), sill_over=rnd.uniform(0.0, WIN_SILL_OVER))
    else:  # a band narrower than the wall
        look["k"] = fixed["k"] if want else rnd.choices((2, 3), WIN4_LINES_W)[0]
        look["inset"] = rnd.uniform(*(rng if want else WIN_INSET_W))
        pressed = fixed["face"] != 0 if want else rnd.random() < P_WIN_TO_FACE
        look["face"] = rnd.choice([-1, 1]) if pressed else rnd.uniform(-1.0, 1.0)
        look["rims"] = fixed["rims"] if want else rnd.random() < P_WIN_RIMS
        look["boss"] = rnd.random() < P_WIN_BOSS or bool(fixed.get("boss")) and P_WIN_BOSS > 0  # the table's band in the middle: blocks
        look["bhollow"] = look["boss"] and rnd.random() < WIN_BOSS_HOLLOW
        if look["rims"] and not look["boss"]:  # the faces go on, no frame of its own: pressed, the mirror of type 3 broken
            look["face"] = rnd.choice([-1, 1])
        if look["rims"] and rnd.random() < P_WIN_SILL:  # R45: the sill box
            look.update(sill=True, sill_d=rnd.uniform(*WIN_SILL_DEPTH), sill_over=rnd.uniform(0.0, WIN_SILL_OVER))
        if rnd.random() < P_WIN_SUNK:  # R66
            look.update(sunk=True, sunk_d=rnd.uniform(*WIN_SUNK_DEPTH))
    if typ in (3, 4):
        look["ends"] = rnd.random() < P_WIN_ENDS
        # joints across the window, sections each labelled (the author, 2026-12-20; ADR 0035 had withdrawn R48)
        look["joints"] = rnd.randint(*WIN_JOINTS) if rnd.random() < P_WIN_JOINTS else 0
        if typ == 4 and not look["rims"]:  # the author, 2026-12-20: no joints in a sunk band (type 4) -- a post there
            look["joints"] = 0  # breaks the pitch, none of the crops of the table has it
        look["jkind"] = rnd.choice(WIN_JOINT_KINDS)
        if typ == 3:  # small squares on the inner lines (the author, 2026-12-20)
            look["sq"] = rnd.uniform(*WIN3_SQ_STEP) if rnd.random() < P_WIN3_SQ else 0.0
            look["sqk"] = rnd.random() ** 2  # their size, 0 a dot three line widths on the middle of the inner lines to
            # 1 the largest (a px of paper left to the outer lines), the small more often (the author, 2026-12-20)
            if fixed.get("step"):  # the step (2026-12-23): its frame and its own marks alone
                look.update(step=True, ends=False, joints=0, sq=0.0, flip=rnd.random() < 0.5)
            elif not look.get("uneven") and (look["k"] != 3 or fixed.get("free") or not want):  # the steps between
                # the lines at random, no cluster (the author, 2026-12-21); three lines symmetric, the middle on the
                # axis (his type 3, 2026-12-21), but for t3_k3_free (his type 4)
                look["spread"] = spread3(rnd, look["k"])
    if WIN_COLUMNS:  # the plan's real drawing whose window columns it takes (docs/adr/0069), and whether the plan's
        # windows take them or the formulas (P_WIN_BRUSH)
        look["cols"] = rnd.randrange(len(win_columns()))
        look["brush"] = rnd.random() < P_WIN_BRUSH
    return look


import window_brushes as WB  # docs/adr/0043: the window looks each wall holds, reckoned at design time
_WB_TABLE = WB.load()

WIN_COLUMNS = True  # docs/adr/0069 (the author, 2026-12-25): a window drawn by a column of pixels across a real
# window, stretched along the gap -- tools/training/generator/windows/window_columns.json: the windows of the real train and val
# drawings and of the author's two of 2026-12-25, one list a drawing, each column the rows face to face at the
# network's input; those darker than their wall's fill and those of grey fill with lines at the faces only left out
# (spec_simulator_windows_from_pictures, "The brush"); a plan takes one drawing, each window the column nearest to its
# wall's thickness
_COLS = []
P_WIN_PAIR = 0.15  # docs/adr/0069, the author's crop of 2026-12-25: of the windows drawn by the brush, this share a pair
# of windows end to end, each its own label: three lines, the middle one by a face -- by one face in the one, the other
# in the other --, a black square at each end of each from the middle line to its face, inside the window ...
WIN_PAIR_SPLIT = (0.35, 0.65)  # ... the two meeting at this share of the gap ...
WIN_PAIR_T_MIN = 6.0  # ... in a wall this many px thick at the input at least (three lines and paper between them) ...
WIN_PAIR_MID = 0.28  # ... the middle line this share of the thickness off its face
P_WIN_BRUSH = 0.5  # docs/adr/0069 (the author, 2026-12-25: "for the walls we kept the formulas, 50 to 50; for the
# windows the same"): of the plans, this share draw their windows by the real profiles, the rest by the formulas
WIN_END_MAX = 0.4  # ... the two ends of a window no more than this share of its gap (the author: no slits) ...
WIN_MID_MIN = 1.0  # ... and the middle between ends and joints this many thicknesses long at least
WIN_COL_TOL = 0.25  # a window of the plan's drawing within this share of the gap's thickness (1 px at least), else
# one of another drawing


def win_columns():
    """-> the columns of window_columns.json, one list a drawing (read once)"""
    if not _COLS:
        import json as _json
        with open(os.path.join(os.path.dirname(os.path.abspath(WB.__file__)), "window_columns.json"),
                  encoding="utf-8") as fh:
            _COLS.extend(_json.load(fh))
    return _COLS


def _rows(c, n):
    """the column c made n rows long, each row the mean of the old over its span"""
    c = np.float64(c)
    edges = np.linspace(0.0, len(c), n + 1)
    cum = np.concatenate([[0.0], np.cumsum(c)])
    at = np.interp(edges, np.arange(len(c) + 1), cum)
    return list((at[1:] - at[:-1]) / (edges[1:] - edges[:-1]))


def _patch(p, n, k):
    """a patch (along, each a column of rows) made n rows long and its length along scaled by k, whole px"""
    w = max(1, int(round(len(p) * k)))
    return [_rows(p[min(len(p) - 1, int(i * len(p) / w))], n) for i in range(w)]


def win_brush(look, T, L, rnd):
    """-> the plan's brush (look["cols"]) for a gap T px thick and L px long at the network's input: (the middle
    column, [(from, to, patch)] the ends at the jambs and the joints, px along from the first jamb) -- a window of
    the plan's drawing of the thickness nearest to the gap's, its rows made T long, its ends and joints scaled alike; an end
    no longer than the wall is thick, the two no more than WIN_END_MAX of the gap, every stretch of the middle between
    them WIN_MID_MIN thicknesses long at least, else drawn without them (never a slit)"""
    ws = win_columns()[look.get("cols", 0) % len(win_columns())]
    tol = max(1.0, WIN_COL_TOL * T)
    if min(abs(len(w["c"]) - T) for w in ws) > tol:  # the plan's drawing has no window of about this thickness: a
        # window of another drawing that has, never one squeezed or stretched far (its lines would fade or swell)
        ws = [w for d in win_columns() for w in d]
    near = min(abs(len(w["c"]) - T) for w in ws)
    w = rnd.choice([w for w in ws if abs(len(w["c"]) - T) == near])  # any window of the nearest thickness
    n0, n = len(w["c"]), max(1, int(round(T)))
    k = n / n0
    parts = []
    ea = _patch(w["a"], n, k) if "a" in w else []
    eb = _patch(w["b"], n, k) if "b" in w else []
    if len(ea) + len(eb) <= WIN_END_MAX * L and max(len(ea), len(eb)) <= n + 1:
        if ea:
            parts.append((0.0, float(len(ea)), ea))
        if eb:
            parts.append((L - len(eb), L, eb))
    for pos, p in w.get("j", []):
        q = _patch(p, n, k)
        x0 = pos * L - len(q) / 2
        parts.append((x0, x0 + len(q), q))
    def fits(parts):  # in order, none over another, every stretch of the middle between them long enough
        cuts = [0.0] + [x for r in sorted(parts, key=lambda r: r[0]) for x in r[:2]] + [L]
        mids = [(x0, x1) for x0, x1 in zip(cuts[::2], cuts[1::2]) if not (x0 == x1 and x0 in (0.0, L))]
        return all(b >= a for a, b in zip(cuts, cuts[1:])) and all(x1 - x0 >= WIN_MID_MIN * n for x0, x1 in mids)
    if not fits(parts):
        parts = [r for r in parts if r[0] == 0.0 or r[1] == L]  # the joints out first, then the ends
        if not fits(parts):
            parts = []
    return _rows(w["c"], n), sorted(parts, key=lambda r: r[0])

# The window tables (the author, 2026-12-23: "the power of Python", not the JSON's numbers alone): an array indexed by
# the size of the picture at the network's input (SIZE_FROM[i]: its long side from this many px), each size a table
# {the wall's thickness at the input, whole px: its brush function}; a function (T, hair, grid) -> {"looks": the row
# of window looks the wall holds -- name: [] or the continuous key's range --, "paper": the widest paper between two
# neighbouring lines of a window of three lines and more, px at the input, or None}. A function owns its constants,
# dice and limits and may serve many cells and sizes. What a look draws is checked after it all the same (_reckon():
# a window that does not read is never drawn). Every cell is a line of spec_simulator_windows_from_pictures ("By the
# size of the picture") with the real drawings it was set by.


# the brushes: (T, hair, grid) -> {"looks", "paper"}
JSON = lambda T, h, g: {"looks": _WB_TABLE.get(f"{T}|{h:g}|{g}", {}), "paper": None}  # window_brushes.json as it is
P9 = lambda T, h, g: dict(JSON(T, h, g), paper=9.0)  # the JSON, the paper between neighbours 9 px at most
NO = lambda T, h, g: {"looks": {}, "paper": None}  # no window

SIZE_FROM = (0, 960)  # the picture's long side at the input from so many px: the index into WINDOW_TABLES
WINDOW_TABLES = [
    {  # 0: under 960 px -- as the JSON (not measured; the real labelled set is all 640 px)
        4: JSON, 5: JSON, 6: JSON, 7: JSON, 8: JSON, 9: JSON, 10: JSON, 11: JSON,
        12: JSON, 13: JSON, 14: JSON, 15: JSON, 16: JSON, 17: JSON, 18: JSON, 19: JSON,
        20: JSON, 21: JSON, 22: JSON, 23: JSON, 24: JSON, 25: JSON, 26: JSON, 27: JSON,
        28: JSON, 29: JSON, 30: JSON, 31: JSON, 32: JSON, 33: JSON, 34: JSON, 35: JSON,
        36: JSON, 37: JSON, 38: JSON, 39: JSON, 40: JSON, 41: JSON, 42: JSON, 43: JSON,
        44: JSON, 45: JSON, 46: JSON,
    },
    {  # 1: 960 px and more -- 22 real drawings of 1024-1430 px, 161 windows (the author, 2026-12-23)
        4: P9, 5: P9, 6: P9, 7: P9, 8: P9, 9: P9, 10: P9, 11: P9,
        12: P9, 13: P9, 14: P9, 15: P9, 16: P9, 17: P9, 18: P9, 19: P9,
        20: NO, 21: NO, 22: NO, 23: NO, 24: NO, 25: NO, 26: NO, 27: NO,
        28: NO, 29: NO, 30: NO, 31: NO, 32: NO, 33: NO, 34: NO, 35: NO,
        36: NO, 37: NO, 38: NO, 39: NO, 40: NO, 41: NO, 42: NO, 43: NO,
        44: NO, 45: NO, 46: NO,
    },
]


def size_no():
    """the index of the plan's picture in WINDOW_TABLES"""
    return max(i for i, lo in enumerate(SIZE_FROM) if _NET_LONG >= lo)


def brush_cell(T, hair, grid):
    """the cell of the plan's size for a wall T px thick at the input (past the table's last, its last)"""
    T = min(max(int(T), WB.TS[0]), WB.TS[-1])
    return WINDOW_TABLES[size_no()][T](T, hair, grid)


_WB_LOOKS = None  # name -> (fixed keys, continuous key, range), filled at first use (needs this module's constants)
_WB_W = None  # name -> the recipe's share of the plans


def wall_wkeys(wl):
    """the wall's keys in the table of window looks: its thickness at the network's input (whole px, 4-28), the hair
    of its lines there (0.9-2.0 px in steps of 0.1), its lines on the input's pixels or on none -> ["T|hair|grid"],
    every pair of the steps round its thickness and its hair (a wall of 4.4 px at a hair of 1.47 px is asked as 4 and
    5 px, at 1.4 and 1.5 px: a look it holds is held at all of them); [] under 4 px. The walls drawn by the
    dictionary of their thicknesses (wall_pair()) stand on one whole px"""
    t, h = wl.t * (_TSCALE or 1.0), _HAIR * (_TSCALE or 1.0)
    if abs(t - round(t)) < 1e-3:  # a wall of the dictionary: on its whole px
        t = float(round(t))
    if t < WB.TS[0]:
        return []
    g = "grid" if (_GX or _GY) else "free"
    Ts = sorted({min(math.floor(t), WB.TS[-1]), min(math.ceil(t), WB.TS[-1])})
    hs = sorted({min(max(round(math.floor(h * 10 + 1e-6) / 10, 1), 0.9), 2.0),
                 min(max(round(math.ceil(h * 10 - 1e-6) / 10, 1), 0.9), 2.0)})
    return [f"{T}|{hh:g}|{g}" for T in Ts for hh in hs]


def wall_rows(hair, grid):
    """the dictionary of the walls' thicknesses for a sheet (docs/adr/0043, the author, 2026-12-18): its hair at the
    network's input and its grid -> {T: the table's row} for every whole T of the table"""
    hs = sorted({min(max(round(math.floor(hair * 10 + 1e-6) / 10, 1), 0.9), 2.0),
                 min(max(round(math.ceil(hair * 10 - 1e-6) / 10, 1), 0.9), 2.0)})
    out = {}
    for T in WB.TS:
        rows = [brush_cell(T, h, grid)["looks"] for h in hs]
        out[T] = {n: v for n, v in rows[0].items() if all(n in r for r in rows[1:])}
    return out


def wall_pair(x_out, x_in, hair, grid, look):
    """the pair of the plan's thicknesses at the network's input from the dictionary of its sheet: the outer walls the
    whole px nearest to x_out whose row holds the plan's look (else any window at all; past the table's 28 px the row
    of 28), the inner ones x_in rounded, OBJ_PX's least at least, thinner than the outer -> (T_out, T_in) px"""
    rows = wall_rows(hair, grid)
    name = look_name(look)
    key = _table()[0][name][1]

    def holds(T):
        r = rows[min(T, WB.TS[-1])]
        if name not in r:
            return False
        v = r[name]
        return not v or key is None or key == "wide" and T >= WIN_THIN_T and look["type"] == 3 or v[0] <= look[key] <= v[1]

    top = max(WB.TS[-1], int(math.ceil(x_out)) + 1)
    cand = [T for T in range(WB.TS[0], top + 1) if holds(T)] or \
           [T for T in range(WB.TS[0], top + 1) if rows[min(T, WB.TS[-1])]]
    T_out = min(cand, key=lambda T: (abs(T - x_out), T)) if cand else max(WB.TS[0], int(round(x_out)))
    T_in = min(max(int(round(x_in)), int(math.ceil(OBJ_PX["wall"][0]))), T_out)
    return T_out, T_in


def look_name(look):
    """the table's name of a look window_look() threw"""
    typ, k = look["type"], look["k"]
    if typ == 1:
        return ("t1_kends" if look.get("kends") else "t1_knots") if look["knots"] else "t1_bar" if look[
            "thick"] else "t1_dash"
    if typ == 2:
        return "t2" + (("_wide1" if look.get("wside") else "_wide") if look.get("wide") else "")
    if typ == 5:
        return f"t5_k{k}"
    if typ == 3:
        if look.get("step"):
            return "t3_step"
        if look.get("uneven"):
            return f"t3_uneven_k{k}"
        if look.get("wide"):
            return f"t3_k{k}_wide"
        return "t3_k3_free" if k == 3 and look.get("spread") else f"t3_k{k}"
    return f"t4_k{k}_{'face' if abs(look['face']) == 1 else 'middle'}{'_rims' if look['rims'] else ''}"


def type4_share():
    """the share of the plans whose look is a sunk band (the key 4): its brushes among all, every brush alike"""
    looks, w = _table()
    return sum(w[n] for n, (f, _, _) in looks.items() if f["type"] == 4)


def _table():
    global _WB_LOOKS, _WB_W
    if _WB_LOOKS is None:
        ns = types.SimpleNamespace(**globals())  # the generator's constants, as WB reads them off synth_plans
        _WB_LOOKS, _WB_W = WB.brushes(ns), WB.weights(ns)
    return _WB_LOOKS, _WB_W


def held_range(wl, name):
    """the table's word on the look `name` in the wall wl: None -- not held; [] -- held, no continuous key; [lo, hi]
    -- held over this range, at every key round the wall"""
    rows = [brush_cell(int(T), float(h), g)["looks"] for T, h, g in (k.split("|") for k in wall_wkeys(wl))]
    if not rows or any(name not in r for r in rows):
        return None
    v = [r[name] for r in rows]
    if not v[0]:
        return []
    lo, hi = max(x[0] for x in v), min(x[1] for x in v)
    return [lo, hi] if lo <= hi else None


def table_holds(wl, look):
    """the table holds the plan's look in wl: its name, and its continuous key inside the range"""
    name = look_name(look)
    rng = held_range(wl, name)
    if rng is None:
        return False
    key = _table()[0][name][1]
    if key == "wide" and wl.t * (_TSCALE or 1.0) >= WIN_THIN_T:
        return look["type"] == 3  # a thick wall draws the plan's box as plain type 3 (wide_wall()); type 2's box: none
        # there, as type 2 (2026-12-21)
    return not rng or key is None or rng[0] <= look[key] <= rng[1]


def table_look(walls, need, rnd):
    """"One look a plan", 3-4 by the table (docs/adr/0043): one of the looks the table holds in `need` of the walls at
    least, thrown once by the recipe's shares, its continuous key inside the range those walls hold -> want for
    window_look(rnd, want), or None: the table holds no look in so many walls"""
    looks, w = _table()
    cand = []
    for name, (fixed, key, rng) in looks.items():
        held = [r for r in (held_range(wl, name) for wl in walls) if r is not None]
        if len(held) < need or not w.get(name):
            continue
        if key is not None:
            lo, hi = max(r[0] for r in held), min(r[1] for r in held)
            if lo > hi:
                continue  # no value all of them hold: not taken
            rng = (lo, hi)
        cand.append((name, (fixed, key, rng)))
    if not cand:
        return None
    return rnd.choices(cand, [w[n] for n, _ in cand])[0][1]


def mush_look(look):
    """mush windows: never a dark frame -- the plan's look with no sill box and no frame sunk into the wall ends; a
    joint across a window is never drawn (ADR 0035); the frame blocks of a band narrower than the wall stay, made
    mush with it"""
    return dict(look, sill=False, sunk=False, mush=True, joints=0)  # one strip: no joint across the whole gap (a pier
    # of the wall, the window read as two -- the author, 2026-12-16)


WIN_MUSH_MADE = False  # the author, 2026-12-22: "no forced grey fill in windows at all; mush comes only of thin lines
# drawn close, and they are never so pale that drawn close the eye loses the structure" (WIN_LINES_SEEN)
_MUSH_OK = False  # the plan's walls take mush windows (mush_plan()), set by dress_walls()


def mush_plan(wlook):
    """mush windows: whether a plan of the walls' look `wlook` (wall_look()) takes them at all -- one style a drawing
    (the author, 2026-12-18): only where the outer walls are drawn "realistic" themselves, a grey with the stripes of
    R95, a black with the faint pattern of R44; and a wall with room for the lines of the lightest mush (mush_room())"""
    tones, faint = wlook["tones"], wlook["faint"]
    stripes = random.Random(_STRIPES).choices(STRIPE_KINDS, STRIPE_KIND_W)[0] != "none"
    ok = (tones[0] is not None and stripes) or (tones[0] is None and faint[0] is not None)
    ok = ok and WIN_MUSH_MADE  # 2026-12-22: no mush made at all
    return ok and mush_room(tones[0] if tones[0] is not None else wlook["ink"])


def _tight3(wl, look):
    """the author, 2026-12-20 (his crop of a thin grey wall: type 3, its lines under two px of paper apart): a grey wall
    of a mush plan that cannot hold the plain lines of type 3 holds them pressed to WIN_MUSH_TIGHT px of paper -- the
    window made mush (sheet: window_tight()) -> the mush look to reckon it by, or None"""
    if not (_MUSH_OK and look.get("type") == 3 and not look.get("uneven") and not look.get("wide")
            and wl.tones is not None and wl.tones[2] is not None):
        return None
    return mush_look(look)


def window_tight(wl, a, b, look):
    """mush windows (the author, 2026-12-20): does the window of the look in the gap [a, b] of wl lay two of its lines
    WIN_MUSH_TIGHT px of paper apart or closer at the network's input -- reckoned as draw_window() reckons it; a
    wall that holds type 3 only so (_tight3(), wl.tight) always"""
    if getattr(wl, "tight", False):
        return True
    t = wl.t
    fig = getattr(wl, "fig", {}).get((a, b))
    qa, qb = -t / 2, t / 2
    if fig:
        qa, qb = (qa, fig[1]) if fig[0] > 0 else (fig[1], qb)
    T, h, whole, q = _across(wl, qa, qb)
    lay = _reckon(look, T, (qb - qa) * (_TSCALE or 1.0), h, whole)
    if lay is None:
        return False
    ls = sorted(lay["lines"])
    return any(y - (x + w) <= WIN_MUSH_TIGHT + 1e-6 for (x, w, _), (y, v, _) in zip(ls, ls[1:]))


def mush_room(fill, paper=WIN_PAPER_TONE):
    """mush windows: a wall of this fill leaves room for the lines of the lightest mush (WIN_MUSH_LINES[0] under the
    paper between them, never under the fill) -- else the plan draws no mush (the author, 2026-12-18)"""
    return paper - fill >= WIN_MUSH_LINES[0] + WIN_MUSH_ROUND


def mush_degree(rnd):
    """mush windows: the madness of a plan's draughtsman, 0 light (M02) to 1 heavy (M03), the light more often"""
    return rnd.random() ** WIN_MUSH_POW


def _mid(look):
    """type 1: the make of its middle -- "knots", "bar", "dash", or None: a line as the faces (a look that asks no
    middle of its own, as a door's sill drawn by a plan of knots)"""
    if look.get("thick"):
        return "knots" if look.get("knots") else "bar"
    return "dash" if look.get("dash") else None


def _narrow(look):
    """the band look: a band narrower than the wall (type 3 with the faces across the gap, type 4 without)"""
    return look.get("type", 3) in (4, 5)  # type 5: the cluster, a band of its own between the faces


# ... the lines, reckoned at the network's input .....................................................................

def _r(x):
    """to the nearest whole pixel, a half up (round() takes a half to the even one: two edges a pixel apart would
    meet)"""
    return math.floor(x + 0.5)


def _widen(w, whole):
    """a line's width: on a grid of pixels (whole: its cell, px at the network's input) a whole number of them"""
    return math.ceil(w / whole - 1e-9) * whole if whole else w


def _equal(x0, x1, k, h, whole, spread=None, cap=True):
    """k equal lines at an equal step over [x0, x1], the outer edges of the outer two on x0 and x1: hair lines, or
    where that leaves more paper than WIN_GAP_MAX of a line, lines of the least width that keeps it -- a quarter of
    their step, a line on a face thickened inward (docs/adr/0026) -> ([(x, w)], the step). spread: the k - 1 steps'
    shares of the whole (type 3, WIN3_SPREAD_MIN), the widest step keeping WIN_GAP_MAX; the step returned the even one.
    cap False: hair lines whatever the paper (the three symmetric lines of type 3, the author, 2026-12-22)"""
    sh = list(spread) if spread and len(spread) == k - 1 else [1.0 / (k - 1)] * (k - 1)
    top = max(sh)
    w = h
    if cap and (x1 - x0 - w) * top - w > WIN_GAP_MAX * w:
        w = _widen((x1 - x0) * top / (1 + WIN_GAP_MAX + top), whole)
    run, xs = x1 - x0 - w, [x0]
    for f in sh:
        xs.append(xs[-1] + run * f)
    return [(x, w) for x in xs], run / (k - 1)


def _paper(ls):
    """the widest paper between two neighbouring lines [(x, w)], px at the network's input"""
    return max((y - (x + w) for (x, w), (y, _) in zip(ls, ls[1:])), default=0.0)


def spread3(rnd, k):
    """type 3 flush: the k - 1 steps between its lines at random over the simplex, each WIN3_SPREAD_MIN of the even
    step at least (the author, 2026-12-21) -> their shares of the whole"""
    e = [rnd.expovariate(1.0) for _ in range(k - 1)]
    free = 1.0 - WIN3_SPREAD_MIN
    return [(WIN3_SPREAD_MIN + free * (k - 1) * v / sum(e)) / (k - 1) for v in e]


def _face(reveal, wb, h, whole):
    """the width of a face line across the gap, `reveal` from the face to the nearest line (wb wide) of the band: a
    hair, or thickened inward until the paper between them is within WIN_GAP_MAX of the thicker (docs/adr/0026)"""
    return h if reveal - h <= WIN_GAP_MAX * max(h, wb) else _widen(reveal / (1 + WIN_GAP_MAX), whole)


def _uneven(T, k, r, h, whole):
    """type 3 with the wide paper at the faces: the faces and k inner lines at an equal step s about the axis, the
    paper at each face r steps wide, every line of the least width that keeps docs/adr/0026 -> (s, the faces' width,
    the inner lines' width)"""
    n = 2 * r + k - 1  # the steps the papers take; the rest of T is ink

    def widths(s):  # a face thickened where its paper asks for it, the inner group as wide with it: the outer lines
        # never heavier than the inner ones (the author, 2026-12-18: "the same or weaker")
        wb = h if s - h <= WIN_GAP_MAX * h else _widen(s / (1 + WIN_GAP_MAX), whole)
        wf = h if r * s <= WIN_GAP_MAX * max(h, wb) else _widen(r * s / WIN_GAP_MAX, whole)
        return min(wf, max(wf, wb)), max(wf, wb)

    lo, hi = 0.0, T / n  # the step: the greatest whose papers and lines fit T
    while hi - lo > 1e-9:
        s = (lo + hi) / 2
        wf, wb = widths(s)
        lo, hi = (s, hi) if n * s + 2 * wf + wb <= T else (lo, s)
    wf, wb = widths(hi)  # whole pixels: the widths of the step just past it, the step then what they leave
    return (T - 2 * wf - wb) / n, wf, wb


def _apart(lines, h, whole=1.0, mush=False):
    """"One look a plan", 2: every two neighbours of the lines [(x, w, role)] stand WIN_STEP_NET px and WIN_STEP hairs
    from line to line at least, a hair of paper between them; WIN_STEP_NET_FREE px on no grid of pixels (whole 0), but
    in a mush window"""
    step = max(WIN_STEP_NET_FREE if not whole and not mush else WIN_STEP_NET, WIN_STEP * h)
    return all(y - (x + w) >= (WIN_STEP - 1) * h - 1e-9 and (y + v / 2) - (x + w / 2) >= step - 1e-9
               for (x, w, _), (y, v, _) in zip(lines, lines[1:]))


def _win_box(look, T, Tn):
    """R22, G63: the edges of the lines' box across a gap T px (Tn at the network's input): the faces, or in a thin wall
    of a look that draws it a box wider than the wall, out past both faces alike, or for type 2 past one face alone,
    the other flush (look["wside"], the author, 2026-12-21)"""
    if not (look.get("wide") and Tn < WIN_THIN_T):
        return 0.0, T
    bw = look["wide"] * Tn
    side = look.get("wside", 0)
    return ((T - bw) / 2, (T + bw) / 2) if side == 0 else (T - bw, T) if side < 0 else (0.0, bw)


def _reckon(look, T, Tn, h, whole):
    """"One look a plan", 2: the lines of the look across a gap, in px at the network's input from one face of the gap
    as drawn (0) to the other (T), in a wall Tn px thick there; h: a hair; whole: the cell of the pixels the lines
    stand on, in px at the network's input -- 1 its own pixels, more: the drawing's, coarser than it; 0: on none.
    -> {"lines": [(x, w, role)] in order (x: the edge nearer the face 0; role: "line", "mid" -- type 1's middle --,
    "face" -- a face across the gap beside a narrower band), "band": (x0, x1, k) -- the band's edges and lines,
    "step": the band's lines from line to line, "sill": (x, w, side) or None} or None: the wall cannot hold the look
    and gets no window ("One look a plan", 3)"""
    typ, k = look.get("type", 3), look["k"]
    if Tn < WIN_EDGES_T:
        return None
    step = max(WIN_STEP_NET_FREE if not whole and not look.get("mush") else WIN_STEP_NET, WIN_STEP * h)  # _apart()'s
    if typ == 2:  # two lines at the faces, in a wall of any thickness (the author, 2026-12-22: types 2 and 3 in thick
        # walls too; ~~in a thin wall alone, or where three flush lines cannot stand apart, docs/adr/0041~~); hair
        # lines, the paper between them as wide as the wall leaves (no cap of docs/adr/0026, as type 3's three lines)
        x0, x1 = _win_box(look, T, Tn)
        ls, s = _equal(x0, x1, 2, h, whole, cap=False)
        if _paper(ls) > WIN2_PAPER_MAX + 1e-9:  # wider than any real one (the author, 2026-12-22)
            return None
        lines, band = [(x, w, "line") for x, w in ls], (x0, x1, 2)
    elif typ == 1:  # the faces and a middle on the axis; the knotted line in a wall thick enough for it (R75)
        if _mid(look) in ("knots", "bar") and Tn < WIN_THICK_T:
            return None
        ls, s = _equal(0.0, T, 3, h, whole)
        lines, band = [(x, w, role) for (x, w), role in zip(ls, ("line", "mid", "line"))], (0.0, T, 3)
    elif typ == 3 and look.get("uneven"):  # the faces and an inner group, wide paper at each face (A25, G50)
        s, wf, wb = _uneven(T, k, look["r"], h, whole)
        x0 = wf + look["r"] * s
        lines = [(0.0, wf, "line")] + [(x0 + j * s, wb, "line") for j in range(k)] + [(T - wf, wf, "line")]
        band = (x0, T - x0, k)
        if T - 2 * x0 < WIN_BAND_MIN:
            return None
    elif typ == 3:  # equal lines flush with the gap; in a thin wall of a plan that draws it, over a box wider than it
        x0, x1 = _win_box(look, T, Tn)  # R22, G63
        sh = look.get("spread") if look.get("spread") and len(look["spread"]) == k - 1 else None
        # the three symmetric lines (the author's type 3): hair lines, the paper between them as wide as the wall
        # leaves -- no cap of docs/adr/0026 (the author, 2026-12-22: the real ones in thick walls are hairs with wide
        # paper, ours were drawn as heavy black bars)
        cap = not ((k == 3 or look.get("step")) and not sh and not look.get("wide"))  # the step: hairs as well
        for g in ((1.0, 0.75, 0.5, 0.25, 0.0) if sh else (0.0,)):  # the random steps drawn toward the even one as far
            # as the wall asks: a line never wider than the paper beside it, the lines apart (the author, 2026-12-21)
            ls, s = _equal(x0, x1, k, h, whole, [1 / (k - 1) + g * (f - 1 / (k - 1)) for f in sh] if g else None,
                           cap)
            if g == 0.0 or (_apart([(x, w, "line") for x, w in ls], h, whole, look.get("mush", False))
                            and (k != 3 or _paper(ls) <= WIN3_PAPER_MAX + 1e-9)
                            and all(y - (x + w) >= w - 1e-9 for (x, w), (y, _) in zip(ls, ls[1:]))):
                break
        if (k == 3 or look.get("step")) and _paper(ls) > WIN3_PAPER_MAX + 1e-9:  # wider than any real one (the
            # author, 2026-12-22)
            return None
        if not cap and k == 3 and whole and s < WIN_STEP_NET_FREE - 1e-9:  # the three symmetric lines in a thin wall: the middle
            # on a whole pixel, the steps uneven by one (2 and 3 in a wall of 6 px; the author, 2026-12-22, his crop
            # of three hair lines in a wall of 6 px)
            m = x0 + math.floor((ls[1][0] - x0) / whole + 1e-9) * whole
            snap = [ls[0], (m, ls[1][1]), ls[2]]
            if all(y - (x + w) >= w - 1e-9 for (x, w), (y, _) in zip(snap, snap[1:])):  # where the paper beside it
                ls = snap  # stays as wide as a line at least
        lines, band = [(x, w, "line") for x, w in ls], (x0, x1, k)
        look = dict(look, tight=not cap)
    else:  # a band narrower than the wall, a reveal of one step at least to each face: never in a thin wall
        if Tn < WIN_THIN_T:
            return None
        room = T - 2 * step
        if typ == 5:  # the cluster: its lines pressed close, WIN5_STEP apart at most, WIN5_PAPER of the wall at most
            bw = max(WIN_BAND_MIN, (k - 1) * step + h)  # the band's edges are its outer lines' outer edges
            if bw > WIN5_PAPER * T or step > WIN5_STEP + 1e-9:
                return None
            look = dict(look, inset=bw / T)
        least = max([WIN_BAND_MIN] + ([WIN_FACE_MIN[0], WIN_FACE_MIN[1] * T] if abs(look["face"]) == 1 else []))
        bw = min(max(look["inset"] * T, least), room)  # its share of the thickness, never past the room
        if bw < least:
            return None
        x0 = step + (room - bw) * (1 + look["face"]) / 2
        ls, s = _equal(x0, x0 + bw, k, h, whole)
        lines, band = [(x, w, "line") for x, w in ls], (x0, x0 + bw, k)
        if look["rims"]:  # the faces across the gap: type 3; a face thickened inward where its paper asks for it
            # (docs/adr/0026), the band's lines as wide with it: the outer lines never heavier than the inner ones
            # (the author, 2026-12-18: "the same or weaker")
            f0, f1 = _face(x0, ls[0][1], h, whole), _face(T - x0 - bw, ls[0][1], h, whole)
            if typ == 5:  # the cluster: hair faces with wide paper to it, as its originals (A20, A22, R06, G24)
                f0 = f1 = ls[0][1]
            if max(f0, f1) > ls[0][1] + 1e-9:
                wn = max(f0, f1)
                if k * wn > bw:
                    return None
                sn = (bw - wn) / (k - 1)
                ls, s = [(x0 + j * sn, wn) for j in range(k)], sn
                lines = [(x, w, "line") for x, w in ls]
            lines = [(0.0, f0, "face")] + lines + [(T - f1, f1, "face")]
            mids = [x + w / 2 for x, w, _ in lines]
            gaps = [q - p for p, q in zip(mids, mids[1:])]
            if max(gaps) <= WIN4_EQUAL * min(gaps) and typ == 5:  # equal lines flush are no cluster: not held here
                return None
            if max(gaps) <= WIN4_EQUAL * min(gaps):  # all within WIN4_EQUAL of each other: read as equal lines flush
                ls, s = _equal(0.0, T, k + 2, h, whole)
                lines, band = [(x, w, "line") for x, w in ls], (0.0, T, k + 2)
    if not _apart(lines, h, whole, look.get("mush", False) or look.get("tight", False)):  # the three symmetric
        # lines 2 px apart off the pixels' grid too, as a mush window's (the author, 2026-12-22: three lines in 6 px)
        return None
    if any(y - (x + w) < max(w, v) - 1e-9 for (x, w, _), (y, v, _) in zip(lines, lines[1:])):  # a line never wider
        # than the paper beside it (the author, 2026-12-18: slits between heavy lines, the outer ones merged with the
        # wall -- a wall to the eye): such a look is not held in this wall
        return None
    inner = [w for _, w, _ in lines[1:-1]]
    if inner and max(lines[0][1], lines[-1][1]) > max(inner) + 1e-9:  # the outer lines never the heaviest (the author,
        # 2026-12-18: "a thick line only in the middle -- a cluster; the outer lines the same or of smaller weight"):
        # a face thickened inward to keep its paper (_face(), _uneven()) -- the wall does not hold the look
        return None
    sill = None
    if look.get("sill"):  # R45: a box of hair lines off the face the band stands at (a band in the middle: the far one)
        side, depth = look.get("sill_side") or (-1 if look["face"] < 0 else 1), look["sill_d"] * T
        x, w, _ = lines[0] if side < 0 else lines[-1]
        sill = (-depth, h, side) if side < 0 else (T + depth - h, h, side)
        pair = [(sill[0], h, "sill"), (x, w, "line")] if side < 0 else [(x, w, "line"), (sill[0], h, "sill")]
        if not _apart(pair, h):
            return None
    paper_max = brush_cell(round(Tn), h, "free")["paper"]  # WINDOW_TABLES: the size's widest paper between lines
    if paper_max is not None and len(lines) >= 3 and _paper([ln[:2] for ln in lines]) > paper_max + 1e-9:
        return None
    return {"lines": lines, "band": band, "step": s, "sill": sill}


def _grid_hair(grid):
    """the pixels a straight window's lines stand on, the drawing coming to the network's input by the factor `grid`
    along the axis across the wall: the coarser of the two rasters -- the input's pixels where the drawing is the
    finer (grid <= 1), the drawing's own where the input is (a line thinner than a pixel of the drawing is not drawn
    sharp) -> (the cell in px at the network's input, a hair there: a whole number of cells, HAIR_SEEN at least)"""
    cell = max(1.0, grid)
    return cell, math.ceil(max(HAIR_SEEN, (_HAIR * grid if grid > 1.0 else 0.0)) / cell - 1e-9) * cell


def _lays(t, look, g, hair, gx, gy):
    """the look across a wall t px thick, the drawing brought to the network's input by the factor g (gx, gy along
    the axes where the sheet has a grid; a hair `hair` px in the drawing), wherever the wall stands: -> what _reckon()
    gives for every thickness the gap may take there, or None where one of them cannot hold the look. First as the
    wall's geometry is (a tilted wall: the fill takes half a pixel past each face), then on every count of rows a
    straight wall's fill may take (its corners rounded to whole pixels: ceil(t) to floor(t) + 2), and where the sheet
    has a grid on every count of whole pixels those rows may take on it (_grid_hair())"""
    rows = range(math.ceil(t), math.floor(t) + 3)
    spans = [((t + 1) * g, hair * g, 0.0)] + [(n * g, hair * g, 0.0) for n in rows]
    for grid in {gx, gy} - {0.0}:
        cell, h = _grid_hair(grid)
        if cell > 1.0:  # the drawing's pixels: the rows as they are
            spans += [(n * cell, h, cell) for n in rows]
        else:  # the input's: every count of them the rows may take
            spans += [(float(n), h, cell) for n in range(math.floor(grid * rows[0]), math.ceil(grid * rows[-1]) + 1)]
    lays = [_reckon(look, T, t * g, h, whole) for T, h, whole in spans]
    return None if any(v is None for v in lays) else [dict(v, T=T, h=h, whole=whole) for v, (T, h, whole) in zip(lays, spans)]


def window_band(t, look):
    """"One look a plan", 3: the band (n0, n1, k) across a wall t px thick in the drawing where the lines of the
    plan's look run -- its edges in px off the axis, its lines; the two faces for a look flush with the gap, a band
    narrower than the wall for the band look and the inner group of type 3, a box past both faces for the box of a
    thin wall (R22, G63); an edge is the middle of the hair-wide row of pixels the band ends with, as a wall's face is
    the middle of its outer row. None: the wall cannot hold the look at the sheet's scale, wherever it stands on the
    pixels, and gets no window"""
    g = _TSCALE or 1.0
    lays = _lays(t, look, g, _HAIR, _GX, _GY)
    if lays is None:
        return None
    x0, x1, k = lays[0]["band"]
    if x0 == 0.0 and x1 == (t + 1) * g:
        return -t / 2, t / 2, k
    return x0 / g - t / 2, x1 / g - t / 2 - 1.0, k


def win_inks():
    """the tones a plan's window lines are thrown from: WIN_INK_TONES darker than the darkest floor (FLOOR_TONE), so
    that a window's line never melts into a room's floor beside it (the author, 2026-12-24)"""
    return tuple(t for t in WIN_INK_TONES if t < FLOOR_TONE[0])


def window_ink(look, style, ink, tone):
    """the recipe's "the windows' lines against their wall" (R78): the tone of the look's lines, one of WIN_INK_TONES
    whatever the wall (the author, 2026-12-24; ~~the look's offset over the darkest of the wall of this style, its ink
    and its grey~~), under the gap's paper by WIN_BG_OVER at least"""
    return int(min(win_inks()[look["ink"]], WIN_PAPER_TONE - WIN_BG_OVER))


def thin_ink(ink):
    """one manner a plan (the author, 2026-12-18: "usually every line of a drawing is in one style"): the tone of its
    thin lines -- the windows, their sills, the balconies, the furniture -- the pale windows' in a pale plan, else
    `ink`, the walls'"""
    return int(WIN_PAPER_TONE - pale_depth(_WINLOOK)) if pale_wall(0) else int(ink)


def _drawn_ink(look, ink):
    """the tone a window's lines are drawn in: `ink` under the gap's paper by WIN_BG_OVER at least; in a pale plan the
    look's depth under the paper; a hair line coming to the network's input thinner than a px darker, so that it is
    seen there WIN_LINES_SEEN under the paper at least (the author, 2026-12-24: kept with the three tones)"""
    if pale_wall(0):
        return int(WIN_PAPER_TONE - pale_depth(look))
    net = min(1.0, max(1e-3, _HAIR * _TSCALE))
    return int(max(0.0, min(ink, WIN_PAPER_TONE - WIN_BG_OVER, WIN_PAPER_TONE - WIN_LINES_SEEN / net)))


def pale_depth(look):
    """a pale plan's lines under the paper as drawn: the look's depth, deeper where a hair line comes to the network's
    input thinner than a px and would be seen less than WIN_LINES_SEEN (the author, 2026-12-22)"""
    net = min(1.0, max(1e-3, _HAIR * _TSCALE))
    return min(WIN_PAPER_TONE, max(look["pale"], WIN_LINES_SEEN / net))


def _levels(profile):
    """a profile across, [(px, level)] -> (its plain mean; its light part -- the mean of its points lighter than that
    mean, None: a flat one has none)"""
    mean = sum(w * v for w, v in profile) / sum(w for w, _ in profile)
    lit = [(w, v) for w, v in profile if v > mean]
    return mean, sum(w * v for w, v in lit) / sum(w for w, _ in lit) if lit else None


def _gap_profile(look, lay, t, L, ink):
    """the profile across the gap of a window L px long in a wall t px thick, [(px, level)] from face to face, as the
    author measures it ("the mean brightness of the window over the whole area of the gap"): across every strip
    between two edges of what the window lays there (_parts(): its lines, its joints, the lines across its ends, its
    frame blocks, its knots) the mean along the gap -- the paper less the share of its length under ink"""
    g, paper = _TSCALE or 1.0, float(WIN_PAPER_TONE)
    lo, hi = 0.0, lay["T"] / g
    rects = [(max(0.0, s0), min(L, s1), max(lo, q0), min(hi, q1))
             for s0, s1, q0, q1 in _parts(look, lay, lay["T"], t, L, lambda x: x / g, lay["whole"], lay["h"])["rects"]]
    rects = [r for r in rects if r[1] > r[0] and r[3] > r[2]]
    ys = sorted({lo, hi} | {v for r in rects for v in r[2:]})
    out = []
    for y0, y1 in zip(ys, ys[1:]):
        if y1 - y0 < 1e-9:
            continue
        cover = end = 0.0
        for s0, s1 in sorted(r[:2] for r in rects if r[2] <= y0 + 1e-9 and r[3] >= y1 - 1e-9):
            cover, end = cover + max(0.0, s1 - max(s0, end)), max(end, s1)
        out.append((y1 - y0, paper - cover / L * (paper - ink)))
    return out


def _lighter(look, lay, t, L, ink, body):
    """Details, "the whole opening lighter than the wall": the plain mean across the gap, lines and paper together,
    over the plain mean across the wall's body (equal breaks it), and its light part WIN_LIGHT_OVER levels over the
    wall's (a flat wall: its level; a gap with no light part breaks it)"""
    mean, lit = _levels(_gap_profile(look, lay, t, L, ink))
    wmean, wlit = _levels(body)
    return mean > wmean and lit is not None and lit >= (wmean if wlit is None else wlit) + WIN_LIGHT_OVER


def _lengths(look, t, most):
    """the lengths, `most` at most, at which a window of the look in a wall t px thick is at its darkest: the shortest
    a window is made (R79), and every length at which it takes one more joint, knot or dash -- between two of them
    what lies across the gap stays while the gap grows"""
    least = WIN_MIN_T * t
    out = [least]

    def every(first, step):  # first, first + step, ...: past each a count grows by one
        n = max(0, math.ceil((least - first) / step))
        while first + n * step <= most:
            out.append(first + n * step + 1e-6)
            n += 1

    if _mid(look) == "knots" and not look.get("kends"):  # A6: two knots whatever the length
        every(0.5 * look["knot"] * t, look["knot"] * t)
    if _mid(look) == "dash":
        every(-WIN_DASH[1] * t, (WIN_DASH[0] + WIN_DASH[1]) * t)
    return sorted(v for v in set(out) if v <= max(most, least))


def window_in(wl, look):
    """"One look a plan", 3: the band of the plan's look in the wall wl (window_band()), or None -- the wall cannot
    hold the look and gets no window: its lines at the sheet's scale, and, the wall's tones known (wl.tones, wl.body:
    dress_walls()), the whole opening lighter than the wall (Details) -- wherever the wall stands on the pixels and
    however long its window is made. Reckoned once a wall and a look (wl.fit)"""
    key = (_TSCALE, _HAIR, _GX, _GY, _PALE_SHARE, _MUSH_OK, wl.t, wl.len, wl.tones,
           None if wl.body is None else tuple(wl.body))
    if wl.fit[0] is look and wl.fit[1] == key:
        wl.tight = wl.fit[3]
        return wl.fit[2]

    def held(lk):
        band = window_band(wl.t, lk)
        if band is not None and wl.body is not None:
            ink = _drawn_ink(lk, window_ink(lk, *wl.tones))
            lays = _lays(wl.t, lk, _TSCALE or 1.0, _HAIR, _GX, _GY)
            if not all(_lighter(lk, v, wl.t, L, ink, wl.body) for L in _lengths(lk, wl.t, wl.len) for v in lays):
                band = None
        return band

    band, wl.tight = held(look), False
    if band is None and _tight3(wl, look) is not None:  # type 3 pressed tight in a thin grey wall, made mush
        band = held(_tight3(wl, look))
        wl.tight = band is not None
    wl.fit = (look, key, band, wl.tight)
    return band


def ink_offsets(walls, look, need):
    """R78 by the walls' tones (the author, 2026-12-18: no fitting at run time, the tones too): the offsets of the ten
    a plan throws its windows' lines by over the darkest of the wall, kept where the whole opening stays lighter than
    the wall (Details) in `need` of the walls at least -> their indices; the look itself is not changed"""
    return [k for k in range(len(win_inks()))
            if sum(1 for wl in walls if window_in(wl, dict(look, ink=k)) is not None) >= need]


def window_scale(t, look, most):
    """step 1's scale: the least factor from the drawing to the network's input, `most` at most, at which a wall t px
    thick holds the look -- its gap on a whole number of pixels there -> the factor, or None: at none (two lines:
    never in a thick wall)"""
    for n in range(1, int(most * math.ceil(t)) + 1):
        g = n / math.ceil(t)
        if _lays(t, look, g, _hair(g), g, g):
            return g
    return None


def wide_wall(t, look):
    """R22, G63: whether the windows of a wall t px thick are a box wider than it -- a plan of type 3 that draws them
    so, and a thin wall"""
    return look.get("type") in (2, 3) and not look.get("uneven") and look.get("wide", 0.0) > 0 and \
        t * _TSCALE < WIN_THIN_T  # type 2 too (the author, 2026-12-21)


def window_type(t, look, band):
    """"One look a plan", 5: the type of a window is its plan's look -- the band look type 3 with the faces drawn
    across the gap, type 4 without (the window sunk into the gap)"""
    typ = look.get("type", 3)
    return typ if typ != 4 else 3 if look["rims"] else 4


def band_lines(t, band):
    """the lines across a window of the band (n0, n1, k) between faces drawn across the gap: the band's own, and each
    face the band does not reach"""
    n0, n1, k = band
    return k + (n0 > -t / 2 + 1e-6) + (n1 < t / 2 - 1e-6)


def plan_windows(walls, look):
    """"One look a plan", 3, before anything of a plan is drawn: every window gap its band (wl.win); the gaps of a wall
    that cannot hold the look, and those with no room in the wall for the frame the look sinks into it (R66), are no
    gaps -- their cuts dropped; what a drawing records of its windows cleared"""
    for wl in walls:
        wins = sorted(c[:2] for c in wl.cuts if c[2] == "window")
        band = window_in(wl, look)
        keep = set(_sunk_room(wl, wins, look, band)) if band else set()
        wl.win = {ab: band for ab in wins if ab in keep}
        for ab in [ab for ab in wl.win if not clip_ok(window_label(wl, *ab))]:  # R27: a label past the frame (a wide box
            keep.discard(ab)  # of a thin wall at the sheet's edge) would be dropped and its gap left unlabelled: no gap
            del wl.win[ab]
        if look.get("step"):  # the step: a gap of one door or two, no other (WIN3_STEP_LEN)
            keep = {ab for ab in keep if step_len(ab[1] - ab[0])}
            wl.win = {ab: v for ab, v in wl.win.items() if ab in keep}
        wl.cuts = [c for c in wl.cuts if c[2] != "window" or c[:2] in keep]
        wl.wfull = bool(look.get("uneven"))  # the image entry: an inner group labelled face to face is no band
        wl.wbox = look.get("type") == 2  # type 2's box of a thin wall labelled face to face of the box (2026-12-21)
        wl.bare, wl.pale, wl.thick, wl.sunk, wl.sillbox, wl.wlw = set(), set(), {}, {}, {}, {}
        wl.mid = {}


def step_lens():
    """the step's two lengths (WIN3_STEP_LEN) in px of the drawing: of the plan's one single door, [] with none"""
    if globals().get("_DOOR_W") is None:
        return []
    d = _DOOR_W * SIZE * _DK
    return [f(d) for f in WIN3_STEP_LEN]


def step_len(L):
    """a gap L long is one of the step's two lengths"""
    return any(abs(L - v) <= 1e-6 * max(v, 1.0) + 1e-6 for v in step_lens())


def _sunk_room(wl, wins, look, band):
    """R66: the windows [(a, b)] of wl, in order, whose frame has its wall -- the depth of the frame at each end clear
    of every other gap, of a fireplace's box and of the wall's ends, twice that between two windows; every window where
    the look sinks no frame"""
    e = look["sunk_d"] * wl.t if look.get("sunk") else 0.0
    if not e or band[1] - band[0] >= wl.t - 1e-6:
        return wins
    other = [c[:2] for c in wl.cuts if c[2] != "window"] + [g for g in (fire_gap(wl, f) for f in wl.fires) if g]
    out = []
    for a, b in wins:
        left = max([-wl.e0] + [c1 for _, c1 in other if c1 <= a])
        right = min([wl.len + wl.e1] + [c0 for c0, _ in other if c0 >= b])
        if a - left >= e and right - b >= e and (not out or a - out[-1][1] >= 2 * e):
            out.append((a, b))
    return out


# ... the drawing ................................................................................................

def _across(wl, qa, qb):
    """the gap of wl between its faces qa < qb (px off the axis) as it comes to the network's input -> (T, hair,
    whole, q): its thickness there, a hair, the cell of the pixels its lines stand on (0: on none; _reckon()), and
    q(x): px off the axis of the place x px from the face qa. A tilted wall as its geometry is: the fill takes half a
    pixel past each face. A straight wall on the rows its fill takes (its corners rounded to whole pixels); where the
    sheet has a grid, on the coarser pixels of the two (_grid_hair()): the whole pixels those rows take at the
    network's input, or the rows themselves"""
    g = _TSCALE or 1.0
    if is_tilted(wl.p0, wl.p1):
        return (qb - qa + 1) * g, _HAIR * g, 0.0, lambda x: qa - 0.5 + x / g
    u = unit((wl.p1[0] - wl.p0[0], wl.p1[1] - wl.p0[1]))
    if abs(u[0]) >= abs(u[1]):  # along x: across is y = p0.y + u0 * q
        base, sg, grid = wl.p0[1], (1.0 if u[0] > 0 else -1.0), _GY
    else:  # along y: across is x = p0.x - u1 * q
        base, sg, grid = wl.p0[0], (-1.0 if u[1] > 0 else 1.0), _GX
    c0, c1 = sorted((base + sg * qa, base + sg * qb))
    e0, e1 = float(np.round(c0)), float(np.round(c1)) + 1.0  # the edges of its rows, as ipoly() rounds their corners
    cell, h = (_grid_hair(grid) if grid else (0.0, _HAIR * g))
    if grid:
        g = grid
    if cell == 1.0:  # on the input's pixels: the rows' edges on them
        e0, e1 = float(_r(e0 * g)) / g, float(_r(e1 * g)) / g
    T = float(_r((e1 - e0) * g / cell)) * cell if cell else (e1 - e0) * g
    if sg > 0:
        return T, h, cell, lambda x: e0 + x / g - 0.5 - base
    return T, h, cell, lambda x: base - (e1 - x / g - 0.5)


def _win_pair(img, wl, a, b, ja, jb, qa, qb, T, g, ink, rnd):
    """P_WIN_PAIR: two windows end to end in the gap [ja, jb] (the author's crop of 2026-12-25): each three lines, the
    middle one WIN_PAIR_MID of the thickness off a face, the one's by one face, the other's by the other; a black square
    at each end of each, from its middle line to that face, as long as the wall is thick (a quarter of the window at
    most); where they meet the window's labels part (wl.wsplit, window_labels())"""
    lw = 1.0 / g  # a line one px at the input
    d = max(2.0, round(WIN_PAIR_MID * T)) / g
    m = ja + rnd.uniform(*WIN_PAIR_SPLIT) * (jb - ja)
    side = rnd.choice((-1, 1))
    for s0, s1, sd in ((ja, m, side), (m, jb, -side)):
        _bar(img, wl, s0, s1, qa, qa + lw, ink)
        _bar(img, wl, s0, s1, qb - lw, qb, ink)
        mq = qa + d if sd < 0 else qb - d - lw
        _bar(img, wl, s0, s1, mq, mq + lw, ink)
        sq = min(T / g, (s1 - s0) / 4)
        f0, f1 = (qa, mq + lw) if sd < 0 else (mq, qb)
        for e0 in (s0, s1 - sq):
            _bar(img, wl, e0, e0 + sq, f0, f1, 0)
    if not hasattr(wl, "wsplit"):
        wl.wsplit = {}
    wl.wsplit[(a, b)] = m
    wl.wlw[(a, b)] = lw


def _bar(img, wl, s0, s1, q0, q1, ink):
    """the rectangle from s0 to s1 along wl and from q0 to q1 across it in `ink`, by its exact area (hair_line()): a
    line, a line across, a block, a knot"""
    q = (q0 + q1) / 2
    hair_line(img, at(wl.p0, wl.p1, s0, q), at(wl.p0, wl.p1, s1, q), ink, abs(q1 - q0))


def _box(img, wl, s0, s1, q0, q1, ink, w):
    """the outline of the rectangle s0..s1 along wl, q0..q1 across it, its lines w wide, inside it"""
    for r in ((s0, s1, q0, q0 + w), (s0, s1, q1 - w, q1), (s0, s0 + w, q0, q1), (s1 - w, s1, q0, q1)):
        _bar(img, wl, *r, ink)


def _clear(img, wl, s0, s1, q0, q1):
    """the rectangle s0..s1 along wl, q0..q1 across it, cleared to the sheet's paper by its exact area"""
    pts = np.float64(seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1, n0=q0, n1=q1))
    x0, y0 = np.maximum(np.floor(pts.min(0)).astype(int) - 2, 0)
    x1, y1 = np.minimum(np.ceil(pts.max(0)).astype(int) + 3, [img.shape[1], img.shape[0]])
    if x1 <= x0 or y1 <= y0:
        return
    inv = 255 - img[y0:y1, x0:x1]  # hair_line() darkens: the same on the negative
    p, q = (np.float64(at(wl.p0, wl.p1, s, (q0 + q1) / 2)) - (x0, y0) for s in (s0, s1))
    hair_line(inv, p, q, 255 - int(WIN_PAPER_TONE), abs(q1 - q0))
    img[y0:y1, x0:x1] = 255 - inv


def window_paper(img, wl, a, b, ink, n0=None, n1=None):
    """the background of a window: the gap [a, b] of wl cleared to the sheet's paper from face to face (across n0..n1:
    a box wider than the wall), no floor tone under it; its lines WIN_BG_OVER under the paper at least -> (the ink,
    the paper)"""
    paper = int(WIN_PAPER_TONE)
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b, n0=n0, n1=n1))], 1)
    img[m > 0] = paper
    return int(min(ink, paper - WIN_BG_OVER)), paper


def _sill_clean(img, wl, s0, s1, qo):
    """Details, the sill box: "its strip and 2 px round it off every line, letter and wall" -- the strip s0..s1 along
    wl out to the box's outer edge qo (px off the axis), 2 px more at its three open sides, the wall's own place left
    out, holds one tone: clean paper or an even floor. Asked before the window is drawn"""
    sg = 1.0 if qo > 0 else -1.0
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=s0 - 1.5, b=s1 + 1.5, n0=min(0.0, qo + 1.5 * sg),
                                    n1=max(0.0, qo + 1.5 * sg)))], 1)
    cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, wl.e0, wl.e1))], 0)
    v = img[m > 0]
    return v.size > 0 and int(v.min()) == int(v.max())


def _parts(look, lay, T, t, L, q, whole, h):
    """what a window of the look lays in ink between its jambs -- one reckoning for the drawing (draw_window()) and for
    the tones reckoned before it (_gap_profile()): the lay of its lines (_reckon()) across a gap T px wide at the
    network's input in a wall t px thick, the gap L px long from jamb to jamb; q(x): the place across, in px of the
    drawing, of x px at the network's input; whole, h: as _reckon() has them -> {"rows": [(from, to, role)] its lines
    across, "band": (from, to), "flush", "box", "narrow", "lw": the width of the band's lines, "sunk": (how far the
    frame runs into each wall end, R66; its box there, as long as the band is wide), "rects": [(s0, s1, q0, q1)] every
    filled rectangle, s along the gap from its first jamb, "knots": (their line's middle, its width, how many) or None}"""
    def edge(x):  # px off the axis of the place x; on a grid of pixels a whole one of them
        return q(_r(x / whole) * whole if whole else x)

    def wide(w):  # px in the drawing of w px at the network's input
        return q(w) - q(0.0)

    def span(x, w):  # a line on a grid of pixels: whole ones wide, all of a width alike, each held at the face it is
        # nearer to -- one at the far face kept off the wall's edge (the author, 2026-12-18: a window's lines of mixed
        # weight; its start alone was snapped, the far line ran half a pixel into the face and read twice as heavy)
        if not whole:
            return q(x), q(x + w)
        n = max(1, _r(w / whole))
        a = _r(x / whole) if x + w / 2 <= T / 2 else _r((x + w) / whole) - n
        return q(a * whole), q((a + n) * whole)

    rows = [(*span(x, w), role) for x, w, role in lay["lines"]]
    x0, x1, _ = lay["band"]
    b0, b1 = edge(x0), edge(x1)
    flush, box = x0 <= 0.0 and x1 >= T, x0 < 0.0 or x1 > T  # box: out past a face, one or both (2026-12-21)
    narrow = _narrow(look) and not flush
    lw = next(q1 - q0 for q0, q1, role in rows if role != "face")
    e = look["sunk_d"] * t if narrow and look.get("sunk") else 0.0
    fl = min(b1 - b0, e)
    rects, knots, mid = [], None, None  # mid: type 1's middle across (the label's, the author, 2026-12-20)

    def outline(s0, s1, q0, q1):  # a box of lines lw wide, inside it
        rects.extend(((s0, s1, q0, q0 + lw), (s0, s1, q1 - lw, q1), (s0, s0 + lw, q0, q1), (s1 - lw, s1, q0, q1)))

    step = look.get("step") and len(rows) == 4
    for j, (q0, q1, role) in enumerate(rows):
        if step and j in (1, 2):  # the step: each half of the middle along its half of the gap (2026-12-23)
            first = (j == 1) != bool(look.get("flip"))
            rects.append((0.0, L / 2, q0, q1) if first else (L / 2, L, q0, q1))
            continue
        if role == "mid" and _mid(look) == "dash":  # G14: dashes of WIN_DASH, the pattern about the middle of the gap
            dl, gl = WIN_DASH[0] * t, WIN_DASH[1] * t
            n = max(1, int((L + gl) // (dl + gl)))
            s = (L - n * dl - (n - 1) * gl) / 2
            rects.extend((max(0.0, s + j * (dl + gl)), min(L, s + j * (dl + gl) + dl), q0, q1) for j in range(n))
            continue
        if role == "mid" and _mid(look) == "bar":  # R01, R15: a dark bar about a third of the wall, reveal to reveal
            c = (q0 + q1) / 2
            rects.append((0.0, L, c - WIN1_BAR * lw / 2, c + WIN1_BAR * lw / 2))
            mid = (c - WIN1_BAR * lw / 2, c + WIN1_BAR * lw / 2)
            continue
        rects.append((-e + fl, L + e - fl, q0, q1) if role == "line" and e else (0.0, L, q0, q1))  # sunk: box to box
        if role == "mid" and _mid(look) == "knots":  # A9, A6: knots where the sections of the look meet -- a square of
            # the line and its own width at either side; a window of one section: its knots at the jambs
            w = q1 - q0
            n = -1 if look.get("kends") else int(round(L / (look["knot"] * t))) - 1  # A6: at the ends only
            ss = [L * (j + 1) / (n + 1) for j in range(n)] if n > 0 else [1.5 * w, L - 1.5 * w]
            rects.extend((c - 1.5 * w, c + 1.5 * w, q0 - w, q1 + w) for c in ss)
            knots = ((q0 + q1) / 2, w, len(ss))
            mid = (q0 - w, q1 + w)
        elif role == "mid":
            mid = (q0, q1)
    if step:  # the square where the halves meet, across from one to the other; a block as wide at each jamb, between
        # its half and the face it keeps to, short: a nub (the author's crops)
        a_, b_ = (rows[1], rows[2]) if not look.get("flip") else (rows[2], rows[1])
        w = rows[2][1] - rows[1][0]
        rects.append((L / 2 - w / 2, L / 2 + w / 2, rows[1][0], rows[2][1]))
        for s0, (r, f) in ((0.0, (a_, rows[0] if a_ is rows[1] else rows[3])),
                           (L, (b_, rows[3] if b_ is rows[2] else rows[0]))):
            c0_, c1_ = min(r[0], f[0]), max(r[1], f[1])
            u = min(c1_ - c0_, 2.5 * lw, L / 6)  # a small nub, as in the crops
            rects.append((s0, s0 + u, c0_, c1_) if s0 == 0.0 else (s0 - u, s0, c0_, c1_))
    c0, c1 = (b0, b1) if narrow else (rows[0][0], rows[-1][1])  # what a line across spans: the band, or every line
    if look.get("ends"):  # G20, R19: a line across at each end
        rects += [(0.0, lw, c0, c1), (L - lw, L, c0, c1)]
    if look.get("boss") and narrow:  # frame blocks at the ends of a narrow band, as long as the band is wide
        for s0 in (0.0, L - (b1 - b0)):
            if look.get("bhollow"):
                outline(s0, s0 + b1 - b0, b0, b1)
            else:
                rects.append((s0, s0 + b1 - b0, b0, b1))
    glass = (b0 + lw, b1 - lw) if look.get("glass") and narrow and b1 - b0 > 2 * lw else None
    inner = [r for r in rows if r[2] != "face"][1:-1] if window_type(t, look, (0, 0, 0)) == 3 else []
    if not inner and _mid(look) == "bar" and mid:  # the bar (type 1, back from type 3 2026-12-21): its squares on it
        inner = [(mid[0], mid[1], "mid")]
    if look.get("sq") and inner:  # small squares across the inner lines, short of the outer two by half the paper
        # between (the author, 2026-12-20): a frame's knots, no joint -- the sections and the label as without them
        outer = [r for r in rows if r[2] != "face"]
        px = wide(1.0)  # a px of the network's input in the drawing
        # the paper to each outer line: a px of it always left white, never crossed (the author, 2026-12-20: across a
        # tight window of three lines a square reads as a joint -- two sections)
        g0, g1 = max(0.0, (inner[0][0] - outer[0][1] - px) / 2), max(0.0, (outer[-1][0] - inner[-1][1] - px) / 2)
        m0, m1 = inner[0][0] - g0, inner[-1][1] + g1  # the largest
        cm, big = (m0 + m1) / 2, (m1 - m0) / 2
        bar = inner[0][2] == "mid"  # the bar's squares by their own rule (WIN1_BAR_SQ, the author, 2026-12-21)
        big = big if bar else min(big, (outer[-1][0] - outer[0][1]) / 6)  # type 3: a side a third of the paper between the outer lines at
        # most: as much white each side as the square (the author, 2026-12-22: squares filling the whole window)
        half = min(big, 1.5 * lw + (big - 1.5 * lw) * look.get("sqk", 1.0))
        if inner[0][2] == "mid":  # the bar's squares: WIN1_BAR_SQ of its widths, small (the author, 2026-12-21)
            half = min(big, WIN1_BAR_SQ * (inner[0][1] - inner[0][0]) / 2)
        q0, q1 = cm - half, cm + half
        bounds = [0.0] + sorted(look.get("jpos", ())) + [L] if big >= (lw / 2 if bar else 1.5 * lw) - 1e-6 else [0.0]  # no room for the
        # smallest square: none (the author, 2026-12-22; ~~half a line~~)
        for u, v in zip(bounds, bounds[1:]):
            n = max(1, int(round((v - u) / max(look["sq"] * t, WIN3_SQ_MIN / (_TSCALE or 1.0)))) - 1)
            for j in range(n):
                c = u + (v - u) * (j + 1) / (n + 1)
                rects.append((c - (q1 - q0) / 2, c + (q1 - q0) / 2, q0, q1))
    for c in look.get("jpos", ()):  # joints across the window at c from the first jamb: the borders of its sections
        if look.get("jkind") == "ticks" and len(rows) > 2:  # a pair of short ticks across the inner lines,
            # between the outer ones, never touching the faces
            for d in (-lw, lw):
                rects.append((c + d - lw / 2, c + d + lw / 2, rows[0][1], rows[-1][0]))
        else:  # a line across from face to face
            rects.append((c - lw / 2, c + lw / 2, rows[0][0], rows[-1][1]))
    return {"rows": rows, "band": (b0, b1), "flush": flush, "box": box, "narrow": narrow, "lw": lw, "sunk": (e, fl),
            "rects": rects, "knots": knots, "glass": glass, "mid": mid}


def room_side(wl, a, b, poly):
    """the side of an outer wall the plan's outline is on at the gap [a, b]: +1 or -1 across the wall (at()'s sign),
    None where neither or both points 3 px off the faces fall inside"""
    pg = np.array(poly, np.float32)
    inside = [s for s in (-1, 1) if cv2.pointPolygonTest(pg, tuple(map(float, at(wl.p0, wl.p1, (a + b) / 2,
                                                                                    s * (wl.t / 2 + 3)))), False) > 0]
    return inside[0] if len(inside) == 1 else None


def draw_window(img, wl, a, b, ink, rnd, look, band, solid=None, room=None):
    """a window of the plan's look in the gap [a, b] of wl: its lines as _reckon() reckons them for this wall at the
    network's input, drawn once -- nothing is measured after and no dice are thrown (rnd, band and solid are the
    callers': the band is window_band()'s of the same look, a wall it is None for holds no window). On the paper of
    the gap, in `ink` (the plan's offset over its wall, R78) or pale; by the look the dashed or the knotted middle of
    type 1, lines across the ends, frame blocks at the ends of a narrow band, joints, the frame sunk into the wall
    ends, a sill box off a face. A figured gap (R55) holds the window in its narrow part, with nothing of what the
    wall's own faces and ends carry: no box wider than the wall, no sunk frame, no sill box. Records for the label
    and the image entry: wl.win (the band as drawn), wl.bare, wl.pale, wl.thick, wl.sunk, wl.sillbox, wl.wlw"""
    t = wl.t
    for name, new in (("win", dict), ("bare", set), ("pale", set), ("thick", dict), ("sunk", dict), ("sillbox", dict),
                      ("wlw", dict)):
        if not hasattr(wl, name):
            setattr(wl, name, new())
    wl.wbox = look.get("type") == 2  # type 2's box labelled face to face of the box (2026-12-21)
    wl.sillbox.pop((a, b), None)
    fig = getattr(wl, "fig", {}).get((a, b))
    qa, qb = -t / 2, t / 2
    if fig:
        qa, qb = (qa, fig[1]) if fig[0] > 0 else (fig[1], qb)
        look = dict(look, wide=0.0, sunk=False, sill=False)
    if room and look.get("sill"):  # the sill box off the face into the room, never to the street (the author,
        # 2026-12-18); the band where it stands (room: the sign of the room's side across the wall)
        look = dict(look, sill_side=room)
    T, h, whole, q = _across(wl, qa, qb)
    lay = _reckon(look, T, (qb - qa) * (_TSCALE or 1.0), h, whole)
    if lay is None and look.get("mush"):  # the mush is thrown after the walls got their windows (window_band(), not
        # mush): its own step may not fit where the plain look did -- drawn by the plain look's lines, made mush after
        # (v101.23 stopped at 86% on such a type 4)
        lay = _reckon(dict(look, mush=False), T, (qb - qa) * (_TSCALE or 1.0), h, whole)
    if lay is None:
        raise ValueError(f"a window in a wall that cannot hold the plan's look: t {t:.2f}, look {look}")

    def edge(x):  # px off the axis of the place x; on a grid of pixels a whole one of them
        return q(_r(x / whole) * whole if whole else x)

    def wide(w):  # px in the drawing of w px at the network's input
        return q(w) - q(0.0)

    ja, jb = a - 0.5, b + 0.5  # the jambs: the gap's fill takes half a pixel past [a, b], as past each face
    nj = min(look.get("joints", 0), int((b - a) // max(t, 1.0)) - 1) if not fig and look.get("type") in (3, 4) else 0
    if nj > 0:  # sections about equal, within WIN_JOINT_JITTER of each other (the author, 2026-12-20: "not carried
        # away by asymmetry"), none shorter than the wall is thick (no slit)
        w_ = [1.0 + rnd.uniform(-WIN_JOINT_JITTER, WIN_JOINT_JITTER) for _ in range(nj + 1)]
        lens = [(b - a) * x / sum(w_) for x in w_]
        cs = [sum(lens[:j + 1]) for j in range(nj)]  # from a
        look = dict(look, jpos=[c + (a - ja) for c in cs])
    p = _parts(look, lay, T, t, jb - ja, q, whole, h)
    # ~~the sections butt against a pair of ticks (2026-12-20); type 5: a post cuts the cluster into sections~~ (the
    # author, 2026-12-21: one label over the whole span, window_labels(); type 5's posts not drawn)
    rows, (b0, b1), k = p["rows"], p["band"], lay["band"][2]
    flush, box, narrow, lw = p["flush"], p["box"], p["narrow"], p["lw"]
    sill = None
    if lay["sill"]:  # R45: on clean paper or an even floor alone, else the window without its sill box (Details)
        x, w, side = lay["sill"]
        s0, over = edge(x), look["sill_over"] * t
        qf, qo = (edge(0.0), s0) if side < 0 else (edge(T), s0 + wide(w))  # the face it stands off, its outer edge
        if _sill_clean(img, wl, ja - over, jb + over, qo):
            sill = (s0, s0 + wide(w), qf, qo, over)
    g = _TSCALE or 1.0
    Lg = (jb - ja) * g
    if not look.get("sill_door"):  # a pair end to end in the plans of either kind, the profiles' and the formulas'
        # (the author, 2026-12-25; docs/adr/0071: the step window is two windows)
        pair = look["pair"] if "pair" in look else rnd.random() < P_WIN_PAIR  # the stand sets it
        if pair and T >= WIN_PAIR_T_MIN and Lg >= 4 * T:
            window_paper(img, wl, a, b, ink)
            _win_pair(img, wl, a, b, ja, jb, qa, qb, T, g, ink, rnd)
            wl.bare.discard((a, b))
            wl.win[(a, b)] = (qa, qb, k)
            if not hasattr(wl, "wext"):
                wl.wext = {}
            wl.wext[(a, b)] = (qa, qb)
            if pale_wall(t):
                wl.pale.add((a, b))
            return
    if WIN_COLUMNS and look.get("brush") and not look.get("sill_door"):  # docs/adr/0069: the real window across the
        # gap, face to face, from jamb to jamb: its ends and joints as drawn, its middle stretched between them
        window_paper(img, wl, a, b, ink)
        col, parts = win_brush(look, T, Lg, rnd)
        flip = rnd.random() < 0.5  # which face is the street's: either
        n = len(col)
        step = (qb - qa) / n
        row = lambda r: qa + ((n - 1 - r) if flip else r) * step
        cuts = [0.0] + [x for r in parts for x in r[:2]] + [(jb - ja) * g]
        for x0, x1 in zip(cuts[::2], cuts[1::2]):  # the middle, stretched
            for r, v in enumerate(col):
                if v < WIN_PAPER_TONE - 0.5 and x1 > x0:
                    _bar(img, wl, ja + x0 / g, ja + x1 / g, row(r), row(r) + step, int(round(v)))
        for x0, _, patch in parts:  # the ends and joints, a cell a px
            for i, c in enumerate(patch):
                for r, v in enumerate(c):
                    if v < WIN_PAPER_TONE - 0.5:
                        _bar(img, wl, ja + (x0 + i) / g, ja + (x0 + i + 1) / g, row(r), row(r) + step, int(round(v)))
        wl.bare.discard((a, b))
        wl.win[(a, b)] = (qa, qb, k)
        if not hasattr(wl, "wext"):
            wl.wext = {}
        wl.wext[(a, b)] = (qa, qb)  # labelled face to face
        wl.wlw[(a, b)] = step
        if pale_wall(t):
            wl.pale.add((a, b))
        return
    ink, paper = window_paper(img, wl, a, b, ink, *((b0 + 0.5, b1 - 0.5) if box else ()))
    ink = _drawn_ink(look, ink)
    if pale_wall(t):  # pale windows: every window of a pale plan, one depth a plan
        wl.pale.add((a, b))
    wl.bare.discard((a, b))
    if narrow and (not look["rims"] or look.get("type") == 5):
        wl.bare.add((a, b))  # the faces drawn across the gap: drawn by band_lines(), counted apart (sheet.py)
    wl.win[(a, b)] = (qa, qb, k) if flush and not box else (b0 + 0.5, b1 - 0.5, k)
    if not hasattr(wl, "wext"):  # the window's first line and its last, the faces drawn across the gap among them
        wl.wext = {}
    wl.wext[(a, b)] = (min(r[0] for r in rows) + 0.5, max(r[1] for r in rows) - 0.5)
    wl.wlw[(a, b)] = max(q1 - q0 for q0, q1, _ in rows)  # the thickest line
    e, fl = p["sunk"]  # R66: the frame runs this far into each wall end, its box at the far end
    if e:
        wl.sunk[(a, b)] = e
        for s0, s1, c0 in ((ja - e, ja, ja - e), (jb, jb + e, jb + e - fl)):
            _clear(img, wl, s0, s1, b0, b1)
            _box(img, wl, c0, c0 + fl, b0, b1, ink, lw)
    if p.get("glass"):  # type 5: grey glass between the cluster's lines, under them
        _bar(img, wl, ja, jb, *p["glass"], int(round(ink + (WIN_PAPER_TONE - ink) * look["glass"])))
    for s0, s1, q0, q1 in p["rects"]:
        _bar(img, wl, ja + s0, ja + s1, q0, q1, ink)
    if p["knots"]:
        c, w, n = p["knots"]
        wl.thick[(a, b)] = (c, w, n, 3 * w)
    if sill:  # R45: a box of hair lines off the face, past the jambs
        s0, s1, qf, qo, over = sill
        _bar(img, wl, ja - over, jb + over, s0, s1, ink)
        for s in (ja - over, jb + over - (s1 - s0)):
            _bar(img, wl, s, s + s1 - s0, min(qf, qo), max(qf, qo), ink)
        wl.sillbox[(a, b)] = (lay["sill"][2], qo - 0.5 * lay["sill"][2], over, 1)


# ... the label ..................................................................................................

WIN_GROWN = False  # R102 for the windows (the author, 2026-12-17, a trial from v101.20): off -- a window's label is its gap
# alone, no piece of the wall at its ends; the doors, sliding doors and openings keep theirs


def window_label(wl, a, b, grow=True):
    """the label of the window cut [a, b] (spec_simulator_windows_from_pictures, the author, 2026-12-20): a plain
    rectangle, never figured -- along from reveal to reveal, to the far ends of a frame sunk into the wall ends (the
    widest white: the frame the window's, not the wall's); across from the window's first line to its last, the faces
    drawn across the gap among them (never into a niche, R55), a box wider than a thin wall and a sill box off a face
    outside it. grow: R102, its
    ends into the wall (gap_run()); False -- the gap alone, what the drawing and the windows' audit measure. The
    whole window: window_labels()"""
    s0, s1, lo, hi = _label_span(wl, a, b, grow)
    return seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=s1, n0=lo, n1=hi)


def window_labels(wl, a, b, grow=True):
    """the labels of the window cut [a, b]: one, the whole span from reveal to reveal over its joints (the author,
    2026-12-21: "the sections inside a span do not work, always label the whole span as one section"; ~~its sections,
    cut by its joints across, each a label of its own~~, 2026-12-20); a pair end to end two (P_WIN_PAIR, the author,
    2026-12-25: "not one window but two")"""
    m = getattr(wl, "wsplit", {}).get((a, b))
    if m is not None:  # a pair end to end (P_WIN_PAIR): two windows, each its own label, parted where they meet
        s0, s1, lo, hi = _label_span(wl, a, b, grow)
        return [seg_rect(wl.p0, wl.p1, wl.t, a=s0, b=m, n0=lo, n1=hi),
                seg_rect(wl.p0, wl.p1, wl.t, a=m, b=s1, n0=lo, n1=hi)]
    return [window_label(wl, a, b, grow)]


def _label_span(wl, a, b, grow):
    """-> (along: from, to; across: from, to) of the label of the window cut [a, b], window_label()"""
    ga, gb = gap_run(wl, a, b) if grow and WIN_GROWN else (a, b)
    band = getattr(wl, "win", {}).get((a, b))
    lo, hi = -wl.t / 2, wl.t / 2
    if band is None:  # no band chosen yet (before render())
        return ga, gb, lo, hi
    n0, n1, _ = band
    if n1 - n0 > wl.t + 1e-6:  # the box wider than its thin wall (G63): face to face of the wall, not the box; type 2's
        # face to face of the box (the author, 2026-12-21)
        return (ga, gb, n0, n1) if getattr(wl, "wbox", False) else (ga, gb, lo, hi)
    es = getattr(wl, "sunk", {}).get((a, b), 0.0)
    s0, s1 = min(ga, a - es), max(gb, b + es)  # to the widest white: a frame sunk into the wall ends the window's
    ext = getattr(wl, "wext", {}).get((a, b))
    if ext:  # across, from the window's first line to its last (spec_simulator_windows_from_pictures, "The label");
        # a line on a face's pixel is at the face
        lo, hi = (ext[0] if ext[0] - lo >= 1.0 else lo), (ext[1] if hi - ext[1] >= 1.0 else hi)
    f = getattr(wl, "fig", {}).get((a, b))
    if f:  # a figured gap (R55): its narrow part
        lo, hi = (lo, f[1]) if f[0] > 0 else (f[1], hi)
    return s0, s1, lo, hi


# ... mush windows ................................................................................................

def _by(pair, deg):
    return pair[0] + deg * (pair[1] - pair[0])


def window_round(before, m, fill):
    """mush windows: the tone round a window (its gap and label, the mask m) in the sheet `before` it was drawn -- the
    median of a ring of WIN_MUSH_RING px round it, the wall left out (WIN_MUSH_ROUND over its fill at least): the paper,
    or the floor of a toned room; the paper where the ring holds nothing else"""
    d = cv2.dilate(m, np.ones((2 * WIN_MUSH_RING + 1, 2 * WIN_MUSH_RING + 1), np.uint8))
    v = before[(d > 0) & (m == 0)].astype(np.float32)
    v = v[v >= fill + WIN_MUSH_ROUND]
    return float(np.median(v)) if v.size else float(WIN_PAPER_TONE)


def window_mush(img, before, wl, a, b, fill, deg):
    """mush windows: the window drawn in the gap [a, b] of wl made over by the plan's degree `deg` (mush_degree()) --
    its strip blurred by WIN_MUSH_BLUR px at the network's input, a third of the step of its lines at most, so that
    the stripes stay; after the blur its lines WIN_MUSH_LINES levels under the paper between them, never under the
    walls' fill, the paper between them never over the tone round the window; the gap WIN_MUSH_WAY (WIN_MUSH_WAY_SOLID
    by black walls) of the way from the walls' fill to that tone on average; what the window drew past its gap and
    label taken back to `before`, the sheet before it was drawn -> the grey between its lines"""
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b))], 1)
    cv2.fillPoly(m, [ipoly(window_label(wl, a, b, grow=False))], 1)  # a box wider than the wall: the gap and its label
    past = (img != before) & (m == 0)
    img[past] = before[past]
    ys, xs = np.nonzero(m)
    if xs.size == 0:
        return None
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    box, mb = img[y0:y1, x0:x1].astype(np.float32), m[y0:y1, x0:x1].astype(np.float32)
    paper, g = float(WIN_PAPER_TONE), _TSCALE or 1.0
    sur = window_round(before, m, fill)
    ink = np.clip((paper - box) / max(paper - float(box[mb > 0].min()), 1.0), 0.0, 1.0) * mb  # 1 a line, 0 the paper
    n0, n1, k = wl.win[(a, b)]
    sig = min(_by(WIN_MUSH_BLUR, deg), (n1 - n0) / (k - 1) * g / 3.0) / g  # in the sheet's px
    blur = cv2.GaussianBlur(ink, (0, 0), sig) / np.maximum(cv2.GaussianBlur(mb, (0, 0), sig), 1e-3)
    v = blur[mb > 0]
    blur = (blur - float(v.min())) / max(float(v.max()) - float(v.min()), 1e-6)  # 0 the paper between, 1 a line's core
    mean = float(blur[mb > 0].mean())
    way = fill + _by(WIN_MUSH_WAY if fill >= GREY_MIN else WIN_MUSH_WAY_SOLID, deg) * (sur - fill)  # the gap's mean
    # no grey strip with nothing seen in it, by any wall (the author, 2026-12-18; black walls first, then two crops of
    # pale strips on light grey walls, "we have fun, but we are in our right mind"): the lines as far under the paper
    # between them as the lightest mush's, the gap moved for them; a wall too light for it takes no mush (mush_room())
    lines = WIN_MUSH_LINES[0]
    way = max(fill + lines * (1.0 - mean), min(way, sur - lines * mean))
    c = min(lines, (way - fill) / max(1.0 - mean, 1e-6), (sur - way) / max(mean, 1e-6))
    grey = way + c * mean  # the lines at grey - c: never under the fill; the grey never over the tone round
    img[y0:y1, x0:x1][mb > 0] = np.round(grey - c * blur)[mb > 0].astype(np.uint8)
    return grey


# ... the doors' ink (R62), read by tools/training/generator/doors/doors.py .........................................................

def seen_ink(img, wl, a, b, ink):
    """R62: the ink of a door's lines in the gap [a, b] of wl -- the ink given, darkened where the median of the paper
    there (a floor tone, a tile) is not INK_CONTRAST over it"""
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(m, [ipoly(seg_rect(wl.p0, wl.p1, wl.t, a=a, b=b))], 1)
    px = img[m > 0]
    if px.size == 0:
        return ink
    paper = int(np.median(px if px.ndim == 1 else px.mean(axis=1)))
    return int(ink) if paper - INK_CONTRAST >= ink else int(max(0, paper - INK_CONTRAST))


# ... at a window, and none: balconies (R47), the pieces (R53), a line along the outer face (R69) ..........................

def draw_balcony(img, wl, a, b, ink, rnd, poly, walls_mask, avoid=None, door=False):
    """R47: a balcony outline off the outer face of a window or a door (the face whose point 3 px off it is outside
    the plan's outline), about as long as the gap, 0.3-1 of its length deep, a cross in P_BALCONY_CROSS of them; not
    drawn over another wall, over avoid (the label of a door that swings out) or off the canvas. Unlabelled. No side
    along the wall's face (2026-12-18: out of a window too); out of a door (door: any but a window) no line crosses
    the passage, no cross (R54)"""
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
    if door:  # out of a door all of it beyond the passage's clearance (R54): no side inside the gap, deeper than it
        e0, e1 = max(e0, 4.0), max(e1, 4.0)
        depth = max(depth, min(max(CLEAR_MIN * t, CLEAR_DEPTH * L), CLEAR_MAX * SIZE) + 7)  # the second outline 3 px in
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
    edge = np.zeros_like(m)
    cv2.polylines(edge, [ipoly(r)], True, 1, lw_(3))
    if (not door or avoid is not None) and in_passage(edge):  # R54: a window's or a swing door's balcony keeps out of
        # a passage beside it (a sliding door's own clearance is its: its balcony lies beyond it)
        return
    p = ipoly(r)

    def outline(q):  # the face side (corners 0-1 when the balcony is on +n, 2-3 on -n) left open, out of a window too
        # (the author, 2026-12-18: it lay on the window's outer face line in the full ink -- a black stick by the pale
        # lines of the window, one line of another weight inside its label)
        cv2.polylines(img, [q[[1, 2, 3, 0]] if s > 0 else q[[2, 1, 0, 3]]], False, ink, lw_(1), cv2.LINE_AA)

    outline(p)
    if rnd.random() < P_BALCONY_DOUBLE:  # R47: a second outline inside, background as the first
        g = rnd.uniform(1.5, 3.0)
        r2 = seg_rect(wl.p0, wl.p1, t, a=a - e0 + g, b=b + e1 - g, n0=q0 + (g if s > 0 else g),
                      n1=q1 - (g if s > 0 else g))
        outline(ipoly(r2))
    if rnd.random() < P_BALCONY_CROSS and not door:
        cv2.line(img, tuple(int(v) for v in p[0]), tuple(int(v) for v in p[2]), ink, lw_(1), cv2.LINE_AA)
        cv2.line(img, tuple(int(v) for v in p[1]), tuple(int(v) for v in p[3]), ink, lw_(1), cv2.LINE_AA)


def flush_kinds():
    """R53 (the author, 2026-12-17: "any furniture"): every piece the furniture draws -- not the classes' own looks
    (a fireplace) and not the arcs that read as doors"""
    return [k for k in _FURN_SIZE if k not in ("fireplace", "stair-arc", "arc-free", "arc-swing")]


def pieces_at_windows(img, walls, gap_mask, poly, rnd):
    """R53: AT_WIN_TOILET of the small windows of the outer walls (axis-aligned) get a toilet right against them inside,
    0-2 px off the face, AT_WIN_TOILET_BIG of the larger ones a toilet of its own size anywhere along them; of the rest
    AT_WIN_OUT a furniture symbol pressed to the outer face, 0-4 px off it, AT_WIN_OUT_ALONG of the window long.
    Besides (2026-12-17), on each side apart AT_WIN_FLUSH of the windows a piece of any furniture right against the
    face, AT_WIN_FLUSH_ALONG of the window long, thrown again up to AT_WIN_FLUSH_TRIES times. On free paper only (as R50), unlabelled -> how many drawn"""
    forbid = _glued_forbid(walls, gap_mask)
    pg = np.array(poly, np.float32)
    ink = rnd.randint(max(60, _WLOOK["ink"] + 40), 170) if rnd.random() < 0.7 else _WLOOK["ink"]
    kinds = flush_kinds()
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
            pieces = []  # (side, kind, along, depth, paper to the face, start along the wall)
            if b - a <= AT_WIN_SMALL * SIZE and rnd.random() < AT_WIN_TOILET:  # a toilet under a small window
                along = max(8.0, (b - a) * rnd.uniform(0.6, 1.1))
                pieces.append((-out[0], "toilet", along, along * rnd.uniform(1.4, 1.9),
                               rnd.choice([0, 0, 1, 2]) + (WIN_STEP - 1) * _HAIR,  # R53 (2026-12-09): paper to its line
                               mid - along / 2 + rnd.uniform(-0.15, 0.15) * (b - a)))
            elif b - a > AT_WIN_SMALL * SIZE and rnd.random() < AT_WIN_TOILET_BIG:  # a toilet at a larger window
                along = _FURN_SIZE["toilet"][0] * PX * rnd.uniform(0.9, 1.2)
                pieces.append((-out[0], "toilet", along, along * rnd.uniform(1.4, 1.9),
                               rnd.choice([0, 0, 1, 2]) + (WIN_STEP - 1) * _HAIR, rnd.uniform(a, max(a, b - along))))
            elif rnd.random() < AT_WIN_OUT:  # a piece outside, at the outer face
                along = (b - a) * rnd.uniform(*AT_WIN_OUT_ALONG)
                pieces.append((out[0], rnd.choice(AT_WIN_KINDS), along, max(8.0, along * rnd.uniform(0.3, 0.8)),
                               rnd.choice([0, 0, 1, 2, 3, 4]) + (WIN_STEP - 1) * _HAIR,
                               mid - along / 2 + rnd.uniform(-0.2, 0.2) * (b - a)))
            if rnd.random() < AT_WIN_CLOSET:  # built-in cabinets inside, along the window (ADR 0063)
                door = (_DOOR_W if globals().get("_DOOR_W") is not None else sum(DOOR_LEN) / 2) * SIZE * _DK
                along = (b - a) * rnd.uniform(*AT_WIN_CLOSET_ALONG)
                pieces.append((-out[0], "closet", along, max(8.0, door * rnd.uniform(*AT_WIN_CLOSET_DEPTH)),
                               rnd.choice([0, 1, 2, 3]) + (WIN_STEP - 1) * _HAIR,
                               mid - along / 2 + rnd.uniform(-0.15, 0.15) * (b - a)))
            for sgn, what, along, depth, gap, s0 in pieces:
                drawn += _piece_at(img, forbid, wl, mid, h, sgn, what, along, depth, gap, s0, ink, rnd)
            for sgn in (-out[0], out[0]):  # besides: right against the face, inside and outside apart
                if rnd.random() < AT_WIN_FLUSH:
                    for _ in range(AT_WIN_FLUSH_TRIES):
                        what = rnd.choice(kinds)
                        along = (b - a) * rnd.uniform(*AT_WIN_FLUSH_ALONG)
                        depth = _FURN_SIZE[what][1] * PX * rnd.uniform(0.8, 1.2)  # its own depth
                        s0 = mid - along / 2 + rnd.uniform(-0.1, 0.1) * (b - a)
                        if _piece_at(img, forbid, wl, mid, h, sgn, what, along, depth, 0.0, s0, ink, rnd):
                            drawn += 1
                            break
    return drawn


def _piece_at(img, forbid, wl, mid, h, sgn, what, along, depth, gap, s0, ink, rnd):
    """R53: one piece against the face sgn of a window of wl, gap px of paper off it -> 1 drawn, 0 not (no free paper,
    off the sheet, or a solid stroke); forbid takes its place"""
    short = max(8.0, 2 * _WLOOK["t_med"])  # R10: the short side two median thicknesses at least
    s0 -= (max(along, short) - along) / 2  # widened about the same middle
    along, depth = max(along, short), max(depth, short)
    # checked from 5 px off the face: a window's sill line and its face lines (R45) lie closer, and a piece
    # stands over them as it stands over the sill of a real window
    m = _glued_place(img, forbid, wl, s0, along, sgn, depth + gap + 1, start=5.0)
    if m is None:
        return 0
    P = _symbol(what, along, depth, ink, rnd)  # the back at the top, against the wall
    if solid_stroke(P, _WLOOK["t_med"]):  # R1
        return 0
    if gap == 0.0:  # right against the face (2026-12-17): the paper the symbol leaves at its back cut off
        rows = np.where(P.min(axis=1) < 200)[0]
        if rows.size == 0:
            return 0
        P = P[rows[0]:]
        depth = float(P.shape[0])  # its back on the face, wherever the face lies
    nx, ny = (lambda p, q: (p[0] - q[0], p[1] - q[1]))(at(wl.p0, wl.p1, mid, sgn), at(wl.p0, wl.p1, mid))
    P = np.rot90(P, 2 if ny < -0.5 else 0 if ny > 0.5 else 1 if nx > 0.5 else 3)
    c0 = at(wl.p0, wl.p1, s0, sgn * (h + gap))
    c1 = at(wl.p0, wl.p1, s0 + along, sgn * (h + gap + depth))
    X, Y = int(round(min(c0[0], c1[0]))), int(round(min(c0[1], c1[1])))
    ph, pw = P.shape
    if X < 2 or Y < 2 or X + pw > CW - 2 or Y + ph > CH - 2:
        return 0
    np.minimum(img[Y:Y + ph, X:X + pw], P, out=img[Y:Y + ph, X:X + pw])
    forbid |= cv2.dilate(m, np.ones((5, 5), np.uint8))
    _look("wall")
    return 1


def face_lines(img, walls, poly, ink, rnd):
    """docs/adr/0006 R69: on FACE_LINE_WALLS straight outer walls with two windows or more (and no other cut but plain
    empty gaps) 1-2 hair lines along the outer face, WIN_STEP - 1 .. WIN_STEP + 2 hair widths off it, WIN_STEP apart, from the first window to the last, each
    end run on to the wall's end in half of them; unlabelled -> how many walls"""
    pg = np.array(poly, np.float32)
    cand = [wl for wl in walls if wl.outer and not wl.pillar and not is_tilted(wl.p0, wl.p1)
            and sum(c[2] == "window" for c in wl.cuts) >= 2
            and all(c[2] == "window" or (c[2] == "empty" and c[4] == 1) for c in wl.cuts)]  # R54: none over a passage
    rnd.shuffle(cand)
    done = 0
    for wl in cand[:rnd.randint(*FACE_LINE_WALLS)]:
        q = at(wl.p0, wl.p1, wl.len / 2, wl.t / 2 + 3)
        sgn = 1 if cv2.pointPolygonTest(pg, (float(q[0]), float(q[1])), False) < 0 else -1
        if any(box[0] == sgn for box in getattr(wl, "sillbox", {}).values()):
            continue  # a sill box on the outer face: the line would run through it, inside the window's label (2026-12-15)
        wins = [c for c in wl.cuts if c[2] == "window"]
        s0 = -wl.e0 if rnd.random() < 0.5 else wins[0][0]
        s1 = wl.len + wl.e1 if rnd.random() < 0.5 else wins[-1][1]
        off = rnd.uniform(WIN_STEP - 1, WIN_STEP + 2) * _HAIR  # R69 (2026-12-09): two hair widths of paper to the window
        for j in range(rnd.choice([1, 2])):
            d = sgn * (wl.t / 2 + 0.5 + off + WIN_STEP * j * _HAIR)
            cv2.line(img, ipoly([at(wl.p0, wl.p1, s0, d)])[0], ipoly([at(wl.p0, wl.p1, s1, d)])[0], ink, _HAIR,
                     cv2.LINE_AA)
        done += 1
    return done

