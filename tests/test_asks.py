"""Offline tests for `tools/asks/asks.py`. No test opens a browser."""

from __future__ import annotations

import http.client
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock

from support import ROOT, TOOLS, Result, ToolTestCase, git, run_main

import asks  # `support` puts its directory in sys.path

SCRIPT = TOOLS / "asks" / "asks.py"
BUG_KEYS = ["fixed", "notabug", "wontfix", "deferred"]


class AsksTestCase(ToolTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.repo = self.make_repo(ignore="local/\n")
        self.dir = self.repo / "local" / "asks"

    def tool(self, mode: str, *args) -> Result:
        return run_main(asks.main, mode, "--dir", self.dir, *args)

    def add(self, i: str = "A1", *flags) -> dict:
        r = self.tool("add", "--id", i, "--title", f"Ask {i}", *flags)
        self.assertEqual(r.code, 0, r.err)
        return self.ask(i)

    def ask(self, i: str = "A1") -> dict:
        return asks.load(self.dir / f"{i}.json")

    def write(self, name: str, text: str) -> Path:
        path = self.tmp / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path


class GuardTest(AsksTestCase):
    """An ask has private text, so it must not be in a place that git tracks."""

    def setUp(self) -> None:
        super().setUp()
        # These two do not come back, so a guard that fails must not let them start.
        self.serve = self.enter(mock.patch.object(asks, "do_serve"))
        self.enter(mock.patch.object(asks, "do_events"))

    def test_refuses_a_directory_that_is_not_ignored_and_makes_nothing(self) -> None:
        self.dir = self.repo / "asks"
        for args in (["add", "--id", "A1", "--title", "x"], ["serve", "--port", "0", "--no-open"],
                     ["list"], ["status"], ["events"]):
            with self.subTest(mode=args[0]):
                r = self.tool(*args)
                self.assertEqual(r.code, 1)
                for text in ("not gitignored", "local/asks", "--allow-tracked"):
                    self.assertIn(text, r.err)
                self.assertFalse(self.dir.exists())

    def test_serve_and_add_refuse_a_directory_that_git_tracks_now(self) -> None:
        self.dir = self.repo / "asks"
        self.dir.mkdir()
        self.assertIn("not gitignored", self.tool("serve", "--port", "0", "--no-open").err)
        self.assertIn("not gitignored", self.tool("add", "--id", "A1", "--title", "x").err)
        self.assertEqual(list(self.dir.iterdir()), [])

    def test_allow_tracked_overrides_the_guard(self) -> None:
        self.dir = self.repo / "asks"
        self.add("A1", "--allow-tracked")
        self.assertIn("A1", self.tool("list").out)

    def test_accepts_an_ignored_directory_and_a_directory_outside_a_repository(self) -> None:
        self.add("A1")
        self.assertEqual(git(self.repo, "status", "--porcelain"), "")
        self.dir = self.tmp / "outside"
        self.add("A1")
        self.tool("serve")
        a = self.serve.call_args[0][0]
        self.assertEqual((a.dir, a.port, a.agent_name, a.no_open), (str(self.dir), 8765, "Agent", False))


class QueueTest(AsksTestCase):
    """`add`, `list`, `reply` and `done`."""

    def test_an_ask_has_the_four_trays_of_a_bug(self) -> None:
        a = self.add("A1", "--body", self.write("body.md", "The facts."), "--pick", "wontfix", "--commit", "HEAD")
        self.assertEqual([o[0] for o in a["options"]], BUG_KEYS)
        self.assertEqual((a["state"], a["pick"], a["body"], a["choice"]), ("open", "wontfix", "The facts.", None))

    def test_custom_options(self) -> None:
        a = self.add("V1", "--option", "minor=1.1.0=No break. x=y", "--option", "major=2.0.0", "--option", "wait", "--pick", "major")
        self.assertEqual(a["options"], [["minor", "1.1.0", "No break. x=y"], ["major", "2.0.0", ""], ["wait", "wait", ""]])
        self.assertEqual(a["pick"], "major")

    def test_add_refuses_bad_values_and_writes_nothing(self) -> None:
        cases = {
            "--pick later is not an option": ["--pick", "later"],
            "occurs two times": ["--option", "a=A", "--option", "a=B"],
            "the KEY is empty": ["--option", "=Label"],
            "--body file not found": ["--body", self.tmp / "none.md"],
            "--report file not found": ["--report", self.tmp / "none.md"],
            "--patch file not found": ["--patch", self.tmp / "none.diff"],
        }
        for text, flags in cases.items():
            with self.subTest(text):
                self.assertIn(text, self.tool("add", "--id", "A1", "--title", "x", *flags).err)
        for i in ("../x", "a/b", ".x", "", "x" * 82):
            with self.subTest(id=i):
                self.assertIn("bad id", self.tool("add", "--id", i, "--title", "x").err)
        self.assertEqual(self.tool("list").out, "")

    def test_again_opens_an_ask_with_its_notes_and_its_place(self) -> None:
        first = self.add("A1")
        self.add("A2")
        self.tool("reply", "--id", "A1", "a", "reply")
        self.tool("done", "--id", "A1", "--choice", "fixed", "Done.")
        self.assertIn("use --again", self.tool("add", "--id", "A1", "--title", "x").err)
        self.assertEqual(self.tool("add", "--id", "A1", "--title", "New facts", "--again").code, 0)
        a = self.ask("A1")
        self.assertEqual((a["state"], a["title"], a["choice"], a["outcome"], a["order"]), ("open", "New facts", None, "", first["order"]))
        self.assertEqual([t["text"] for t in a["thread"]], ["a reply"])

    def test_list_reply_and_done(self) -> None:
        self.add("B2")
        self.add("A1")
        self.assertEqual(self.tool("reply", "--id", "A1", "Because", "of", "x.").code, 0)
        self.assertEqual([(t["who"], t["text"]) for t in self.ask("A1")["thread"]], [("me", "Because of x.")])
        self.assertEqual(self.tool("done", "--id", "A1", "--choice", "notabug", "I", "removed", "it.").code, 0)
        self.assertEqual((self.ask("A1")["state"], self.ask("A1")["outcome"]), ("done", "I removed it."))
        rows = [line.split(None, 3) for line in self.tool("list").out.splitlines()]
        self.assertEqual(rows, [["B2", "open", "-", "Ask B2"], ["A1", "done", "notabug", "Ask A1"]])

    def test_reply_and_done_need_an_ask_and_a_known_choice(self) -> None:
        self.add("A1")
        for args in (["reply", "--id", "A9", "x"], ["done", "--id", "A9", "x"]):
            r = self.tool(*args)
            self.assertEqual((r.code, r.err), (1, "no ask A9\n"))
        self.assertIn("--choice other is not an option of A1", self.tool("done", "--id", "A1", "--choice", "other", "x").err)
        self.assertEqual(self.ask("A1")["state"], "open")

    def test_other_files_in_the_directory_are_not_asks(self) -> None:
        self.add("A1")
        for name, text in (("half.json", '{"id": '), ("list.json", "[]"), ("other.json", "{}"), ("status.txt", "x")):
            (self.dir / name).write_text(text, encoding="utf-8")
        self.assertEqual([a["id"] for a in asks.asks(str(self.dir))], ["A1"])

    @unittest.skipUnless(asks.fcntl, "Windows has no fcntl")
    def test_a_change_waits_for_the_other_processes(self) -> None:
        # `reply` runs in its own process while the server saves a ruling. No change must be lost.
        self.add("A1")
        thread = threading.Thread(target=asks.change, args=(str(self.dir), "A1", lambda a: a.update(note="mine")))
        with (self.dir / ".lock").open("a", encoding="utf-8") as f:
            asks.fcntl.flock(f, asks.fcntl.LOCK_EX)
            thread.start()
            thread.join(0.2)
            self.assertTrue(thread.is_alive())
            asks.save(str(self.dir / "A1.json"), {**self.ask("A1"), "outcome": "theirs"})
        thread.join(10)
        self.assertEqual((self.ask("A1")["note"], self.ask("A1")["outcome"]), ("mine", "theirs"))


class ServerTest(AsksTestCase):
    """The live page, on a free port of 127.0.0.1."""

    def setUp(self) -> None:
        super().setUp()
        self.dir.mkdir(parents=True)
        self.server = asks.make_server(str(self.dir), str(self.repo), 0, "Robo")
        thread = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01})
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def request(self, method: str, path: str, body=None, **headers) -> tuple[int, dict, bytes]:
        c = http.client.HTTPConnection("127.0.0.1", self.server.server_address[1], timeout=10)
        try:
            c.request(method, path, body, {k.replace("_", "-"): v for k, v in headers.items()})
            r = c.getresponse()
            return r.status, dict(r.getheaders()), r.read()
        finally:
            c.close()

    def get(self, path: str, status: int = 200):
        code, _, data = self.request("GET", path)
        self.assertEqual(code, status, data)
        return json.loads(data)

    def post(self, path: str, status: int = 200, **data) -> dict:
        code, _, reply = self.request("POST", path, json.dumps(data), X_Asks="1")
        self.assertEqual(code, status, reply)
        return json.loads(reply)

    def test_the_page_and_its_files(self) -> None:
        for path, kind, text in (("/", "text/html", b"<title>Asks</title>"), ("/page.css", "text/css", b"{"),
                                 ("/page.js", "text/javascript", b"/api/asks")):
            code, headers, body = self.request("GET", path)
            self.assertEqual((code, headers["Content-Type"]), (200, f"{kind}; charset=utf-8"))
            self.assertIn(text, body)
            self.assertIn("default-src 'none'; script-src 'self'", headers["Content-Security-Policy"])
            self.assertEqual((headers["X-Content-Type-Options"], headers["Cache-Control"]), ("nosniff", "no-store"))
        for path in ("/asks.py", "/../asks.py", "/api", "/api/other"):
            self.assertEqual(self.request("GET", path)[0], 404, path)

    def test_the_server_listens_on_this_machine_only(self) -> None:
        self.assertEqual(self.server.server_address[0], "127.0.0.1")

    def test_api_asks(self) -> None:
        self.add("A1", "--body", self.write("b.md", "The *facts*."))
        self.tool("reply", "--id", "A1", "A reply.")
        v = self.get("/api/asks")
        self.assertEqual((v["agent_name"], v["status"], [a["id"] for a in v["asks"]]), ("Robo", "", ["A1"]))
        self.assertEqual(v["title"], self.repo.name)
        self.assertTrue(v["repo"].endswith(self.repo.name))
        self.assertIn("facts", v["asks"][0]["body_html"])
        self.assertIn("A reply.", v["asks"][0]["thread"][0]["html"])
        (self.dir / "status.txt").write_text("Two of nine are done.\n", encoding="utf-8")
        self.assertEqual(self.get("/api/asks")["status"], "Two of nine are done.")

    def test_answer_note_and_undo(self) -> None:
        self.add("A1")
        self.assertEqual(self.post("/api/answer", id="A1", choice="wontfix", note=" not now \n"), {"ok": True, "state": "answered"})
        a = self.ask()
        self.assertEqual((a["state"], a["choice"], a["note"], bool(a["answered"])), ("answered", "wontfix", "not now", True))
        self.assertEqual(self.post("/api/note", id="A1", note="Why?")["state"], "answered")
        self.assertEqual([(t["who"], t["text"]) for t in self.ask()["thread"]], [("you", "Why?")])
        self.assertEqual(self.post("/api/undo", id="A1")["state"], "open")
        a = self.ask()
        self.assertEqual((a["state"], a["choice"], a["note"], a["answered"], len(a["thread"])), ("open", None, "", None, 1))
        self.assertEqual(self.post("/api/undo", id="A1")["state"], "open")  # two clicks
        self.assertEqual(self.post("/api/discuss", id="A1", note="talk in terminal"), {"ok": True, "state": "discuss"})
        a = self.ask()
        self.assertEqual((a["state"], a["choice"], a["note"], bool(a["answered"])), ("discuss", "discuss", "talk in terminal", True))
        self.assertEqual(self.post("/api/undo", id="A1")["state"], "open")

    def test_an_answer_can_use_a_custom_option(self) -> None:
        self.add("V1", "--option", "minor=1.1.0", "--option", "major=2.0.0")
        self.assertIn("unknown choice", self.post("/api/answer", 400, id="V1", choice="fixed")["error"])
        self.post("/api/answer", id="V1", choice="major")
        self.assertEqual(self.ask("V1")["choice"], "major")

    def test_an_ask_that_is_done_takes_only_notes(self) -> None:
        self.add("A1")
        self.tool("done", "--id", "A1", "--choice", "fixed", "Done.")
        for path in ("/api/answer", "/api/discuss", "/api/undo"):
            self.assertIn("already carried this one out", self.post(path, 400, id="A1", choice="fixed")["error"])
        self.post("/api/note", id="A1", note="One more thing.")
        self.assertEqual((self.ask()["state"], len(self.ask()["thread"])), ("done", 1))

    def test_other_sites_and_other_hosts_get_403(self) -> None:
        self.add("A1")
        body = json.dumps({"id": "A1", "choice": "fixed"})
        for headers in ({}, {"X_Asks": "0"}, {"X_Asks": "1", "Host": "evil.example"}, {"X_Asks": "1", "Host": "127.0.0.1.evil.example"}):
            with self.subTest(headers):
                self.assertEqual(self.request("POST", "/api/answer", body, **headers)[0], 403)
        for path in ("/", "/api/asks", "/page.js"):
            self.assertEqual(self.request("GET", path, Host="evil.example:8765")[0], 403, path)
        self.assertEqual(self.ask()["state"], "open")
        self.assertEqual(self.request("GET", "/api/asks", Host="localhost:8765")[0], 200)

    def test_a_request_without_a_host_gets_403(self) -> None:
        with socket.create_connection(self.server.server_address, timeout=10) as s:
            s.sendall(b"GET /api/asks HTTP/1.0\r\n\r\n")
            self.assertIn(b" 403 ", s.makefile("rb").readline())

    def test_bad_requests_get_400(self) -> None:
        self.add("A1")
        for path, data in (("/api/answer", {"id": "A1"}), ("/api/answer", {"choice": "fixed"}), ("/api/note", {"id": "A1", "note": " "}),
                           ("/api/note", {"id": "A9", "note": "x"}), ("/api/note", {"id": "../A1", "note": "x"}), ("/api/other", {"id": "A1"})):
            with self.subTest(path=path, data=data):
                self.assertTrue(self.post(path, 400, **data)["error"])
        for body in ("", "not json", "[]", '"text"', "null"):
            with self.subTest(body=body):
                self.assertEqual(self.request("POST", "/api/note", body, X_Asks="1")[0], 400)
        self.assertEqual(self.request("POST", "/api/note", X_Asks="1", Content_Length="-1")[0], 400)
        self.assertEqual((self.ask()["state"], self.ask()["thread"]), ("open", []))

    def test_the_diff_of_a_commit(self) -> None:
        (self.repo / "tests").mkdir()
        (self.repo / "tests" / "t.txt").write_text("t\n", encoding="utf-8")
        (self.repo / "z.sql").write_text("-- old\nkeep\n", encoding="utf-8")
        self.commit(self.repo, "two")
        (self.repo / "tests" / "t.txt").write_text("t2\n", encoding="utf-8")
        (self.repo / "z.sql").write_text("++ new\nkeep\n", encoding="utf-8")
        self.add("A1", "--commit", self.commit(self.repo, "three"))
        code, tests = self.get("/api/diff?id=A1")
        self.assertEqual((code["name"], code["add"], code["del"]), ("z.sql", 1, 1))
        # These two lines look like the header of a file, but they are the change.
        self.assertEqual(code["lines"], ["@@ -1,2 +1,2 @@", "--- old", "+++ new", " keep"])
        self.assertEqual(tests["name"], "tests/t.txt")

    def test_the_diff_of_a_merge_and_of_a_patch_file(self) -> None:
        git(self.repo, "checkout", "-q", "-b", "side")
        (self.repo / "side.txt").write_text("s\n", encoding="utf-8")
        self.commit(self.repo, "side")
        git(self.repo, "checkout", "-q", "main")
        git(self.repo, "merge", "-q", "--no-ff", "-m", "merge", "side")
        self.add("A1", "--commit", "HEAD")
        self.assertEqual([f["name"] for f in self.get("/api/diff?id=A1")], ["side.txt"])
        patch = self.write("x.diff", "diff --git a/p.txt b/p.txt\nindex 1..2\n--- a/p.txt\n+++ b/p.txt\n@@ -1 +1 @@\n-a\n+b\n")
        self.add("A2", "--patch", patch)
        self.assertEqual(self.get("/api/diff?id=A2"), [{"name": "p.txt", "lines": ["@@ -1 +1 @@", "-a", "+b"], "add": 1, "del": 1}])

    def test_the_repository_of_an_ask_comes_before_the_one_of_the_server(self) -> None:
        other = self.make_repo("other")
        (other / "other.txt").write_text("o\n", encoding="utf-8")
        self.commit(other, "two")
        self.add("A1", "--commit", "HEAD", "--repo", other)
        self.assertEqual([f["name"] for f in self.get("/api/diff?id=A1")], ["other.txt"])

    def test_a_diff_that_cannot_be_shown_is_an_error_with_a_reason(self) -> None:
        self.add("A1", "--commit", "0123abc")
        self.assertIn("0123abc", self.get("/api/diff?id=A1", 404)["error"])
        self.add("A2")
        self.assertEqual(self.get("/api/diff?id=A2", 404), {"error": "The change is empty."})
        self.assertTrue(self.get("/api/diff?id=A9", 404)["error"])

    def test_the_report_and_its_new_place(self) -> None:
        report = self.write("queue/new/A01-01-x.md", "The report.")
        self.add("A1", "--report", report)
        self.assertIn("The report.", self.get("/api/report?id=A1")["html"])
        (self.tmp / "queue" / "fixed").mkdir()
        moved = report.rename(self.tmp / "queue" / "fixed" / report.name)
        self.assertIn("The report.", self.get("/api/report?id=A1")["html"])
        moved.unlink()
        self.assertEqual(self.get("/api/report?id=A1")["html"], "<p>This ask has no report.</p>")

    @unittest.skipUnless(shutil.which("node"), "the script of the page needs node")
    def test_the_script_of_the_page(self) -> None:
        self.add("A1", "--commit", "HEAD")
        self.tool("reply", "--id", "A1", "A reply.")
        r = subprocess.run(["node", str(ROOT / "tests" / "page_check.mjs"), self.server.url, str(TOOLS / "asks" / "page.js"),
                            str(self.dir)], capture_output=True, text=True, timeout=30)
        if r.returncode == 77:
            self.skipTest("node is older than 18")
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_a_port_that_is_in_use_gives_a_free_port(self) -> None:
        port = self.server.server_address[1]
        servers = [self.server]
        for idx in range(5):
            srv = asks.make_server(str(self.dir), str(self.repo), port=port, title=f"proj-{idx}")
            self.addCleanup(srv.server_close)
            servers.append(srv)
        ports = [s.server_address[1] for s in servers]
        self.assertEqual(len(set(ports)), len(servers))
        self.assertEqual(servers[1].agent_name, "Agent")
        self.assertEqual(servers[1].page_title, "proj-0")

    def test_custom_title_and_default_title(self) -> None:
        srv = asks.make_server(str(self.dir), str(self.repo), port=0, title="Circuit Relay Train")
        self.addCleanup(srv.server_close)
        self.assertEqual(srv.page_title, "Circuit Relay Train")
        default_srv = asks.make_server(str(self.dir), str(self.repo), port=0)
        self.addCleanup(default_srv.server_close)
        self.assertEqual(default_srv.page_title, self.repo.name)


class MarkdownTest(unittest.TestCase):
    TEXT = 'A `Vec<u8>`, a Vec<u8> and <b id="note">x</b>.\n\n<script>alert(1)</script>\n'

    def check(self, html: str) -> None:
        for tag in ("<b", "<u8", "<script"):
            self.assertNotIn(tag, html)
        self.assertEqual(html.count("Vec&lt;u8&gt;"), 2)

    def test_html_in_the_text_stays_text(self) -> None:
        self.check(asks.markdown(self.TEXT))

    def test_the_text_is_escaped_without_the_markdown_package(self) -> None:
        with mock.patch.dict(sys.modules, markdown=None):
            html = asks.markdown(self.TEXT)
        self.check(html)
        self.assertTrue(html.startswith("<pre>A `Vec"))

    @unittest.skipUnless(importlib.util.find_spec("markdown"), "the optional `markdown` package is not installed")
    def test_the_markdown_package_renders_the_text(self) -> None:
        html = asks.markdown("# T\n\n| a |\n| - |\n| 1 |\n\n```\n<x>\n```\n")
        for tag in ("<h1>T</h1>", "<td>1</td>", "<code>&lt;x&gt;"):
            self.assertIn(tag, html)


class EventsTest(AsksTestCase):
    def events(self, seen: dict, everything: bool = False) -> list[str]:
        return list(asks.new_events(asks.asks(str(self.dir)), seen, everything))

    def change(self, **fields) -> None:
        asks.change(str(self.dir), "A1", lambda a: a.update(fields))

    def note(self, text: str) -> None:
        asks.change(str(self.dir), "A1", lambda a: a["thread"].append({"who": "you", "at": "", "text": text}))

    def test_each_change_is_one_line(self) -> None:
        self.add("A1")
        seen: dict = {}
        self.assertEqual(self.events(seen), [])
        self.note("One\nline.")
        self.note("Two.")
        self.change(state="answered", choice="fixed", answered="t1", note="Now,\nplease.")
        self.assertEqual(self.events(seen), ["NOTE A1: One line.", "NOTE A1: Two.", "ANSWER A1 = fixed: Now, please."])
        self.assertEqual(self.events(seen), [])
        self.change(choice="wontfix", answered="t2", note="")
        self.assertEqual(self.events(seen), ["ANSWER A1 = wontfix"])
        self.change(state="open", choice=None, answered=None)
        self.assertEqual(self.events(seen), ["UNDONE A1"])
        self.change(state="discuss", choice="discuss", answered="t3", note="needs terminal")
        self.assertEqual(self.events(seen), ["DISCUSS A1: needs terminal"])
        self.change(state="open", choice=None, answered=None, note="")
        self.assertEqual(self.events(seen), ["UNDONE A1"])

    def test_events_once_and_cursor_persists_state(self) -> None:
        self.add("A1")
        cursor = self.dir / "events.cursor"
        self.change(state="discuss", choice="discuss", answered="t1", note="bring to terminal")
        r1 = self.tool("events", "--once", "--cursor", cursor, "--interval", "0.05")
        self.assertEqual((r1.code, r1.out.strip()), (0, "DISCUSS A1: bring to terminal"))
        # Cursor saved, so a second run wakes only when a brand-new event arrives.
        def trigger_later() -> None:
            time.sleep(0.15)
            self.change(state="answered", choice="fixed", answered="t2", note="decided")
        t = threading.Thread(target=trigger_later)
        t.start()
        try:
            r2 = self.tool("events", "--once", "--cursor", cursor, "--interval", "0.05")
        finally:
            t.join(5)
        self.assertEqual((r2.code, r2.out.strip()), (0, "ANSWER A1 = fixed: decided"))

    def test_the_first_look_shows_what_nobody_handled_yet(self) -> None:
        self.add("A1")
        self.note("Old.")
        self.tool("reply", "--id", "A1", "An answer.")
        self.note("New.")
        self.change(state="answered", choice="fixed", answered="t1")
        self.assertEqual(self.events({}), ["NOTE A1: New.", "ANSWER A1 = fixed"])
        self.assertEqual(self.events({}, everything=True), ["NOTE A1: Old.", "NOTE A1: New.", "ANSWER A1 = fixed"])
        self.tool("done", "--id", "A1", "Done.")
        self.assertEqual(self.events({}), [])

    def test_a_note_on_an_ask_that_is_done_is_an_event(self) -> None:
        self.add("A1")
        self.tool("done", "--id", "A1", "Done.")
        seen: dict = {}
        self.events(seen)
        self.note("Undo this one.")
        self.assertEqual(self.events(seen), ["NOTE A1: Undo this one."])

    def test_again_is_not_an_undo_of_the_user(self) -> None:
        self.add("A1")
        self.change(state="answered", choice="fixed", answered="t1", asked="t0")
        seen: dict = {}
        self.events(seen)
        self.tool("add", "--id", "A1", "--title", "New facts", "--again")
        self.assertEqual(self.events(seen), [])

    def test_events_once_defaults_to_dir_cursor_and_no_cursor_disables_it(self) -> None:
        self.add("A1")
        self.add("A2")
        self.change(state="answered", choice="fixed", answered="t1")
        r1 = self.tool("events", "--once", "--interval", "0.02")
        self.assertEqual((r1.code, r1.out.strip()), (0, "ANSWER A1 = fixed"))
        self.assertTrue((self.dir / "events.cursor").is_file())

        # Second --once without --cursor uses DIR/events.cursor and waits for A2 instead of replaying A1.
        def answer_a2() -> None:
            time.sleep(0.08)
            asks.change(str(self.dir), "A2", lambda a: a.update(state="answered", choice="wontfix", answered="t2"))

        t = threading.Thread(target=answer_a2)
        t.start()
        try:
            r2 = self.tool("events", "--once", "--interval", "0.02")
        finally:
            t.join(5)
        self.assertEqual((r2.code, r2.out.strip()), (0, "ANSWER A2 = wontfix"))

        # --no-cursor replays unhandled answers without touching a cursor file.
        (self.dir / "events.cursor").unlink()
        r3 = self.tool("events", "--once", "--no-cursor", "--interval", "0.02")
        self.assertEqual(r3.code, 0)
        self.assertEqual(r3.out.splitlines(), ["ANSWER A1 = fixed", "ANSWER A2 = wontfix"])
        self.assertFalse((self.dir / "events.cursor").exists())

    def test_events_settle_coalesces_answers_and_wakes_immediately_on_note_or_open_zero(self) -> None:
        self.add("A1")
        self.add("A2")
        self.add("A3")

        # Coalesces two rapid answers while A3 remains open.
        def click_two() -> None:
            time.sleep(0.04)
            asks.change(str(self.dir), "A1", lambda a: a.update(state="answered", choice="fixed", answered="t1"))
            time.sleep(0.04)
            asks.change(str(self.dir), "A2", lambda a: a.update(state="answered", choice="wontfix", answered="t2"))

        t = threading.Thread(target=click_two)
        t.start()
        try:
            r1 = self.tool("events", "--settle", "0.18", "--interval", "0.02")
        finally:
            t.join(5)
        self.assertEqual(r1.code, 0)
        self.assertEqual(r1.out.splitlines(), ["ANSWER A1 = fixed", "ANSWER A2 = wontfix"])

        # Urgent NOTE bypasses a long --settle wait immediately.
        self.add("A4")
        def answer_then_note() -> None:
            time.sleep(0.04)
            asks.change(str(self.dir), "A3", lambda a: a.update(state="answered", choice="fixed", answered="t3"))
            time.sleep(0.04)
            asks.change(str(self.dir), "A4", lambda a: a["thread"].append({"who": "you", "at": "t4", "text": "clarify?"}))

        t0 = time.monotonic()
        t = threading.Thread(target=answer_then_note)
        t.start()
        try:
            r2 = self.tool("events", "--settle", "5.0", "--interval", "0.02")
        finally:
            t.join(5)
        self.assertLess(time.monotonic() - t0, 2.0)
        self.assertEqual(r2.out.splitlines(), ["ANSWER A3 = fixed", "NOTE A4: clarify?"])

        # Answering the final open card (open == 0) also bypasses --settle immediately.
        def answer_last() -> None:
            time.sleep(0.04)
            asks.change(str(self.dir), "A4", lambda a: a.update(state="answered", choice="fixed", answered="t5"))

        t0 = time.monotonic()
        t = threading.Thread(target=answer_last)
        t.start()
        try:
            r3 = self.tool("events", "--settle", "5.0", "--interval", "0.02")
        finally:
            t.join(5)
        self.assertLess(time.monotonic() - t0, 2.0)
        self.assertEqual(r3.out.splitlines(), ["ANSWER A4 = fixed"])

    def test_events_wait_all_interrupts_on_note_and_discuss_and_exits_on_open_zero(self) -> None:
        self.add("A1")
        self.add("A2")
        self.add("A3")

        # User answers A1 and posts a NOTE on A2 while A3 is still open -> immediate wakeup, never swallowed.
        def answer_and_ask_note() -> None:
            time.sleep(0.04)
            asks.change(str(self.dir), "A1", lambda a: a.update(state="answered", choice="fixed", answered="t1"))
            time.sleep(0.04)
            asks.change(str(self.dir), "A2", lambda a: a["thread"].append({"who": "you", "at": "t2", "text": "what is this?"}))

        t = threading.Thread(target=answer_and_ask_note)
        t.start()
        try:
            r1 = self.tool("events", "--wait-all", "--interval", "0.02")
        finally:
            t.join(5)
        self.assertEqual(r1.code, 0)
        self.assertEqual(r1.out.splitlines(), [
            "ANSWER A1 = fixed",
            "NOTE A2: what is this?",
            "STATUS open=2 answered=1 discuss=0 done=0 pending_notes=1",
        ])

        # Agent replies to A2, re-arms --wait-all; user marks A2 discuss while A3 is still open -> immediate wakeup.
        self.assertEqual(self.tool("reply", "--id", "A2", "Explanation.").code, 0)
        def click_discuss() -> None:
            time.sleep(0.04)
            asks.change(str(self.dir), "A2", lambda a: a.update(state="discuss", choice="discuss", answered="t3", note="talk"))

        t = threading.Thread(target=click_discuss)
        t.start()
        try:
            r2 = self.tool("events", "--wait-all", "--interval", "0.02")
        finally:
            t.join(5)
        self.assertEqual(r2.out.splitlines(), [
            "DISCUSS A2: talk",
            "STATUS open=1 answered=1 discuss=1 done=0 pending_notes=0",
        ])

        # User answers the last open card A3 -> open == 0 -> clean exit with STATUS.
        def answer_a3() -> None:
            time.sleep(0.04)
            asks.change(str(self.dir), "A3", lambda a: a.update(state="answered", choice="wontfix", answered="t4"))

        t = threading.Thread(target=answer_a3)
        t.start()
        try:
            r3 = self.tool("events", "--wait-all", "--interval", "0.02")
        finally:
            t.join(5)
        self.assertEqual(r3.out.splitlines(), [
            "ANSWER A3 = wontfix",
            "STATUS open=0 answered=2 discuss=1 done=0 pending_notes=0",
        ])

        # Calling --wait-all when open is already 0 returns immediately with STATUS instead of hanging.
        r4 = self.tool("events", "--wait-all", "--interval", "0.02")
        self.assertEqual(r4.out.splitlines(), ["STATUS open=0 answered=2 discuss=1 done=0 pending_notes=0"])

    def test_status_reports_counts_open_discuss_and_unanswered_notes(self) -> None:
        self.add("A1")
        self.add("A2")
        self.add("A3")
        asks.change(str(self.dir), "A1", lambda a: a.update(state="answered", choice="fixed", answered="t1"))
        asks.change(str(self.dir), "A2", lambda a: a["thread"].append({"who": "you", "at": "t2", "text": "question"}))
        self.tool("done", "--id", "A3", "--choice", "fixed", "Done.")
        r = self.tool("status")
        self.assertEqual(r.code, 0)
        lines = r.out.splitlines()
        self.assertEqual(lines[0], "STATUS open=1 answered=1 discuss=0 done=1 pending_notes=1")
        self.assertIn("A2", lines[1])
        self.assertIn("1 unanswered note", lines[1])
        self.tool("reply", "--id", "A2", "Answered.")
        r2 = self.tool("status")
        self.assertEqual(r2.out.splitlines()[0], "STATUS open=1 answered=1 discuss=0 done=1 pending_notes=0")
        self.assertNotIn("unanswered note", r2.out)


class PopperTest(AsksTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.dir.mkdir(parents=True)
        self.server = asks.make_server(str(self.dir), port=0)
        self.addCleanup(self.server.server_close)
        self.open = self.enter(mock.patch.object(asks, "open_browser"))
        self.popper = asks.Popper(self.server)

    def opened(self, t: float) -> bool:
        """Whether the browser opens at the time `t`."""
        self.open.reset_mock()
        self.popper.step(t)
        return self.open.called

    def test_the_browser_opens_for_a_new_ask_when_no_page_is_open(self) -> None:
        self.assertFalse(self.opened(1000))
        self.add("A1")
        self.assertTrue(self.opened(1003))
        self.open.assert_called_once_with(self.server.url)
        self.assertFalse(self.opened(1006))  # the same ask

    def test_the_browser_stays_closed_when_a_page_asked_a_moment_ago(self) -> None:
        self.add("A1")
        self.server.seen = 1000.0
        self.assertFalse(self.opened(1000 + asks.PAGE_OPEN))
        self.assertFalse(self.opened(2000))  # the page showed A1
        self.add("A2")
        self.assertTrue(self.opened(2003))

    def test_the_browser_does_not_open_again_and_again(self) -> None:
        self.add("A1")
        self.assertTrue(self.opened(1000))
        self.add("A2")
        self.assertFalse(self.opened(1010))
        self.assertTrue(self.opened(1000 + asks.POP_GAP + 1))

    def test_an_ask_with_a_ruling_does_not_open_the_browser(self) -> None:
        self.add("A1")
        self.tool("done", "--id", "A1", "Done.")
        self.assertFalse(self.opened(1000))


class BrowserTest(unittest.TestCase):
    def open(self, platform: str, installed: bool = True) -> tuple:
        """The command that starts, or the URL that goes to `webbrowser`."""
        with mock.patch.object(sys, "platform", platform), \
                mock.patch.object(asks.shutil, "which", return_value="/bin/x" if installed else None), \
                mock.patch.object(asks.subprocess, "Popen") as popen, \
                mock.patch.object(asks.webbrowser, "open") as web:
            asks.open_browser("http://127.0.0.1:1/")
        self.assertEqual(popen.call_count + web.call_count, 1)
        return tuple(popen.call_args[0][0]) if popen.called else ("webbrowser", *web.call_args[0])

    def test_each_platform_has_its_opener(self) -> None:
        url = "http://127.0.0.1:1/"
        self.assertEqual(self.open("linux"), ("xdg-open", url))
        self.assertEqual(self.open("darwin"), ("open", url))
        self.assertEqual(self.open("win32"), ("webbrowser", url))
        self.assertEqual(self.open("linux", installed=False), ("webbrowser", url))


class ScriptTest(AsksTestCase):
    def test_the_page_has_no_fixed_agent_name(self) -> None:
        script = (TOOLS / "asks" / "page.js").read_text(encoding="utf-8")
        self.assertIn("v.agent_name", script)
        for path in (TOOLS / "asks").glob("page.*"):
            self.assertIsNone(re.search("claude|codex", path.read_text(encoding="utf-8"), re.IGNORECASE), path)

    def test_serve_in_its_own_process(self) -> None:
        self.add("A1")
        (self.tmp / "link.py").symlink_to(SCRIPT)
        with subprocess.Popen([sys.executable, str(self.tmp / "link.py"), "serve", "--dir", str(self.dir), "--port", "0", "--no-open",
                               "--agent-name", "Robo"], cwd=self.tmp, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as p:
            try:
                port = int(re.fullmatch(r"http://127\.0\.0\.1:(\d+)/\n", p.stdout.readline())[1])
                self.assertEqual((self.dir / "url.txt").read_text(encoding="utf-8").strip(), f"http://127.0.0.1:{port}/")
                c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
                c.request("GET", "/api/asks")
                v = json.loads(c.getresponse().read())
                c.close()
            finally:
                p.send_signal(signal.SIGINT)
                _, err = p.communicate(timeout=10)
        self.assertFalse((self.dir / "url.txt").exists())
        self.assertEqual((v["agent_name"], v["asks"][0]["id"], err), ("Robo", "A1", ""))


if __name__ == "__main__":
    unittest.main()
