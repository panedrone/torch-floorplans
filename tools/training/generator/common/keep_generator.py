"""
=== panedrone: the generator kept next to the set it draws (the old sets are not reproducible by switches,
the generator simply changes): tools/training/generator/ (common/ with synth_plans.py, a folder a drawn class) copied
into <set>/generator_<version>, before the set is drawn. tools/training/build_run.py runs it before the pass.

    python tools/training/generator/common/keep_generator.py data/synth_v110
"""
import argparse
import os
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
from banner import banner, finished  # noqa: E402

GENERATOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # tools/training/generator


def run(argv=None):
    """the generator copied next to a set (the command line's arguments, or argv)"""
    ap = argparse.ArgumentParser()
    ap.add_argument("set", help="the set the generator is about to draw, data/synth_<version>")
    a = ap.parse_args(argv)
    gen = os.path.join(a.set, "generator_" + os.path.basename(os.path.normpath(a.set)).split("_", 1)[1])
    banner("generator kept next to the set", f"tools/training/generator/ -> {gen}")
    shutil.copytree(GENERATOR, gen, ignore=shutil.ignore_patterns("__pycache__"))
    finished()


if __name__ == "__main__":
    run()
