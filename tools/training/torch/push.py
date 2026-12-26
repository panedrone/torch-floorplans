"""
=== panedrone: the push of main (docs/adr/0052): one version of the shipped weights in the history. The commits that
hold the current weights/r50v2_1024.pt keep it; every commit with an older version loses the file. A push without
new weights is a plain push (nothing rewritten); a push after new weights rewrites the commits since the previous
ones were shipped and goes to GitHub with a force-push, so a clone and a pull carry one copy of the weights, not one
per "vNN shipped".

    python tools/training/torch/push.py            # rewrite (if an older version of the weights is in the history), push, clean-up
    python tools/training/torch/push.py --dry-run  # say what would happen, change nothing

Another clone of the repository takes the new main with `git fetch origin && git reset --hard origin/main`, never
with `git pull` (after a rewrite a merge would bring every old copy of the weights back).
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "common"))
import tools_path  # noqa: E402,F401  (every folder of tools/ on the import path)
from banner import banner, finished  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
WEIGHTS = "weights/r50v2_1024.pt"
BRANCH = "main"
REMOTE = "origin"
ZERO = "0" * 40


def git(*args, check=True, env=None):
    """the output of a git command run in the repository"""
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                       env=None if env is None else {**os.environ, **env})
    if check and r.returncode:
        sys.exit(f"git {' '.join(args)} failed:\n{r.stderr.strip()}")
    return r.stdout.strip()


def versions():
    """every version (blob) of the weights the history of HEAD holds, from the commits that changed the file"""
    out = set()
    for line in git("log", "--format=", "--raw", "--no-abbrev", "--no-renames", "HEAD", "--", WEIGHTS).splitlines():
        old, new = line.split()[2:4]  # ":mode mode old new status\tpath"
        out |= {old, new} - {ZERO}
    return out


def rewrite(keep):
    """main with the weights blob keep only: the file out of every commit holding another version of it; the tree of
    the newest commit stays exactly as it was"""
    tip, tree = git("rev-parse", "HEAD"), git("rev-parse", "HEAD^{tree}")
    print(f"older versions of the weights out of the history, {keep[:7]} kept", flush=True)
    drop = (f'b=$(git rev-parse -q --verify ":{WEIGHTS}") && [ "$b" != {keep} ] && '
            f"git rm -q --cached {WEIGHTS} || true")
    git("filter-branch", "-f", "--index-filter", drop, "--", BRANCH, env={"FILTER_BRANCH_SQUELCH_WARNING": "1"})
    git("update-ref", "-d", f"refs/original/refs/heads/{BRANCH}", check=False)
    if git("rev-parse", "HEAD^{tree}") != tree or versions() != {keep}:  # never: the newest commit keeps its files
        git("reset", "--hard", "-q", tip)
        sys.exit(f"the rewrite went wrong; main reset to {tip[:7]}, nothing pushed")
    print(f"{tip[:7]} -> {git('rev-parse', '--short', 'HEAD')}, same files", flush=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="say what would happen, change nothing")
    a = ap.parse_args(argv)
    banner("push", f"{BRANCH} -> {REMOTE}, one version of the weights in the history")
    if git("rev-parse", "--abbrev-ref", "HEAD") != BRANCH:
        sys.exit(f"not on {BRANCH}")
    if git("status", "--porcelain", "--untracked-files=no"):
        sys.exit("uncommitted changes: commit them first")
    keep = git("rev-parse", "-q", "--verify", f"HEAD:{WEIGHTS}", check=False)
    if not keep:
        sys.exit(f"the newest commit has no {WEIGHTS}")
    old = versions() - {keep}
    lease = git("rev-parse", "--verify", "-q", f"refs/remotes/{REMOTE}/{BRANCH}", check=False)
    print(f"older versions of the weights in the history: {len(old) or 'none'}"
          f"{' -> rewrite, force-push' if old else ' -> plain push'}; "
          f"{REMOTE}/{BRANCH} expected at {lease[:7] or '(none)'}", flush=True)
    if a.dry_run:
        finished()
        return
    if old:
        rewrite(keep)
        # the lease: GitHub's main is still what this clone pushed or fetched last; another clone's push is not lost
        cmd = ["git", "push", f"--force-with-lease={BRANCH}:{lease}", REMOTE, BRANCH]
    else:
        cmd = ["git", "push", REMOTE, BRANCH]  # a fast-forward or nothing; refused if GitHub's main moved
    if subprocess.run(cmd, cwd=ROOT).returncode:
        sys.exit(f"push refused: {REMOTE}/{BRANCH} moved since this clone saw it, or the network failed")
    if old:  # the old copies of the weights out of this clone too
        git("reflog", "expire", "--expire-unreachable=now", "--all")
        git("gc", "--prune=now", "-q")
    size = [s for s in git("count-objects", "-vH").splitlines() if s.startswith("size-pack")]
    print(f".git: {size[0] if size else '?'}", flush=True)
    finished()


if __name__ == "__main__":
    main()
