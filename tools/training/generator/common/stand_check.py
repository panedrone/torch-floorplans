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
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
from banner import banner, finished  # noqa: E402

TESTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))), "tests")


def run(argv=None):
    """the stand (no arguments of its own)"""
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args(argv)
    import stand
    import synth_plans as sp
    banner("stand", "every approved case of every class drawn again, pixel for pixel")
    sp._table()  # the windows' table, filled at its first use: filled before the snapshot, no change of a case's
    before = {k: v for k, v in vars(sp).items() if k.isupper() and k not in stand.PLAN_STATE}  # the rules' constants
    ok = unittest.TextTestRunner(stream=sys.stdout).run(
        unittest.defaultTestLoader.discover(TESTS, pattern="test_stand_*.py", top_level_dir=TESTS)).wasSuccessful()
    if not ok:
        sys.exit("the stand failed: no set is drawn")
    changed = sorted(k for k, v in before.items() if vars(sp).get(k) is not v)
    if changed:  # a case that set a share for its drawing and did not put it back: the set would be drawn by it
        sys.exit(f"the stand left the generator changed: {', '.join(changed)}")
    finished()


if __name__ == "__main__":
    run()
