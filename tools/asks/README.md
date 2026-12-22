# asks

A local web page with the decisions that wait for the owner. An agent adds an ask and goes on
with other work. The owner opens the page at any time and answers with one key. The agent
gets each answer as one line of output. An open ask is not an approval.

The tool needs Python 3 (standard library only). With the optional `markdown` package, the
page renders Markdown. Without it, the page shows the same text without a layout.

## Use

```bash
A="python3 <aifixer>/tools/asks/asks.py"
D="<repo>/local/asks"           # git must ignore local/

$A serve  --dir "$D" --repo <repo> --title "my-project" --agent-name "Release bot"   # the page, in a background shell
$A events --dir "$D" --once --cursor "$D/events.cursor"   # wakes agent in ~1 s on any click, note, or terminal handoff

$A add    --dir "$D" --id cache-1 --title "Keep the fix for the old cache entries?" \
          --body facts.md --commit abc1234 --report report.md --pick fixed
$A reply  --dir "$D" --id cache-1 "Yes, the test failed before the fix."
$A done   --dir "$D" --id cache-1 "The commit stays on the branch."
$A list   --dir "$D"
```

Without `--option`, an ask has the four answers for a bug. These are `fixed`, `notabug`,
`wontfix` and `deferred`. `--option KEY=LABEL=EFFECT` gives other answers, and `--pick KEY`
marks the one that the agent recommends.

```bash
$A add --dir "$D" --id semver-1 --title "Which version gets the new option?" --pick minor \
       --option "minor=1.1.0=Callers do not change." --option "major=2.0.0=Callers must change."
```

- `--body` is a short Markdown file. Write what happens before and after, and what people
  notice. The owner must be able to answer in some seconds.
- `--commit` or `--patch` gives the page a change to show, and `--report` gives it a report.
  When the report moves to a different folder of its queue, the page still finds it.
- `--again` opens an ask again with new facts and keeps its notes.
- When the agent runs `done` on the ask that is on the screen, the page goes on to the next
  ask. A line above it gives the outcome, with a button to go back. A note that is not sent yet
  keeps the closed ask on the screen. An ask that is done still takes notes.
- The page shows the text of `status.txt` in `$D` below the list of asks.

`events` prints `ANSWER <id> = <key>: <note>`, `DISCUSS <id>: <note>`, `NOTE <id>: <text>`
and `UNDONE <id>` (polling every `1.0` s by default; override with `--interval`). Use
`--once --cursor "$D/events.cursor"` in a background shell so the first new click, note, or
"Discuss in terminal" handoff exits immediately and wakes the coordinator in the terminal
without repeating already-seen events or missing events between runs. After a restart without
`--cursor`, it prints each answer and note not yet handled with `done` or `reply`.

Every ask also shows a built-in **Discuss in terminal** (`t`) tray beside its options so the
owner can bounce complex decisions out of the ticketed web queue straight into the terminal
conversation instead of typing a long thread on the page.

| Key | Action |
| --- | --- |
| `1` to `9` | Answer with this tray |
| `t` | Move this ask to the terminal ("Discuss in terminal") |
| `d`, `r` | Show or hide the change, the report |
| `n` | Write a note. `Esc` leaves it |
| `j`, `k` | Go to the next ask, or to the one before |

`serve` prints the URL and writes it to `url.txt` in `$D`. The default port is 8765; when it
is in use (such as running several projects at once), `serve` scans upward (`8766`..`8784`) and
then falls back to an OS-assigned free port so concurrent projects never collide. The browser
tab title and sidebar header show `--title` (defaulting to the `--repo` directory name) plus
the repo path so multiple open tabs stay distinguishable when alt-tabbing. The browser opens
when a new ask comes and no page is open, at most one time in 10 minutes. `--no-open` turns
this off.

## Private by design

- The tool refuses a directory that git can track. Its usual place is `<repo>/local/asks`,
  with `local/` in `.gitignore` or `.git/info/exclude`. `--allow-tracked` overrides this.
- The server listens on `127.0.0.1` only. It refuses a request with a foreign `Host`, and a
  change without the header `X-Asks: 1`, so a web site cannot read or answer an ask.
- HTML in an ask or in a report is shown as text.
- The page has no login. On a shared machine, each local user can open it.

## Tests

`python3 -m unittest discover -s tests -v` in the root of the repository tests this tool with
a live server on a free port. It opens no browser.
