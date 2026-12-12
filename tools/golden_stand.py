"""
=== panedrone: the golden stand before a build (the author, 2026-12-11): tests/test_golden_*.py, every approved case of
every class drawn again pixel for pixel (tools/golden.py), in this process. A failure ends the process; so does a name
of the generator a case replaced for its drawing that is not put back (golden.PATCHED; the state a plan sets for
itself is not looked at): the set a build draws next comes from the generator of this process. tools/build_run.py runs
it before any set is drawn.

    python tools/golden_stand.py
"""
import argparse
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from banner import banner, finished  # noqa: E402

TESTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tests")


def run(argv=None):
    """the golden stand (no arguments of its own)"""
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args(argv)
    import golden
    import synth_plans as sp
    banner("golden stand", "every approved case of every class drawn again, pixel for pixel")
    before = dict(vars(sp))
    ok = unittest.TextTestRunner(stream=sys.stdout).run(
        unittest.defaultTestLoader.discover(TESTS, pattern="test_golden_*.py", top_level_dir=TESTS)).wasSuccessful()
    if not ok:
        sys.exit("the golden stand failed: no set is drawn")
    changed = sorted(k for k in golden.PATCHED if vars(sp).get(k) is not before.get(k))
    if changed:
        sys.exit(f"the golden stand left the generator changed: {', '.join(changed)}")
    finished()


if __name__ == "__main__":
    run()
