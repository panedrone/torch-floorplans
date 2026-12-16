"""
=== panedrone: the console banner of a task (the author, 2026-12-12: every module announces itself in the log): a
frame with the task's name and what it works on centred in it, plain text, no colours. ASCII only: the log is read by
Get-Content in the code page of the console.
"""
import time

from progress import hm

WIDTH = 64  # the frame's inner width at least; a longer line widens it
_OPEN = []  # (title, the time it started) of every banner not finished yet, the newest last


def banner(title, *lines):
    """the head of a task: its name and what it works on, centred in a frame"""
    rows = [title] + list(lines)
    w = max([WIDTH] + [len(r) + 4 for r in rows])
    print()
    print("." + "-" * w + ".")
    for r in rows:
        print("|" + r.center(w) + "|")
    print("'" + "-" * w + "'", flush=True)
    _OPEN.append((title, time.time()))


def finished():
    """the end of the newest banner's task, with its time"""
    title, t0 = _OPEN.pop()
    print(f"{title}: done in {hm(time.time() - t0)}", flush=True)
