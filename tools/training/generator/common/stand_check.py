"""
=== panedrone: the stand of every class before a build (tests/test_stand_<class>.py, tools/training/generator/common/stand.py): every approved
case drawn again by the generator's own code, pixel for pixel and label for label, in this process. A failure ends the
process: no set is drawn by a generator that no longer draws what was approved; so does a constant of the
generator a case set for its drawing and did not put back. tools/training/build_run.py runs it before
any set is drawn. Run alone it starts a Go plan server of its own: the scenes of the labels' check take their walls
from it as a build's do (docs/adr/0090).

    python tools/training/generator/common/stand_check.py
"""
import argparse
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
from banner import banner, finished  # noqa: E402
from progress import SEP, hm  # noqa: E402

TESTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))), "tests")

CHECKS = {  # the long checks of a stand (tests/stand_cases.py), as the log names them
    "test_labels_seen": "are its labels dark enough to be seen, on plans thrown at random",
    "test_labels_take_no_emptiness": "does a label take bare paper, on the approved pictures",
    "test_labels_take_no_emptiness_thrown": "does a label take bare paper, on objects thrown at random",
}


class Said(unittest.TextTestResult):
    """the log says what is checked and not a dot a test (the author, 2027-01-01): a line as a class begins, with the
    number of its pictures, a line as each long check begins, a line for every failure at once"""
    classes = {}  # the name of a TestCase -> the number of its approved pictures, in the order they run

    def startTest(self, test):
        super().startTest(test)
        if not hasattr(self, "t0"):
            self.t0, self.at = time.time(), None
        cls, name = type(test).__name__, test._testMethodName
        if cls != self.at:
            self.at = cls
            n, k = self.classes.get(cls, 0), list(self.classes).index(cls) + 1 if cls in self.classes else 0
            self.say(f"{k}/{len(self.classes)} {self.title()}: " +
                     (f"{n} pictures drawn again against the approved" if cls != "TestStandEveryClass"
                      else "has every class a stand of its own"))
        if name in CHECKS:
            self.say(f"{self.title()}: {CHECKS[name]}")

    def title(self):
        return self.at.replace("TestStand_", "").replace("TestStandEveryClass", "every class").replace("_", " ")

    def say(self, line):
        self.stream.write(SEP.join([hm(time.time() - self.t0), line]) + "\n")
        self.stream.flush()

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.say(f"FAILED {test._testMethodName}")

    def addError(self, test, err):
        super().addError(test, err)
        self.say(f"ERROR {test._testMethodName}" if hasattr(self, "t0") else f"ERROR {test}")

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None:
            self.say(f"FAILED {test._testMethodName} {subtest._subDescription()}")


def check(pattern="test_stand_*.py", stream=None):
    """the stands of tests/ by the pattern, one after another, said line by line -> passed"""
    suite = unittest.defaultTestLoader.discover(TESTS, pattern=pattern, top_level_dir=TESTS)
    Said.classes, todo = {}, [suite]
    while todo:
        t = todo.pop(0)
        if isinstance(t, unittest.TestSuite):
            todo[:0] = list(t)
        else:
            Said.classes.setdefault(type(t).__name__, 0)
            Said.classes[type(t).__name__] += t._testMethodName not in CHECKS and t._testMethodName != "test_every_case_approved"
    return unittest.TextTestRunner(stream=stream or sys.stdout, verbosity=0, resultclass=Said).run(suite).wasSuccessful()


def run(argv=None):
    """the stand (no arguments of its own)"""
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args(argv)
    import stand
    import synth_plans as sp
    banner("stand", "every approved case of every class drawn again, pixel for pixel")
    sp._table()  # the windows' table, filled at its first use: filled before the snapshot, no change of a case's
    before = {k: v for k, v in vars(sp).items() if k.isupper() and k not in stand.PLAN_STATE}  # the rules' constants
    if not check():
        sys.exit("the stand failed: no set is drawn")
    changed = sorted(k for k, v in before.items() if vars(sp).get(k) is not v)
    if changed:  # a case that set a share for its drawing and did not put it back: the set would be drawn by it
        sys.exit(f"the stand left the generator changed: {', '.join(changed)}")
    finished()


if __name__ == "__main__":
    run()
