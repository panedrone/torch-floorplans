"""The audit's own measure of a window (tools/evaluate_windows.py check(), the rows window_thick, window_merged,
window_extra, window_edges of the audit of a set) on the windows of the golden stand, drawn at scales that put the
walls between the pixels of the sheet.

    .venv\\Scripts\\python.exe -m unittest discover -s tests -p test_window_audit_on_stand.py

Why (2026-12-12): the stand's walls stand on whole pixels at scale 1, so its pictures did not show that the face lines
of a type 1 window were drawn where the face fell and came out wider than its middle line; the audit of a whole set
found it, after twenty minutes of drawing (window_thick 28.9% of the thick windows of v109). The same measure on the
same cases at other scales finds it in seconds."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import evaluate_windows as ew  # noqa: E402
import golden  # noqa: E402

SCALES = (1.0, 0.93, 0.87, 0.81, 0.76)  # the walls on whole pixels, and between them four ways


def measured(case, f):
    """the case of the windows' stand at the sheet's scale f -> [(the window's entry, check() of it)] of its
    straight windows"""
    c = dict(golden.CLASSES["windows"][case], f=f)
    img, _ = golden.run(f"windows:{case}", c)
    out = []
    for w in golden.LAST["entry"].get("wins", []):
        if w.get("tilted") or w.get("fig"):
            continue
        r = ew.check(img, w, f)
        if r is not None:
            out.append((w, r))
    return out


class TestType1(unittest.TestCase):
    """R75: a hair line along each face, the line between them never thinner than a face line"""

    def check(self, case):
        for f in SCALES:
            got = measured(case, f)
            thick = [(w, res) for w, (cat, res) in got if cat == "thick"]
            self.assertTrue(thick, f"{case} at {f}: no thick window drawn")
            for w, res in thick:
                bad = [k for k in ew.THICK if k != "crisp" and not res[k]]
                self.assertEqual(bad, [], f"{case} at {f}: a window of a wall {w['t']} px fails {bad}")

    def test_knotted_line(self):
        self.check("t1_knots")

    def test_knotted_line_in_a_solid_wall(self):
        self.check("t1_bar_solid_knots")

    def test_bar_in_a_framed_wall(self):
        self.check("t1_bar_framed")


class TestLines(unittest.TestCase):
    """R45, R81: the lines a window is said to have are seen, none more, the outer ones where the label ends"""

    def check(self, case):
        for f in SCALES:
            got = [(w, res) for w, (cat, res) in measured(case, f) if cat == "lines" and not w.get("mush")]
            self.assertTrue(got, f"{case} at {f}: no window drawn")
            for w, res in got:
                bad = [k for k in ("lines", "edges") if not res[k]] + [k for k in ("extra",) if res[k]]
                self.assertEqual(bad, [], f"{case} at {f}: a window of {w['k']} lines in a wall {w['t']} px: {bad}")

    def test_three_equal_lines(self):
        self.check("t3_three")

    def test_four_lines_in_a_framed_wall(self):
        self.check("t3_four_framed")

    def test_band_between_faces(self):
        self.check("t4_band")

    def test_cluster(self):
        self.check("t5_thick_inner")

    def test_two_lines_of_a_thin_wall(self):
        self.check("t2_thin")


if __name__ == "__main__":
    unittest.main()
