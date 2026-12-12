"""
=== panedrone: no drawing code outside the specs and the stand (the author, 2026-12-11): every function of
tools/synth/ is run by a golden case (tools/golden.py), or it is not allowed. The entry's own plumbing (generate,
run) draws nothing and is named here.

Every statement too (2026-12-12): a function a case calls may still hold a branch no case reaches -- the sliding door
on the face lived so, called by its case and falling back to the snake every time. A statement of tools/synth/ no
case runs is a failure, but for
  - a bare way out (continue, break, pass, raise, return of nothing, of a name or of a constant): a guard;
  - what NOT_RUN names, each with its reason: a rule switched off in the recipe and waiting for the author's word, a
    guard no drawing reaches. A name there excuses its statement and what follows it in the same block.
NOT_RUN is checked both ways: a statement it names that a case does run, or that is no longer in the code, fails too.
"""
import ast
import glob
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

PLUMBING = {"generate", "run", "set_chaos"}  # the command line, the pool and the mode (ADR 0023): no drawing
SYNTH = os.path.join(ROOT, "tools", "synth")

# (file, function, the statement's first line): why no case runs it
# guards only: a rule switched off or a branch no plan reaches is removed, not listed
NOT_RUN = {
    ("plan.py", "subdivide", "dead.add(r)"):
        "a guard: a room too narrow for a wall across it leaves the list; not met in 150 plans nor in 135 throws",
    ("text.py", "_east_ok", "_EAST_OK[k] = False"): "a guard: a font file that cannot be read",
    ("windows.py", "draw_window", "wl.sunk = {}"):
        "a sunk band on a wall render() did not prepare (a window off the walls); met in ordinary plans, no case yet",
    ("windows.py", "seen_ink", "return int(max(0, paper - INK_CONTRAST))  # darkened under the paper"):
        "a guard (R62): a door's line lighter than its paper allows; the doors take the walls' ink and a floor is 40 "
        "over the walls' tone, so 0 of 4559 calls in 200 plans (2026-12-12; the pale frame of the sliding doors, "
        "withdrawn, called it with the paper's white)",
    ("windows.py", "fill_runs", "A = np.float64([[gx, 0, 0.5 * gx - 0.5], [0, gy, 0.5 * gy - 0.5]])"):
        "the audit's call (tools/evaluate_windows.py): a sheet with no affine of its own",
}

COMPOUND = (ast.If, ast.For, ast.While, ast.Try, ast.With, ast.FunctionDef)


def _bare(st):
    """a way out with nothing computed, a declaration, a docstring: no branch of a rule"""
    if isinstance(st, (ast.Continue, ast.Break, ast.Pass, ast.Raise, ast.Global, ast.Nonlocal)):
        return True
    if isinstance(st, ast.Expr) and isinstance(st.value, ast.Constant):
        return True
    if isinstance(st, ast.Return):
        v = st.value
        return v is None or isinstance(v, (ast.Constant, ast.Name)) or (
            isinstance(v, (ast.List, ast.Tuple, ast.Dict, ast.Set)) and "Name(" not in ast.dump(v))
    return False


def statements(path):
    """the simple statements of a part's functions -> [(function, first line, last line, text, block)]; the headers
    of if / for / while are left out (a header runs whenever its block is reached); block: the path of the blocks
    the statement lies in, each named by the line of its if / for / def"""
    with open(path, encoding="utf-8") as f:
        src = f.read()
    lines = src.split("\n")
    out = []

    def walk(fn, body, block):
        for st in body:
            if isinstance(st, COMPOUND):
                for field in ("body", "orelse", "finalbody"):
                    if getattr(st, field, None):
                        walk(fn, getattr(st, field), block + (st.lineno,))
                for h in getattr(st, "handlers", []):
                    walk(fn, h.body, block + (h.lineno,))
            elif not _bare(st):
                out.append((fn, st.lineno, st.end_lineno, lines[st.lineno - 1].strip(), block))

    for node in ast.parse(src).body:
        if isinstance(node, ast.FunctionDef) and node.name not in PLUMBING:
            walk(node.name, node.body, (node.lineno,))
    return out


def not_run(files, hit):
    """-> (the statements no case ran and NOT_RUN does not excuse, the names of NOT_RUN that excused nothing)"""
    missed, used = [], set()
    for p, part in files.items():
        lines = hit[part]
        sts = statements(p)
        excused = []  # (block, from this line on)
        for fn, a, b, text, block in sts:
            if (part, fn, text) in NOT_RUN and not any(n in lines for n in range(a, b + 1)):
                used.add((part, fn, text))
                excused.append((block, a))
        for fn, a, b, text, block in sts:
            if any(n in lines for n in range(a, b + 1)):
                continue
            if any(block[:len(bl)] == bl and (block[len(bl)] if len(block) > len(bl) else a) >= line
                   for bl, line in excused):
                continue
            missed.append(f"{part}:{a} {fn}: {text[:90]}")
    return missed, sorted(f"{k[0]} {k[1]}: {k[2][:80]}" for k in set(NOT_RUN) - used)


class TestGoldenCoverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import golden
        if golden.foreign():  # the cases need the fonts and Pillow they were approved with
            raise unittest.SkipTest(golden.foreign())
        golden.sp._FONTS = golden.sp._EAST_FONTS = golden.sp._JUNK_FILES = None  # found again under the tracer
        cls.files = {os.path.normcase(p): os.path.basename(p) for p in sorted(glob.glob(os.path.join(SYNTH, "*.py")))}
        cls.called, cls.hit = set(), {name: set() for name in cls.files.values()}
        part_of = {}

        def tracer(frame, ev, arg):
            fn = frame.f_code.co_filename
            part = part_of.get(fn)
            if part is None:
                part = part_of[fn] = cls.files.get(os.path.normcase(fn), "")
            if not part:
                return None
            cls.called.add(frame.f_code.co_name)
            lines = cls.hit[part]
            lines.add(frame.f_lineno)

            def local(frame, ev, arg):
                if ev == "line":
                    lines.add(frame.f_lineno)
                return local
            return local
        sys.settrace(tracer)
        try:
            for c, cases in golden.CLASSES.items():
                for name in cases:
                    golden.draw_case(c, name)
        finally:
            sys.settrace(None)

    def test_every_function_runs_in_a_case(self):
        missed = []
        for p in self.files:
            with open(p, encoding="utf-8") as f:
                src = f.read()
            for node in ast.parse(src).body:
                if isinstance(node, ast.FunctionDef) and node.name not in self.called | PLUMBING:
                    missed.append(f"{os.path.basename(p)}:{node.lineno} {node.name}")
        self.assertEqual(missed, [], f"{len(missed)} functions of the generator no golden case runs")

    def test_every_statement_runs_in_a_case(self):
        missed, stale = not_run(self.files, self.hit)
        if missed:  # every one on its own line: a list cut short by the diff of an assert tells nothing
            self.fail(f"{len(missed)} statements of the generator no golden case runs: a case for the spec item, "
                      "or the code removed (NOT_RUN only with a reason)\n" + "\n".join(missed))
        if stale:
            self.fail("NOT_RUN names what a case runs now, or what is no longer in the code\n" + "\n".join(stale))


if __name__ == "__main__":
    unittest.main()
