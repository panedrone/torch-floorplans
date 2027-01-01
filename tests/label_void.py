"""The principle "A label does not take emptiness" (the author, 2026-12-27; docs/specs/simulator/spec_simulator_principles.md)
measured on a drawing whose wall runs along x: cut a label into lines one px wide, across the wall and along it; a line
with no ink inside the label is bare paper the label took. The longest run of such lines side by side is the void."""
import cv2
import numpy as np

INK_UNDER = 200  # darker than this is drawn
VOID_MAX = 4  # px: the gap of a dashed arc (sp.ARC_DASH, 3 px) and a pixel of its rounding


def _run(empty):
    best = cur = 0
    for e in empty:
        cur = cur + 1 if e else 0
        best = max(best, cur)
    return best


def void(img, poly, reach=0):
    """-> (the longest run of empty lines met going along the wall, across it), px. reach: ink this many px off the
    label across the wall fills a line too -- a sliding door's label is the band of its leaves, the jamb boxes it
    runs through are drawn wider than it, white within"""
    grey = img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    m = np.zeros(grey.shape, np.uint8)
    cv2.fillPoly(m, [np.round(np.float32(poly).reshape(-1, 2)).astype(np.int32)], 1)
    near = cv2.dilate(m, np.ones((2 * reach + 1, 1), np.uint8)) if reach else m
    ink = (near > 0) & (cv2.erode(grey, np.ones((3, 3), np.uint8)) < INK_UNDER)  # a line on the label's very edge counts
    out = []
    for axis in (0, 1):
        inside = np.flatnonzero(m.any(axis))
        out.append(_run(~ink.any(axis)[inside[0]:inside[-1] + 1]) if len(inside) else 0)
    return tuple(out)


def margin(img, poly, trim=3):
    """-> px between a long edge of the label and the nearest drawn line, the larger of the two edges: the bare paper a
    label of a gap takes across its wall beside its lines (an opening of one line labelled from face to face: the
    author, 2026-12-28). The wall ends do not count: trim px off either end of the label are left out. A label with
    no ink at all -> its whole width"""
    grey = img if img.ndim == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    m = np.zeros(grey.shape, np.uint8)
    cv2.fillPoly(m, [np.round(np.float32(poly).reshape(-1, 2)).astype(np.int32)], 1)
    cols = np.flatnonzero(m.any(0))[trim:-trim or None]
    rows = np.flatnonzero(m.any(1))
    if not len(cols) or not len(rows):
        return 0
    ink = (grey[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1] < INK_UNDER).any(1)
    if not ink.any():
        return len(rows)
    drawn = np.flatnonzero(ink)
    return int(max(drawn[0], len(rows) - 1 - drawn[-1]))
