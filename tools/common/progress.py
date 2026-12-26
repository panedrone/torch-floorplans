"""
=== panedrone: one progress line for the long loops of the data build (tools/training/generator/common/synth_plans.py, tools/training/augmentation/augment_set.py,
tools/training/torch/mix_sets.py, tools/training/generator/common/audit_synth.py).

On a terminal the line is rewritten in place, at most twice a second (a terminal panel redrawn at every item
of a fast loop, 50 a second, loads the processor of the window that shows it): done / all, the share, the pace in items a second (the author, 2026-12-14: "0.18 s each" does not read), the time elapsed and the time left (ETA), both h:mm:ss. Into a
file or a pipe it prints a new line at most every 5 s (and at the end), so that a log shows the pace without being
filled with it.

Every line ends with the load of the whole machine's processor since the previous line ("cpu 93%", every logical
processor counted, whoever loads it), read from Windows itself (GetSystemTimes), as the Task Manager shows it: the
author, 2026-12-12, wants the log itself to say whether the processor works, not a reasoning from the pace.
"""
import sys
import time

_LAST = [0.0]  # when the line was last written to a terminal


def _system_times():
    """(idle, kernel, user) of every processor together, in 100 ns, since boot (kernel includes idle); None off
    Windows"""
    if sys.platform != "win32":
        return None
    import ctypes
    from ctypes import wintypes
    t = [wintypes.FILETIME() for _ in range(3)]
    if not ctypes.windll.kernel32.GetSystemTimes(*(ctypes.byref(x) for x in t)):
        return None
    return tuple((x.dwHighDateTime << 32) | x.dwLowDateTime for x in t)


_CPU = [_system_times()]  # the system times at the previous cpu_load(), the first: at the import


def cpu_load():
    """the load of the whole processor since the previous call (the first call: since the import), as "  cpu 93%";
    "" off Windows"""
    now, prev = _system_times(), _CPU[0]
    if now is None or prev is None:
        return ""
    idle, total = now[0] - prev[0], (now[1] - prev[1]) + (now[2] - prev[2])
    if total <= 0:  # no tick of the system's clock since the previous call: nothing measured yet
        return ""
    _CPU[0] = now
    return f"  cpu {100 * (1 - idle / total):.0f}%"


def hm(s):
    """seconds -> h:mm:ss"""
    m, s = divmod(int(round(s)), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}"


def progress(i, n, t0, what, skipped=0):
    """after item i (0-based) of n, started at time t0 (time.time()); what names the items ("plans", "images");
    skipped: of the k done, those found done already (a resumed pass) -- left out of the rate and the ETA"""
    k = i + 1
    tty = sys.stderr.isatty()
    now = time.time()
    if k != n and now - _LAST[0] < (0.5 if tty else 5.0):
        return
    _LAST[0] = now
    dt = now - t0
    made = k - skipped
    per = dt / max(made, 1)
    left = per * (n - k)
    tail = f"elapsed {hm(dt)}" + ("" if k == n or dt < 2 else f"  ETA {hm(left)}")  # ETA: the time left
    line = f"{what} {k}/{n} {100 * k / n:3.0f}%  {made / max(dt, 1e-9):.0f}/s  {tail}{cpu_load()}"
    if tty:
        sys.stderr.write("\r" + line + ("\n" if k == n else ""))
    else:
        sys.stderr.write(line + "\n")
    sys.stderr.flush()
