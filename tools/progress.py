"""
=== panedrone: one progress line for the long loops of the data build (tools/synth_plans.py, tools/mix_sets.py).

On a terminal the line is rewritten in place, at most twice a second (a terminal panel redrawn at every item
of a fast loop, 50 a second, loads the processor of the window that shows it): done / all, the share, the time per item and the time left. Into a
file or a pipe it prints a new line at most every 5 s (and at the end), so that a log shows the pace without being
filled with it.
"""
import sys
import time

_LAST = [0.0]  # when the line was last written to a terminal


def progress(i, n, t0, what):
    """after item i (0-based) of n, started at time t0 (time.time()); what names the items ("plans", "images")"""
    k = i + 1
    tty = sys.stderr.isatty()
    now = time.time()
    if k != n and now - _LAST[0] < (0.5 if tty else 5.0):
        return
    _LAST[0] = now
    dt = now - t0
    per = dt / k
    left = per * (n - k)
    eta = f"{left / 60:.0f} min" if left >= 90 else f"{left:.0f} s"
    line = f"{what} {k}/{n} {100 * k / n:3.0f}%  {per:.2f} s each  {eta} left"
    if tty:
        sys.stderr.write("\r" + line + ("\n" if k == n else ""))
    else:
        sys.stderr.write(line + "\n")
    sys.stderr.flush()
