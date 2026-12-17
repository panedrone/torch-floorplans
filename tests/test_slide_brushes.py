"""docs/adr/0043, spec_simulator_sliding_doors "The brushes in numbers": every pair of a wall brush and a slider brush in
the table (tools/slide_brushes.py), at every thickness of the wall it is given, holds the spec's first rule -- no
sliding door looks like a window -- before any plan is drawn."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import slide_brushes as sb  # noqa: E402

STEP = 0.25


def thicknesses(lo, hi):
    return [lo + k * STEP for k in range(int(round((hi - lo) / STEP)) + 1)]


class TestSlideBrushes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = sb.table(STEP)

    def pairs(self):
        for (wc, style), row in self.table.items():
            for brush, v in row.items():
                for T in thicknesses(*v["T"]):
                    for tone in sb.STYLES[style]:
                        for lw, m, tex in sb.fits(brush, T, style, tone):
                            yield wc, style, tone, brush, T, lw, m, tex

    def test_every_wall_takes_a_slider(self):
        """every wall brush has a slider brush; a thin wall the leaves on a face -- in a pale grey-framed wall only up to
        the tone where a grey fill 30 levels over it still fits under the palest grey (215 - 30 = 185)"""
        for key, row in self.table.items():
            self.assertTrue(row, f"{key}: no slider brush")
        for style in sb.STYLES:
            tone = min(sb.STYLES[style][1], sb.GREY_FILL[1] - sb.GREY_OVER) if style != "solid" else sb.STYLES[style][1]
            for T in thicknesses(*sb.WALLS["thin"]):
                self.assertTrue(sb.fits("face", T, style, tone), (style, tone, T))
        self.assertFalse(sb.fits("face", 6.0, "grey-framed", 200))  # paler: nothing grey to fill a leaf with

    def test_leaves_thin_whatever_the_wall(self):
        """a leaf 3-4 px at the network's input in every wall (the patio door in a main wall)"""
        for wc, style, tone, brush, T, lw, m, tex in self.pairs():
            self.assertTrue(sb.LEAF[0] <= lw <= sb.LEAF[1], (wc, brush, T, lw))

    def test_the_step_seen(self):
        """two tracks keep paper a leaf wide between them: two leaves with less read as a window's two lines"""
        for wc, style, tone, brush, T, lw, m, tex in self.pairs():
            bands = sorted(sb.section(brush, T, lw, m))
            for (a0, a1), (b0, b1) in zip(bands, bands[1:]):
                self.assertGreaterEqual(b0 - a1, lw - 1e-9, (wc, brush, T, lw, m))

    def test_never_the_whole_wall(self):
        """leaves inside the wall keep 1 px off each face; none stands from face to face (a bar across the gap)"""
        for wc, style, tone, brush, T, lw, m, tex in self.pairs():
            for q0, q1 in sb.section(brush, T, lw, m):
                if brush == "face":
                    self.assertLessEqual(q1, -sb.FACE_OFF[0] + 1e-9, (brush, T))
                    continue
                self.assertGreaterEqual(q0, sb.FACE_GAP - 1e-9, (wc, brush, T, lw, m))
                self.assertLessEqual(q1, T - sb.FACE_GAP + 1e-9, (wc, brush, T, lw, m))

    def test_no_line_from_jamb_to_jamb(self):
        """along the gap no leaf runs whole from jamb to jamb: two leaves or more overlap by a part of a leaf, a slid
        leaf and a pocket's leaf leave a part of the gap open"""
        for name, b in sb.BRUSHES.items():
            n = min(b["leaves"])
            if n >= 2:
                ov = sb.OVER[1]
                self.assertLess(1.0 / (n - (n - 1) * ov), 1.0, name)  # one leaf's share of the gap
        self.assertLess(sb.SLID_OUT[1], 1.0)

    def test_outline_and_tone(self):
        """an empty outline 4 px at least; a grey fill never darker than its wall, by a grey wall 30 levels over it"""
        for wc, style, tone, brush, T, lw, m, tex in self.pairs():
            if tex == "outline":
                self.assertGreaterEqual(lw, sb.OUTLINE_MIN)
            if tex == "grey":
                lo, hi = sb.textures(style, tone, lw)["grey"]
                self.assertLessEqual(lo, hi)
                if style != "solid":
                    self.assertGreaterEqual(lo, tone + sb.GREY_OVER, (style, tone))

    def test_sunk_band(self):
        """the sunk snake: its band of leaves 9-12 px, anywhere from the middle to a face of a thick wall"""
        for T in thicknesses(*sb.WALLS["thick"]):
            for lw in sb.LEAF:
                for at in (0.0, 0.5, 1.0):
                    s = sb.section("sunk", T, lw, 2, at)
                    if s is not None:
                        self.assertTrue(sb.SUNK_BAND[0] - 1e-9 <= s[-1][1] - s[0][0] <= sb.SUNK_BAND[1] + 1e-9)

    def test_places(self):
        """the wide door in outer walls only; the leaves on a face, a slid leaf and the pocket in inner walls"""
        self.assertEqual(sb.BRUSHES["wide"]["place"], "outer")
        for name in ("face", "slid", "pocket"):
            self.assertEqual(sb.BRUSHES[name]["place"], "inner")


if __name__ == "__main__":
    unittest.main()
