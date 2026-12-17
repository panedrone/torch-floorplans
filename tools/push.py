"""
=== panedrone: the push of main (docs/adr/0052): the shipped weights live in the newest commit only. Every older
commit loses weights/r50v2_1024.pt, the newest keeps the current file, and main goes to GitHub with a force-push, so
a clone and a pull carry one copy of the weights, not one per "vNN shipped".

    python tools/push.py            # rewrite (if an older commit has the weights), force-push, local clean-up
    python tools/push.py --dry-run  # say what would happen, change nothing

Another clone of the repository takes the new main with `git fetch origin && git reset --hard origin/main`, never
with `git pull` (a merge would bring every old copy of the weights back).
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from banner import banner, finished  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEIGHTS = "weights/r50v2_1024.pt"
BRANCH = "main"
REMOTE = "origin"


def git(*args, check=True, env=None):
    """the output of a git command run in the repository"""
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                       env=None if env is None else {**os.environ, **env})
    if check and r.returncode:
        sys.exit(f"git {' '.join(args)} failed:\n{r.stderr.strip()}")
    return r.stdout.strip()


def has(rev, path):
    """whether the tree of rev holds path"""
    return subprocess.run(["git", "cat-file", "-e", f"{rev}:{path}"], cwd=ROOT, capture_output=True).returncode == 0


def rewrite():
    """main with the weights in its newest commit only; the tree of the newest commit stays exactly as it was"""
    tip, tree = git("rev-parse", "HEAD"), git("rev-parse", "HEAD^{tree}")
    print(f"weights out of every commit before {tip[:7]}", flush=True)
    git("filter-branch", "-f", "--index-filter", f"git rm -q --cached --ignore-unmatch {WEIGHTS}", "--", BRANCH,
        env={"FILTER_BRANCH_SQUELCH_WARNING": "1"})
    git("update-ref", "-d", f"refs/original/refs/heads/{BRANCH}", check=False)
    git("checkout", tip, "--", WEIGHTS)  # back into the newest commit (filter-branch took it out of the work tree)
    git("commit", "--amend", "--no-edit", "--no-verify", "-q")
    if git("rev-parse", "HEAD^{tree}") != tree:  # never: the newest commit is the same files as before
        git("reset", "--hard", "-q", tip)
        sys.exit(f"the rewritten newest commit differs from {tip[:7]}; main reset to it, nothing pushed")
    print(f"{tip[:7]} -> {git('rev-parse', '--short', 'HEAD')}, same files", flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="say what would happen, change nothing")
    a = ap.parse_args(argv)
    banner("push", f"{BRANCH} -> {REMOTE}, the weights in the newest commit only")
    if git("rev-parse", "--abbrev-ref", "HEAD") != BRANCH:
        sys.exit(f"not on {BRANCH}")
    if git("status", "--porcelain", "--untracked-files=no"):
        sys.exit("uncommitted changes: commit them first (the newest commit is the one that keeps the weights)")
    if not has("HEAD", WEIGHTS):
        sys.exit(f"the newest commit has no {WEIGHTS}")
    lease = git("rev-parse", "--verify", "-q", f"refs/remotes/{REMOTE}/{BRANCH}", check=False)
    older = git("rev-parse", "-q", "--verify", "HEAD~1", check=False)
    need = bool(older) and any(has(c, WEIGHTS) for c in git("rev-list", "HEAD~1").split())
    print(f"older commits with the weights: {'yes, rewrite' if need else 'none'}; "
          f"{REMOTE}/{BRANCH} expected at {lease[:7] or '(none)'}", flush=True)
    if a.dry_run:
        finished()
        return
    if need:
        rewrite()
    # the lease: GitHub's main is still what this clone pushed or fetched last; another clone's push is not overwritten
    r = subprocess.run(["git", "push", f"--force-with-lease={BRANCH}:{lease}", REMOTE, BRANCH], cwd=ROOT)
    if r.returncode:
        sys.exit(f"push refused: {REMOTE}/{BRANCH} moved since this clone saw it, or the network failed")
    if need:  # the old copies of the weights out of this clone too
        git("reflog", "expire", "--expire-unreachable=now", "--all")
        git("gc", "--prune=now", "-q")
    size = [s for s in git("count-objects", "-vH").splitlines() if s.startswith("size-pack")]
    print(f".git: {size[0] if size else '?'}", flush=True)
    finished()


if __name__ == "__main__":
    main()
