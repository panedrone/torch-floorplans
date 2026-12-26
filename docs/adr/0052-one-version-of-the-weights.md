# 0052. One version of the shipped weights in the history

- Status: decided by the author, 2026-12-17; implemented (`tools/training/torch/push.py`).
- Date: 2026-12-17

## Context

`weights/r50v2_1024.pt` is tracked on purpose ([0016](0016-old-runs-cleaned-at-start.md)): a clone runs the model
at once. The file is already the inference copy (`tools/training/torch/slim_ckpt.py`: fp16, no optimizer, ~92 MB against the 368 MB
of a run's `e200.pt`). But git keeps every version ever committed, and the weights of a new training differ in every
byte, so nothing is shared between two versions. By v101.22 the history held 14 versions of the file: 1133 MB of
the repository's 1208 MB. A clone took 1.2 GB; every "vNN shipped" added ~81 MB more for good.

## Decision

- **One version of the weights in the history.** The commits that hold the current `weights/r50v2_1024.pt` keep it;
  every commit with an older version has no file. A clone takes one copy of the weights (~81 MB packed) and the code
  (~75 MB).
- **`main` is pushed with `python tools/training/torch/push.py` only, never with a bare `git push`.** A push without new weights is a
  plain push: nothing rewritten, no force. A push after new weights takes the previous version out of the commits
  that held it (`git filter-branch --index-filter`), checks that the newest commit holds exactly the same files as
  before and that one version is left, and force-pushes with a lease (GitHub's `main` must still be what this clone
  saw last, so another clone's push is never overwritten). Then the old copies are pruned from this clone
  (`reflog expire`, `gc --prune=now`). Only the commits since the previous weights were shipped get new hashes.
- **Another clone takes `main` with `git fetch origin && git reset --hard origin/main`**, never with `git pull`: after
  a rewrite a merge of the old history with the new one would bring every old copy of the weights back. Commits of
  that clone not yet pushed are moved over with `git cherry-pick` first.
- The author owns the repository; the force-push is accepted. An old commit checked out runs with no weights of its
  own (the weights of a past version are in its run folder's `eNNN.pt`, while kept).
- 2026-12-17, the first form of the rule (the weights in the newest commit only) rewrote the previous commit on every
  push, new weights or not, and left every "vNN shipped" commit empty; replaced the same day by the one version.

## Alternatives rejected

- **Git LFS**: the same one copy per clone without a rewrite, but one more tool on every machine, a quota on GitHub,
  and a clone without git-lfs gets a pointer file instead of the weights.
- **The weights out of git** (a GitHub Release as the download): a clone no longer runs the model at once (0016).
- **The weights in the newest commit only** (the first form): a rewrite and a force-push on every push.
- **A bare `git push` as before**: ~81 MB more in every clone and every pull, for good, with every shipped version.
