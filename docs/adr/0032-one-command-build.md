# 0032. The build in one command: `python build.py`, its output in the launcher's console

- Status: accepted 2026-12-16 (the author), implemented (`build.py`, `tools/training/version.py`, `tools/training/build_run.py` with no
  arguments). Not closed: not yet used for a whole build; the first one is the build after `v101.15`.
- Date: 2026-12-16

## Context

A build (the data, its audit, the training) runs for hours. Windows slows down the processes of a minimised window
(EcoQoS), so a build in a console that was minimised ran at a fraction of its speed. Since 2026-12-09 it was started
as `tools/training/build_run.py VER --train --detach`: a process of its own with no window, its output written to
`data/build_VER.log`, watched with `Get-Content data\build_VER.log -Wait -Tail 30` in a terminal tab. The version was
an argument, as were `--train`, `--run` and `--resume`.

The author, 2026-12-16: he does not like the log in a file and reading it the roundabout way; he wants a plain Python
launcher with no arguments, the version taken from a Python file anyone finds in the repository, that just runs the
current build and training. Whatever Windows needs is done by the launcher; the launcher depends on no module of the
project, starts Python with no window and prints its output in its own console. Else someone who cloned the
repository throws it away at the first attempt to run the build.

## Decision

- `build.py` at the repository's root, no arguments: `python build.py`. It starts `tools/training/build_run.py` with the same
  interpreter, with no window (`CREATE_NO_WINDOW`), and prints the build's output in its own console as it comes. It
  imports nothing of the project. Ctrl+C stops the build and every worker it started.
- `tools/training/version.py` holds the one line `VERSION = "vNN"`: the version a build makes. A new build starts by changing it.
- `tools/training/build_run.py` takes no arguments: it reads the version, makes the data, audits it and always trains. Started
  again after a stop or an outage, it goes on: a set already there is kept, the run goes on from its newest checkpoint.
- The speed whatever the windows do stays with `tools/common/full_speed.py`, imported by every step.

## Rejected

- **The detached build with its output in a file** (2026-12-09 to 2026-12-16): independent of any window, its log
  kept after an outage; but the output is read the roundabout way, and the version and the switches were arguments to
  remember. Replaced.
- **The build's output read from a file by the launcher**: the same file under another name.
- **Arguments for the version and the run** (`--run` for another run on the same data, `--resume`): the version is
  where everyone reads it; a run on the same data is a new version line.

## Consequences

- Closing the launcher's console stops the build; started again, it goes on from where it stopped.
- After an outage nothing tells what was printed last: the run's `epochs.jsonl` and its newest checkpoint say how far it got.
