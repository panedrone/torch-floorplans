"""
=== panedrone: the brushes of the sliding doors (docs/adr/0043; spec_simulator_sliding_doors, "The brushes" and "The
brushes in numbers"): which sliding doors a wall takes, reckoned here once, at design time, not while a plan is drawn.

A wall brush is a wall at the network's input: its class of thickness (thin, middle, thick) and its style (solid,
grey, grey-framed). A slider brush is one of the seven looks of the spec; its leaves are thin and never follow the
wall (3-4 px whatever the wall: the patio door in a main wall). table() gives every wall brush the slider brushes
that fit it, each with the thicknesses of the wall it fits (the bounds of the wall's multiplier: the multiplier
thickens the wall alone) and the textures its tone allows. section() lays a slider brush across a wall; the test
(tests/test_slide_brushes.py) checks every pair at every thickness against the spec's first rule -- no sliding door
looks like a window -- before any plan is drawn. Nothing here draws.
"""

WALLS = {"thin": (4.0, 9.0), "middle": (9.0, 14.0), "thick": (14.0, 28.0)}  # px at the network's input
STYLES = {"solid": (0, 60), "grey": (110, 150), "grey-framed": (110, 210)}  # the fill's tone (solid: its ink)
LEAF = (3.0, 4.0)  # a leaf across, px at the network's input, whatever the wall
OUTLINE_MIN = 4.0  # an empty outline this wide at least; a thinner leaf is filled grey (an empty one reads as two hairs)
FACE_GAP = 1.0  # the leaves inside a wall keep this far off each face
FACE_OFF = (1.0, 3.0)  # leaves on a face: this far off it
GREY_FILL = (140, 215)  # a leaf filled grey
GREY_OVER = 30  # ... by a grey wall this many levels lighter than the wall at least
SUNK_BAND = (9.0, 12.0)  # the sunk snake: the band of its leaves
POCKET_MIN = 7.0  # the pocket: a wall this thick at least
OVER = (0.06, 0.15)  # leaves overlapping by this share of a leaf
SLID_OUT = (0.3, 0.6)  # a leaf slid past the jamb: run out over this share of the gap

# the seven slider brushes: the wall classes each takes, its leaves and tracks, where across the wall, the place; leaf,
# tex: the leaves' widths and textures a brush keeps to (the leaves on a face: grey, 3 px)
BRUSHES = {
    "face": dict(walls=("thin",), leaves=(2,), tracks=(2,), where="face", place="inner", leaf=(3.0,), tex=("grey",)),
    "snake": dict(walls=("middle", "thick"), leaves=(2,), tracks=(2,), where="middle", place="any"),
    "step": dict(walls=("middle",), leaves=(2, 3), tracks=(2,), where="middle", place="any"),
    "slid": dict(walls=("middle",), leaves=(2,), tracks=(1,), where="middle", place="inner"),
    "sunk": dict(walls=("thick",), leaves=(2,), tracks=(2,), where="sunk", place="any"),
    "wide": dict(walls=("thick",), leaves=(3, 4), tracks=(2, 3), where="middle", place="outer"),
    "pocket": dict(walls=("thin", "middle", "thick"), leaves=(1,), tracks=(1,), where="middle", place="inner"),
}


def section(brush, T, lw, m, at=0.5):
    """the leaves of `brush` across a wall T px thick, lw px each on m tracks, from face 0 to face T: [(q0, q1)] the
    tracks' bands in px (off the wall: below 0 or past T), or None where the brush does not fit. at: where a band
    narrower than the wall stands between its two extreme places (0: by face 0, 1: by face T; the sunk snake)"""
    if not LEAF[0] <= lw <= LEAF[1]:
        return None
    if brush == "face":  # off the wall along face 0: two tracks, a leaf of paper between
        off = FACE_OFF[0] + (FACE_OFF[1] - FACE_OFF[0]) * at
        return [(-off - lw, -off), (-off - 3 * lw, -off - 2 * lw)]
    if brush == "pocket" and T < POCKET_MIN:
        return None
    band = (2 * m - 1) * lw  # m tracks, a leaf of paper between every two: the step seen
    room = T - 2 * FACE_GAP
    if band > room + 1e-9:
        return None
    if brush == "sunk" and not SUNK_BAND[0] - 1e-9 <= band <= SUNK_BAND[1] + 1e-9:
        return None
    x0 = FACE_GAP + (room - band) * (at if brush == "sunk" else 0.5)
    return [(x0 + 2 * j * lw, x0 + 2 * j * lw + lw) for j in range(m)]


def textures(style, tone, lw):
    """the textures a leaf lw px wide may take in a wall of this style and tone: "outline" (white inside, in the ink;
    OUTLINE_MIN wide at least), "grey" (a fill, as (lo, hi), never darker than the wall), "ink" (the stepped line's
    bar)"""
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
            if section(brush, T, lw, m) is None:
                continue
            if brush == "step":  # a bar in the ink, a leaf wide
                ways.append((lw, m, "ink"))
                continue
            for tex in textures(style, tone, lw):
                if tex in b.get("tex", (tex,)):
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
