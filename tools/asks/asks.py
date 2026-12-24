#!/usr/bin/env python3
"""A queue of asks to the user, on a local web page. The agent that asks never waits.

  asks.py add    --dir D --id ID --title T [--body FILE] [--option KEY=LABEL=EFFECT ...]
                 [--pick KEY] [--commit HASH] [--repo REPO] [--report FILE] [--patch FILE] [--again]
  asks.py serve  --dir D [--repo REPO] [--port 8765] [--title TITLE] [--agent-name NAME] [--no-open]
                                            the page, on 127.0.0.1 only
  asks.py events --dir D [--once] [--wait-all] [--settle SEC] [--cursor FILE | --no-cursor] [--interval 1]
                                            print one line for each answer, discuss, or note
  asks.py reply  --dir D --id ID TEXT       answer a note of the user
  asks.py done   --dir D --id ID TEXT       the answer is carried out, TEXT is what was done
  asks.py list   --dir D
  asks.py status --dir D                    counts plus open, discuss, and unanswered-note asks

With no --option an ask has the four trays of a bug: fixed, notabug, wontfix, deferred.
The browser opens when an ask comes and no page is open.

If D is inside a git repository, the tool refuses it unless D is gitignored
(convention: <repo>/local/asks with 'local/' in .gitignore or .git/info/exclude),
or --allow-tracked is passed.
"""

from __future__ import annotations

import argparse
import contextlib
import html
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from urllib.parse import parse_qs, urlparse

try:
    import fcntl
except ImportError:  # Windows
    fcntl = None

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import gitguard  # noqa: E402

BUG = [["fixed", "Keep the fix", "The change stays."],
       ["notabug", "Not a bug", "I take the change out. The code was right."],
       ["wontfix", "Won't fix", "I take the change out. It stays as it was, for good."],
       ["deferred", "Later", "I take the change out and bring this back on the next run."]]
LOCK = threading.RLock()
PAGE_OPEN = 20  # seconds. The page asks for the queue each 4 seconds, so a longer time means no page.
POP_GAP = 600  # seconds between two times that the browser opens


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def path_of(d, i):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,80}", i):
        raise ValueError(f"bad id: {i!r}")
    return os.path.join(d, i + ".json")


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(p, a):
    tmp = f"{p}.{os.getpid()}.{threading.get_ident()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(a, f, indent=1, ensure_ascii=False)
    os.replace(tmp, p)


def asks(d):
    out = []
    for n in os.listdir(d):
        if n.endswith(".json"):
            try:
                a = load(os.path.join(d, n))
            except (ValueError, OSError):
                continue
            if isinstance(a, dict) and "order" in a:
                out.append(a)
    return sorted(out, key=lambda a: a["order"])


@contextlib.contextmanager
def locked(d):
    """Let one writer at a time change the asks: a thread of the server, or another `asks.py`."""
    with LOCK, open(os.path.join(d, ".lock"), "a", encoding="utf-8") as f:
        if fcntl:
            fcntl.flock(f, fcntl.LOCK_EX)
        yield


def change(d, i, fn):
    with locked(d):
        p = path_of(d, i)
        if not os.path.exists(p):
            raise ValueError(f"no ask {i}")
        a = load(p)
        fn(a)
        save(p, a)
        return a


def markdown(text):
    """Render Markdown. HTML in the text stays text: a report can quote code such as `Vec<u8>`,
    and a report is not a trusted source of page elements."""
    try:
        import markdown as md
        m = md.Markdown(extensions=["fenced_code", "tables", "sane_lists"])
        m.preprocessors.deregister("html_block")
        m.inlinePatterns.deregister("html")
        return m.convert(text)
    except (ImportError, AttributeError):  # not installed, or older than 3.0
        return "<pre>" + html.escape(text) + "</pre>"


def diff_text(a, repo):
    if a.get("patch") and os.path.exists(a["patch"]):
        with open(a["patch"], encoding="utf-8", errors="replace") as f:
            return f.read()
    if a.get("commit"):
        # -m with --first-parent gives the change of a merge commit too.
        r = subprocess.run(["git", "-C", a.get("repo") or repo, "show", "--format=", "--no-color", "-m",
                            "--first-parent", "--no-ext-diff", *a["commit"].split()],
                           capture_output=True, encoding="utf-8", errors="replace")
        if r.returncode:
            raise ValueError(r.stderr.strip() or "git show failed")
        return r.stdout
    return ""


def diff_of(a, repo):
    files, in_hunk = [], False
    for line in diff_text(a, repo).splitlines():
        if line.startswith("diff --git "):
            files.append({"name": line.split(" b/")[-1], "lines": [], "add": 0, "del": 0})
            in_hunk = False
            continue
        if not files:
            continue
        # Only the lines before the first hunk are headers. In a hunk, `--- x` is the removed line `-- x`.
        in_hunk = in_hunk or line.startswith("@@")
        if in_hunk:
            files[-1]["add"] += line.startswith("+")
            files[-1]["del"] += line.startswith("-")
        elif re.match(r"(index |--- |\+\+\+ |new file|deleted file|similarity|rename |old mode|new mode)", line):
            continue
        files[-1]["lines"].append(line)
    if not files:
        raise ValueError("The change is empty.")
    return sorted(files, key=lambda f: (f["name"].startswith("tests/"), f["name"]))


def report_of(a):
    """The path of the report, or "". A bug report can move to another folder of its queue."""
    p = a.get("report") or ""
    if not p or os.path.exists(p):
        return p
    queue = os.path.dirname(os.path.dirname(p))
    for folder in sorted(os.listdir(queue)) if os.path.isdir(queue) else []:
        moved = os.path.join(queue, folder, os.path.basename(p))
        if os.path.exists(moved):
            return moved
    return ""


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, code, body, kind):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def json(self, value, code=200):
        self.send(code, json.dumps(value, ensure_ascii=False), "application/json; charset=utf-8")

    def local(self):
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        return host in ("127.0.0.1", "localhost")

    def do_GET(self):
        s = self.server
        if not self.local():
            return self.send(403, "This page is for this machine only.", "text/plain")
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        static = {"/": ("page.html", "text/html"), "/page.css": ("page.css", "text/css"), "/page.js": ("page.js", "text/javascript")}
        try:
            if url.path in static:
                name, kind = static[url.path]
                with open(os.path.join(HERE, name), "rb") as f:
                    return self.send(200, f.read(), kind + "; charset=utf-8")
            if url.path == "/api/asks":
                s.seen = time.time()
                items = asks(s.dir)
                for a in items:
                    a["body_html"] = markdown(a.get("body", ""))
                    for t in a.get("thread", []):
                        t["html"] = markdown(t["text"])
                try:
                    with open(os.path.join(s.dir, "status.txt"), encoding="utf-8") as f:
                        status = f.read().strip()
                except OSError:
                    status = ""
                return self.json({
                    "asks": items,
                    "status": status,
                    "agent_name": s.agent_name,
                    "title": s.page_title,
                    "repo": s.repo_display,
                })
            if url.path == "/api/diff":
                return self.json(diff_of(load(path_of(s.dir, q.get("id", ""))), s.repo))
            if url.path == "/api/report":
                p = report_of(load(path_of(s.dir, q.get("id", ""))))
                if not p:
                    return self.json({"html": "<p>This ask has no report.</p>"})
                with open(p, encoding="utf-8", errors="replace") as f:
                    return self.json({"html": markdown(f.read())})
        except (OSError, ValueError, KeyError) as e:
            return self.json({"error": str(e)}, 404)
        self.send(404, "Not found.", "text/plain")

    def do_POST(self):
        s = self.server
        if not self.local() or self.headers.get("X-Asks") != "1":
            return self.send(403, "This page is for this machine only.", "text/plain")
        try:
            size = min(max(int(self.headers.get("Content-Length") or 0), 0), 1 << 20)
            m = json.loads(self.rfile.read(size))
            if not isinstance(m, dict):
                raise ValueError("bad request")
            text = str(m.get("note") or "").strip()

            def answer(a):
                if a["state"] == "done":
                    raise ValueError("I already carried this one out. Send a note to change it.")
                if m["choice"] not in [o[0] for o in a["options"]]:
                    raise ValueError("unknown choice")
                a.update(state="answered", choice=m["choice"], note=text, answered=now())

            def discuss(a):
                if a["state"] == "done":
                    raise ValueError("I already carried this one out. Send a note to change it.")
                a.update(state="discuss", choice="discuss", note=text, answered=now())

            def undo(a):
                if a["state"] == "done":
                    raise ValueError("I already carried this one out. Send a note to change it.")
                a.update(state="open", choice=None, note="", answered=None)

            def note(a):
                if not text:
                    raise ValueError("the note is empty")
                a.setdefault("thread", []).append({"who": "you", "at": now(), "text": text})

            fn = {"/api/answer": answer, "/api/discuss": discuss, "/api/undo": undo, "/api/note": note}[self.path]
            a = change(s.dir, str(m["id"]), fn)
            return self.json({"ok": True, "state": a["state"]})
        except (OSError, ValueError, KeyError, TypeError) as e:
            self.json({"error": str(e) or "bad request"}, 400)


def open_browser(url):
    opener = {"linux": "xdg-open", "darwin": "open"}.get(sys.platform)
    if opener and shutil.which(opener):
        subprocess.Popen([opener, url], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
    else:
        webbrowser.open(url)


class Popper:
    """Opens the page when a new ask waits and no page is open."""

    def __init__(self, server):
        self.server, self.known, self.last = server, set(), 0.0

    def step(self, t):
        waiting = {a["id"] for a in asks(self.server.dir) if a["state"] == "open"}
        if t - self.server.seen <= PAGE_OPEN:
            self.known = waiting
        elif waiting - self.known and t - self.last > POP_GAP:
            self.last, self.known = t, waiting
            open_browser(self.server.url)

    def run(self):
        while True:
            try:
                self.step(time.time())
            except (OSError, webbrowser.Error) as e:
                print(f"cannot open the page: {e}", file=sys.stderr, flush=True)
            time.sleep(3)


def short_path(path):
    home = os.path.expanduser("~")
    if home and (path == home or path.startswith(home + os.sep)):
        return "~" + path[len(home):]
    return path


def default_title(repo_path):
    name = os.path.basename(repo_path.rstrip(os.sep))
    return name or repo_path


class _AsksHTTPServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"


def make_server(d, repo=".", port=8765, agent_name="Agent", title=""):
    """The page on 127.0.0.1. When `port` is in use, scan upward then fall back to a free port."""
    candidates = [*range(port, min(port + 20, 65536)), 0] if port > 0 else [0]
    s = None
    for candidate in candidates:
        try:
            s = _AsksHTTPServer(("127.0.0.1", candidate), Handler)
            break
        except OSError:
            continue
    if s is None:
        s = _AsksHTTPServer(("127.0.0.1", 0), Handler)
    s.daemon_threads = True
    repo_real = os.path.realpath(repo)
    s.dir, s.repo, s.agent_name, s.seen = d, repo_real, agent_name, 0.0
    s.page_title = title.strip() or default_title(repo_real)
    s.repo_display = short_path(repo_real)
    s.url = f"http://127.0.0.1:{s.server_address[1]}/"
    return s


def do_serve(a):
    s = make_server(a.dir, a.repo, a.port, a.agent_name, a.title)
    url_file = os.path.join(a.dir, "url.txt")
    tmp = f"{url_file}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(s.url + "\n")
    os.replace(tmp, url_file)
    print(s.url, flush=True)
    if not a.no_open:
        threading.Thread(target=Popper(s).run, daemon=True).start()
    try:
        s.serve_forever()
    finally:
        with contextlib.suppress(OSError):
            if os.path.exists(url_file):
                with open(url_file, encoding="utf-8") as f:
                    if f.read().strip() == s.url:
                        os.unlink(url_file)


def option(text):
    key, _, rest = text.partition("=")
    label, _, effect = rest.partition("=")
    if not key:
        raise argparse.ArgumentTypeError("the KEY is empty")
    return [key, label or key, effect]


def do_add(a):
    for flag in ("body", "report", "patch"):
        if getattr(a, flag) and not os.path.isfile(getattr(a, flag)):
            sys.exit(f"--{flag} file not found: {getattr(a, flag)}")
    body = ""
    if a.body:
        with open(a.body, encoding="utf-8") as f:
            body = f.read()
    opts = a.option or BUG
    keys = [o[0] for o in opts]
    if len(set(keys)) != len(keys):
        sys.exit(f"an option KEY occurs two times: {', '.join(keys)}")
    if a.pick and a.pick not in keys:
        sys.exit(f"--pick {a.pick} is not an option: {', '.join(keys)}")
    p = path_of(a.dir, a.id)
    with locked(a.dir):
        old = load(p) if os.path.exists(p) else None
        if old and not a.again:
            sys.exit(f"ask {a.id} exists, use --again to ask it again")
        save(p, {"id": a.id, "title": a.title, "body": body, "options": opts, "pick": a.pick,
                 "commit": a.commit, "repo": os.path.realpath(a.repo) if a.repo else None,
                 "report": os.path.realpath(a.report) if a.report else None,
                 "patch": os.path.realpath(a.patch) if a.patch else None,
                 "order": old["order"] if old else time.time(), "state": "open", "choice": None, "note": "",
                 "asked": now(), "answered": None, "outcome": "", "thread": (old or {}).get("thread", [])})
    print(f"asked {a.id}")


def one_line(text):
    return " ".join(text.split())


def new_events(items, seen, everything=False):
    """Yield a line for each change since the last call. `seen` keeps the state between calls.

    The first look at an ask skips the notes that have a reply, and the asks that are done.
    `everything` turns that off.
    """
    for k in items:
        thread = k.get("thread", [])
        notes = [t["text"] for t in thread if t["who"] == "you"]
        mark = (k["state"], k.get("choice"), k.get("answered"), len(notes), k.get("asked"))
        old = seen.get(k["id"])
        seen[k["id"]] = mark
        if old is None:
            replied = max((i for i, t in enumerate(thread) if t["who"] == "me"), default=-1)
            handled = 0 if everything else sum(t["who"] == "you" for t in thread[:replied + 1])
            old = ("open", None, None, handled, k.get("asked"))
            if k["state"] == "done" and not everything:
                continue
        for text in notes[old[3]:]:
            yield f"NOTE {k['id']}: {one_line(text)}"
        if k["state"] == "answered" and mark[:3] != old[:3]:
            yield f"ANSWER {k['id']} = {k['choice']}" + (f": {one_line(k['note'])}" if k["note"] else "")
        if k["state"] == "discuss" and mark[:3] != old[:3]:
            yield f"DISCUSS {k['id']}" + (f": {one_line(k['note'])}" if k["note"] else "")
        if k["state"] == "open" and old[0] in ("answered", "discuss") and mark[4] == old[4]:  # not `add --again`
            yield f"UNDONE {k['id']}"


def pending_notes(k):
    """Count user notes posted after the latest agent reply."""
    thread = k.get("thread", [])
    replied = max((i for i, t in enumerate(thread) if t["who"] == "me"), default=-1)
    return sum(t["who"] == "you" for t in thread[replied + 1:])


def board_counts(items):
    counts = {"open": 0, "answered": 0, "discuss": 0, "done": 0, "pending_notes": 0}
    for k in items:
        state = k.get("state", "open")
        if state in counts:
            counts[state] += 1
        counts["pending_notes"] += pending_notes(k)
    return counts


def status_line(items):
    c = board_counts(items)
    return (f"STATUS open={c['open']} answered={c['answered']} discuss={c['discuss']} "
            f"done={c['done']} pending_notes={c['pending_notes']}")


def is_urgent(lines):
    return any(line.startswith(("NOTE ", "DISCUSS ")) for line in lines)


def load_cursor(path):
    if not path or not os.path.exists(path):
        return {}
    try:
        raw = load(path)
    except (ValueError, OSError):
        return {}
    if not isinstance(raw, dict):
        return {}
    return {k: tuple(v) for k, v in raw.items() if isinstance(v, list) and len(v) == 5}


def save_cursor(path, seen):
    if not path:
        return
    save(path, {k: list(v) for k, v in seen.items()})


def resolve_cursor(a):
    if getattr(a, "no_cursor", False):
        return None
    if a.cursor:
        return a.cursor
    if a.once or getattr(a, "wait_all", False) or getattr(a, "settle", 0) > 0:
        return os.path.join(a.dir, "events.cursor")
    return None


def do_events(a):
    wait_all = bool(getattr(a, "wait_all", False))
    settle = max(0.0, float(getattr(a, "settle", 0.0) or 0.0))
    once = bool(a.once or settle > 0)
    cursor = resolve_cursor(a)
    seen = load_cursor(cursor)
    last_event_at = None
    while True:
        items = asks(a.dir)
        lines = list(new_events(items, seen, a.all))
        if lines:
            for line in lines:
                print(line, flush=True)
            save_cursor(cursor, seen)
            last_event_at = time.monotonic()
        elif cursor and not os.path.exists(cursor):
            save_cursor(cursor, seen)

        open_count = sum(1 for k in items if k.get("state") == "open")

        if wait_all:
            if is_urgent(lines) or (items and open_count == 0):
                print(status_line(items), flush=True)
                return
        elif once and last_event_at is not None:
            if is_urgent(lines) or open_count == 0 or settle <= 0:
                return
            if time.monotonic() - last_event_at >= settle:
                return

        time.sleep(a.interval)


def do_reply(a):
    change(a.dir, a.id, lambda k: k.setdefault("thread", []).append({"who": "me", "at": now(), "text": " ".join(a.text)}))


def do_done(a):
    def fn(k):
        if a.choice and a.choice not in [o[0] for o in k["options"]]:
            raise ValueError(f"--choice {a.choice} is not an option of {a.id}")
        k.update(state="done", outcome=" ".join(a.text), closed=now())
        if a.choice:
            k["choice"] = a.choice
    change(a.dir, a.id, fn)


def do_list(a):
    for k in asks(a.dir):
        print(f"{k['id']:<14} {k['state']:<9} {k.get('choice') or '-':<9} {k['title'][:100]}")


def do_status(a):
    items = asks(a.dir)
    print(status_line(items))
    for k in items:
        notes = pending_notes(k)
        if k.get("state") in ("open", "discuss") or notes:
            tag = f" ({notes} unanswered note{'s' if notes != 1 else ''})" if notes else ""
            print(f"  {k['id']:<14} {k['state']:<9} {k['title'][:90]}{tag}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    p = {m: sub.add_parser(m) for m in ("add", "serve", "events", "reply", "done", "list", "status")}
    for x in p.values():
        x.add_argument("--dir", required=True, help="the directory of the asks")
        x.add_argument("--allow-tracked", action="store_true",
                       help="allow a directory inside a git repo even if not gitignored")
    for m in ("add", "reply", "done"):
        p[m].add_argument("--id", required=True)
    p["add"].add_argument("--title", required=True, help="the question")
    p["add"].add_argument("--body", help="Markdown file: the facts, the options, the recommendation")
    p["add"].add_argument("--option", action="append", default=[], type=option, metavar="KEY=LABEL=EFFECT",
                          help="one tray. Repeat it for each tray (default: the four trays of a bug)")
    p["add"].add_argument("--pick", metavar="KEY", help="the option that the agent recommends")
    p["add"].add_argument("--commit", help="the page can show this commit")
    p["add"].add_argument("--repo", help="the repository of --commit (default: the --repo of serve)")
    p["add"].add_argument("--report", help="the page can show this Markdown file")
    p["add"].add_argument("--patch", help="the page can show this diff file")
    p["add"].add_argument("--again", action="store_true", help="open an ask again, with its notes")
    p["serve"].add_argument("--repo", default=".")
    p["serve"].add_argument("--port", type=int, default=8765)
    p["serve"].add_argument("--title", default="", help="browser tab and header title (default: repo directory name)")
    p["serve"].add_argument("--agent-name", default="Agent", help="the name of the agent on the page")
    p["serve"].add_argument("--no-open", action="store_true", help="do not open the browser")
    p["events"].add_argument("--all", action="store_true", help="also print the old notes and answers")
    p["events"].add_argument("--once", action="store_true", help="exit as soon as one or more new events arrive")
    p["events"].add_argument("--wait-all", action="store_true",
                             help="wait until no asks remain open, exiting immediately on any NOTE or DISCUSS")
    p["events"].add_argument("--settle", type=float, default=0.0, metavar="SEC",
                             help="coalesce consecutive answers for SEC quiet seconds (implies --once; 0s wait on NOTE/DISCUSS or open=0)")
    p["events"].add_argument("--cursor", help="JSON file storing seen event state (default with --once/--wait-all: DIR/events.cursor)")
    p["events"].add_argument("--no-cursor", action="store_true", help="do not read or write a cursor file")
    p["events"].add_argument("--interval", type=float, default=1.0, help="poll interval in seconds (default: 1.0)")
    p["done"].add_argument("--choice", metavar="KEY", help="record this option as the ruling")
    for m in ("reply", "done"):
        p[m].add_argument("text", nargs="+")
    a = ap.parse_args(argv)
    a.dir = os.path.realpath(a.dir)
    if a.mode in ("add", "serve") or not os.path.exists(a.dir):
        gitguard.require_private(a.dir, "asks directory", "local/asks", allow_tracked=a.allow_tracked)
    os.makedirs(a.dir, exist_ok=True)
    try:
        {"add": do_add, "serve": do_serve, "events": do_events, "reply": do_reply,
         "done": do_done, "list": do_list, "status": do_status}[a.mode](a)
    except ValueError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
