"""Offline tests for `tools/bughunt/bughunt.py` and `tools/gitguard.py`."""

from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import signal
import stat
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock

from support import TOOLS, Result, ToolTestCase, git, run_main

import bughunt  # `support` puts its directory in sys.path
import gitguard

SCRIPT = TOOLS / "bughunt" / "bughunt.py"
ANSWER = 'say("assistant"); say("result", is_error=False, result=f"answer {n}", total_cost_usd=0.5)\n'
FULL = 'say("assistant"); say("result", is_error=True, result="Prompt is too long"); sys.exit(1)\n'


def mode_of(path) -> int:
    return stat.S_IMODE(os.lstat(path).st_mode)


def value_of(argv: list[str], flag: str) -> str:
    return argv[argv.index(flag) + 1]


class GuardTest(ToolTestCase):
    """A queue has private reports, so it must not be in a place that git tracks."""

    def setUp(self) -> None:
        super().setUp()
        self.repo = self.make_repo()
        self.q = self.repo / "local" / "bughunt"

    def init(self, queue: Path, *flags: str) -> Result:
        return run_main(bughunt.main, "init", "--queue", queue, *flags)

    def ignore(self, text: str) -> None:
        (self.repo / ".gitignore").write_text(text, encoding="utf-8")

    def test_refuses_a_queue_that_is_not_ignored_and_makes_no_directory(self) -> None:
        r = self.init(self.q)
        self.assertEqual(r.code, 1)
        for text in ("not gitignored", ".gitignore", ".git/info/exclude", str(self.q), "--allow-tracked"):
            self.assertIn(text, r.err)
        self.assertFalse((self.repo / "local").exists())

    def test_refuses_the_repository_root(self) -> None:
        r = self.init(self.repo)
        self.assertEqual(r.code, 1)
        self.assertIn("repository root", r.err)
        self.assertFalse((self.repo / "jobs").exists())

    def test_refuses_a_queue_inside_dot_git(self) -> None:
        r = self.init(self.repo / ".git" / "bughunt")
        self.assertEqual(r.code, 1)
        self.assertIn("inside a .git directory", r.err)
        self.assertFalse((self.repo / ".git" / "bughunt").exists())

    def test_accepts_a_rule_for_the_full_directory(self) -> None:
        for rule in ("local/\n", "local\n", "/local/\n", "local/bughunt/\n"):
            with self.subTest(rule=rule):
                self.ignore(rule)
                self.assertEqual(self.init(self.q), (0, mock.ANY, mock.ANY))
                self.assertTrue((self.q / "BRIEF.md").is_file())
                self.assertNotIn("local", git(self.repo, "status", "--porcelain"))

    def test_accepts_a_rule_in_info_exclude(self) -> None:
        with (self.repo / ".git" / "info" / "exclude").open("a", encoding="utf-8") as f:
            f.write("\nlocal/\n")
        self.assertEqual(self.init(self.q).code, 0)

    def test_refuses_a_rule_that_covers_only_a_part(self) -> None:
        rules = {
            "a negation": "local/*\n!local/bughunt/\n",
            "a negation for the jobs": "local/bughunt/*\n!local/bughunt/jobs/\n",
            "dot files": ".*\n",
            "suffixes": "*.json\n*.md\n*.log\n",
        }
        for name, rule in rules.items():
            with self.subTest(name):
                self.ignore(rule)
                r = self.init(self.q)
                self.assertEqual(r.code, 1)
                self.assertIn("not gitignored", r.err)
                self.assertFalse(self.q.exists())

    def test_allow_tracked_overrides_the_guard(self) -> None:
        self.assertEqual(self.init(self.repo / "tracked-queue", "--allow-tracked").code, 0)
        self.assertTrue((self.repo / "tracked-queue" / "BRIEF.md").is_file())

    def test_accepts_a_queue_outside_any_repository(self) -> None:
        self.assertEqual(self.init(self.tmp / "outside-queue").code, 0)

    def test_follows_a_link_to_a_tracked_directory(self) -> None:
        link = self.tmp / "link"
        link.symlink_to(self.repo)
        self.assertIn("not gitignored", self.init(link / "queue").err)
        self.assertFalse((self.repo / "queue").exists())
        with self.assertRaisesRegex(SystemExit, "repository root"):
            gitguard.require_private(str(link), "queue", "local/bughunt")

    def test_refuses_when_git_cannot_examine_the_repository(self) -> None:
        # For example, a different user owns the repository. The owner can still commit the queue.
        fake = self.bin / "git"
        fake.write_text("#!/bin/sh\necho 'fatal: detected dubious ownership in repository' >&2\nexit 128\n")
        fake.chmod(0o755)
        r = self.init(self.q)
        self.assertEqual(r.code, 1)
        self.assertIn("detected dubious ownership", r.err)
        self.assertFalse(self.q.exists())

    def test_the_variables_of_a_git_hook_do_not_change_the_answer(self) -> None:
        other = self.make_repo("other", ignore="local/\n")
        with mock.patch.dict(os.environ, GIT_DIR=str(other / ".git"), GIT_WORK_TREE=str(other)):
            self.assertIn("not gitignored", self.init(self.q).err)
            self.ignore("local/\n")
            self.assertEqual(self.init(self.q).code, 0)

    def test_accepts_a_queue_when_git_is_not_installed(self) -> None:
        with mock.patch.dict(os.environ, PATH=str(self.bin)):
            self.assertEqual(self.init(self.q).code, 0)

    def test_each_mode_refuses_to_make_a_tracked_queue(self) -> None:
        # These two do not come back, so a guard that fails must not let them start.
        self.enter(mock.patch.object(bughunt, "do_run"))
        self.enter(mock.patch.object(bughunt, "do_events"))
        for mode in (["status"], ["index"], ["events"], ["run"], ["move", "A01-01", "fixed"]):
            with self.subTest(mode=mode[0]):
                r = run_main(bughunt.main, mode[0], "--queue", self.q, *mode[1:])
                self.assertIn("not gitignored", r.err)
                self.assertFalse(self.q.exists())


class SnapshotTest(ToolTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.repo = self.make_repo()
        (self.repo / "README.md").write_text("two\n", encoding="utf-8")
        self.head = self.commit(self.repo, "two")
        self.tree = self.tmp / "snap"

    def snapshot(self, action: str, *flags: str, repo: Path | None = None, tree: Path | None = None) -> Result:
        return run_main(bughunt.main, "snapshot", action, "--repo", repo or self.repo, "--tree", tree or self.tree, *flags)

    def worktrees(self) -> int:
        return len(git(self.repo, "worktree", "list").splitlines())

    def test_create_makes_a_frozen_detached_tree(self) -> None:
        r = self.snapshot("create")
        self.assertEqual((r.code, r.err), (0, ""))
        self.assertEqual((self.tree / "README.md").read_text(), "two\n")
        self.assertEqual(git(self.tree, "rev-parse", "HEAD"), self.head)
        self.assertEqual(git(self.tree, "rev-parse", "--abbrev-ref", "HEAD"), "HEAD")
        for path in [self.tree, *self.tree.rglob("*")]:
            self.assertEqual(mode_of(path) & 0o222, 0, path)
        self.assertEqual(git(self.tree, "status", "--porcelain"), "")
        self.assertEqual(git(self.repo, "status", "--porcelain"), "")

    def test_create_uses_the_revision(self) -> None:
        self.assertEqual(self.snapshot("create", "--rev", "HEAD~1").code, 0)
        self.assertEqual((self.tree / "README.md").read_text(), "one\n")

    def test_create_refuses_a_revision_that_is_not_there(self) -> None:
        self.assertIn("--rev nope is not a commit", self.snapshot("create", "--rev", "nope").err)
        self.assertFalse(self.tree.exists())

    def test_create_does_not_run_the_hooks_of_the_repository(self) -> None:
        hook = self.repo / ".git" / "hooks" / "post-checkout"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text(f"#!/bin/sh\ntouch '{self.tmp}/hook-ran'\n", encoding="utf-8")
        hook.chmod(0o755)
        self.assertEqual(self.snapshot("create").code, 0)
        self.assertFalse((self.tmp / "hook-ran").exists())

    def test_create_makes_the_mount_points_of_the_codex_sandbox(self) -> None:
        (self.repo / ".codex").mkdir()
        (self.repo / ".codex" / "config.toml").write_text("x = 1\n", encoding="utf-8")
        self.commit(self.repo, "a tracked .codex")
        self.assertEqual(self.snapshot("create").code, 0)
        for name in (".agents", ".aws", ".codex"):
            self.assertTrue((self.tree / name).is_dir(), name)
        self.assertEqual((self.tree / ".codex" / "config.toml").read_text(), "x = 1\n")

    def test_create_and_clean_do_not_change_the_target_of_a_link(self) -> None:
        outside = self.tmp / "outside.txt"
        outside.write_text("x", encoding="utf-8")
        outside.chmod(0o640)
        (self.repo / "link").symlink_to(outside)
        self.commit(self.repo, "a link")
        self.assertEqual(self.snapshot("create").code, 0)
        self.assertEqual(mode_of(outside), 0o640)
        outside.chmod(0o440)
        self.assertEqual(self.snapshot("clean").code, 0)
        self.assertEqual(mode_of(outside), 0o440)

    def test_create_refuses_a_tree_inside_the_repository(self) -> None:
        git(self.repo, "worktree", "add", "-q", "-b", "work", str(self.tmp / "work"))
        (self.tmp / "link").symlink_to(self.repo)
        for place in (self.repo, self.repo / ".git", self.tmp / "work", self.tmp / "link"):
            with self.subTest(place=place):
                self.assertIn("inside the repository", self.snapshot("create", tree=place / "snap").err)
                self.assertFalse((place / "snap").exists())
        self.assertEqual(self.worktrees(), 2)

    def test_create_refuses_a_directory_that_is_in_use(self) -> None:
        self.assertEqual(self.snapshot("create").code, 0)
        self.assertIn("is a work tree of the repository already", self.snapshot("create").err)
        busy = self.tmp / "busy"
        busy.mkdir()
        (busy / "work.txt").write_text("mine\n", encoding="utf-8")
        self.assertIn("already exists", self.snapshot("create", tree=busy).err)
        self.assertEqual((busy / "work.txt").read_text(), "mine\n")
        self.assertEqual(self.worktrees(), 2)

    def test_create_needs_a_repository(self) -> None:
        self.assertIn("not a git repository", self.snapshot("create", repo=self.bin).err)

    def test_create_leaves_no_tree_when_the_freeze_fails(self) -> None:
        chmod_all = bughunt.chmod_all

        def fail(mode: str, tree: str) -> None:
            if mode == "a-w":
                raise OSError("no space")
            chmod_all(mode, tree)

        with mock.patch.object(bughunt, "chmod_all", fail), self.assertRaises(OSError):
            self.snapshot("create")
        self.assertFalse(self.tree.exists())
        self.assertEqual(self.worktrees(), 1)

    def test_clean_removes_a_frozen_tree(self) -> None:
        (self.tmp / "link").symlink_to(self.tree)
        for tree in (self.tree, self.tmp / "link"):
            with self.subTest(tree=tree.name):
                self.assertEqual(self.snapshot("create").code, 0)
                r = self.snapshot("clean", tree=tree)
                self.assertEqual((r.code, r.err), (0, ""))
                self.assertFalse(self.tree.exists())
                self.assertEqual(self.worktrees(), 1)

    def test_clean_refuses_a_directory_that_is_not_a_snapshot(self) -> None:
        git(self.repo, "worktree", "add", "-q", "-b", "work", str(self.tmp / "work"))
        foreign = self.tmp / "foreign"
        foreign.mkdir()
        (foreign / "file").write_text("x", encoding="utf-8")
        foreign.chmod(0o555)
        for tree in (self.repo, self.tmp / "work", foreign):
            with self.subTest(tree=tree.name):
                self.assertIn("is not a snapshot", self.snapshot("clean", tree=tree).err)
                self.assertTrue(any(tree.iterdir()))
        self.assertEqual(mode_of(foreign), 0o555)
        self.assertEqual(self.worktrees(), 2)

    def test_clean_keeps_the_changes_in_a_tree_that_a_person_made_writable(self) -> None:
        self.assertEqual(self.snapshot("create").code, 0)
        bughunt.chmod_all("u+w", str(self.tree))
        (self.tree / "README.md").write_text("work\n", encoding="utf-8")
        self.assertIn("modified or untracked files", self.snapshot("clean").err)
        self.assertEqual((self.tree / "README.md").read_text(), "work\n")

    def test_clean_forgets_a_tree_that_a_person_deleted(self) -> None:
        self.assertEqual(self.snapshot("create").code, 0)
        bughunt.chmod_all("u+w", str(self.tree))
        shutil.rmtree(self.tree)
        self.assertEqual(self.snapshot("clean").code, 0)
        self.assertEqual(self.worktrees(), 1)


class QueueTest(ToolTestCase):
    """`init`, `add`, `status`, `move` and `index`."""

    def setUp(self) -> None:
        super().setUp()
        self.repo = self.make_repo(ignore="local/\n")
        self.tree = self.tmp / "ro-tree"
        self.assertEqual(run_main(bughunt.main, "snapshot", "create", "--repo", self.repo, "--tree", self.tree).code, 0)
        self.q = self.repo / "local" / "bughunt"

    def tool(self, mode: str, *args) -> Result:
        return run_main(bughunt.main, mode, "--queue", self.q, *args)

    def add(self, jid: str, *flags) -> Result:
        prompt = self.tmp / "prompt.md"
        prompt.write_text("read\n", encoding="utf-8")
        return self.tool("add", "--id", jid, "--cwd", self.tree, "--prompt", prompt, *flags)

    def job(self, jid: str) -> dict:
        return bughunt.load(self.q / "jobs" / f"{jid}.json")

    def report(self, folder: str, name: str, title: str = "x", severity: str = "low") -> Path:
        path = self.q / folder / f"{name}.md"
        path.write_text(f"# {title}\n\n- severity: {severity}\n- kind: fix\n", encoding="utf-8")
        return path

    def test_init_fills_the_templates_and_keeps_the_existing_files(self) -> None:
        dep = self.tmp / "dep1"
        dep.mkdir()
        r = self.tool("init", "--tree", self.tree, "--read", dep)
        self.assertEqual((r.code, r.err), (0, ""))
        brief = (self.q / "BRIEF.md").read_text(encoding="utf-8")
        for text in ("demo-lib", str(self.tree), str(self.q), str(dep), git(self.repo, "rev-parse", "--short", "HEAD")):
            self.assertIn(text, brief)

        (self.q / "BRIEF.md").write_text("MINE\n", encoding="utf-8")
        r = self.tool("init", "--tree", self.tree)
        self.assertEqual(r.code, 0)
        self.assertIn("kept existing:", r.out)
        self.assertEqual((self.q / "BRIEF.md").read_text(encoding="utf-8"), "MINE\n")

    def test_init_takes_the_project_name_from_the_repository(self) -> None:
        # The name of the snapshot directory is not the name of the project.
        self.assertIn("project=demo-lib", self.tool("init", "--tree", self.tree).out)
        self.assertIn("project=other", self.tool("init", "--project", "other").out)

    def test_init_tells_about_a_tree_that_is_absent_or_writable(self) -> None:
        self.assertIn("--tree is not a directory", self.tool("init", "--tree", self.tmp / "none").err)
        self.assertFalse(self.q.exists())
        self.assertIn("BRIEF.md has no snapshot", self.tool("init").err)
        self.assertIn("is writable", self.tool("init", "--tree", self.repo).err)

    def test_each_template_is_used_and_only_the_reader_fields_stay(self) -> None:
        names = sorted(p.name for p in (TOOLS / "bughunt" / "templates").iterdir())
        self.assertEqual(sorted(src for src, _ in bughunt.TEMPLATES), names)
        self.tool("init", "--tree", self.tree)
        fields = {m for _, dst in bughunt.TEMPLATES for m in re.findall(r"@\w+@", (self.q / dst).read_text(encoding="utf-8"))}
        self.assertEqual(fields, {"@ID@", "@LEADS_FILE@"})

    def test_the_templates_name_each_folder(self) -> None:
        for name in ("BRIEF.md", "QUEUE_README.md"):
            text = (TOOLS / "bughunt" / "templates" / name).read_text(encoding="utf-8")
            for folder in bughunt.FOLDERS:
                self.assertIn(f"`{folder}/`", text, name)

    def test_add_writes_the_job(self) -> None:
        r = self.add("A01")
        self.assertEqual((r.code, r.err), (0, ""))
        j = self.job("A01")
        self.assertEqual((j["cli"], j["model"], j["effort"], j["state"], j["cwd"]), ("claude", "", "", "todo", str(self.tree)))

        r = self.add("A02", "--prompt", self.tmp / "prompt.md", "--cli", "codex", "--model", "m", "--effort", "high", "--front")
        self.assertEqual((r.code, r.err), (0, ""))
        j2 = self.job("A02")
        self.assertEqual((j2["cli"], j2["model"], j2["effort"], len(j2["prompts"])), ("codex", "m", "high", 2))
        self.assertLess(j2["order"], j["order"])

        lines = self.tool("status").out.splitlines()
        self.assertEqual([line.split()[:3] for line in lines[:2]], [["A02", "codex", "todo"], ["A01", "claude", "todo"]])

    def test_add_refuses_bad_values(self) -> None:
        for jid in ("../escape", "a/b", "a..b", ".hidden", "a b", "a*", ""):
            with self.subTest(jid=jid):
                self.assertIn("invalid job id", self.add(jid).err)
        self.assertIn("--read is not a directory", self.add("A01", "--read", self.tmp / "none").err)
        self.assertIn("--prompt file not found", self.add("A01", "--prompt", self.tmp / "none.md").err)
        self.assertIn("--cwd is not a directory", self.add("A01", "--cwd", self.tmp / "none").err)
        self.assertEqual(self.add("A01", "--cli", "other").code, 2)
        self.assertEqual(self.add("A01").code, 0)
        self.assertIn("job A01 exists", self.add("A01").err)

    def test_add_refuses_the_id_of_an_older_job(self) -> None:
        # The new job would read the old stream, and then resume a session that is not there.
        self.assertEqual(self.add("A01").code, 0)
        (self.q / "agents" / "A01").mkdir()
        (self.q / "agents" / "A01" / "err.log").touch()
        (self.q / "jobs" / "A01.json").unlink()
        self.assertIn("Use a new id", self.add("A01").err)

    def test_a_writable_tree_is_a_warning_for_claude_and_an_error_for_codex(self) -> None:
        r = self.add("A01", "--cwd", self.repo)
        self.assertEqual(r.code, 0)
        self.assertIn("is writable", r.err)
        r = self.add("A02", "--cwd", self.repo, "--cli", "codex")
        self.assertEqual(r.code, 1)
        self.assertIn("codex can write in its work directory", r.err)
        self.assertFalse((self.q / "jobs" / "A02.json").exists())

    def test_codex_refuses_a_tree_with_one_writable_file(self) -> None:
        bughunt.chmod_all("u+w", str(self.tree))
        (self.tree / "a").mkdir()
        (self.tree / "a" / "deep.txt").write_text("x", encoding="utf-8")
        bughunt.chmod_all("a-w", str(self.tree))
        (self.tree / "a" / "deep.txt").chmod(0o644)
        self.assertIn(str(self.tree / "a" / "deep.txt"), self.add("A01", "--cli", "codex").err)

    def test_move_and_index(self) -> None:
        self.tool("init")
        self.report("new", "A01-01-minor", "Minor | doc", "low")
        self.report("new", "A01-02-crash", "Crash on empty input", "critical")
        self.assertEqual(self.tool("index").code, 0)
        index = (self.q / "QUEUE.md").read_text(encoding="utf-8")
        self.assertLess(index.index("A01-02-crash"), index.index("A01-01-minor"))
        self.assertIn("| Minor / doc |", index)

        self.assertEqual(self.tool("move", "A01-02", "doing").code, 0)
        r = self.tool("move", "A01-02", "fixed", "--commit", r"dead\1beef", "Fixed", "with", "test.")
        self.assertEqual(r.code, 0, r.err)
        text = (self.q / "fixed" / "A01-02-crash.md").read_text(encoding="utf-8")
        self.assertIn("- severity: critical\n- commit: dead\\1beef\n", text)
        self.assertRegex(text, r"## Log\n\n- [\d: -]+ -> doing\.\n- [\d: -]+ -> fixed\. Fixed with test\.\n$")
        out = self.tool("index").out
        self.assertIn("new=1 doing=0", out)
        self.assertIn("fixed=1", out)

    def test_move_needs_one_report_and_a_folder_of_the_queue(self) -> None:
        self.tool("init")
        path = self.report("new", "A01-01-x")
        self.report("new", "A01-02-y")
        self.assertIn("2 reports match A01: new/A01-01-x.md, new/A01-02-y.md", self.tool("move", "A01", "fixed").err)
        self.assertIn("0 reports match", self.tool("move", "B09", "fixed").err)
        self.assertIn("no folder jobs", self.tool("move", "A01-01", "jobs").err)
        self.assertNotIn("## Log", path.read_text(encoding="utf-8"))

    def test_move_does_not_overwrite_a_report(self) -> None:
        # In the second pass, a reader writes a report again that the coordinator moved already.
        self.tool("init")
        self.report("new", "A01-01-x", "First text")
        self.assertEqual(self.tool("move", "A01-01", "doing").code, 0)
        self.report("new", "A01-01-x", "WITHDRAWN")
        self.assertIn("2 reports match A01-01: new/A01-01-x.md, doing/A01-01-x.md", self.tool("move", "A01-01", "fixed").err)
        self.assertIn("exists", self.tool("move", "new/A01-01", "doing").err)
        self.assertIn("First text", (self.q / "doing" / "A01-01-x.md").read_text(encoding="utf-8"))
        self.assertEqual(self.tool("move", "new/A01-01", "notabug").code, 0)
        self.assertIn("WITHDRAWN", (self.q / "notabug" / "A01-01-x.md").read_text(encoding="utf-8"))

    def test_a_queue_path_can_have_glob_characters(self) -> None:
        self.q = self.tmp / "queue [1]"
        self.tool("init")
        self.report("new", "A01-01-x")
        self.assertEqual(self.add("A01").code, 0)
        self.assertIn("new=1", self.tool("index").out)
        self.assertIn("A01", self.tool("status").out)

    def test_the_script_runs_through_a_link_from_a_different_directory(self) -> None:
        (self.tmp / "link.py").symlink_to(SCRIPT)
        r = subprocess.run([sys.executable, str(self.tmp / "link.py"), "--help"], cwd=self.tmp, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        for mode in ("snapshot", "init", "add", "run", "events", "status", "index", "move"):
            self.assertIn(mode, r.stdout)


class CommandTest(ToolTestCase):
    """The command line, the environment and the input of a reader."""

    def job(self, **fields) -> dict:
        return {"id": "A01", "prompts": ["/q/prompts/A01-1.md"], "step": 0, "cwd": "/tree", "read": ["/dep"], "model": "",
                "effort": "", "session": "S", "tries": 0, **fields}

    def test_claude_command(self) -> None:
        self.assertEqual(bughunt.command("/q", self.job(cli="claude")), [
            "claude", "-p", "--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands",
            "--tools", "Read,Grep,Glob,Write", "--permission-mode", "dontAsk",
            "--output-format", "stream-json", "--verbose", "--add-dir", "/q", "--add-dir", "/dep", "--session-id", "S",
            "--allowedTools", "Grep", "Glob", "Edit(//q/new/**)", "Edit(//q/agents/A01/**)",
            "Read(//q/**)", "Read(//tree/**)", "Read(//dep/**)"])

    def test_claude_resumes_its_session(self) -> None:
        cmd = bughunt.command("/q", self.job(cli="claude"), resume=True)
        self.assertEqual(value_of(cmd, "--resume"), "S")
        self.assertNotIn("--session-id", cmd)

    def test_claude_can_read_a_prompt_outside_the_queue(self) -> None:
        cmd = bughunt.command("/q", self.job(prompts=["/q/prompts/A01-1.md", "/elsewhere/PASS2.md"]))
        self.assertIn("Read(//elsewhere/PASS2.md)", cmd)
        self.assertNotIn("Read(//q/prompts/A01-1.md)", cmd)

    def test_a_path_with_pattern_characters_is_escaped_in_the_permissions_of_claude(self) -> None:
        # Without the backslashes, claude refuses each write in a queue such as `/app[1]/q`.
        cmd = bughunt.command("/app[1]/q", self.job(cwd="/a*b?", read=[], prompts=["/app[1]/q/prompts/A01-1.md"]))
        self.assertEqual(cmd[-4:], [r"Edit(//app\[1\]/q/new/**)", r"Edit(//app\[1\]/q/agents/A01/**)",
                                    r"Read(//app\[1\]/q/**)", r"Read(//a\*b?/**)"])
        self.assertEqual(value_of(cmd, "--add-dir"), "/app[1]/q")

    def test_codex_command(self) -> None:
        # `--add-dir` makes a directory writable, so the `read` directory /dep must not be here.
        self.assertEqual(bughunt.command("/q", self.job(cli="codex")), [
            "codex", "exec", "--sandbox", "workspace-write", "--config", 'approval_policy="never"',
            "--config", "sandbox_workspace_write.exclude_slash_tmp=true",
            "-C", "/tree", "--add-dir", "/q/new", "--add-dir", "/q/agents/A01",
            "--ephemeral", "--skip-git-repo-check", "-"])

    def test_model_and_effort_are_in_the_command_only_when_set(self) -> None:
        for cli in bughunt.CLIS:
            with self.subTest(cli=cli):
                cmd = " ".join(bughunt.command("/q", self.job(cli=cli)))
                self.assertNotRegex(cmd, "--model|effort")
        cmd = bughunt.command("/q", self.job(cli="claude", model="M", effort="high"))
        self.assertEqual((value_of(cmd, "--model"), value_of(cmd, "--effort")), ("M", "high"))
        cmd = bughunt.command("/q", self.job(cli="codex", model="M", effort="high"))
        self.assertEqual(value_of(cmd, "--model"), "M")
        self.assertIn('model_reasoning_effort="high"', cmd)
        self.assertEqual(cmd[-1], "-")

    def test_a_job_file_without_a_cli_is_a_claude_job(self) -> None:
        self.assertEqual(bughunt.command("/q", self.job())[0], "claude")

    def test_a_reader_does_not_get_the_session_or_the_api_keys_of_the_caller(self) -> None:
        with mock.patch.dict(os.environ, {name: "x" for name in bughunt.PARENT_VARS}, KEEP="1"):
            for cli in bughunt.CLIS:
                env = bughunt.reader_env("/q", self.job(cli=cli))
                self.assertEqual(set(env) & set(bughunt.PARENT_VARS), set())
                self.assertEqual(env["KEEP"], "1")
        for name in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "CODEX_API_KEY"):
            self.assertIn(name, bughunt.PARENT_VARS)

    def test_the_temporary_files_of_codex_go_to_its_own_directory(self) -> None:
        env = bughunt.reader_env("/q", self.job(cli="codex"))
        self.assertEqual((env["TMPDIR"], env["TMPPREFIX"]), ("/q/agents/A01", "/q/agents/A01/zsh"))
        self.assertEqual(bughunt.reader_env("/q", self.job()).get("TMPDIR"), os.environ.get("TMPDIR"))


class RunnerTest(ToolTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.q = self.tmp / "queue"
        bughunt.ensure_queue_dirs(str(self.q), ["prompts"])
        self.tree = self.tmp / "tree"
        self.tree.mkdir()
        (self.tree / "code.txt").write_text("code\n", encoding="utf-8")
        bughunt.chmod_all("a-w", str(self.tree))

    def add(self, jid: str = "A01", *prompts: str, cli: str = "claude") -> Path:
        flags = []
        for i, text in enumerate(prompts or ("read the code",), 1):
            path = self.q / "prompts" / f"{jid}-{i}.md"
            path.write_text(text, encoding="utf-8")
            flags += ["--prompt", path]
        r = run_main(bughunt.main, "add", "--queue", self.q, "--id", jid, "--cwd", self.tree, "--cli", cli, *flags)
        self.assertEqual(r.code, 0, r.err)
        return self.q / "jobs" / f"{jid}.json"

    def running(self, jid: str = "A01", cli: str = "claude") -> tuple[Path, dict]:
        """A job in its first try, with a directory for its files."""
        path = self.add(jid, cli=cli)
        j = bughunt.load(path)
        j.update(state="running", tries=1)
        bughunt.save(str(path), j)
        (self.q / "agents" / jid).mkdir()
        return path, j

    def run_queue(self, jobs: int = 4, stall: float = 60, until=None) -> str:
        """Run the runner until no job waits. Return `run.log`."""
        until = until or (lambda: all(j["state"] in ("done", "failed") for _, j in bughunt.jobs(str(self.q))))
        sleep, deadline = time.sleep, time.monotonic() + 30

        def tick(_seconds: float) -> None:
            sleep(0.01)
            if time.monotonic() > deadline:
                raise AssertionError("the runner did not come to an end")
            if until():
                (self.q / "stop").touch()

        with mock.patch.object(time, "sleep", tick), mock.patch.object(bughunt, "RETRY_PAUSE", 0.05):
            bughunt.do_run(argparse.Namespace(queue=str(self.q), jobs=jobs, gap=0, stall=stall))
        return (self.q / "run.log").read_text(encoding="utf-8")

    def test_claude_gets_each_prompt_in_one_session(self) -> None:
        self.fake_cli("claude", ANSWER)
        path = self.add("A01", "first", "second", "third")
        log = self.run_queue()
        calls = self.calls("claude")
        self.assertEqual([c["stdin"] for c in calls], ["first", "second", "third"])
        session = value_of(calls[0]["argv"], "--session-id")
        self.assertEqual([value_of(c["argv"], "--resume") for c in calls[1:]], [session, session])
        self.assertEqual({c["cwd"] for c in calls}, {str(self.tree)})
        results = [(self.q / "agents" / "A01" / f"result-{i}.md").read_text() for i in (1, 2, 3)]
        self.assertEqual(results, ["answer 0\n", "answer 1\n", "answer 2\n"])
        j = bughunt.load(path)
        self.assertEqual((j["state"], j["cost"]), ("done", 1.5))
        for text in ("JOB A01 ended prompt 1", "JOB A01 ended prompt 2", "JOB A01 done", "RUN stopped"):
            self.assertIn(text, log)

    def test_claude_resumes_after_a_crash(self) -> None:
        self.fake_cli("claude", 'if n == 0:\n    say("assistant"); sys.exit(3)\n' + ANSWER)
        path = self.add()
        log = self.run_queue()
        first, second = self.calls("claude")
        self.assertEqual(value_of(second["argv"], "--resume"), value_of(first["argv"], "--session-id"))
        self.assertEqual(second["stdin"], bughunt.RESUME)
        self.assertEqual(bughunt.load(path)["state"], "done")
        self.assertIn("JOB A01 stopped with exit 3, will try again", log)
        self.assertIn("JOB A01 resumed at prompt 1 of 1", log)

    def test_claude_starts_again_when_its_session_never_began(self) -> None:
        self.fake_cli("claude", "if n == 0:\n    sys.exit(1)\n" + ANSWER)
        self.add()
        self.run_queue()
        first, second = self.calls("claude")
        self.assertNotEqual(value_of(second["argv"], "--session-id"), value_of(first["argv"], "--session-id"))
        self.assertTrue(second["stdin"].endswith("read the code"))

    def test_a_full_context_goes_on_in_a_new_session(self) -> None:
        # Prompt 1 ends. The context is full in prompt 2. The new session stops one time, and then it ends.
        self.fake_cli("claude", f'if n == 1:\n    {FULL}if n == 2:\n    say("assistant"); sys.exit(1)\n{ANSWER}')
        path = self.add("A01", "first", "second")
        log = self.run_queue()
        one, two, three, four = self.calls("claude")
        self.assertEqual(value_of(two["argv"], "--resume"), value_of(one["argv"], "--session-id"))
        session = value_of(three["argv"], "--session-id")
        self.assertNotEqual(session, value_of(one["argv"], "--session-id"))
        for text in ("An earlier session worked on this job", str(self.q / "prompts" / "A01-1.md"), "result-1.md", "notes.md",
                     f"{self.q}/*/A01-*.md"):
            self.assertIn(text, three["stdin"])
        self.assertTrue(three["stdin"].endswith("second"))
        self.assertEqual((value_of(four["argv"], "--resume"), four["stdin"]), (session, bughunt.RESUME))
        self.assertEqual(bughunt.load(path)["state"], "done")
        self.assertIn("JOB A01 FULL, a new session goes on", log)
        self.assertIn("JOB A01 started again at prompt 2 of 2", log)

    def test_a_job_fails_after_the_last_try(self) -> None:
        for name, body, word in (("a crash", "sys.exit(1)", "stopped"), ("a full context", FULL, "FULL")):
            with self.subTest(name):
                shutil.rmtree(self.q)
                bughunt.ensure_queue_dirs(str(self.q), ["prompts"])
                (self.tmp / "claude.calls").unlink(missing_ok=True)
                self.fake_cli("claude", body)
                path = self.add()
                log = self.run_queue()
                self.assertEqual(len(self.calls("claude")), bughunt.MAX_TRIES)
                self.assertEqual(bughunt.load(path)["state"], "failed")
                self.assertEqual((log.count(f"JOB A01 {word}"), log.count("JOB A01 FAILED")), (bughunt.MAX_TRIES - 1, 1))

    def test_codex_gets_each_prompt_with_the_paths_of_the_earlier_work(self) -> None:
        self.fake_cli("codex", 'print("transcript", file=sys.stderr); print(f"answer {n}")')
        path = self.add("A01", "first", "second", cli="codex")
        self.run_queue()
        one, two = self.calls("codex")
        mine = self.q / "agents" / "A01"
        self.assertEqual(one["stdin"], "first")
        for text in (str(self.q / "prompts" / "A01-1.md"), str(mine / "result-1.md"), str(mine / "notes.md")):
            self.assertIn(text, two["stdin"])
        self.assertTrue(two["stdin"].endswith("second"))
        self.assertEqual((one["cwd"], one["env"]["TMPDIR"]), (str(self.tree), str(mine)))
        self.assertEqual((mine / "result-1.md").read_text() + (mine / "result-2.md").read_text(), "answer 0\nanswer 1\n")
        self.assertEqual((mine / "err.log").read_text(), "transcript\ntranscript\n")
        self.assertEqual(bughunt.load(path)["state"], "done")

    def test_codex_starts_again_after_a_failure(self) -> None:
        # An exit with 0 and no last message is a failure too.
        self.fake_cli("codex", 'if n == 0:\n    sys.exit("ERROR: stream disconnected")\nif n == 1:\n    sys.exit(0)\nprint("ok")')
        path = self.add(cli="codex")
        log = self.run_queue()
        calls = self.calls("codex")
        self.assertEqual([c["stdin"].startswith("An earlier session") for c in calls], [False, True, True])
        self.assertIn("will try again: 'ERROR: stream disconnected'", log)
        self.assertIn("will try again: 'no last message'", log)
        self.assertIn("JOB A01 started again at prompt 1 of 1", log)
        self.assertEqual(bughunt.load(path)["state"], "done")

    def test_only_an_error_line_of_codex_can_be_a_limit(self) -> None:
        # stderr is also the transcript, and the reader can read code about a limit.
        cases = {
            "ERROR: stream disconnected\ncode about a rate limit\n": 20,
            "ERROR: You've hit your usage limit. Try again in 2 hours.\ntokens used\n": 600,
        }
        for i, (text, wait) in enumerate(cases.items()):
            with self.subTest(text=text):
                path, j = self.running(f"A0{i}", cli="codex")
                (self.q / "agents" / j["id"] / "err.log").write_text(text, encoding="utf-8")
                self.assertEqual(bughunt.finish(str(self.q), str(path), j, code=1), wait)

    def test_a_limit_does_not_count_as_a_try(self) -> None:
        # The first try stays, because the next session must know that there was one before it.
        for tries, after in ((3, 2), (1, 1)):
            path, j = self.running(f"A0{tries}", cli="codex")
            (self.q / "agents" / j["id"] / "err.log").write_text("ERROR: usage limit reached\n", encoding="utf-8")
            bughunt.finish(str(self.q), str(path), {**j, "tries": tries}, code=1)
            self.assertEqual(bughunt.load(path)["tries"], after)

    def test_a_limit_pauses_only_the_readers_of_its_cli(self) -> None:
        self.fake_cli("claude", 'say("rate_limit_event", rate_limit_info=dict(status="rejected", resetsAt=time.time() + 900))\n'
                                "sys.exit(1)")
        self.fake_cli("codex", 'print("ok")')
        first, second, codex = self.add("A01"), self.add("A02"), self.add("C01", cli="codex")
        log = self.run_queue(jobs=1, until=lambda: bughunt.load(codex)["state"] == "done")
        self.assertEqual(len(self.calls("claude")), 1)
        self.assertRegex(log, r"JOB A01 LIMIT sleeping [89]\d\ds \(resets ")
        self.assertTrue(bughunt.load(first)["note"].startswith("limit: "))
        self.assertEqual([bughunt.load(p)["state"] for p in (first, second)], ["todo", "todo"])

    def test_a_job_that_cannot_start_does_not_stop_the_other_jobs(self) -> None:
        self.fake_cli("claude", ANSWER)
        thawed, absent, good = self.add("A01", cli="codex"), self.add("A02", cli="codex"), self.add("A03")
        for path, tree in ((thawed, self.tmp / "thawed"), (absent, self.tmp / "absent")):
            bughunt.save(str(path), {**bughunt.load(path), "cwd": str(tree)})
        (self.tmp / "thawed").mkdir()
        (self.tmp / "absent").mkdir(mode=0o555)
        with mock.patch.dict(os.environ, PATH=str(self.bin)):
            (self.bin / "codex").unlink()
            log = self.run_queue(jobs=1, until=lambda: bughunt.load(good)["state"] == "done")
        self.assertEqual(log.count("JOB A01 cannot start"), 1)
        self.assertIn("thawed is writable", bughunt.load(thawed)["note"])
        self.assertIn("No such file or directory: 'codex'", bughunt.load(absent)["note"])

    def test_the_runner_goes_on_when_a_person_deletes_the_file_of_a_job(self) -> None:
        gone, good = self.add("A01"), self.add("A02")
        self.fake_cli("claude", f"import pathlib\npathlib.Path({str(gone)!r}).unlink(missing_ok=True)\n{ANSWER}")
        log = self.run_queue(jobs=1)
        self.assertIn("JOB A01 stopped, and its job file is gone", log)
        self.assertEqual(bughunt.load(good)["state"], "done")

    def test_the_stop_file_starts_no_reader(self) -> None:
        path = self.add()
        (self.q / "stop").touch()
        self.assertIn("RUN stopped", self.run_queue())
        self.assertEqual((self.calls("claude"), bughunt.load(path)["state"]), ([], "todo"))

    def test_an_old_failure_does_not_count_for_the_next_try(self) -> None:
        path, j = self.running()
        stream, err = self.q / "agents" / "A01" / "stream-1.jsonl", self.q / "agents" / "A01" / "err.log"
        stream.write_text('{"type":"assistant"}\n{"type":"result","is_error":true,"result":"You hit your limit",'
                          '"total_cost_usd":3.5}\n', encoding="utf-8")
        err.write_text("HTTP 429 rate limit exceeded\n", encoding="utf-8")
        self.assertEqual(bughunt.finish(str(self.q), str(path), j, code=1), 600)
        j = bughunt.load(path)
        self.assertEqual((j["cost"], j["tries"]), (3.5, 1))

        # The second try writes nothing to the stream, and its failure is not a limit.
        offsets = stream.stat().st_size, err.stat().st_size
        with err.open("a", encoding="utf-8") as f:
            f.write("unexpected crash\n")
        self.assertEqual(bughunt.finish(str(self.q), str(path), {**j, "tries": 2}, 1, *offsets), 20)
        j = bughunt.load(path)
        self.assertEqual((j["cost"], j["tries"], j["note"]), (3.5, 2, "exit 1: unexpected crash\n"))

    def test_the_wait_after_a_limit(self) -> None:
        now = 1_700_000_000
        day = 86400
        week = {"status": "rejected", "unifiedWindows": {"seven_day": {"status": "rejected", "resetsAt": now + 3 * day}}}
        allowed = {"status": "allowed", "resetsAt": now + 3 * day,
                   "unifiedWindows": {"seven_day": {"status": "allowed", "resetsAt": now + 3 * day}}}
        for name, info, expected in (
            ("until the reset", {"status": "rejected", "resetsAt": now + 1200}, (1215, now + 1200)),
            ("one hour when the reset is far", week, (3600, now + 3 * day)),
            ("no rejected window", allowed, (600, None)),
            ("a reset in the past", {"status": "rejected", "resetsAt": now - 5}, (600, None)),
            ("no event", None, (600, None)),
        ):
            with self.subTest(name):
                self.assertEqual(bughunt.limit_wait_seconds(info, now), expected)

    def test_the_last_result_of_a_stream(self) -> None:
        stream = self.tmp / "stream.jsonl"
        stream.write_text('{"type":"assistant"}\nnot json "type":"result"\n{"type":"result","result":"ok"}\n', encoding="utf-8")
        self.assertEqual(bughunt.last_result(str(stream)), ({"type": "result", "result": "ok"}, True))
        self.assertEqual(bughunt.last_result(str(stream), stream.stat().st_size), (None, False))
        self.assertEqual(bughunt.last_result(str(self.tmp / "none")), (None, False))

    def test_a_second_runner_stops_and_changes_nothing(self) -> None:
        path, _ = self.running()
        with (self.q / "run.lock").open("w", encoding="utf-8") as f:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            f.write("pid 999999\n")
            f.flush()
            r = run_main(bughunt.main, "run", "--queue", self.q)
        self.assertEqual(r.code, 1)
        self.assertIn("already active", r.err)
        self.assertIn("pid 999999", r.err)
        self.assertEqual(bughunt.load(path)["state"], "running")

    def test_a_new_runner_stops_the_readers_of_a_dead_runner(self) -> None:
        for cli in bughunt.CLIS:
            with self.subTest(cli=cli):
                self.fake_cli(cli, "time.sleep(20)")
                path = self.add(f"A-{cli}", cli=cli)
                p = bughunt.start(str(self.q), str(path), bughunt.load(path))["p"]
                self.wait_for(lambda: self.calls(cli))  # until the shell of the fake CLI starts Python
                bughunt._cleanup_orphans(str(self.q))
                self.assertEqual(p.wait(timeout=5), -signal.SIGTERM)
                self.assertEqual(bughunt.load(path)["state"], "todo")

    def test_a_new_runner_does_not_kill_a_process_that_got_the_old_pid(self) -> None:
        sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(20)"], start_new_session=True)
        try:
            for cli in bughunt.CLIS:
                path, j = self.running(f"A-{cli}", cli=cli)
                bughunt.save(str(path), {**j, "pid": sleeper.pid})
                bughunt._cleanup_orphans(str(self.q))
                self.assertIsNone(sleeper.poll())
                self.assertEqual(bughunt.load(path)["state"], "todo")
        finally:
            sleeper.kill()
            sleeper.wait(timeout=5)

    def test_the_command_line_of_a_process_without_proc(self) -> None:
        with mock.patch.object(os.path, "isdir", return_value=False):
            self.assertIn("python", bughunt._command_line(os.getpid()).lower())

    def test_a_large_prompt_and_a_reader_that_exits_at_once(self) -> None:
        program = self.bin / "claude"
        program.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        path = self.add("A01", "x" * 200_000)
        self.assertEqual(bughunt.start(str(self.q), str(path), bughunt.load(path))["p"].wait(timeout=5), 1)

    def test_a_quiet_reader_gets_sigterm_and_then_sigkill(self) -> None:
        self.fake_cli("claude", 'signal.signal(signal.SIGTERM, signal.SIG_IGN)\nsay("assistant")\ntime.sleep(20)')
        path = self.add()
        stream = self.q / "agents" / "A01" / "stream-1.jsonl"

        def ignores_sigterm() -> bool:
            return stream.exists() and stream.stat().st_size > 0

        kill, timers = bughunt._kill_pg, []

        def slow_kill(pid: int, sig: int) -> None:
            # A reader in a slow system call ends some time after SIGKILL. The log has one line for it.
            if sig != signal.SIGKILL:
                kill(pid, sig)
            elif not timers:
                timers.append(threading.Timer(0.2, kill, (pid, sig)))
                timers[0].start()

        # The reader is quiet from the moment when it ignores SIGTERM. A slow machine does not change that.
        activity = mock.patch.object(bughunt, "last_activity", lambda q, entry: 0 if ignores_sigterm() else time.time())
        with activity, mock.patch.object(bughunt, "_kill_pg", slow_kill), mock.patch.object(bughunt, "STALL_KILL_GRACE", 0.1):
            log = self.run_queue(until=ignores_sigterm)
        self.assertEqual((log.count("sending SIGTERM"), log.count("sending SIGKILL")), (1, 1), log)
        self.assertIn("RUN stopped", log)
        self.assertEqual(bughunt.load(path)["state"], "todo")

    def test_the_time_before_a_try_does_not_count_as_a_stall(self) -> None:
        # The stream is older than the start of the try, for example after a long limit pause.
        for cli, name in (("claude", "stream-1.jsonl"), ("codex", "err.log")):
            _, j = self.running(f"A-{cli}", cli=cli)
            progress = self.q / "agents" / j["id"] / name
            progress.touch()
            os.utime(progress, (1000, 1000))
            self.assertEqual(bughunt.last_activity(str(self.q), {"j": j, "started_at": 5000}), 5000)
            os.utime(progress, (9000, 9000))
            self.assertEqual(bughunt.last_activity(str(self.q), {"j": j, "started_at": 5000}), 9000)

    def test_run_drain_exits_cleanly_when_all_jobs_finish_without_stop_file(self) -> None:
        self.fake_cli("claude", 'if n == 0:\n    say("assistant"); sys.exit(1)\n' + ANSWER)
        p1 = self.add("A01", "first", "second")
        p2 = self.add("A02", "only")
        sleep = time.sleep
        with mock.patch.object(time, "sleep", lambda _s: sleep(0.01)), \
                mock.patch.object(bughunt, "RETRY_PAUSE", 0.02):
            r = run_main(bughunt.main, "run", "--queue", self.q, "--jobs", "2", "--gap", "0", "--drain")
        self.assertEqual(r.code, 0, r.err)
        self.assertFalse((self.q / "stop").exists())
        self.assertEqual([bughunt.load(p)["state"] for p in (p1, p2)], ["done", "done"])
        self.assertIn("RUN drained (done=2 failed=0 new_reports=0)", r.out)
        self.assertIn("RUN drained (done=2 failed=0 new_reports=0)", (self.q / "run.log").read_text(encoding="utf-8"))

    def test_run_drain_waits_through_rate_limit_pause_and_reports_failed_jobs(self) -> None:
        self.fake_cli("claude", 'if n == 0:\n    say("rate_limit_event", rate_limit_info=dict(status="rejected", resetsAt=time.time() + 1))\n    sys.exit(1)\n' + ANSWER)
        self.fake_cli("codex", 'sys.exit("ERROR: boom")')
        p_ok = self.add("A01", cli="claude")
        p_fail = self.add("C01", cli="codex")
        sleep = time.sleep
        with mock.patch.object(time, "sleep", lambda _s: sleep(0.01)), \
                mock.patch.object(bughunt, "RETRY_PAUSE", 0.02), \
                mock.patch.object(bughunt, "limit_wait_seconds", return_value=(0.03, None)):
            r = run_main(bughunt.main, "run", "--queue", self.q, "--jobs", "2", "--gap", "0", "--drain")
        self.assertEqual(r.code, 0, r.err)
        self.assertEqual((bughunt.load(p_ok)["state"], bughunt.load(p_fail)["state"]), ("done", "failed"))
        self.assertIn("RUN drained (done=1 failed=1 new_reports=0)", r.out)


class EventsTest(ToolTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.q = self.tmp / "queue"
        bughunt.ensure_queue_dirs(str(self.q))

    def report(self, name: str, title: str, age: float = 60) -> Path:
        path = self.q / "new" / name
        path.write_text(f"# {title}\n\n- severity: high\n- kind: fix\n", encoding="utf-8")
        os.utime(path, (time.time() - age, time.time() - age))
        return path

    def events(self, *flags: str, later=()) -> list[str]:
        """Run `events`. Each function in `later` runs in the pause between two looks."""
        steps = iter(later)

        def pause(_seconds: float) -> None:
            step = next(steps, None)
            if step is None:
                raise SystemExit
            step()

        with mock.patch.object(time, "sleep", pause):
            return run_main(bughunt.main, "events", "--queue", self.q, *flags).out.splitlines()

    def test_events_shows_new_reports_and_the_ends_of_jobs(self) -> None:
        self.report("A01-01-old.md", "Old")
        bughunt.log(str(self.q), "JOB A00 done")
        words = ("done", "ended prompt 1", "FULL, a new session goes on", "LIMIT sleeping 600s", "FAILED 'x'",
                 "STALLED (901s quiet)", "stopped with exit 1", "cannot start: x", "started at prompt 1 of 1")

        def later() -> None:
            self.report("A01-02-new.md", "New")
            self.report("A01-03-now.md", "The reader still writes it", age=0)
            with (self.q / "run.log").open("a", encoding="utf-8") as f:
                f.writelines(f"2026-01-02 03:04:05 JOB A01 {word}\n" for word in words)
                f.write("2026-01-02 03:04:05 RUN stopped\n")

        lines = self.events(later=[later])
        self.assertEqual(lines[0], "REPORT A01-02-new.md [high/fix] New")
        self.assertEqual([line.split(" ", 2)[2] for line in lines[1:]],
                         [f"JOB A01 {word}" for word in words[:-1]] + ["RUN stopped"])

    def test_events_all_shows_the_reports_that_wait_now(self) -> None:
        self.report("A01-01-old.md", "Old")
        self.assertEqual(self.events("--all"), ["REPORT A01-01-old.md [high/fix] Old"])

    def test_a_report_that_a_reader_writes_again_after_a_move_is_new_again(self) -> None:
        self.report("A01-01-x.md", "First text")

        def take() -> None:
            (self.q / "new" / "A01-01-x.md").rename(self.q / "doing" / "A01-01-x.md")

        lines = self.events("--all", later=[take, lambda: self.report("A01-01-x.md", "Second text"), lambda: None])
        self.assertEqual(lines, ["REPORT A01-01-x.md [high/fix] First text", "REPORT A01-01-x.md [high/fix] Second text"])

    def test_a_report_that_moves_at_this_moment_is_not_an_error(self) -> None:
        path, seen = self.report("A01-01-x.md", "X"), set()
        gone = str(self.q / "new" / "gone.md")
        with mock.patch.object(bughunt, "reports", return_value=[("new", gone), ("new", str(path))]):
            self.assertEqual(list(bughunt.new_reports(str(self.q), seen)), ["REPORT A01-01-x.md [high/fix] X"])
            self.assertEqual(list(bughunt.new_reports(str(self.q), seen)), [])

    def test_the_head_that_the_brief_asks_for(self) -> None:
        brief = (TOOLS / "bughunt" / "templates" / "BRIEF.md").read_text(encoding="utf-8")
        path = self.q / "new" / "A01-01-x.md"
        path.write_text(brief.split("```\n")[1], encoding="utf-8")
        self.assertEqual(sorted(bughunt.head(str(path))), ["confidence", "kind", "read-at", "severity", "title", "where"])

    def test_events_once_persists_cursor_for_reports_and_run_log(self) -> None:
        self.report("A01-01-old.md", "Old")
        bughunt.log(str(self.q), "JOB A00 done")

        def trigger_first() -> None:
            time.sleep(0.05)
            self.report("A01-02-new.md", "New finding")

        t = threading.Thread(target=trigger_first)
        t.start()
        try:
            r1 = run_main(bughunt.main, "events", "--queue", self.q, "--once", "--interval", "0.02")
        finally:
            t.join(5)
        self.assertEqual(r1.code, 0, r1.err)
        self.assertEqual(r1.out.splitlines(), ["REPORT A01-02-new.md [high/fix] New finding"])
        self.assertTrue((self.q / "events.cursor").is_file())

        # Event occurring between --once runs is delivered immediately without replaying old events.
        with (self.q / "run.log").open("a", encoding="utf-8") as f:
            f.write("2026-01-02 03:04:05 RUN drained (done=1 failed=0 new_reports=2)\n")
        r2 = run_main(bughunt.main, "events", "--queue", self.q, "--once", "--interval", "0.02")
        self.assertEqual(r2.code, 0, r2.err)
        self.assertEqual(r2.out.splitlines(), ["2026-01-02 03:04:05 RUN drained (done=1 failed=0 new_reports=2)"])

        # Rewriting a moved report with a newer mtime surfaces it again across --once runs.
        moved = self.q / "new" / "A01-02-new.md"
        moved.rename(self.q / "doing" / "A01-02-new.md")
        self.report("A01-02-new.md", "Second finding", age=20)
        r3 = run_main(bughunt.main, "events", "--queue", self.q, "--once", "--interval", "0.02")
        self.assertEqual(r3.code, 0, r3.err)
        self.assertEqual(r3.out.splitlines(), ["REPORT A01-02-new.md [high/fix] Second finding"])


if __name__ == "__main__":
    unittest.main()
