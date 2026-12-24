#!/usr/bin/env python3
"""A bug queue that headless AI readers fill and one coordinator empties.

  bughunt.py snapshot create --repo REPO --tree DIR [--rev HEAD]   make a read-only work tree outside the repo
  bughunt.py snapshot clean  --repo REPO --tree DIR                remove that work tree
  bughunt.py init   --queue DIR [--project NAME] [--tree DIR]      create a queue and starter templates
  bughunt.py add    --queue DIR --id ID --cwd DIR --prompt FILE [--cli claude|codex] [--front]
                                                                   queue one reader job
  bughunt.py run    --queue DIR [--jobs 16] [--drain]              start readers until DIR/stop exists (or all jobs finish with --drain)
  bughunt.py events --queue DIR [--once] [--cursor FILE | --no-cursor] [--interval 4]
                                                                   print one line for each new report or job end
  bughunt.py status --queue DIR                                    the jobs
  bughunt.py index  --queue DIR                                    write DIR/QUEUE.md from the reports
  bughunt.py move   --queue DIR REPORT FOLDER [LOG LINE]           add a log line and move a report

A `claude` reader has only Read, Grep, Glob and Write, and it can write only in DIR/new and
in its own directory DIR/agents/ID. A `codex` reader has a shell in the `workspace-write`
sandbox of codex. That sandbox also lets it write in its work directory, so a codex job
needs a read-only snapshot.

A job can have more than one prompt. The reader gets the next one when it ends the one
before. A usage limit or a crash does not lose a job. A `claude` job goes on in its own
session, until the context of that session is full. Then, and after each stop of a `codex`
job, a new session goes on. It gets the paths of the earlier work.

If DIR is inside a git repository, init/add/run refuse to write there unless DIR is
gitignored (convention: <repo>/local/bughunt with 'local/' in .gitignore or
.git/info/exclude), or --allow-tracked is passed.
"""

from __future__ import annotations

import argparse
import fcntl
import glob
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import uuid
from typing import NamedTuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import gitguard  # noqa: E402

FOLDERS = ["new", "doing", "investigate", "ask", "fixed", "notabug", "wontfix", "deferred", "duplicate"]
TEMPLATES = [
    ("QUEUE_README.md", "README.md"),
    ("BRIEF.md", "BRIEF.md"),
    ("THESIS.md", "THESIS.md"),
    ("PREMISE_THEORIST.md", "PREMISE_THEORIST.md"),
    ("PREMISE_SRE_CONSUMER.md", "PREMISE_SRE_CONSUMER.md"),
    ("PREMISE_COMPLEXITY_BENCH.md", "PREMISE_COMPLEXITY_BENCH.md"),
    ("DECIDED.md", "DECIDED.md"),
    ("QUEUED.md", "QUEUED.md"),
    ("PASS2.md", os.path.join("prompts", "PASS2.md")),
    ("LEADS.md", os.path.join("prompts", "LEADS.md")),
]
CLIS = ["claude", "codex"]
# A reader does not get these. It must not join the session of the caller, and it must use
# the login of its CLI, because many readers on an API key can cost a lot of money.
PARENT_VARS = ["CLAUDE_CODE_CHILD_SESSION", "CLAUDECODE", "CLAUDE_CODE_SESSION_ID",
               "CLAUDE_CODE_MESSAGING_SOCKET", "CLAUDE_CODE_MESSAGING_TOKEN",
               "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_PID", "CLAUDE_EFFORT",
               "CLAUDE_CODE_CHILD_NOTES_DIR", "CLAUDE_CODE_SESSION_ATTENDED",
               "CLAUDE_CODE_STARTER_READS_FOLDER_SETTINGS", "CLAUDE_CODE_EXECPATH", "AI_AGENT",
               "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "OPENAI_API_KEY", "CODEX_API_KEY"]
LIMIT = re.compile(r"(usage|session|weekly|rate|hour|opus)[^.\n]{0,40}limit|hit your limit|limit reached|"
                   r"overloaded|\b429\b|\b529\b", re.I)
RESUME = ("Your process stopped before the end (a usage limit or a crash). Go on from where you "
          "stopped. The reports that you filed are in the queue. Do not file them again.")
# The error of claude when the context is full. Each resume of that session gives it again.
FULL = "Prompt is too long"
HANDOFF = """\
An earlier session worked on this job, and you do not remember it. Before you start, read
these files. Some of them can be absent.

{files}

The reports that this job filed are `{queue}/*/{id}-*.md`. Do not file them again. Give a
new report the next free number. Trust the notes for what is read, and not for what is a
bug. Go on from where the earlier session stopped. Write your notes after each file, because
your session can stop too.

This is the prompt:

"""
# The Linux sandbox of codex mounts over these names in its work directory. It makes the ones
# that are absent. It cannot remove them from a read-only directory, and then the first command
# of the reader ends with an error (codex-cli 0.177.4). Git does not list empty directories.
SANDBOX_MOUNTS = (".agents", ".aws", ".codex")
MAX_TRIES = 4
RETRY_PAUSE = 20
STALL_KILL_GRACE = 15
POLL_INTERVAL = 3


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    os.replace(tmp, path)


def jobs(q):
    out = []
    for p in sorted(glob.glob(os.path.join(glob.escape(q), "jobs", "*.json"))):
        try:
            out.append((p, load(p)))
        except (OSError, ValueError):
            pass
    return out


def log(q, text):
    with open(os.path.join(q, "run.log"), "a", encoding="utf-8") as f:
        f.write(f"{now()} {text}\n")
    print(text, flush=True)


# --- snapshots ---


def worktrees(path):
    """The work trees of the repository that holds `path`, as dicts. The main one is the first."""
    out = gitguard.git_output(path, "worktree", "list", "--porcelain")
    return [dict(line.partition(" ")[::2] for line in block.splitlines()) for block in out.split("\n\n")]


def repo_name(path):
    """The directory name of the main work tree, or None when `path` is not in a repository."""
    try:
        return os.path.basename(worktrees(path)[0]["worktree"]) or None
    except gitguard.GitError:
        return None


def first_writable(tree):
    """The first path in `tree` that has a write bit, or None. Symbolic links do not count."""
    for root, _, files in os.walk(tree):
        for path in [root] + [os.path.join(root, name) for name in files]:
            mode = os.lstat(path).st_mode
            if mode & 0o222 and not stat.S_ISLNK(mode):
                return path
    return None


def chmod_all(mode, tree):
    # `chmod -R` does not follow the symbolic links in the tree. `os.chmod` does.
    subprocess.run(["chmod", "-R", mode, tree], check=True)


def snapshot_create(repo, tree, rev):
    trees = [os.path.realpath(w["worktree"]) for w in worktrees(repo)]
    if tree in trees[1:]:
        sys.exit(f"{tree} is a work tree of the repository already. Remove it with `bughunt.py snapshot clean`, "
                 f"or use a new directory.")
    git_dir = os.path.realpath(os.path.join(repo, gitguard.git_output(repo, "rev-parse", "--git-common-dir")))
    for place in [git_dir] + trees:
        if os.path.commonpath([place, tree]) == place:
            sys.exit(f"refusing to put the snapshot in {tree}: it is inside the repository ({place}).\n"
                     f"Use a directory outside the repository.")
    try:
        commit = gitguard.git_output(repo, "rev-parse", "--verify", "--quiet", rev + "^{commit}")
    except gitguard.GitError:
        sys.exit(f"--rev {rev} is not a commit of {repo}")
    # A post-checkout hook of the repository can write files or start a build. It does not run here.
    gitguard.git_output(repo, "-c", "core.hooksPath=/dev/null", "worktree", "add", "--quiet", "--detach", tree, commit)
    try:
        for name in SANDBOX_MOUNTS:
            if not os.path.lexists(os.path.join(tree, name)):
                os.mkdir(os.path.join(tree, name))
        chmod_all("a-w", tree)
    except BaseException:
        chmod_all("u+w", tree)
        gitguard.git_output(repo, "worktree", "remove", "--force", tree)
        raise
    print(f"snapshot of {commit[:12]} in {tree} (read-only)")


def snapshot_clean(repo, tree):
    entry = next((w for w in worktrees(repo)[1:] if os.path.realpath(w["worktree"]) == tree), None)
    if entry is None:
        sys.exit(f"{tree} is not a snapshot of {repo}. See `git worktree list`.")
    if "detached" not in entry:
        sys.exit(f"{tree} is not a snapshot: it is a work tree of {entry.get('branch', 'a branch')}.")
    # A tree that is not read-only can hold the work of a person. Without --force, git keeps a
    # tree that has changes.
    force = []
    if os.path.isdir(tree) and not os.stat(tree).st_mode & 0o222:
        chmod_all("u+w", tree)
        force = ["--force"]
    gitguard.git_output(repo, "worktree", "remove", *force, tree)
    print(f"removed {tree}")


def do_snapshot(a):
    repo, tree = os.path.realpath(a.repo), os.path.realpath(a.tree)
    try:
        if a.action == "create":
            snapshot_create(repo, tree, a.rev)
        else:
            snapshot_clean(repo, tree)
    except gitguard.GitError as e:
        sys.exit(str(e))


# --- the queue ---


def git_short_head(path):
    try:
        return gitguard.git_output(path, "rev-parse", "--short", "HEAD") or None
    except gitguard.GitError:
        return None


def check_queue_safe(q, allow_tracked=False):
    gitguard.require_private(q, "queue", "local/bughunt", ("jobs",), allow_tracked)


def ensure_queue_dirs(q, extra=()):
    for f in FOLDERS + ["agents", "jobs"] + list(extra):
        os.makedirs(os.path.join(q, f), exist_ok=True)


def do_init(a):
    tree = os.path.realpath(a.tree) if a.tree else None
    if tree and not os.path.isdir(tree):
        sys.exit(f"--tree is not a directory: {tree}")
    ensure_queue_dirs(a.queue, ("prompts", "leads", "prior"))
    read_dirs = [os.path.realpath(r) for r in a.read]
    project = a.project or (repo_name(tree) if tree else None) or repo_name(a.queue) or "<project>"
    commit = a.commit or (git_short_head(tree) if tree else None) or "<commit>"
    if read_dirs:
        read_text = ", ".join(f"`{d}`" for d in read_dirs) + ". Read them when you must know what they really do."
    else:
        read_text = "none (pass `--read DIR` to `bughunt.py add` if readers need external libraries)."
    subs = {
        "@PROJECT@": project,
        "@QUEUE@": a.queue,
        "@TREE@": tree or "<read-only-tree>",
        "@COMMIT@": commit,
        "@READ_DIRS@": read_text,
    }
    tpl_dir = os.path.join(os.path.dirname(os.path.realpath(__file__)), "templates")
    created, kept = [], []
    for src_name, dst_rel in TEMPLATES:
        src = os.path.join(tpl_dir, src_name)
        dst = os.path.join(a.queue, dst_rel)
        if os.path.exists(dst):
            kept.append(dst_rel)
            continue
        with open(src, encoding="utf-8") as f:
            text = f.read()
        for k, v in subs.items():
            text = text.replace(k, v)
        with open(dst, "w", encoding="utf-8") as f:
            f.write(text)
        created.append(dst_rel)
    print(f"initialized {a.queue} (project={project}, commit={commit})")
    if created:
        print("created: " + ", ".join(created))
    if kept:
        print("kept existing: " + ", ".join(kept))
    if not tree:
        print("note: BRIEF.md has no snapshot. Make one with `bughunt.py snapshot create`. Then delete BRIEF.md "
              "and run init again with --tree, or replace <read-only-tree> and <commit> in it", file=sys.stderr)
    elif os.stat(tree).st_mode & 0o222:
        print(f"warning: --tree {tree} is writable. Make it with `bughunt.py snapshot create`, "
              f"or freeze it with: chmod -R a-w {tree}", file=sys.stderr)


def reader_dir(q, j):
    return os.path.join(q, "agents", j["id"])


def do_add(a):
    # The id is a part of file names and of the permission patterns of the reader.
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", a.id) or ".." in a.id:
        sys.exit(f"invalid job id: {a.id!r}")
    cwd = os.path.realpath(a.cwd)
    if not os.path.isdir(cwd):
        sys.exit(f"--cwd is not a directory: {cwd}")
    prompts = [os.path.realpath(p) for p in a.prompt]
    for p in prompts:
        if not os.path.isfile(p):
            sys.exit(f"--prompt file not found: {p}")
    reads = [os.path.realpath(r) for r in a.read]
    for r in reads:
        if not os.path.isdir(r):
            sys.exit(f"--read is not a directory: {r}")
    if a.cli == "codex":
        problem = codex_problem(cwd)
        if problem:
            sys.exit(problem)
    elif os.stat(cwd).st_mode & 0o222:
        print(f"warning: --cwd {cwd} is writable; prefer a read-only snapshot outside the repo "
              f"(bughunt.py snapshot create)", file=sys.stderr)
    ensure_queue_dirs(a.queue)
    order = time.time()
    if a.front:
        orders = [j["order"] for _, j in jobs(a.queue) if j["state"] == "todo"]
        order = (min(orders) if orders else order) - 1
    job = {"id": a.id, "cli": a.cli, "prompts": prompts, "step": 0,
           "cwd": cwd,
           "read": reads, "model": a.model, "effort": a.effort,
           "order": order, "state": "todo", "session": str(uuid.uuid4()), "tries": 0,
           "started": None, "ended": None, "cost": 0.0, "note": ""}
    path = os.path.join(a.queue, "jobs", a.id + ".json")
    if os.path.exists(path):
        sys.exit(f"job {a.id} exists")
    if os.path.exists(os.path.join(reader_dir(a.queue, job), "err.log")):
        sys.exit(f"{reader_dir(a.queue, job)} has the files of an older job {a.id}. Use a new id.")
    save(path, job)
    print(f"added {a.id}")


# --- the readers ---


def cli_of(j):
    return j.get("cli") or "claude"


def codex_problem(cwd):
    """The reason why a codex reader must not start in `cwd`, or None. Its sandbox lets it write there."""
    path = first_writable(cwd)
    if path:
        return (f"{path} is writable, and codex can write in its work directory. "
                f"Use a read-only snapshot (bughunt.py snapshot create)")
    return None


def permission(tool, path, under=""):
    """A permission rule of claude for an absolute path. The path is a pattern there, as in .gitignore."""
    # A `?` stays as it is. claude 2.1.355 refuses the path when the rule has `\?`.
    pattern = re.sub(r"([][*])", r"\\\1", path)
    return f"{tool}(/{pattern}{under})"


def claude_command(q, j, resume):
    allowed = ["Grep", "Glob", permission("Edit", os.path.join(q, "new"), "/**"), permission("Edit", reader_dir(q, j), "/**")]
    allowed += [permission("Read", d, "/**") for d in [q, j["cwd"]] + j["read"]]
    # A new session reads the earlier prompts of the job. Most of the time they are in the queue.
    allowed += [permission("Read", p) for p in j["prompts"] if not p.startswith(q + os.sep)]
    cmd = ["claude", "-p"]
    cmd += ["--model", j["model"]] if j["model"] else []
    cmd += ["--effort", j["effort"]] if j["effort"] else []
    cmd += ["--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands",
            "--tools", "Read,Grep,Glob,Write", "--permission-mode", "dontAsk",
            "--output-format", "stream-json", "--verbose"]
    for d in [q] + j["read"]:
        cmd += ["--add-dir", d]
    cmd += ["--resume", j["session"]] if resume else ["--session-id", j["session"]]
    cmd += ["--allowedTools"] + allowed
    return cmd


def codex_command(q, j):
    # --add-dir makes a directory writable. The reader can read all other files without a flag,
    # so the `read` directories of the job must not be here.
    cmd = ["codex", "exec", "--sandbox", "workspace-write", "--config", 'approval_policy="never"',
           "--config", "sandbox_workspace_write.exclude_slash_tmp=true",
           "-C", j["cwd"], "--add-dir", os.path.join(q, "new"), "--add-dir", reader_dir(q, j),
           "--ephemeral", "--skip-git-repo-check"]
    cmd += ["--model", j["model"]] if j["model"] else []
    cmd += ["--config", f'model_reasoning_effort="{j["effort"]}"'] if j["effort"] else []
    return cmd + ["-"]


def command(q, j, resume=False):
    return codex_command(q, j) if cli_of(j) == "codex" else claude_command(q, j, resume)


def stream_of(q, j):
    return os.path.join(reader_dir(q, j), f"stream-{j['step'] + 1}.jsonl")


def result_of(q, j, step):
    return os.path.join(reader_dir(q, j), f"result-{step + 1}.md")


def err_of(q, j):
    return os.path.join(reader_dir(q, j), "err.log")


def progress_of(q, j):
    """The file that grows while the reader works. `codex` writes its transcript to stderr."""
    return err_of(q, j) if cli_of(j) == "codex" else stream_of(q, j)


def reader_env(q, j):
    env = {k: v for k, v in os.environ.items() if k not in PARENT_VARS}
    if cli_of(j) == "codex":
        # The sandbox closes /tmp, but a shell needs a place for the text of a here-document.
        # `bash` uses TMPDIR and `zsh` uses TMPPREFIX.
        env.update(TMPDIR=reader_dir(q, j), TMPPREFIX=os.path.join(reader_dir(q, j), "zsh"))
    return env


def session_state(q, j):
    """Return (whether the job has a session to resume, whether that session has the current prompt)."""
    if cli_of(j) == "codex":
        return False, False
    step, pos = j.get("session_from", (0, 0))
    has_prompt = last_result(stream_of(q, j), pos if j["step"] == step else 0)[1]
    return has_prompt or j["step"] > step, has_prompt


def reader_input(q, j, resume, has_prompt):
    """The text that the reader gets on stdin. The two flags are from `session_state`."""
    if has_prompt:
        return RESUME.encode("utf-8")
    with open(j["prompts"][j["step"]], "rb") as f:
        prompt = f.read()
    if resume or not (j["step"] or j["tries"]):
        return prompt
    files = j["prompts"][:j["step"]] + [result_of(q, j, s) for s in range(j["step"])]
    files.append(os.path.join(reader_dir(q, j), "notes.md"))
    text = HANDOFF.format(files="\n".join(f"- `{p}`" for p in files), queue=q, id=j["id"])
    return text.encode("utf-8") + prompt


def start(q, path, j):
    """Start a reader on the current prompt of the job. Raise OSError when it cannot start."""
    os.makedirs(reader_dir(q, j), exist_ok=True)
    if cli_of(j) == "codex":
        problem = codex_problem(j["cwd"])
        if problem:
            raise OSError(problem)
        out_path, out_mode = result_of(q, j, j["step"]), "wb"
    else:
        out_path, out_mode = stream_of(q, j), "ab"
    resume, has_prompt = session_state(q, j)
    if not resume:
        j["session"] = str(uuid.uuid4())
    verb = "resumed" if has_prompt else "started again" if j["tries"] else "started"
    err_path = err_of(q, j)
    stream_pos = os.path.getsize(out_path) if os.path.exists(out_path) else 0
    err_pos = os.path.getsize(err_path) if os.path.exists(err_path) else 0
    with tempfile.TemporaryFile() as inp:
        inp.write(reader_input(q, j, resume, has_prompt))
        inp.seek(0)
        with open(out_path, out_mode) as out, open(err_path, "ab") as err:
            p = subprocess.Popen(command(q, j, resume), cwd=j["cwd"], env=reader_env(q, j), stdin=inp,
                                 stdout=out, stderr=err, start_new_session=True)
    j.update(state="running", tries=j["tries"] + 1, pid=p.pid, started=j["started"] or now(), note="")
    save(path, j)
    log(q, f"JOB {j['id']} {verb} at prompt {j['step'] + 1} of {len(j['prompts'])} (pid {p.pid})")
    return {"p": p, "j": j, "stream_pos": stream_pos, "err_pos": err_pos,
            "started_at": time.time(), "stalled_at": None, "killed": False}


def inspect_stream(path, start_offset=0):
    res, began, rl_info = None, False, None
    try:
        with open(path, "rb") as f:
            if start_offset > 0:
                f.seek(start_offset)
            for raw in f:
                line = raw.decode("utf-8", errors="replace")
                if '"type":"assistant"' in line[:400]:
                    began, res = True, None
                if '"type":"result"' in line:
                    try:
                        d = json.loads(line)
                        if d.get("type") == "result":
                            res = d
                    except ValueError:
                        pass
                if '"type":"rate_limit_event"' in line[:400]:
                    try:
                        d = json.loads(line)
                        if d.get("type") == "rate_limit_event" and isinstance(d.get("rate_limit_info"), dict):
                            rl_info = d["rate_limit_info"]
                    except ValueError:
                        pass
    except OSError:
        pass
    return res, began, rl_info


def last_result(path, start_offset=0):
    res, began, _ = inspect_stream(path, start_offset)
    return res, began


def limit_wait_seconds(rl_info, now_ts=None):
    now_ts = time.time() if now_ts is None else now_ts
    resets_at = None
    if isinstance(rl_info, dict):
        windows = rl_info.get("unifiedWindows")
        if isinstance(windows, dict):
            candidates = [
                w.get("resetsAt") for w in windows.values()
                if isinstance(w, dict) and w.get("status") == "rejected" and isinstance(w.get("resetsAt"), (int, float))
            ]
            if candidates:
                resets_at = max(candidates)
        if resets_at is None and rl_info.get("status") == "rejected" and isinstance(rl_info.get("resetsAt"), (int, float)):
            resets_at = rl_info["resetsAt"]
    if resets_at is not None and resets_at > now_ts:
        delta = resets_at - now_ts
        if delta <= 21600:
            return max(60, int(delta) + 15), resets_at
        return 3600, resets_at
    return 600, None


def _is_rl_rejected(rl_info):
    if not isinstance(rl_info, dict):
        return False
    if rl_info.get("status") == "rejected":
        return True
    windows = rl_info.get("unifiedWindows")
    if isinstance(windows, dict):
        return any(isinstance(w, dict) and w.get("status") == "rejected" for w in windows.values())
    return False


def tail_of(path, start_offset, size):
    """The last `size` characters that came into the file after `start_offset`."""
    try:
        with open(path, "rb") as f:
            f.seek(max(start_offset, f.seek(0, os.SEEK_END) - 4 * size))
            return f.read().decode("utf-8", errors="replace")[-size:]
    except OSError:
        return ""


class Outcome(NamedTuple):
    ok: bool
    text: str  # the last message of the reader
    error: str  # what stderr tells about a failure
    cost: float = 0.0
    rl_info: dict | None = None


def claude_outcome(q, j, code, stream_pos, err_pos):
    res, _, rl_info = inspect_stream(stream_of(q, j), stream_pos)
    res = res or {}
    ok = bool(res) and not res.get("is_error") and code == 0
    return Outcome(ok, str(res.get("result") or ""), tail_of(err_of(q, j), err_pos, 600),
                   float(res.get("total_cost_usd") or 0), rl_info)


def codex_outcome(q, j, code, err_pos):
    text = tail_of(result_of(q, j, j["step"]), 0, 600).strip()
    if code == 0:
        return Outcome(bool(text), text, "" if text else "no last message")
    # stderr is also the transcript, and the transcript can quote code that has the words of a
    # limit. Only the error lines tell why codex stopped.
    errors = [line for line in tail_of(err_of(q, j), err_pos, 4000).splitlines() if line.startswith("ERROR")]
    return Outcome(False, "", errors[-1] if errors else "no error line in err.log")


def finish(q, path, j, code, stream_pos=0, err_pos=0):
    if cli_of(j) == "codex":
        out = codex_outcome(q, j, code, err_pos)
    else:
        out = claude_outcome(q, j, code, stream_pos, err_pos)
    why = out.text or out.error
    j["cost"] = round(j.get("cost", 0) + out.cost, 2)
    wait = 0
    if out.ok:
        if cli_of(j) == "claude":
            with open(result_of(q, j, j["step"]), "w", encoding="utf-8") as f:
                f.write(out.text + "\n")
        if j["step"] + 1 < len(j["prompts"]):
            j.update(state="todo", step=j["step"] + 1, tries=0, note="")
            log(q, f"JOB {j['id']} ended prompt {j['step']}")
        else:
            j.update(state="done", ended=now(), note="")
            log(q, f"JOB {j['id']} done")
    elif LIMIT.search(out.text + " " + out.error) or _is_rl_rejected(out.rl_info):
        wait, resets_at = limit_wait_seconds(out.rl_info)
        reset_note = f" (resets {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(resets_at))})" if resets_at else ""
        msg = (why or f"rate_limit_event rejected{reset_note}")[:200]
        j.update(state="todo", tries=max(1, j["tries"] - 1), note="limit: " + msg)
        log(q, f"JOB {j['id']} LIMIT sleeping {wait}s{reset_note} {msg!r}")
    elif j["tries"] < MAX_TRIES and cli_of(j) == "claude" and FULL in why:
        # A new session starts after this point of the stream.
        j.update(state="todo", session_from=[j["step"], os.path.getsize(stream_of(q, j))], note="the context was full")
        log(q, f"JOB {j['id']} FULL, a new session goes on")
    elif j["tries"] < MAX_TRIES:
        j.update(state="todo", note=f"exit {code}: " + why[:200])
        log(q, f"JOB {j['id']} stopped with exit {code}, will try again: {why[:200]!r}")
        wait = RETRY_PAUSE
    else:
        j.update(state="failed", ended=now(), note=f"exit {code}: " + why[:200])
        log(q, f"JOB {j['id']} FAILED {why[:200]!r}")
    save(path, j)
    return wait


def _kill_pg(pid, sig):
    try:
        os.killpg(pid, sig)
    except ProcessLookupError:
        pass
    except PermissionError:
        try:
            os.kill(pid, sig)
        except OSError:
            pass


def _command_line(pid):
    """The command line of a process, or "" when the process ended."""
    if os.path.isdir("/proc/self"):
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                return f.read().replace(b"\0", b" ").decode("utf-8", errors="replace")
        except OSError:
            return ""
    return subprocess.run(["ps", "-ww", "-o", "command=", "-p", str(pid)], capture_output=True, text=True).stdout


def _is_reader(q, j):
    """True when the pid of the job is still its reader, and not a new process that got the same pid."""
    if not j.get("pid"):
        return False
    # The session id is in the command line of claude. The directory of the reader is in that of codex.
    mark = reader_dir(q, j) if cli_of(j) == "codex" else j.get("session")
    line = _command_line(j["pid"])
    return bool(mark) and cli_of(j) in line and f" {mark} " in f" {line.strip()} "


def _cleanup_orphans(q):
    orphans = []
    for path, j in jobs(q):
        if j["state"] == "running":
            if _is_reader(q, j):
                _kill_pg(j["pid"], signal.SIGTERM)
                orphans.append(j)
            j["state"] = "todo"
            save(path, j)
    if not orphans:
        return
    deadline = time.time() + 5
    while time.time() < deadline:
        orphans = [j for j in orphans if _is_reader(q, j)]
        if not orphans:
            return
        time.sleep(0.2)
    for j in orphans:
        _kill_pg(j["pid"], signal.SIGKILL)


def last_activity(q, entry):
    # The file can be from an attempt before a long limit pause, so the start of this attempt counts too.
    try:
        return max(entry["started_at"], os.path.getmtime(progress_of(q, entry["j"])))
    except OSError:
        return entry["started_at"]


def do_run(a):
    q, live = a.queue, {}
    pause = {}  # CLI -> the time when its next reader can start. Each CLI has its own usage limit.
    hold = {}  # job file -> the time of the next try, for a job that cannot start
    lock_path = os.path.join(q, "run.lock")
    lock_fd = open(lock_path, "a+", encoding="utf-8")
    try:
        try:
            fcntl.flock(lock_fd.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            lock_fd.seek(0)
            holder = lock_fd.read().strip()
            sys.exit(f"another bughunt runner is already active on {q}" + (f" ({holder})" if holder else ""))
        lock_fd.seek(0)
        lock_fd.truncate()
        lock_fd.write(f"pid {os.getpid()} started {now()}\n")
        lock_fd.flush()
        _cleanup_orphans(q)
        log(q, f"RUN started, {a.jobs} readers at a time")
        while True:
            for path in list(live):
                entry = live[path]
                p, j = entry["p"], entry["j"]
                code = p.poll()
                if code is None:
                    quiet = time.time() - last_activity(q, entry)
                    if entry["stalled_at"] is None:
                        if quiet > a.stall:
                            entry["stalled_at"] = time.time()
                            log(q, f"JOB {j['id']} STALLED ({int(quiet)}s quiet), sending SIGTERM to pgid {p.pid}")
                            _kill_pg(p.pid, signal.SIGTERM)
                    elif not entry["killed"] and time.time() - entry["stalled_at"] > STALL_KILL_GRACE:
                        entry["killed"] = True
                        log(q, f"JOB {j['id']} STALLED still alive after SIGTERM, sending SIGKILL to pgid {p.pid}")
                        _kill_pg(p.pid, signal.SIGKILL)
                    continue
                del live[path]
                if not os.path.exists(path):
                    log(q, f"JOB {j['id']} stopped, and its job file is gone")
                    continue
                wait = finish(q, path, load(path), code, entry["stream_pos"], entry["err_pos"])
                if wait:
                    pause[cli_of(j)] = max(pause.get(cli_of(j), 0), time.time() + wait)
            if os.path.exists(os.path.join(q, "stop")):
                if not live:
                    log(q, "RUN stopped")
                    return
            else:
                all_jobs = jobs(q)
                if len(live) < a.jobs:
                    todo = sorted((j["order"], path, j) for path, j in all_jobs if j["state"] == "todo"
                                  and time.time() >= max(pause.get(cli_of(j), 0), hold.get(path, 0)))
                    if todo:
                        _, path, j = todo[0]
                        try:
                            live[path] = start(q, path, j)
                        except OSError as e:
                            # The other jobs go on. The same cause goes into the log only once.
                            hold[path] = time.time() + RETRY_PAUSE
                            note = f"cannot start: {e}"
                            if j["note"] != note:
                                j["note"] = note
                                save(path, j)
                                log(q, f"JOB {j['id']} {note}")
                            continue
                        time.sleep(a.gap)
                        continue
                if getattr(a, "drain", False) and not live and not any(j["state"] == "todo" for _, j in all_jobs):
                    done_n = sum(1 for _, j in all_jobs if j["state"] == "done")
                    fail_n = sum(1 for _, j in all_jobs if j["state"] == "failed")
                    new_n = sum(1 for f, _ in reports(q) if f == "new")
                    log(q, f"RUN drained (done={done_n} failed={fail_n} new_reports={new_n})")
                    return
            time.sleep(POLL_INTERVAL)
    finally:
        lock_fd.close()


# --- the reports ---


def reports(q):
    for folder in FOLDERS:
        for p in sorted(glob.glob(os.path.join(glob.escape(q), folder, "*.md"))):
            yield folder, p


def head(path):
    h = {"title": ""}
    with open(path, encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f):
            if line.startswith("# ") and not h["title"]:
                h["title"] = line[2:].strip()
            m = re.match(r"- (\w[\w -]*):\s*(.*)", line)
            if m and i < 40:
                h.setdefault(m.group(1).strip().lower(), m.group(2).strip())
    return h


def new_reports(q, seen):
    """Yield a line for each report in `new/` that is not in `seen`, when its reader finished it."""
    paths = [p for f, p in reports(q) if f == "new"]
    # A reader can write a report again after the coordinator moved it. Then it is new again.
    seen.intersection_update(paths)
    for p in paths:
        try:
            if p not in seen and time.time() - os.path.getmtime(p) > 5:
                h = head(p)
                seen.add(p)
                yield f"REPORT {os.path.basename(p)} [{h.get('severity', '?')}/{h.get('kind', '?')}] {h['title'][:140]}"
        except OSError:
            pass  # the coordinator moved the report at this moment


EVENT_LOG_RE = re.compile(
    r"JOB \S+ (done|ended|FULL|LIMIT|FAILED|STALLED|stopped|cannot start)|RUN (stopped|drained)"
)


def _load_events_cursor(path):
    if not path or not os.path.exists(path):
        return None
    try:
        raw = load(path)
    except (ValueError, OSError):
        return None
    if not isinstance(raw, dict):
        return None
    return {
        "mtimes": {str(k): int(v) for k, v in (raw.get("mtimes") or {}).items() if isinstance(v, int)},
        "log_pos": int(raw.get("log_pos") or 0),
        "log_inode": raw.get("log_inode"),
    }


def _save_events_cursor(path, seen, log_pos, log_inode):
    if not path:
        return
    mtimes = {}
    for p in seen:
        try:
            mtimes[p] = os.stat(p).st_mtime_ns
        except OSError:
            pass
    save(path, {"mtimes": mtimes, "log_pos": log_pos, "log_inode": log_inode})


def _resolve_events_cursor(a):
    if getattr(a, "no_cursor", False):
        return None
    if getattr(a, "cursor", None):
        return a.cursor
    if getattr(a, "once", False):
        return os.path.join(a.queue, "events.cursor")
    return None


def do_events(a):
    q = a.queue
    once = bool(getattr(a, "once", False))
    interval = float(getattr(a, "interval", 4.0) or 4.0)
    cursor = _resolve_events_cursor(a)
    log_path = os.path.join(q, "run.log")

    cur = _load_events_cursor(cursor)
    if cur is not None and not a.all:
        seen = set()
        for p, old_mtime in cur["mtimes"].items():
            try:
                if os.stat(p).st_mtime_ns == old_mtime:
                    seen.add(p)
            except OSError:
                pass
        pos = cur["log_pos"]
        inode = cur["log_inode"]
    else:
        seen = {p for f, p in reports(q) if f == "new"} if not a.all else set()
        try:
            st = os.stat(log_path)
            pos, inode = st.st_size, st.st_ino
        except OSError:
            pos, inode = 0, None

    while True:
        lines = list(new_reports(q, seen))
        try:
            st = os.stat(log_path)
            if inode is not None and (st.st_ino != inode or st.st_size < pos):
                pos = 0
            inode = st.st_ino
            with open(log_path, encoding="utf-8") as f:
                f.seek(pos)
                for line in f:
                    if EVENT_LOG_RE.search(line):
                        lines.append(line.strip()[:260])
                pos = f.tell()
        except OSError:
            pass

        if lines:
            for line in lines:
                print(line, flush=True)
            _save_events_cursor(cursor, seen, pos, inode)
            if once:
                return
        elif cursor and not os.path.exists(cursor):
            _save_events_cursor(cursor, seen, pos, inode)

        time.sleep(interval)


def do_status(a):
    tot = 0.0
    for _, j in sorted(jobs(a.queue), key=lambda x: x[1]["order"]):
        s = progress_of(a.queue, j)
        age = f"{int(time.time() - os.path.getmtime(s))}s ago, {os.path.getsize(s) // 1024} KB" if os.path.exists(s) else "-"
        n = len([1 for _, p in reports(a.queue) if os.path.basename(p).startswith(j["id"] + "-")])
        tot += j.get("cost", 0)
        print(f"{j['id']:<6} {cli_of(j):<6} {j['state']:<8} prompt {j['step'] + 1}/{len(j['prompts'])} reports {n:<3} "
              f"tries {j['tries']} last {age:<24} {j['note'][:80]}")
    print(f"list price of the claude runs that ended: {tot:.2f} USD (codex gives no cost)")


def do_index(a):
    rank = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    rows = {f: [] for f in FOLDERS}
    for f, p in reports(a.queue):
        h = head(p)
        rows[f].append((rank.get(h.get("severity", "").split()[0] if h.get("severity") else "", 4), os.path.basename(p), h))
    with open(os.path.join(a.queue, "QUEUE.md"), "w", encoding="utf-8") as out:
        out.write(f"# Bug queue\n\nWritten by `bughunt.py index` on {now()}.\n")
        for f in FOLDERS:
            out.write(f"\n## {f} ({len(rows[f])})\n\n")
            if rows[f]:
                out.write("| Report | Severity | What goes wrong | Commit |\n| --- | --- | --- | --- |\n")
            for _, name, h in sorted(rows[f], key=lambda r: r[:2]):
                out.write(f"| [{name[:-3]}]({f}/{name}) | {h.get('severity', '')} | {h['title'].replace('|', '/')} | {h.get('commit', '')} |\n")
    print(" ".join(f"{f}={len(rows[f])}" for f in FOLDERS))


def do_move(a):
    names = {p: f"{folder}/{os.path.basename(p)}" for folder, p in reports(a.queue)}
    hits = [p for p, name in names.items() if name.startswith(a.report) or os.path.basename(p).startswith(a.report)]
    if len(hits) != 1:
        sys.exit(f"{len(hits)} reports match {a.report}: {', '.join(names[p] for p in hits)}")
    if a.folder not in FOLDERS:
        sys.exit(f"no folder {a.folder}")
    dst = os.path.join(a.queue, a.folder, os.path.basename(hits[0]))
    if dst != hits[0] and os.path.exists(dst):
        sys.exit(f"{dst} exists. The reader wrote the report again after the move. Put the two files together by hand.")
    with open(hits[0], encoding="utf-8") as f:
        text = f.read().rstrip("\n")
    if a.commit:
        text = re.sub(r"^(- severity:.*)$", lambda m: f"{m[1]}\n- commit: {a.commit}", text, count=1, flags=re.M)
    if "\n## Log" not in text:
        text += "\n\n## Log\n"
    text += f"\n- {now()} -> {a.folder}. {' '.join(a.line)}".rstrip()
    with open(hits[0], "w", encoding="utf-8") as f:
        f.write(text + "\n")
    if dst != hits[0]:
        shutil.move(hits[0], dst)
    print(dst)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    snap = sub.add_parser("snapshot", help="a read-only work tree of the code").add_subparsers(dest="action", required=True)
    for action in ("create", "clean"):
        s = snap.add_parser(action)
        s.add_argument("--repo", required=True, help="the live repository")
        s.add_argument("--tree", required=True, help="the directory of the snapshot, outside the repository")
        if action == "create":
            s.add_argument("--rev", default="HEAD", help="the revision to read (default: HEAD of --repo)")
    p = {m: sub.add_parser(m) for m in ("init", "add", "run", "events", "status", "index", "move")}
    for s in p.values():
        s.add_argument("--queue", required=True)
        s.add_argument("--allow-tracked", action="store_true",
                       help="allow a queue inside a git repo even if not gitignored")
    p["init"].add_argument("--project", default="", help="project name for starter templates")
    p["init"].add_argument("--tree", default="", help="path to the read-only snapshot tree")
    p["init"].add_argument("--commit", default="", help="commit SHA recorded in BRIEF.md (default: HEAD of --tree)")
    p["init"].add_argument("--read", action="append", default=[], help="extra readable directory to list in BRIEF.md")
    p["add"].add_argument("--id", required=True)
    p["add"].add_argument("--prompt", action="append", required=True, help="repeat it for the next prompts of the same job")
    p["add"].add_argument("--cwd", required=True, help="the read-only snapshot")
    p["add"].add_argument("--read", action="append", default=[], help="one more directory that the reader may read")
    p["add"].add_argument("--cli", choices=CLIS, default="claude", help="the CLI that runs the reader (default: claude)")
    p["add"].add_argument("--model", default="", help="model of the reader (default: the default of the CLI)")
    p["add"].add_argument("--effort", default="", help="reasoning effort (default: the default of the CLI)")
    p["add"].add_argument("--front", action="store_true", help="put the job before the jobs that wait")
    p["run"].add_argument("--jobs", type=int, default=16, help="readers at the same time")
    p["run"].add_argument("--gap", type=float, default=4, help="seconds between two starts")
    p["run"].add_argument("--stall", type=float, default=900, help="stop a reader that is quiet for this many seconds")
    p["run"].add_argument("--drain", action="store_true", help="exit automatically once no todo or running jobs remain")
    p["events"].add_argument("--all", action="store_true", help="also print the reports that are in new/ now")
    p["events"].add_argument("--once", action="store_true", help="exit as soon as one or more new events arrive")
    p["events"].add_argument("--cursor", help="JSON file storing seen event state (default with --once: QUEUE/events.cursor)")
    p["events"].add_argument("--no-cursor", action="store_true", help="do not read or write a cursor file")
    p["events"].add_argument("--interval", type=float, default=4.0, help="poll interval in seconds (default: 4.0)")
    p["move"].add_argument("report", help="the start of its name, for example A01-01 or new/A01-01")
    p["move"].add_argument("folder", help=", ".join(FOLDERS))
    p["move"].add_argument("line", nargs="*", help="what happened, for the log of the report")
    p["move"].add_argument("--commit", default="", help="the commit of the fix, for the head of the report")
    if argv[:1] == ["move"]:
        a = p["move"].parse_intermixed_args(argv[1:])
        a.mode = "move"
    else:
        a = ap.parse_args(argv)
    if a.mode == "snapshot":
        return do_snapshot(a)
    a.queue = os.path.realpath(a.queue)
    if a.mode in ("init", "add", "run") or not os.path.exists(a.queue):
        check_queue_safe(a.queue, a.allow_tracked)
    if a.mode not in ("init", "add"):
        ensure_queue_dirs(a.queue)
    {"init": do_init, "add": do_add, "run": do_run, "events": do_events, "status": do_status,
     "index": do_index, "move": do_move}[a.mode](a)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
