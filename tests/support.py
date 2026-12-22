"""Helpers for the offline tests of `tools/`.

A test gets its own directory, its own git settings, and fake CLIs. It cannot start a real model.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from typing import NamedTuple
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
for tool in ("asks", "bughunt"):
    sys.path.insert(0, str(TOOLS / tool))

# The start of each fake CLI. It records the call. `n` is the number of the calls before this one,
# and `say` prints one line of stream-json. A fake that sleeps must end by itself in some seconds.
FAKE_HEAD = """\
import json, os, signal, sys, time
prompt = sys.stdin.read()
calls = {calls!r}
n = len(open(calls).readlines()) if os.path.exists(calls) else 0
with open(calls, "a") as f:
    f.write(json.dumps(dict(argv=sys.argv[1:], stdin=prompt, cwd=os.getcwd(), env=dict(os.environ))) + "\\n")
def say(kind, **fields):
    print(json.dumps(dict(type=kind, **fields), separators=(",", ":")), flush=True)
"""


class Result(NamedTuple):
    code: int
    out: str
    err: str


def run_main(main, *args) -> Result:
    """Run the `main` of a tool in this process, as the shell does with a command."""
    out, err, code = io.StringIO(), io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            main([str(a) for a in args])
        except SystemExit as e:
            if isinstance(e.code, str):
                print(e.code, file=err)
            code = e.code if isinstance(e.code, int) else int(e.code is not None)
    return Result(code, out.getvalue(), err.getvalue())


def git(cwd, *args) -> str:
    r = subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True)
    return r.stdout.strip()


class ToolTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(self._remove_tmp)
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(
            PATH=f"{self.bin}{os.pathsep}{env.get('PATH', os.defpath)}",
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            # The directory for temporary files can itself be in a repository.
            GIT_CEILING_DIRECTORIES=str(self.tmp),
            GIT_AUTHOR_NAME="Test",
            GIT_AUTHOR_EMAIL="test@example.com",
            GIT_COMMITTER_NAME="Test",
            GIT_COMMITTER_EMAIL="test@example.com",
        )
        self.enter(mock.patch.dict(os.environ, env, clear=True))
        self.enter(contextlib.redirect_stdout(io.StringIO()))
        for name in ("claude", "codex"):
            self.fake_cli(name, "sys.exit('this test must not start a reader')")

    def _remove_tmp(self) -> None:
        subprocess.run(["chmod", "-R", "u+w", str(self.tmp)], check=True)
        shutil.rmtree(self.tmp)

    def enter(self, context):
        """`with context` until the end of the test."""
        value = context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)
        return value

    def wait_for(self, condition, seconds: float = 10) -> None:
        end = time.monotonic() + seconds
        while not condition():
            if time.monotonic() > end:
                self.fail(f"nothing happened in {seconds} seconds")
            time.sleep(0.01)

    def make_repo(self, name: str = "demo-lib", ignore: str = "") -> Path:
        repo = self.tmp / name
        repo.mkdir()
        git(repo, "init", "-q", "-b", "main")
        (repo / "README.md").write_text("one\n", encoding="utf-8")
        if ignore:
            (repo / ".gitignore").write_text(ignore, encoding="utf-8")
        self.commit(repo, "one")
        return repo

    def commit(self, repo: Path, message: str) -> str:
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", message)
        return git(repo, "rev-parse", "HEAD")

    def fake_cli(self, name: str, body: str) -> None:
        """Put a program `name` first in PATH. `body` is Python that runs after `FAKE_HEAD`."""
        code = self.bin / f"{name}.py"
        code.write_text(FAKE_HEAD.format(calls=str(self.tmp / f"{name}.calls")) + body, encoding="utf-8")
        program = self.bin / name
        program.write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} -S {shlex.quote(str(code))} "$@"\n',
                           encoding="utf-8")
        program.chmod(0o755)

    def calls(self, name: str) -> list[dict]:
        """The calls of a fake CLI, from the first to the last."""
        path = self.tmp / f"{name}.calls"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
