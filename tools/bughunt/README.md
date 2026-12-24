# bughunt

A bug hunt with a queue. Many headless AI readers read a frozen snapshot of the code. They
file one Markdown report for each bug, with evidence, a patch and a regression test. One
coordinator, a person or an AI session, takes the reports off the queue. The coordinator
proves each report in the live repository, fixes the bug and moves the report.

The tool needs Python 3 (standard library only), git, Linux or macOS, and the `claude` or
the `codex` CLI. Log in to the CLI first. The readers do not get the API keys of your
environment, because many readers on an API key can cost a lot of money.

## Keep the queue out of git

A queue has private reports about bugs that are still open. Its usual place is
`<repo>/local/bughunt`. Make git ignore `local/` first.

- In your own repository, add `local/` to `.gitignore`.
- In a shared repository, add `local/` to `.git/info/exclude`, or put the queue outside the
  repository.

The tool asks `git check-ignore` and refuses a queue that git can track. `--allow-tracked`
overrides this.

## Use

```bash
B="python3 <aifixer>/tools/bughunt/bughunt.py"
REPO="$PWD"; Q="$REPO/local/bughunt"; TREE="$HOME/tmp/my-project-bughunt"

# 1. Freeze the code in a detached git work tree without write permission.
$B snapshot create --repo "$REPO" --tree "$TREE"

# 2. Make the queue and its starter files. `init` never overwrites a file.
$B init --queue "$Q" --tree "$TREE"

# 3. Edit BRIEF.md, DECIDED.md and QUEUED.md. Divide the code into slices (A01, A02, ...).
#    Write one prompt for each slice, and add "# Your assignment" with its files.
sed "s/@ID@/A01/g" "$Q/BRIEF.md" > "$Q/prompts/A01-1.md"

# 4. Queue one job for each slice. The second prompt is a second pass over the same code.
$B add --queue "$Q" --id A01 --cwd "$TREE" \
       --prompt "$Q/prompts/A01-1.md" --prompt "$Q/prompts/PASS2.md"

# 5. Start the readers in a background shell.
#    `--drain` exits automatically once all queued jobs finish (no `stop` file or shell loop).
#    Without `--drain`, the runner stays alive until `touch "$Q/stop"`.
$B run --queue "$Q" --jobs 16 --drain

# 6. Watch and triage.
$B events --queue "$Q" --once   # wakes on the next new report or job end (auto-persists $Q/events.cursor)
$B status --queue "$Q"
$B move   --queue "$Q" A01-01 fixed --commit abc1234 "The test failed before the fix."
$B index  --queue "$Q"          # writes QUEUE.md

# 7. Remove the snapshot.
$B snapshot clean --repo "$REPO" --tree "$TREE"
```

- A job can have more than one `--prompt`. The reader gets the next one when it ends the one
  before. A third pass can use `LEADS.md`, with old suspicions from a file in `leads/`.
- `--read DIR` lets a reader read one more directory, for example a dependency. A snapshot
  does not have the files of git submodules, so give them with `--read` too.
- `--model` and `--effort` go to the CLI only when you set them. A `claude` reader ignores
  your user settings, so a model that you set there has no effect.
- A job fails after 4 tries of one prompt. A usage limit does not count as a try. To do the
  slice again, add a job with a new id.
- One `claude` reader uses about 200 MB of memory, so `--jobs 16` uses about 3 GB.
- Delete `stop` before you start the runner again.
- Use `run --drain` to run a batch to completion and `events --once` (which auto-persists
  `"$Q/events.cursor"`; override with `--cursor FILE`, disable with `--no-cursor`) for
  reactive report wakeups. **Never improvise bash/Python `while ... sleep ... touch stop`
  polling loops** around `bughunt.py`.
- After you restart `events`, `--all` also shows the reports that wait in `new/`.

## Runs without a person

- `run.lock` permits one runner for each queue. A new runner stops the readers that a dead
  runner left, and it goes on with their jobs.
- A reader that is quiet for `--stall` seconds (default 900) gets `SIGTERM`, and 15 seconds
  later `SIGKILL`. The signals go to its process group.
- Each try counts only its own output, so an old error does not affect the next try.
- A usage limit pauses only the readers of its CLI. A job that cannot start does not stop the
  other jobs, and `status` shows the reason.

Session resume and the backoff from `rate_limit_event` are native to `claude`. A `codex` job
starts a fresh session after each failure.

| | `--cli claude` (default) | `--cli codex` |
| --- | --- | --- |
| Tools of the reader | `Read`, `Grep`, `Glob`, `Write` | A shell in the `workspace-write` sandbox, with no network |
| Can write in | `new/` and its own `agents/<ID>/` | The same two, and `--cwd` |
| Writable `--cwd` | A warning | Refused |
| Next prompt | Same session | New session with the paths of the earlier prompts, results and notes |
| Crash or stall | Resumes the session | New session with the same paths |
| Full context | New session with the same paths | New session with the same paths |
| Usage limit | Waits until `resetsAt` of the `rate_limit_event`, then resumes. If that is more than 6 hours away, it tries each hour. | Tries again after 10 minutes, in a new session |
| `agents/<ID>/` | `stream-<N>.jsonl`, `result-<N>.md`, `err.log` | `result-<N>.md`, and the transcript in `err.log` |

Only the file modes protect the snapshot from a `codex` reader, and its shell can change
them. The brief forbids it. `git -C "$TREE" status` shows each changed file.

## Folders

The folder of a report is its state. Move a report at the moment its state changes, because
the owner looks at the folders to see how the hunt goes.

| Folder | Meaning |
| --- | --- |
| `new/` | A reader filed it. Nobody read it yet. |
| `doing/` | The coordinator read it and agrees. The fix is in work or in a test run. |
| `investigate/` | It is not clear. It needs another reader or a deeper check. |
| `ask/` | The owner must choose. The report has the options and a recommendation. |
| `fixed/` | Proven, fixed and tested. The log names the commit. |
| `notabug/` | The code is correct. |
| `wontfix/` | It is a bug, and the owner does not want a fix. |
| `deferred/` | No ruling yet. It comes back on the next run. |
| `duplicate/` | The same cause as another report. The log names it. |

In a later pass, a reader can write a report again. If you moved the first version already,
the new one comes into `new/`, and `events` shows it. Then use the folder in the name, for
example `move new/A01-01 ...`.

For each report in `new/`, the coordinator does these steps.

1. Read the report and the live code. Then move the report.
2. Write the regression test, and make sure that it fails.
3. Apply the smallest fix on a work branch, and run the full tests.
4. Commit, and move the report to `fixed/` with `--commit`.

Write the rulings of the owner into `DECIDED.md`, so that the next readers do not file the
same thing again. [`asks.py`](../asks/README.md) shows the reports in `ask/` to the owner
without a wait.

## Templates

`init` copies `templates/` into the queue and fills in the project, the paths and the commit.
`BRIEF.md` has the rules for a line-by-line bug reader, and `QUEUE_README.md` explains the
queue. `PASS2.md` and `LEADS.md` are the prompts for the later passes. `DECIDED.md` and
`QUEUED.md` list what the readers must not file.

For premise and architectural audits (see `skills/premise-audit/SKILL.md`), `init` also
copies `THESIS.md` plus three specialized scanner briefs — `PREMISE_THEORIST.md` (primitive
minimality and verb audit), `PREMISE_SRE_CONSUMER.md` (real-consumer and operational SRE
audit), and `PREMISE_COMPLEXITY_BENCH.md` (asymptotic guarantees, memory density, and
benchmark honesty). You can run those scanners alongside classic `BRIEF.md` slices in the
same queue and route any breaking scope cuts to [`asks.py`](../asks/README.md).

## Tests

`python3 -m unittest discover -s tests -v` in the root of the repository tests this tool with
fake CLIs. It starts no model.
