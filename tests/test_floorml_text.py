"""FloorML's reader and drawer on texts kept in the repository (tests/floorml_plans.json: plans with gaps,
small walls and a look thrown before 2026-12-28, docs/adr/0088 -- nothing throws gaps in the language since): a text
read and written back is the same text; a spoiled one is refused in the same words; a plan read is drawn and labelled
by the generator's brushes."""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from micro import sp  # noqa: E402
import floorml as F  # noqa: E402
import floorml_draw as D  # noqa: E402
from test_walls_gen import setUpModule, tearDownModule  # noqa: E402,F401  (the generator's state put back after)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestFloormlText(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "tests", "floorml_plans.json"), encoding="utf-8") as f:
            cls.kept = json.load(f)

    def test_read_back_as_written(self):
        self.assertTrue(self.kept["whole"])
        for i, c in enumerate(self.kept["whole"]):
            plan = F.read(c["text"])
            self.assertEqual(F.write(plan), c["text"], i)
            self.assertEqual((len(plan.rooms), len(plan.gaps), len(plan.walls), bool(F.check(plan))),
                             (c["rooms"], c["gaps"], c["walls"], c["check"]), i)

    def test_spoiled_refused(self):
        self.assertTrue(self.kept["refused"])
        for i, c in enumerate(self.kept["refused"]):
            if not c["said"]:  # spoiled into another good text
                F.read(c["text"])
                continue
            with self.assertRaises(F.PlanError, msg=c["was"]) as e:
                F.read(c["text"])
            if not c["said"].startswith("not XML"):
                self.assertEqual(str(e.exception), c["said"], i)

    def test_no_closet_is_no_error(self):
        """~~a house has a closet at least~~: closets in P_CLOSETS of the plans (docs/adr/0088)"""
        plan = F.read('<floor-plan>\n  <house points="0,0 60,0 60,40 0,40">\n'
                      '    <room name="bedroom" points="0,0 30,0 30,40 0,40" />\n  </house>\n</floor-plan>\n',
                      styled=False)
        self.assertEqual([r.name for r in plan.rooms], ["house", "bedroom"])

    def test_drawn_and_labelled(self):
        kinds = set()
        for i, c in enumerate(self.kept["whole"][:4]):
            plan = F.read(c["text"])
            img, done, scene = D.draw(plan, junk=i)
            self.assertEqual(img.shape, (D.SIDE, D.SIDE))
            self.assertEqual(len(done), len(plan.gaps), i)
            got = D.labels(scene)
            kinds |= {k for k, *_ in got}
            # a thing a gap; a swing double door one thing and two labels (DOOR2_MEET_SINGLES, docs/adr/0100)
            things = [k for k, *_ in sp.annotate(scene.walls, objects=True) if k != "wall"]
            self.assertEqual(len(things), sum(g.kind != "gap" for g in plan.gaps), i)
            self.assertGreaterEqual(sum(k != "wall" for k, *_ in got), len(things), i)
        self.assertIn("wall", kinds)
        self.assertIn("window", kinds)
        self.assertEqual((sp.SIZE, sp._TURN[0]), (sp.NET_SIDE, 0.0))


if __name__ == "__main__":
    unittest.main()
