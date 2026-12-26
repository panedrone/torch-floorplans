"""tools/inference/real_diff.py: the lists of what got worse, on boxes alone, no network"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import real_diff as rd  # noqa: E402


def o(cls, x, y=0, w=10, h=4):
    return {"cls": cls, "bbox": [x, y, w, h]}


def p(cls, x, y=0, w=10, h=4, s=0.9):
    return dict(o(cls, x, y, w, h), score=s)


class TestCompare(unittest.TestCase):
    def test_lost_to_another_class(self):
        r = rd.compare([o("opening", 0)], [p("opening", 0)], [p("window", 0)])
        self.assertEqual(len(r["lost"]), 1)
        self.assertEqual(r["lost"][0]["now"]["cls"], "window")

    def test_lost_to_nothing(self):
        r = rd.compare([o("opening", 0)], [p("opening", 0)], [])
        self.assertIsNone(r["lost"][0]["now"])

    def test_found_by_both_is_no_news(self):
        r = rd.compare([o("door", 0)], [p("door", 0)], [p("door", 1)])
        self.assertEqual([len(r[k]) for k in ("lost", "gained", "false", "doubled")], [0, 0, 0, 0])

    def test_gained(self):
        r = rd.compare([o("door2", 0)], [], [p("door2", 0)])
        self.assertEqual(len(r["gained"]), 1)

    def test_false_only_where_the_winner_had_none(self):
        self.assertEqual(len(rd.compare([], [], [p("door2", 50)])["false"]), 1)
        self.assertEqual(len(rd.compare([], [p("door2", 50)], [p("door2", 50)])["false"]), 0)

    def test_doubled_new_only(self):
        r = rd.compare([o("door", 0)], [p("door", 0)], [p("door", 0), p("door2", 0)])
        self.assertEqual(len(r["doubled"]), 1)
        r = rd.compare([o("door", 0)], [p("door", 0), p("door2", 0)], [p("door2", 0), p("door", 0)])
        self.assertEqual(len(r["doubled"]), 0)

    def test_one_class_twice_is_not_doubled(self):
        self.assertEqual(len(rd.compare([], [], [p("door", 0), p("door", 0)])["doubled"]), 0)

    def test_counts(self):
        c = rd.counts([rd.compare([o("opening", 0), o("door", 30)], [p("opening", 0), p("door", 30)],
                                  [p("window", 0)])])
        self.assertEqual(c["lost"], {"opening -> window": 1, "door -> nothing": 1})


if __name__ == "__main__":
    unittest.main()
