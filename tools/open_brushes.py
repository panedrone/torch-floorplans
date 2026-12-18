"""
=== panedrone: the brushes of the openings (docs/adr/0043; spec_simulator_openings, "The brushes"): which dashed lines a
wall takes, reckoned here once, at design time, not while a plan is drawn.

Read from 90 real openings kept with the author (2026-12-17): the dashes do not grow with the wall -- a dash 3-7 px,
a gap 3-5 px, a line 1 px wide in walls under 9 px and 2 px from 9 px (all at the network's input); the wall only sets
where the lines stand: on its faces (a double line, a single one on a face) or on its axis (a single line, thin walls
only). table() gives every wall brush the opening brushes that fit it; section() lays an opening brush across a wall;
the test (tests/test_open_brushes.py) checks every pair at every thickness: no dashed line turns solid (a window's
line), no two lines merge into one band. Nothing here draws.
"""

WALLS = {"thin": (4.0, 9.0), "middle": (9.0, 14.0), "thick": (14.0, 28.0)}  # px at the network's input, as the sliders'
STYLES = ("solid", "grey", "grey-framed")
DASH = (3.0, 7.0)  # a dash, px at the network's input, whatever the wall
GAP = (3.0, 5.0)  # the paper between two dashes
DASH_MIN = 2.0  # on a short gap the dashes and their gaps shorter, down to this, then the opening becomes wall
DASHES = 5  # a line of this many dashes at least (never one or two)
LINE_W = (1.0, 2.0)  # the line's width: 1 px in walls under LINE_W_FROM, 2 px from it
LINE_W_FROM = 9.0
PAPER_MIN = 3.0  # two lines keep this much paper between them (the antialiased edges take a pixel of it), else
# they read as one band: a double line from a wall of 5 px

# the three opening brushes: the wall classes each takes, where its lines stand
BRUSHES = {
    "double": dict(walls=("thin", "middle", "thick"), lines="faces"),
    "face": dict(walls=("thin", "middle", "thick"), lines="face"),
    "axis": dict(walls=("thin", "middle", "thick"), lines="axis"),  # any wall: the author, 2026-12-13, "both
    # positions"; ~~thin walls only~~ (read off the 90 kept, 2026-12-17, not the author's word; withdrawn 2026-12-18 on 2.jpeg:
    # a line on the axis of a thick wall)
}


def line_w(T):
    """the width of an opening's line in a wall T px thick at the network's input"""
    return LINE_W[1] if T >= LINE_W_FROM else LINE_W[0]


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


def dashes(L, dash, gap):
    """the dash and the gap of a line L px long at the network's input: as thrown, shorter on a short line so that
    DASHES dashes fit, down to DASH_MIN each; None: not even that fits (the opening becomes wall)"""
    k = min(1.0, L / (DASHES * (dash + gap)))
    d, g = dash * k, gap * k
    return None if min(d, g) < DASH_MIN - 1e-9 else (d, g)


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
