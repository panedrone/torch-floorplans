"""
=== panedrone: one progress line for the long loops of the data build (tools/synth_plans.py, tools/mix_sets.py).

On a terminal the line is rewritten in place: done / all, the share, the time per item and the time left. Into a
file or a pipe it prints a line at every tenth only, so that a log is not filled with it.
"""
import sys
import time


def progress(i, n, t0, what):
    """after item i (0-based) of n, started at time t0 (time.time()); what names the items ("plans", "images")"""
    k = i + 1
    tty = sys.stderr.isatty()
    if not tty and k != n and k * 10 // n == i * 10 // n:
        return
    dt = time.time() - t0
    per = dt / k
    left = per * (n - k)
    eta = f"{left / 60:.0f} min" if left >= 90 else f"{left:.0f} s"
    line = f"{what} {k}/{n} {100 * k / n:3.0f}%  {per:.2f} s each  {eta} left"
    if tty:
        sys.stderr.write("\r" + line + ("\n" if k == n else ""))
    else:
        sys.stderr.write(line + "\n")
    sys.stderr.flush()
