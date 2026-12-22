# Bug hunt queue (@PROJECT@)

Readers (`claude -p` or `codex exec`) read a frozen, read-only snapshot of the code and file
one report for each bug. They do not compile, run, or change the code. One coordinator takes
the reports off the queue, proves each one in the live repository, writes a regression test,
fixes it on the local branch `bughunt`, and moves the report. The tool is `bughunt.py`
(`tools/bughunt/` of the `aifixer` repository).

## Folders

| Folder | Meaning |
| --- | --- |
| `new/` | A reader filed it. Nobody looked at it yet. |
| `doing/` | The coordinator read it and agrees. The fix is in work or in a test run. |
| `investigate/` | It is not clear. Another reader or the coordinator looks at it. |
| `ask/` | The owner must choose. The report has the options and a recommendation. |
| `fixed/` | Fixed on the branch. The report has the commit and the proof. |
| `notabug/` | The code is correct. Final. |
| `wontfix/` | It is a bug, and the owner does not want a fix. Final. |
| `deferred/` | No ruling yet. It comes back on the next run. |
| `duplicate/` | The same bug as another report. The log names it. |

A report moves at the moment its state changes, not at the end of a batch.

Only `notabug/` and `wontfix/` with a ruling of the owner go into `DECIDED.md`. To show the
reports in `ask/` to the owner on a local page, run `asks.py` with `--dir @QUEUE@/ask`.

## A report

The coordinator adds lines to the `## Log` section of a report via `bughunt.py move`:
compiled or not, reproduced or not, the commit, and the reason of a move. `QUEUE.md` is
the index. `bughunt.py index` writes it, so do not edit it by hand.

## Files

- `BRIEF.md`: the base brief that each reader prompt starts from.
- `DECIDED.md`: the rulings of the owner. Readers do not file these.
- `QUEUED.md`: already-known bugs that the coordinator has. Readers do not file these.
- `prompts/`: the assignment prompts for each reader (`<ID>-1.md`, `PASS2.md`, `LEADS.md`).
- `jobs/`, `agents/`, `run.log`: the state of the readers, their streams, and results.
- `leads/`, `prior/`: optional old reviews and per-area leads for pass 3.
