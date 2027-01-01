"""
=== panedrone: the brushes of the sliding doors (docs/adr/0043; spec_simulator_sliding_doors, "The brushes" and "The
brushes in numbers"): which sliding doors a wall takes, reckoned here once, at design time, not while a plan is drawn.

A wall brush is a wall at the network's input: its class of thickness (thin, middle, thick) and its style (solid,
grey, grey-framed). A slider brush is one of the looks of the spec; its leaves are thin and never follow the wall (3-4 px
whatever the wall: the patio door in a main wall; the thin wall's halves 1-2 px, 2026-12-18). table() gives every wall brush the slider brushes
that fit it, each with the thicknesses of the wall it fits (the bounds of the wall's multiplier: the multiplier
thickens the wall alone) and the textures its tone allows. section() lays a slider brush across a wall; the test
(tests/test_slide_brushes.py) checks every pair at every thickness against the spec's first rule -- no sliding door
looks like a window -- before any plan is drawn. Nothing here draws.
"""

WALLS = {"thin": (4.0, 9.0), "middle": (9.0, 14.0), "thick": (14.0, 28.0)}  # px at the network's input
THIN_MIN = 3.0  # the sliders alone: a wall under the thin class from this many px still a thin one (the real thin-wall
# sliders down to 3 px, 2026-12-18); the other brushes keep WALLS
STYLES = {"solid": (0, 60), "grey": (110, 150), "grey-framed": (110, 210)}  # the fill's tone (solid: its ink)
LEAF = (3.0, 4.0)  # a leaf across, px at the network's input, whatever the wall
OUTLINE_MIN = 4.0  # an empty outline this wide at least; a thinner leaf is filled grey (an empty one reads as two hairs)
FACE_GAP = 1.0  # the leaves inside a wall keep this far off each face
FACE_OFF = (1.0, 3.0)  # a leaf slid out along a face: this far off it
GREY_FILL = (140, 215)  # a leaf filled grey
GREY_OVER = 30  # ... by a grey wall this many levels lighter than the wall at least
SUNK_BAND = (7.5, 10.0)  # the sunk snake: the band of its leaves (two leaves of 3-4 px and the paper between)
PAPER = 2.0  # the paper between two tracks, px at the network's input (docs/adr/0104, the author, 2026-12-30: a sliding
# door is two leaves apart with paper seen between them -- 2 px outlive the sheet's shrinking wherever the tracks fall
# on the pixels; at 1 px, half a leaf before, the leaves of a thin wall closed into one line, a gate or a thin wall)
OVER = (0.06, 0.15)  # leaves overlapping by this share of a leaf
SLID_OUT = (0.3, 0.6)  # a leaf slid past the jamb: run out over this share of the gap

# the slider brushes: the wall classes each takes, its leaves and tracks, where across the wall, the place; leaf,
# tex: the leaves' widths and textures a brush keeps to
BRUSHES = {
    # ~~"face": two grey leaves along a face of a thin wall, the gap empty~~ (the author, 2026-12-18, docs/adr/0046: an
    # empty gap in a thin wall with something thin beside it taught "a sliding door" where a plan has an empty gap
    # and its mark)
    "snake": dict(walls=("middle", "thick"), leaves=(2,), tracks=(2,), where="middle", place="any"),
    "slid": dict(walls=("middle",), leaves=(2,), tracks=(1,), where="middle", place="inner"),
    "sunk": dict(walls=("thick",), leaves=(2,), tracks=(2,), where="sunk", place="any"),
    # ~~tracks=(2, 3)~~ (the author, 2026-12-20: "the waterfall constructions out of the generator" -- three or four
    # leaves stepping down three tracks one after another): two tracks only
    "wide": dict(walls=("thick",), leaves=(3, 4), tracks=(2,), where="middle", place="outer"),
    # ~~"pocket": one leaf running into a slot of the wall~~ (the author, 2026-12-27, docs/adr/0082: one leaf in the gap,
    # "in fact we show a window and call it a slider")
    # the author, 2026-12-18 ("you see yourself that they exist"; two tracks in a thin wall had been
    # forbidden "out of despair"): half the real sliders stand in thin walls (167 of 344), drawn so
    "halves": dict(walls=("thin", "middle"), leaves=(2,), tracks=(2,), where="middle", place="any", leaf=(1.0, 2.0),
                   tex=("ink",)),  # two thin leaves in the ink about the axis, overlapping in the middle
}


def paper(tex):
    """the paper between two tracks for a leaf of this texture: a hollow leaf ("outline") none, the two side by side on
    one common line, as real drawings have them; a solid one (grey, ink) PAPER (the author, 2026-12-30, docs/adr/0104)"""
    return 0.0 if tex == "outline" else PAPER


def section(brush, T, lw, m, at=0.5, g=PAPER):
    """the leaves of `brush` across a wall T px thick, lw px each on m tracks, from face 0 to face T: [(q0, q1)] the
    tracks' bands in px (off the wall: below 0 or past T), or None where the brush does not fit. at: where a band
    narrower than the wall stands between its two extreme places (0: by face 0, 1: by face T; the sunk snake); g: the
    paper between two tracks (paper()), the halves always PAPER"""
    leaf = BRUSHES.get(brush, {}).get("leaf", LEAF)
    if not min(leaf) <= lw <= max(leaf):
        return None
    if brush == "halves":  # inside the wall about its axis, paper between them, FACE_GAP off each face (the
        # author, 2026-12-18: the two leaves together never as thick as the thin wall -- on the faces they read as the
        # wall itself, or a window's two lines)
        x0 = (T - 2 * lw - PAPER) / 2
        return [(x0, x0 + lw), (x0 + lw + PAPER, x0 + 2 * lw + PAPER)] if x0 >= FACE_GAP - 1e-9 else None
    band = m * lw + (m - 1) * g  # m tracks
    room = T - 2 * FACE_GAP
    if band > room + 1e-9:
        return None
    if brush == "sunk" and not SUNK_BAND[0] - 1e-9 <= band <= SUNK_BAND[1] + 1e-9:
        return None
    x0 = FACE_GAP + (room - band) * (at if brush == "sunk" else 0.5)
    return [(x0 + j * (lw + g), x0 + j * (lw + g) + lw) for j in range(m)]


def textures(style, tone, lw):
    """the textures a leaf lw px wide may take in a wall of this style and tone: "outline" (white inside, in the ink;
    OUTLINE_MIN wide at least), "grey" (a fill, as (lo, hi), never darker than the wall)"""
    out = {}
    if lw >= OUTLINE_MIN:
        out["outline"] = True
    lo = GREY_FILL[0] if style == "solid" else max(GREY_FILL[0], tone + GREY_OVER)
    if lo <= GREY_FILL[1]:
        out["grey"] = (lo, GREY_FILL[1])
    return out


def fits(brush, T, style, tone):
    """the ways a slider brush fits a wall T px thick of this style and tone: [(lw, m, texture)]"""
    b = BRUSHES[brush]
    ways = []
    for m in b["tracks"]:
        for lw in b.get("leaf", LEAF):
            if brush == "halves":  # a line in the ink
                if section(brush, T, lw, m) is not None:
                    ways.append((lw, m, "ink"))
                continue
            for tex in textures(style, tone, lw):
                if tex in b.get("tex", (tex,)) and section(brush, T, lw, m, g=paper(tex)) is not None:
                    ways.append((lw, m, tex))
    return ways


def table(step=0.25):
    """the table of ADR 0043 for the sliding doors: {(wall class, style): {slider brush: {"T": (lo, hi) the wall's
    thicknesses it fits at every tone of the style, "ways": [(lw, m, texture)] at the thinnest of them}}}"""
    out = {}
    for wc, (t0, t1) in WALLS.items():
        for style, (g0, g1) in STYLES.items():
            row = {}
            for brush, b in BRUSHES.items():
                if wc not in b["walls"]:
                    continue
                Ts = [t0 + k * step for k in range(int(round((t1 - t0) / step)) + 1)]
                ok = [T for T in Ts if all(fits(brush, T, style, g) for g in (g0, g1))]
                if ok:
                    row[brush] = {"T": (ok[0], ok[-1]), "ways": fits(brush, ok[0], style, g1)}
            out[(wc, style)] = row
    return out


if __name__ == "__main__":
    for key, row in table().items():
        print(key, {k: v["T"] for k, v in row.items()})
