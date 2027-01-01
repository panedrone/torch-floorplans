"""
=== panedrone: the brushes of the openings (docs/adr/0043; spec_simulator_openings, "The brushes"): which dashed lines a
wall takes, reckoned here once, at design time, not while a plan is drawn.

Read from 90 real openings kept with the author (2026-12-17): the dashes do not grow with the wall -- a dash 5-8 px,
a gap 3-4 px (all at the network's input; 2026-12-21, the author's drawing; was 3-7 and 3-5), thrown once a drawing (2026-12-21); the line is the drawing's thin line; the
lines stand on the wall's faces, a double line, or one line alone on a face or on the axis (~~withdrawn 2026-12-21~~,
back 2026-12-28 as v101.35 had them: docs/adr/0091). table() gives every wall brush the opening brushes that fit it; section() lays an opening brush across a wall;
the test (tests/test_open_brushes.py) checks every pair at every thickness: no dashed line turns solid (a window's
line), no two lines merge into one band. Nothing here draws.
"""


WALLS = {"thin": (4.0, 9.0), "middle": (9.0, 14.0), "thick": (14.0, 28.0)}  # px at the network's input, as the sliders'
STYLES = ("solid", "grey", "grey-framed")
DASH = (5, 8)  # a dash, whole px at the network's input, whatever the wall: the author's drawing of 2026-12-21 (a dash
# 5-6 px between two rooms, 7-8 px under a kitchen); ~~(3.0, 7.0) until 2026-12-21; (1.0, 2.0) the same day~~ (dashes as
# short as the line is wide read as beads, not as a hand's dashed line)
GAP = (3, 4)  # the paper between two dashes, whole px: about 3 px on the same drawing; ~~from 0.75 of the dash, 2 px at
# least, to 4 px~~ (2026-12-21, withdrawn the same day on the author's drawing: there the gap is about half the dash)
DASHES = 5  # a line of this many dashes at least (never one or two)
LINE_W = (1.0,)  # ~~(1.0, 2.0): 1 px in walls under 9 px, 2 px from it~~ (the author, 2026-12-21: "implausibly bold";
# the line is the drawing's thin line, _GAP_HAIR, about 1 px at the input whatever the wall)
PAPER_MIN = 3.0  # two lines keep this much paper between them (the antialiased edges take a pixel of it), else
# they read as one band: a double line from a wall of 5 px

# the three opening brushes: the wall classes each takes, where its lines stand, its weight in a plan's throw: one line
# or two even (the author, 2026-12-30, docs/adr/0106), the one line on a face or on the axis even; one line is drawn with no label (docs/adr/0109)
BRUSHES = {
    "double": dict(walls=("thin", "middle", "thick"), lines="faces", weight=2),
    "face": dict(walls=("thin", "middle", "thick"), lines="face", weight=1),  # one line on a face
    "axis": dict(walls=("thin", "middle", "thick"), lines="axis", weight=1),  # one line on the axis, any wall (the author,
    # 2026-12-13: "both positions")
    # The two single lines: withdrawn by the author 2026-12-21 ("we throw out drawing and labelling openings with a
    # single dashed line"), the axis back in 0.1 on 2026-12-25 and withdrawn 2026-12-26; back by him 2026-12-28 as
    # v101.35 had them (v218 e060 found no opening of one line on a real drawing; docs/adr/0091). A wall too thin for
    # the double line takes one line (~~an empty passage~~)
}


def line_w(T):
    """the width of an opening's line at the network's input, whatever the wall (2026-12-21)"""
    return LINE_W[0]


def section(brush, T):
    """the lines of `brush` across a wall T px thick, from face 0 to face T: [(q0, q1)] their bands in px, or None
    where it does not fit (two lines with less than PAPER_MIN between them)"""
    w = line_w(T)
    if BRUSHES[brush]["lines"] == "axis":
        return [(T / 2 - w / 2, T / 2 + w / 2)]
    if BRUSHES[brush]["lines"] == "face":
        return [(0.0, w)]
    if T - 2 * w < PAPER_MIN - 1e-9:
        return None
    return [(0.0, w), (T - w, T)]


def throw(r):
    """the drawing's dash and gap at the network's input, whole px, by the dice r (random.Random or the module)"""
    return float(r.randint(*DASH)), float(r.randint(*GAP))  # whole px: fractional ones blur into one grey line


def dashes(L, dash, gap):
    """the dash and the gap of a line L px long at the network's input: the drawing's own, never shortened
    (2026-12-21); None: DASHES dashes of them do not fit (an empty passage there)"""
    return (dash, gap) if L >= DASHES * dash + (DASHES - 1) * gap - 1e-9 else None


def table(step=0.25):
    """{wall class: {opening brush: (lo, hi) the wall's thicknesses it fits}} -- the style does not change what fits"""
    out = {}
    for wc, (t0, t1) in WALLS.items():
        row = {}
        for brush, b in BRUSHES.items():
            if wc not in b["walls"]:
                continue
            Ts = [t0 + k * step for k in range(int(round((t1 - t0) / step)) + 1)]
            ok = [T for T in Ts if section(brush, T) is not None]
            if ok:
                row[brush] = (ok[0], ok[-1])
        out[wc] = row
    return out


if __name__ == "__main__":
    for wc, row in table().items():
        print(wc, row)
