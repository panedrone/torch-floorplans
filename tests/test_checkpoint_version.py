"""the build a checkpoint is of, as the viewer's header shows it: the key "version", else the name of its run folder"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "common"))
import model as mdl  # noqa: E402


class TestVersion(unittest.TestCase):
    def test_the_key_first(self):
        self.assertEqual(mdl.version({"version": "v7"}, "runs/r50v2_1024_v8/e200.pt"), "v7")

    def test_the_folder(self):
        for folder, want in (("r50v2_1024_v238", "v238"), ("keep_v238", "v238"), ("r50v2_1024_v101_35", "v101_35"),
                             ("weights", None), ("r50v2_1024", None)):
            self.assertEqual(mdl.version({}, f"runs/{folder}/e200.pt"), want, folder)


if __name__ == "__main__":
    unittest.main()
