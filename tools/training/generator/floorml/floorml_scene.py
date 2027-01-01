"""A FloorML plan as walls of the plan generator (its Wall, read only): what the brushes draw on, the junk keeps off and the
labels are cut from.
"""
import math

import numpy as np

import floorml as F

KIND = {"window": "window", "door": "door", "double_door": "door2", "slider": "door-s", "opening": "opening",
        "gap": "empty"}


def rects(plan, i, most=3):
    """The generator furnishes boxes: the largest boxes free in room i, whole units, one after another."""
    k = F.R
    m = plan.own == i
    m = m[:m.shape[0] // k * k, :m.shape[1] // k * k]
    m = m.reshape(m.shape[0] // k, k, m.shape[1] // k, k).all((1, 3))
    whole, out = m.sum(), []
    ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
    if not len(ys):
        return out
    y0, x0 = int(ys[0]), int(xs[0])  # looked for in the frame of the room, not all over the house: the same boxes
    m = m[y0:int(ys[-1]) + 1, x0:int(xs[-1]) + 1]
    for _ in range(most):
        best, box, run = 0, None, np.zeros(m.shape[1], int)
        for y in range(m.shape[0]):
            run = np.where(m[y], run + 1, 0)
            stack = []  # (left end, height) of the boxes that end on this row
            for x, h in enumerate(run.tolist() + [0]):
                at = x
                while stack and stack[-1][1] >= h:
                    at, top = stack.pop()
                    if top * (x - at) > best:
                        best, box = top * (x - at), (at, y + 1 - top, x, y + 1)
                stack.append((at, h))
        if box is None or min(box[2] - box[0], box[3] - box[1]) < F.BUILTIN_DEEP[0] or out and best < 0.15 * whole:
            break
        out.append((box[0] + x0, box[1] + y0, box[2] + x0, box[3] + y0))
        m[box[1]:box[3], box[0]:box[2]] = False
    return out


class Scene:
    """A plan as the generator has it: whole walls with their gaps, boxes for rooms, the outline. The brushes, the junk
    and the labels all stand on these walls."""

    def __init__(self, sp, plan, sheet, tones, hinges):
        """hinges: {gap: the generator's word for how its leaves are drawn}"""
        self.sp, self.plan, self.gaps = sp, plan, []
        self.px = px = lambda x, y: (x * sheet.s + sheet.px - 0.5, y * sheet.s + sheet.py - 0.5)
        self.poly = [px(*p) for p in plan.house.pts]
        self.shapes = [np.int32(np.round([px(*p) for p in r.pts])) for r in plan.rooms[1:]]
        runs, piers = [tuple(v) for v in plan.runs()], [plan.pier_walls(*v) for v in plan.piers]
        for _, _, (a, b), e in piers:  # the thin walls end at a pier's passages: the pier stands for what is between
            c = next(c for c, *_ in plan.piers if F.dist(c, a, b) < F.EPS)
            for p, q in list(runs):
                if max(F.dist(a, p, q), F.dist(b, p, q)) < F.EPS:  # the wall that runs on: cut in two
                    near = min((a, b), key=lambda v: math.dist(v, p))
                    runs[runs.index((p, q)):runs.index((p, q)) + 1] = [(p, near), (b if near == a else a, q)]
                elif F.dist(e, p, q) < F.EPS and min(math.dist(c, p), math.dist(c, q)) < F.EPS:  # the joining wall
                    runs[runs.index((p, q))] = (e, q) if math.dist(c, p) < F.EPS else (p, e)
        lines = [(p, q, True) for p, q in F.segments(plan.house.pts)] + [(p, q, False) for p, q in runs]
        self.walls = [self.wall(sheet, p, q, outer, tones) for p, q, outer in lines]
        for wl, (p, q, outer) in zip(self.walls, lines):
            wl.e0, wl.e1 = (self.reach(lines, sheet, c, F.unit(o, c)[0], outer) for c, o in ((p, q), (q, p)))
        for g in plan.gaps:
            own, a, b, side, end = sheet.wall(g, tones)
            p, q = sp.at(own.p0, own.p1, a), sp.at(own.p0, own.p1, b)
            for wl in self.walls:
                (s0, d0), (s1, d1) = wl.project(p), wl.project(q)
                if wl.outer == g.outer and max(d0, d1) < 1.5 and min(s0, s1) > -2 and max(s0, s1) < wl.len + 2:
                    break
            else:
                raise F.PlanError(f"a {g.kind} stands in no wall")
            if s0 > s1:
                s0, s1, side, end = s1, s0, -side, not end
            s0, s1 = round(s0, 6), round(s1, 6)
            wl.cuts.append((s0, s1, KIND[g.kind], side, hinges(g, end)))
            self.gaps.append((g, wl, *wl.cuts[-1]))
        self.small = []  # the pillars and the stubs: walls of their own, filled as the inner walls
        for x, y, size, turn in plan.pillars:
            c, s = math.cos(math.radians(turn)) * size / 2, math.sin(math.radians(turn)) * size / 2
            wl = self.wall(sheet, (x - c, y - s), (x + c, y + s), False, tones, size)
            wl.pillar = True
            self.small.append(wl)
        for p, q, share in plan.stubs:
            t = sheet.out if plan.stub_wall(p)[1] > 1 else sheet.s  # px, its wall's
            u = F.unit(p, q)[0]
            wl = self.wall(sheet, (p[0] + u[0] * t / 2 / sheet.s, p[1] + u[1] * t / 2 / sheet.s), q, False, tones,
                           share * t / sheet.s)
            wl.e0 = t / 2  # into its wall, to the middle line
            self.small.append(wl)
        for parts in piers:  # a thick pier: two walls of their own, as the layout by steps labels them
            for p, q, t in parts[:2]:
                wl = self.wall(sheet, p, q, False, tones, t)
                wl.pillar = True
                self.small.append(wl)
        self.walls += self.small
        for wl in self.walls:
            wl.cuts.sort()
            if plan.style["doors"]["sill"] != "none":
                wl.sill = {c[:2] for c in wl.cuts if c[2] in ("door", "door2")}

    def rooms(self):
        return [(*self.px(x0, y0), *self.px(x1, y1)) for i in range(len(self.plan.rooms))
                for x0, y0, x1, y1 in rects(self.plan, i)]

    @staticmethod
    def reach(lines, sheet, c, v, outer):
        """How far past its last point c a wall runs, going v: an outer one to its mitre, an inner one to the outer
        face of the outer wall it stands on, to the far face of an inner one, or to its mitre at a free corner."""
        t, out = (sheet.out if outer else sheet.s), 0.0
        for a, b, other in lines:
            if F.dist(c, a, b) > F.EPS or outer and not other:
                continue
            u = F.unit(a, b)[0]
            sin, cos = abs(v[0] * u[1] - v[1] * u[0]), v[0] * u[0] + v[1] * u[1]
            if sin < 1e-3:
                continue  # the wall itself, or its own line running on
            if min(math.dist(c, a), math.dist(c, b)) > F.EPS or other and not outer:
                out = max(out, ((sheet.out if other else sheet.s) - t * abs(cos)) / 2 / sin)
            else:
                turn = math.acos(max(-1.0, min(1.0, cos if math.dist(c, a) < F.EPS else -cos)))
                out = max(out, min(t, t / 2 * math.tan(turn / 2)))
        return out

    def wall(self, sheet, p, q, outer, tones, t=None):
        """t: the thickness of a small wall, in units"""
        u, d = F.unit(p, q)
        own, a, b, _, _ = sheet.wall(F.Gap(p, u, 0, d, "gap", 0, street=-1 if outer else 0), tones, t)
        wl = self.sp.Wall(self.sp.at(own.p0, own.p1, a), self.sp.at(own.p0, own.p1, b), own.t, outer=outer)
        wl.tones, wl.style, wl.body, wl.faint = own.tones, own.style, own.body, None
        wl.win, wl.fig, wl.sill, wl.ssub = {}, {}, set(), {}
        wl.bare, wl.pale, wl.thick, wl.sunk, wl.sillbox, wl.wlw, wl.mid = set(), set(), {}, {}, {}, {}, {}
        wl.wfull = wl.wbox = False
        return wl
