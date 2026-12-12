"""
=== panedrone: the generator kept next to the set it draws (the old sets are not reproducible by switches,
the generator simply changes): tools/synth_plans.py and tools/synth/ copied into <set>/generator_<version>, before the
set is drawn. tools/build_run.py runs it before the pass.

    python tools/keep_generator.py data/synth_v110
"""
import argparse
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from banner import banner, finished  # noqa: E402

TOOLS = os.path.dirname(os.path.abspath(__file__))


def run(argv=None):
    """the generator copied next to a set (the command line's arguments, or argv)"""
    ap = argparse.ArgumentParser()
    ap.add_argument("set", help="the set the generator is about to draw, data/synth_<version>")
    a = ap.parse_args(argv)
    gen = os.path.join(a.set, "generator_" + os.path.basename(os.path.normpath(a.set)).split("_", 1)[1])
    banner("generator kept next to the set", f"tools/synth_plans.py and tools/synth/ -> {gen}")
    os.makedirs(gen)
    shutil.copy(os.path.join(TOOLS, "synth_plans.py"), gen)
    shutil.copytree(os.path.join(TOOLS, "synth"), os.path.join(gen, "synth"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    finished()


if __name__ == "__main__":
    run()
