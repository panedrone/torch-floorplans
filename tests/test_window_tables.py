"""
=== panedrone: the window tables (tools/training/generator/windows/windows.py WINDOW_TABLES; spec_simulator_windows_from_pictures, "By
the size of the picture"): an array by the size of the picture at the network's input, each size a table of the walls'
thicknesses to brush functions.
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.join(ROOT, "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import synth_plans as sp  # noqa: E402


class TestWindowTables(unittest.TestCase):
    def setUp(self):
        self.net_long = sp._NET_LONG
        self.addCleanup(setattr, sp, "_NET_LONG", self.net_long)

    def test_every_size_every_thickness(self):
        self.assertEqual(len(sp.SIZE_FROM), len(sp.WINDOW_TABLES))
        self.assertEqual(list(sp.SIZE_FROM), sorted(sp.SIZE_FROM))
        self.assertEqual(sp.SIZE_FROM[0], 0)
        for table in sp.WINDOW_TABLES:
            self.assertEqual(sorted(table), list(sp.WB.TS))
            for T, fn in table.items():
                cell = fn(T, 1.0, "free")
                self.assertEqual(set(cell), {"looks", "paper"})

    def test_size_index(self):
        sp._NET_LONG = 640.0
        self.assertEqual(sp.size_no(), 0)
        sp._NET_LONG = 1024.0
        self.assertEqual(sp.size_no(), 1)

    def test_small_picture_as_the_json(self):
        sp._NET_LONG = 640.0
        for T in sp.WB.TS:
            self.assertEqual(sp.brush_cell(T, 1.0, "free")["looks"], sp._WB_TABLE.get(f"{T}|1|free", {}))
            self.assertIsNone(sp.brush_cell(T, 1.0, "free")["paper"])

    def test_big_picture_as_measured(self):
        sp._NET_LONG = 1024.0  # 22 real drawings of 1024-1430 px (2026-12-23): walls with windows to 19 px, paper 9
        for T in sp.WB.TS:
            cell = sp.brush_cell(T, 1.0, "free")
            if T > 19:
                self.assertEqual(cell["looks"], {})
            else:
                self.assertEqual(cell["paper"], 9.0)


if __name__ == "__main__":
    unittest.main()
