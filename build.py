"""The whole build in one command, from the repository's root:

    python build.py

No arguments. It draws the data version named in tools/training/version.py, audits it and trains its run (tools/training/build_run.py):
the version and the plans are what the repository says, nothing to pass. The build runs as a process of its own with
no window, its output printed here as it comes. Close this window or press Ctrl+C and the build stops; started again,
it goes on from where it stopped (a set already drawn is kept, a run goes on from its newest checkpoint).

Nothing of the project is imported here: this file only starts the build and shows what it prints."""
import os
import subprocess
import sys


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    p = subprocess.Popen([sys.executable, "-u", os.path.join(root, "tools", "training", "build_run.py")], cwd=root,
                         env=dict(os.environ, FP_COLOR="1"),  # the build's colours, though it prints into a pipe
                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))  # Windows: a console of its own, no window
    out = sys.stdout.buffer
    try:
        while True:
            chunk = os.read(p.stdout.fileno(), 65536)  # as it comes, its progress lines included
            if not chunk:
                break
            out.write(chunk)
            out.flush()
    except KeyboardInterrupt:  # the build and every worker it started
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        else:
            p.terminate()
    sys.exit(p.wait())


if __name__ == "__main__":
    main()
