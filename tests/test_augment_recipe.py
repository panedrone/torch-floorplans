"""
=== panedrone: tools/training/augmentation/augment.json is the mirror of "The recipe" in docs/adr/0008: the same keys, the same values,
and every key the augmentation knows. Skipped where docs/ is not in the checkout (it is not published).

    python -m unittest discover -s tests -v
"""
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.join(ROOT, "tools"), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
import augment  # noqa: E402

ADR = os.path.join(os.path.dirname(ROOT), "docs", "adr", "0008-augmentation-recipe.md")
JSON = os.path.join(ROOT, "tools", "training", "augmentation", "augment.json")


@unittest.skipUnless(os.path.isfile(ADR), "docs/adr/0008 is not here (the decisions stand in the folder above the checkout, not published)")
class TestRecipeMirrorsAdr(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(ADR, encoding="utf-8") as f:
            table = f.read().split("## The recipe", 1)[1].split("\n## ", 1)[0]
        cls.adr = {}
        for line in table.splitlines():
            m = re.match(r"\|\s*`(\w+)`\s*\|\s*`([^`]+)`\s*\|", line)
            if m:
                cls.adr[m.group(1)] = json.loads(m.group(2))
        with open(JSON, encoding="utf-8") as f:
            cls.json = {k: v for k, v in json.load(f).items() if k != "comment"}

    def test_same_keys_and_values(self):
        self.assertEqual(self.json, self.adr)

    def test_every_key_of_the_augmentation(self):
        self.assertEqual(set(self.json), set(augment.DEFAULTS) - {"seed"})


if __name__ == "__main__":
    unittest.main()
