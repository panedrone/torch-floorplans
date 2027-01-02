"""
=== panedrone: what a label holds at the network's input: no pale nothing is drawn and labelled (a pale dotted
opening over a gap the shrink has emptied teaches the network to find openings in the empty space between two walls).
Two measures of one object of a scene, on its grey picture as the network gets it:

- contrast(): how much darker its line is than what lies around it -- the median of a ring of RING px round the label,
  no other label's pixel in it (a window's ring is not its walls, a wall's not the wall it joins), less the mean of
  the label's darkest pixels as many as its long side is long: one line along it (a door's leaf; the label of a
  door is empty but for its leaf and swing: a deviation would not help, it is emptiness there). A label over nothing
  has none.
- deviation(): the spread (standard deviation) of the grey inside the label -- a window and a sliding door across
  their whole label, an opening across the
  band of its lines alone, the floor between them left out: its two outer thirds across the wall (a line on each
  face) or its middle third (one line on the axis), whichever spreads more. A label over one flat tone has none.
- dashes(): an opening's dashes seen as dashes (else a solid grey line between two walls is labelled an opening) --
  along each of its outer thirds and its middle third (a line on each face, on one face, on
  the axis) the darkest grey across it, a px a step, its spread, the greatest of the three; a solid line, the same
  all along, has none.

The limits (LEAST) are our own scenes' 1st percentile: measured on what we draw, not on other people's drawings.
tests/test_stand_<class>.py draws
SCENES scenes as a build draws them (scenes()) and fails when more than SHARE of a class's objects fall under its
limits -- the stand before every build (tools/training/generator/common/stand_check.py): a generator that draws a
class paler than it does now draws no set.
"""
import multiprocessing
import os
import time

import cv2
import numpy as np

from progress import progress

RING = 4  # px round the label at the network's input: its surroundings
DEV_OF = {"window": "label", "door-s": "label", "opening": "lines"}  # the classes whose deviation is measured, and where
LINES = 1 / 3  # an opening's lines: the outer third of its label across on each side
END = 2  # px along an opening's label left out at each end by dashes(): its jambs' edge
# class -> (the least contrast or None, the least deviation or None, the least dashes or None): our scenes' 1st
# percentile, by the build's plans and augmentation, each set on samples of 600 scenes (the opening's contrast and
# deviation on 6000 scenes, the sliding door's deviation, the opening's dashes and the doors' contrast on 4800), the
# objects under the limits looked at by eye. A window's contrast is none of its look: a light window on a grey floor is
# lighter than its ring, and seen by its lines (the deviation)
LEAST = {"wall": (77, None, None), "window": (None, 12, None), "door": (69, None, None),
         "door-s": (64, 27, None), "opening": (33, 16, 15)}
MEASURES = ("contrast", "deviation", "dashes")
SHARE = 0.02  # the most share of a class's objects under its limits (twice the 1% they were set at)
SCENES = 1800  # the scenes the stand draws, i * 397 of the build's run (by samples of 600 a few pale plans decide a
# class)


def _mask(shape, poly):
    m = np.zeros(shape, np.uint8)
    pts = np.round(np.asarray(poly, np.float64).reshape(-1, 2) * 16).astype(np.int32)
    cv2.fillPoly(m, [pts], 1, cv2.LINE_8, shift=4)
    return m.astype(bool)


def contrast(grey, poly, labelled=None):
    """the label's line against its ring: median(ring) - the mean of its darkest pixels, as many as its long side
    (one line); labelled: every label's pixels of the
    scene, kept out of the ring; None for a label of no pixel or no ring"""
    m = _mask(grey.shape, poly)
    if not m.any():
        return None
    k = 2 * RING + 1
    ring = cv2.dilate(m.astype(np.uint8), np.ones((k, k), np.uint8)).astype(bool) & ~m
    if labelled is not None:
        ring &= ~labelled
    if not ring.any():
        return None
    (_, _), (w, h), _ = cv2.minAreaRect(np.asarray(poly, np.float32).reshape(-1, 2))
    inside = np.sort(grey[m], axis=None)
    n = int(min(inside.size, max(1, np.ceil(max(w, h)))))
    return float(np.median(grey[ring])) - float(inside[:n].mean())


def _lines(m, poly):
    """-> the pixels of m in the outer thirds across the label's long side, and those in its middle third"""
    (cx, cy), (w, h), ang = cv2.minAreaRect(np.asarray(poly, np.float32).reshape(-1, 2))
    a = np.radians(ang + (90 if w >= h else 0))  # the normal to the long side
    half = min(w, h) / 2
    ys, xs = np.nonzero(m)
    d = np.abs((xs + 0.5 - cx) * np.cos(a) + (ys + 0.5 - cy) * np.sin(a))
    keep = d >= half * (1 - 2 * LINES)
    outer, middle = np.zeros_like(m), np.zeros_like(m)
    outer[ys[keep], xs[keep]] = True
    middle[ys[~keep], xs[~keep]] = True
    return outer, middle


def deviation(grey, poly, cls):
    """the grey's spread in the label (DEV_OF: where); None for a class not measured so or no pixel"""
    where = DEV_OF.get(cls)
    if where is None:
        return None
    m = _mask(grey.shape, poly)
    if where == "lines" and m.any():
        spread = [float(grey[b].std()) for b in _lines(m, poly) if b.sum() >= 2]
        return max(spread) if spread else None
    return float(grey[m].std()) if m.sum() >= 2 else None


def dashes(grey, poly, cls):
    """an opening's dashes: along each outer third of its label across and along its middle third (one line on the
    axis), the darkest grey a px a step (its jambs' END px at each end left out), the spread of it;
    the greatest of the three; None for another class or a label too short"""
    if cls != "opening":
        return None
    m = _mask(grey.shape, poly)
    (cx, cy), (w, h), ang = cv2.minAreaRect(np.asarray(poly, np.float32).reshape(-1, 2))
    a = np.radians(ang + (0 if w >= h else 90))  # along the long side
    half, length = min(w, h) / 2, max(w, h)
    ys, xs = np.nonzero(m)
    dx, dy = xs + 0.5 - cx, ys + 0.5 - cy
    along = dx * np.cos(a) + dy * np.sin(a)
    across = -dx * np.sin(a) + dy * np.cos(a)
    best = None
    for side in (-1, 1, 0):
        k = (side * across >= half * (1 - 2 * LINES)) if side else (np.abs(across) <= half * LINES)
        k &= np.abs(along) <= length / 2 - END
        if k.sum() < 4:
            continue
        step = np.floor(along[k] - along[k].min()).astype(int)
        prof = np.full(step.max() + 1, 255.0)
        np.minimum.at(prof, step, grey[ys[k], xs[k]].astype(float))
        if prof.size >= 6:
            best = max(best or 0.0, float(prof.std()))
    return best


def labelled(shape, objects):
    """every label's pixels of a scene, objects [(class, polygon)]"""
    out = np.zeros(shape, bool)
    for _, poly in objects:
        out |= _mask(shape, poly)
    return out


def measure_scene(grey, objects):
    """objects [(class, polygon)] -> [(class, contrast, deviation, dashes)]"""
    lab = labelled(grey.shape, objects)
    return [(cls, contrast(grey, poly, lab), deviation(grey, poly, cls), dashes(grey, poly, cls))
            for cls, poly in objects]


def failures(grey, objects, least=None):
    """objects [(class, polygon)] -> [(class, what, value, limit)] of those under the limits"""
    least = LEAST if least is None else least
    bad = []
    for cls, *got in measure_scene(grey, objects):
        if cls not in least:
            continue
        for what, v, lim in zip(MEASURES, got, least[cls]):
            if lim is not None and v is not None and v < lim:
                bad.append((cls, what, round(v, 1), lim))
    return bad


def _scene(i):
    """scene i of the build's run (plan_scene.Plans of build_run's plans and augmentation) -> [(class, contrast,
    deviation)]"""
    import build_run
    import plan_scene
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
    p = plan_scene.Plans(1, build_run.PLANS, build_run.STEPS, os.path.join(root, build_run.AUGMENT))  # from any folder
    _, png, out, _, _ = p.drawn(i)
    grey = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_GRAYSCALE)
    objects = [({"door-f": "door2"}.get(p.classes[k - 1], p.classes[k - 1]), np.asarray(ring))
               for k, a in out for ring in a["segmentation"]]
    return measure_scene(grey, objects)


_SCENES = []  # scenes() drawn once a process


def scenes():
    """-> [(class, contrast, deviation)] of SCENES scenes of the build's run, drawn once a process"""
    if not _SCENES:
        with multiprocessing.Pool(max(1, min(10, (multiprocessing.cpu_count() or 2) - 2))) as pool:
            t0 = time.time()
            for i, got in enumerate(pool.imap(_scene, [k * 397 for k in range(SCENES)], chunksize=10)):
                _SCENES.extend(got)
                if (i + 1) % 90 == 0 or i + 1 == SCENES:  # a line in the log now and then, the time left in it
                    progress(i, SCENES, t0, "plans thrown")
    return _SCENES


def under(cls):
    """-> (the class's objects in scenes(), {measure: how many under its limit})"""
    got = [m for k, *m in scenes() if k == cls]
    return len(got), {what: sum(1 for m in got if lim is not None and m[j] is not None and m[j] < lim)
                      for j, (what, lim) in enumerate(zip(MEASURES, LEAST[cls]))}
