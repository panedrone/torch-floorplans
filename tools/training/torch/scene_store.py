"""
=== panedrone: the first cache of a training on the plans drawn on the fly (the author, 2026-12-26: "as the file pass,
but through the memory") -- one process, started by data.DrawPool, never by hand. It holds the scenes the scene
workers drew (tools/training/torch/scene_worker.py: plan_scene.Plans.drawn(), the picture as PNG and the objects as
polygons, no mask) until a reader of the training (data.DrawnScenes, a loader worker as those that read the pass's
files) asks for one; the scene given goes. Any scene will do (the author, 2026-12-30: every scene is random, nobody
needs their order): the one held longest is given, so a worker behind the others holds nobody up. No torch, no numpy: it only keeps bytes.

The workers ask the system for free memory before each scene, as before (scenes.short_of_memory()); the store has no
bound of its own.

    python tools/training/torch/scene_store.py        # the key of the connections: environment variable FP_SCENE_KEY;
                                                      # its address is the first line it prints
"""
import os
import sys
import threading
from collections import deque
from multiprocessing.connection import Listener

_held = deque()  # the scenes as drawn, in the order they came
_cv = threading.Condition()
_low = [0]  # draws the workers skipped for want of memory since the last "stats"


def _serve(conn):
    """one connection: a worker's puts, or a reader's gets, or the trainer's stats"""
    try:
        while True:
            msg = conn.recv()
            if msg[0] == "put":  # ("put", i, scene)
                with _cv:
                    _held.append(msg[2])
                    _cv.notify()
            elif msg[0] == "get":  # ("get",) -> the scene held longest, waiting while there is none; it goes from the store
                with _cv:
                    _cv.wait_for(lambda: _held)
                    s = _held.popleft()
                conn.send(s)
                del s
            elif msg[0] == "low":
                with _cv:
                    _low[0] += 1
            elif msg[0] == "stats":  # -> (scenes held, their bytes, skips since the last call)
                with _cv:
                    n, b = len(_held), sum(len(s[1]) for s in _held)
                    lo, _low[0] = _low[0], 0
                conn.send((n, b, lo))
    except (EOFError, OSError):  # the other side is gone
        pass


def main():
    listener = Listener(authkey=bytes.fromhex(os.environ["FP_SCENE_KEY"]))
    print(listener.address, flush=True)
    while True:
        threading.Thread(target=_serve, args=(listener.accept(),), daemon=True).start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:  # Ctrl-C in the trainer's console: leave quietly
        sys.exit(0)
