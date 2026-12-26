"""
=== panedrone: a prediction leaves the project as a COCO file (tools/common/plan_io.py coco()), in the format of the labels
the generator writes. Needs numpy and OpenCV only.

    python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import plan_io  # noqa: E402
import synth_plans as sp  # noqa: E402


class TestPredictionIsCoco(unittest.TestCase):
    def setUp(self):
        # a wall of 100 x 10 px and a door that sticks out of the image on the left
        self.objects = [plan_io.obj(1, 0.99, [10, 20, 110, 20, 110, 30, 10, 30], 1.0),
                        plan_io.obj(3, 0.8, [-5, 50, 15, 50, 15, 70, -5, 70], 1.0)]
        self.coco = plan_io.coco("some/folder/plan.png", 200, 300, self.objects, "e200.pt")

    def test_categories_are_the_generators(self):
        self.assertEqual(plan_io.COCO_CATS, sp.CATS)
        self.assertEqual(self.coco["categories"], [{"id": i, "name": c} for i, c in enumerate(sp.CATS)])

    def test_every_model_class_has_a_category(self):
        self.assertEqual(sorted(plan_io.CLASSES), sorted(plan_io.COCO_CATS))

    def test_image_and_model(self):
        self.assertEqual(self.coco["images"], [{"id": 1, "file_name": "plan.png", "width": 300, "height": 200}])
        self.assertEqual(self.coco["info"]["description"], "e200.pt")

    def test_annotations(self):
        wall, door = self.coco["annotations"]
        self.assertEqual((wall["id"], door["id"]), (1, 2))
        self.assertEqual(wall["image_id"], 1)
        self.assertEqual(wall["category_id"], sp.CATS.index("wall"))
        self.assertEqual(door["category_id"], sp.CATS.index("door"))
        self.assertEqual(wall["score"], 0.99)
        self.assertEqual(wall["segmentation"], [[10, 20, 110, 20, 110, 30, 10, 30]])
        self.assertEqual(wall["bbox"], [10, 20, 100, 10])
        self.assertEqual(wall["area"], 1000)
        self.assertEqual(wall["iscrowd"], 0)

    def test_bbox_is_cut_to_the_image(self):
        door = self.coco["annotations"][1]
        self.assertEqual(door["bbox"], [0, 50, 15, 20])
        self.assertEqual(door["segmentation"][0][0], -5)  # the polygon itself is given as found


if __name__ == "__main__":
    unittest.main()
