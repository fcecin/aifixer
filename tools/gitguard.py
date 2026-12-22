"""Keep private directories out of git history. `bughunt.py` and `asks.py` share this module."""

from __future__ import annotations

import os
import subprocess
import sys

# Git sets these for its hooks. With them, `git -C DIR` uses the repository of the hook and not DIR.
REPOSITORY_VARS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE",
                   "GIT_OBJECT_DIRECTORY", "GIT_PREFIX")


class GitError(Exception):
    """Git failed. The text is the message of git."""


def git(cwd, *args):
    """Run git in `cwd`. Return the completed process, or None when git is not installed."""
    env = {k: v for k, v in os.environ.items() if k not in REPOSITORY_VARS}
    # The guard reads the messages, so they must be in English. A mount point in the work tree
    # must not hide the repository above it.
    env.update(LC_ALL="C", GIT_DISCOVERY_ACROSS_FILESYSTEM="1")
    try:
        return subprocess.run(["git", "-C", cwd, *args], capture_output=True, env=env,
                              encoding="utf-8", errors="surrogateescape")
    except FileNotFoundError:
        return None


def git_output(cwd, *args):
    """Run git in `cwd` and return its output. Raise GitError when git fails."""
    r = git(cwd, *args)
    if r is None:
        raise GitError("git is not installed")
    if r.returncode != 0:
        raise GitError(r.stderr.strip() or f"git {args[0]} failed with exit {r.returncode}")
    return r.stdout.rstrip("\n")


def locate(path):
    """Return (the top of the work tree or None, whether `path` is in a git directory).

    `path` can be absent. The nearest directory above it gives the answer.
    """
    cur = path
    while not os.path.isdir(cur):
        parent = os.path.dirname(cur)
        if parent == cur:
            return None, False
        cur = parent
    r = git(cur, "rev-parse", "--is-inside-git-dir", "--is-inside-work-tree")
    if r is None:
        return None, False
    if r.returncode != 0:
        if "not a git repository" in r.stderr:
            return None, False
        # For example, git does not read a repository of a different owner. The files are still in it.
        raise GitError(r.stderr.strip())
    in_git_dir, in_work_tree = (word == "true" for word in r.stdout.split())
    if in_git_dir or not in_work_tree:
        return None, in_git_dir
    return os.path.realpath(git_output(cur, "rev-parse", "--show-toplevel")), False


def _refusal(path, convention, subdirs):
    """Return the reason why git can track files in `path`, or None when it cannot."""
    path = os.path.realpath(path)
    try:
        top, in_git_dir = locate(path)
        if in_git_dir:
            return "inside a .git directory"
        if not top:
            return None
        exclude = os.path.join(top, git_output(top, "rev-parse", "--git-path", "info/exclude"))
    except GitError as e:
        return f"git cannot examine its repository.\n{e}"
    private = convention.split("/")[0] + "/"
    advice = (f"Add '{private}' to {os.path.join(top, '.gitignore')} (or {exclude} for a shared repo) "
              f"and use {os.path.join(top, convention)}, or use a directory outside the repo.")
    if path == top:
        return f"it is the git repository root.\n{advice}"
    for sub in ("", *subdirs):
        # The name has no dot and no suffix. A rule such as `.*` or `*.json` does not match it,
        # so only a rule for the full directory can pass.
        probe = os.path.join(os.path.relpath(path, top), sub, "probe")
        r = git(top, "check-ignore", "-q", "--", probe)
        if r is None or r.returncode != 0:
            return f"inside git repo {top} and not gitignored.\n{advice}"
    return None


def require_private(path, what, convention, subdirs=(), allow_tracked=False):
    """Stop the program when git can track files in `path`.

    `what` names the directory in the message. `convention` is its usual place in a
    repository, for example "local/bughunt".
    """
    reason = None if allow_tracked else _refusal(path, convention, subdirs)
    if reason:
        sys.exit(f"refusing to use {what} {path}: {reason}\nPass --allow-tracked to override.")
