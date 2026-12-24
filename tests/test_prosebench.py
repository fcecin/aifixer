"""Offline tests for tools/prosebench (workbench HTTP/SSE/CLI + O(1) STT worker)."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shlex
import struct
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
PROSEBENCH = ROOT / "tools" / "prosebench" / "prosebench.py"
STT_WORKER = ROOT / "tools" / "prosebench" / "stt_worker.py"


def run_cli(*args: str, cwd: Path | None = None, timeout: float = 15.0) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(PROSEBENCH), *args],
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def http_req(url: str, *, method: str = "GET", headers: dict | None = None, body: dict | None = None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    with urllib.request.urlopen(req, timeout=5) as resp:
        return resp.status, resp.headers, resp.read().decode("utf-8")


class ProsebenchUnitTest(unittest.TestCase):
    def test_inline_word_diff_and_gitguard(self) -> None:
        sys.path.insert(0, str(PROSEBENCH.parent))
        import prosebench as pb  # noqa: E402

        ops = pb.inline_word_diff("The cat quietly slept.", "The cat slept hard.")
        tags = [(o["op"], o["text"]) for o in ops]
        self.assertIn(("del", "quietly"), tags)
        self.assertIn(("ins", "hard."), tags)

        import stt_worker as sw  # noqa: E402
        self.assertEqual(sw.clean_stream_case("SO I'M NOT SURE I LIKE IT"), "So I'm not sure I like it")
        self.assertEqual(sw.clean_stream_case("Already Mixed Case"), "Already Mixed Case")

        # Deterministic Prose X-Ray catches close word echoes, long sentences, clichés,
        # spelled-out technical numbers, binary antitheses, and standalone mic-drop closers.
        sample = (
            "## Part One\n\n"
            "The system quietly monitors the system seam in twenty-four-byte chunks. "
            "It wasn't a hardware bug; it was a cultural bug.\n\n"
            "Silence never scales.\n\n"
            "## Part Two\n\n"
            + " ".join(["word"] * 34) + ".\n"
        )
        xr = pb.xray_text(sample, echo_window=10, long_sentence=32)
        self.assertTrue(any(e["word"] == "system" for e in xr["echoes"]))
        self.assertTrue(any(c["phrase"] == "quietly" for c in xr["cliches"]))
        self.assertTrue(any(c["phrase"] == "seam" for c in xr["cliches"]))
        self.assertTrue(any("twenty-four-byte" in s["match"] for s in xr["spelled_tech_numbers"]))
        self.assertGreaterEqual(len(xr["antitheses"]), 1)
        self.assertEqual(len(xr["section_closers"]), 1)
        self.assertEqual(xr["section_closers"][0]["text"], "Silence never scales.")
        self.assertEqual(len(xr["long_sentences"]), 1)

        # Tracked git directory must be refused without --allow-tracked.
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            tracked = repo / "work"
            tracked.mkdir()
            r = run_cli("propose", "--dir", str(tracked), "--id", "p1", "--title", "T", "--before", "a", "--after", "b")
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("not gitignored", r.stderr.lower())

            # Gitignored local/ directory is accepted.
            (repo / ".gitignore").write_text("local/\n", encoding="utf-8")
            ignored = repo / "local" / "prosebench"
            r2 = run_cli("propose", "--dir", str(ignored), "--id", "p1", "--title", "T", "--before", "a", "--after", "b")
            self.assertEqual(r2.returncode, 0, r2.stderr)

    def test_live_server_decisions_instructions_taste_and_security(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "bench"
            d.mkdir()
            srv = subprocess.Popen(
                [
                    sys.executable,
                    str(PROSEBENCH),
                    "serve",
                    "--dir", str(d),
                    "--port", "0",
                    "--title", "essay-test",
                    "--no-open",
                    "--mock-stt",
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            try:
                assert srv.stdout is not None
                url = srv.stdout.readline().strip()
                self.assertTrue(url.startswith("http://127.0.0.1:"), f"bad url: {url!r}")

                # Propose one meso edit with context and an extra variant.
                r = run_cli(
                    "propose", "--dir", str(d), "--id", "m1", "--scale", "meso",
                    "--title", "Sharpen verb",
                    "--context-before", "Before context.",
                    "--before", "It was quietly failing.",
                    "--after", "It failed without a log line.",
                    "--context-after", "After context.",
                    "--variant", "alt=Shorter=It failed silently.",
                    "--rationale", "Cut weak adverb.",
                )
                self.assertEqual(r.returncode, 0, r.stderr)
                # Standalone Markdown ticket must also be written under tickets/<id>.md.
                ticket_md = d / "tickets" / "m1.md"
                self.assertTrue(ticket_md.is_file(), "expected tickets/m1.md")
                ticket_text = ticket_md.read_text(encoding="utf-8")
                self.assertIn("Sharpen verb", ticket_text)
                self.assertIn("It failed without a log line.", ticket_text)

                # GET / returns HTML with strict CSP; GET /api/state returns proposal + inline diff.
                code, hdrs, page = http_req(url)
                self.assertEqual(code, 200)
                self.assertIn("default-src 'none'", hdrs.get("Content-Security-Policy", ""))
                self.assertIn("PROSEBENCH", page)

                code, _, raw_state = http_req(url + "api/state")
                self.assertEqual(code, 200)
                st = json.loads(raw_state)
                self.assertEqual(st["title"], "essay-test")
                self.assertEqual(len(st["proposals"]), 1)
                self.assertEqual(st["proposals"][0]["id"], "m1")
                self.assertTrue(any(o["op"] == "ins" for o in st["proposals"][0]["diff"]))

                # POST without X-Prosebench header must be rejected (CSRF guard).
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    http_req(
                        url + "api/decide",
                        method="POST",
                        headers={"Content-Type": "application/json"},
                        body={"id": "m1", "choice": "accept", "note": "nice"},
                    )
                self.assertEqual(ctx.exception.code, 403)

                # Foreign Host header must be rejected.
                with self.assertRaises(urllib.error.HTTPError) as ctx2:
                    http_req(url + "api/state", headers={"Host": "evil.example:8775"})
                self.assertEqual(ctx2.exception.code, 403)

                # Start events --once --cursor in background and submit a voice decision.
                cursor = d / "events.cursor"
                ev_proc = subprocess.Popen(
                    [
                        sys.executable, str(PROSEBENCH), "events",
                        "--dir", str(d), "--once", "--cursor", str(cursor), "--interval", "0.1",
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                code, _, _ = http_req(
                    url + "api/decide",
                    method="POST",
                    headers={"Content-Type": "application/json", "X-Prosebench": "1"},
                    body={"id": "m1", "choice": "accept", "note": "Hits harder and kills quietly"},
                )
                self.assertEqual(code, 200)
                out, err = ev_proc.communicate(timeout=5)
                self.assertEqual(ev_proc.returncode, 0, err)
                self.assertIn("DECIDE m1 = accept | Hits harder and kills quietly", out)

                # Taste ledger + done + global voice instruction flow.
                self.assertEqual(run_cli("taste", "--dir", str(d), "--add", "Ban the word quietly.").returncode, 0)
                self.assertEqual(run_cli("done", "--dir", str(d), "--id", "m1", "Applied.").returncode, 0)

                ev_proc2 = subprocess.Popen(
                    [
                        sys.executable, str(PROSEBENCH), "events",
                        "--dir", str(d), "--once", "--cursor", str(cursor), "--interval", "0.1",
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                code, _, _ = http_req(
                    url + "api/instruct",
                    method="POST",
                    headers={"Content-Type": "application/json", "X-Prosebench": "1"},
                    body={"id": "global", "text": "Skip chapter 1 and check the ending."},
                )
                self.assertEqual(code, 200)
                out2, err2 = ev_proc2.communicate(timeout=5)
                self.assertEqual(ev_proc2.returncode, 0, err2)
                self.assertIn("INSTRUCT global | Skip chapter 1 and check the ending.", out2)
                # Previously seen DECIDE m1 must NOT repeat thanks to cursor!
                self.assertNotIn("DECIDE m1", out2)

                self.assertEqual(run_cli("reply", "--dir", str(d), "--id", "global", "Jumped to ending.").returncode, 0)
                _, _, final_raw = http_req(url + "api/state")
                final_st = json.loads(final_raw)
                self.assertIn("Ban the word quietly.", final_st["taste"])
                self.assertEqual(final_st["proposals"][0]["state"], "done")
                self.assertEqual(final_st["inbox"][-1]["by"], "agent")

                # Reopen a closed item -> moves back to open + emits REOPEN event.
                ev_proc3 = subprocess.Popen(
                    [
                        sys.executable, str(PROSEBENCH), "events",
                        "--dir", str(d), "--once", "--cursor", str(cursor), "--interval", "0.1",
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                code, _, reopen_raw = http_req(
                    url + "api/reopen",
                    method="POST",
                    headers={"Content-Type": "application/json", "X-Prosebench": "1"},
                    body={"id": "m1"},
                )
                self.assertEqual(code, 200)
                reopened = json.loads(reopen_raw)["proposal"]
                self.assertEqual(reopened["state"], "open")
                self.assertIsNone(reopened["choice"])
                out3, err3 = ev_proc3.communicate(timeout=5)
                self.assertEqual(ev_proc3.returncode, 0, err3)
                self.assertIn("REOPEN m1", out3)

                # Decide again with empty note -> still logs a thread entry + emits a new DECIDE event.
                ev_proc4 = subprocess.Popen(
                    [
                        sys.executable, str(PROSEBENCH), "events",
                        "--dir", str(d), "--once", "--cursor", str(cursor), "--interval", "0.1",
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                code, _, dec2_raw = http_req(
                    url + "api/decide",
                    method="POST",
                    headers={"Content-Type": "application/json", "X-Prosebench": "1"},
                    body={"id": "m1", "choice": "alt", "note": ""},
                )
                self.assertEqual(code, 200)
                dec2 = json.loads(dec2_raw)["proposal"]
                self.assertEqual(dec2["thread"][-1]["kind"], "decide")
                self.assertIn("alt", dec2["thread"][-1]["text"])
                out4, err4 = ev_proc4.communicate(timeout=5)
                self.assertEqual(ev_proc4.returncode, 0, err4)
                self.assertIn("DECIDE m1 = alt |", out4)

                # Human files a new item with a highlighted quote -> creates h-001 + NEW event.
                ev_proc5 = subprocess.Popen(
                    [
                        sys.executable, str(PROSEBENCH), "events",
                        "--dir", str(d), "--once", "--cursor", str(cursor), "--interval", "0.1",
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                code, _, new_raw = http_req(
                    url + "api/new",
                    method="POST",
                    headers={"Content-Type": "application/json", "X-Prosebench": "1"},
                    body={"quote": "The old phrase.", "text": "Tighten this opening."},
                )
                self.assertEqual(code, 200)
                created = json.loads(new_raw)["proposal"]
                self.assertEqual(created["id"], "h-001")
                self.assertEqual(created["origin"], "human")
                self.assertTrue((d / "tickets" / "h-001.md").is_file())
                out5, err5 = ev_proc5.communicate(timeout=5)
                self.assertEqual(ev_proc5.returncode, 0, err5)
                self.assertIn("NEW h-001 | quote=The old phrase. | Tighten this opening.", out5)

                # Double /api/voice/start (e.g. rapid F2 repeat) must NEVER deadlock!
                c_s1, _, _ = http_req(
                    url + "api/voice/start",
                    method="POST",
                    headers={"Content-Type": "application/json", "X-Prosebench": "1"},
                    body={},
                )
                c_s2, _, _ = http_req(
                    url + "api/voice/start",
                    method="POST",
                    headers={"Content-Type": "application/json", "X-Prosebench": "1"},
                    body={},
                )
                self.assertEqual(c_s1, 200)
                self.assertEqual(c_s2, 200)
                # Mock worker must normalize ready -> listening and stop -> idle.
                v_state = ""
                for _ in range(30):
                    c_st, _, st_body = http_req(url + "api/state")
                    self.assertEqual(c_st, 200)
                    v_state = json.loads(st_body)["voice"]["state"]
                    if v_state == "listening":
                        break
                    time.sleep(0.05)
                self.assertEqual(v_state, "listening")
                c_stop, _, stop_body = http_req(
                    url + "api/voice/stop",
                    method="POST",
                    headers={"Content-Type": "application/json", "X-Prosebench": "1"},
                    body={},
                )
                self.assertEqual(c_stop, 200)
                self.assertEqual(json.loads(stop_body)["voice"]["state"], "idle")

                # Agent upgrades human-filed h-001 with --again -> preserves origin & thread.
                up = run_cli(
                    "propose", "--dir", str(d), "--id", "h-001", "--scale", "micro",
                    "--title", "Tighten opening", "--before", "The old phrase.",
                    "--after", "The sharp phrase.", "--again",
                )
                self.assertEqual(up.returncode, 0, up.stderr)
                _, _, st_after_raw = http_req(url + "api/state")
                st_after = json.loads(st_after_raw)
                h1 = [p for p in st_after["proposals"] if p["id"] == "h-001"][0]
                self.assertEqual(h1["origin"], "human")
                self.assertEqual(h1["after"], "The sharp phrase.")
                self.assertGreaterEqual(len(h1["thread"]), 1)
            finally:
                srv.terminate()
                try:
                    srv.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    srv.kill()

    def test_preview_serves_html_assets_markdown_and_blocks_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            d = root / "bench"
            d.mkdir()
            pub = root / "pub"
            (pub / "images").mkdir(parents=True)
            html_file = pub / "draft.html"
            html_file.write_text("<html><body><h1>Draft Title</h1><img src='images/a.png'></body></html>", encoding="utf-8")
            (pub / "images" / "a.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            secret = root / "secret.txt"
            secret.write_text("top-secret", encoding="utf-8")

            srv = subprocess.Popen(
                [
                    sys.executable, str(PROSEBENCH), "serve",
                    "--dir", str(d), "--port", "0", "--preview", str(html_file),
                    "--no-open", "--mock-stt",
                ],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            try:
                assert srv.stdout is not None
                url = srv.stdout.readline().strip()
                code, _, st_raw = http_req(url + "api/state")
                self.assertEqual(code, 200)
                pv = json.loads(st_raw)["preview"]
                self.assertTrue(pv["enabled"])
                self.assertEqual(pv["url"], "/preview/draft.html")
                mtime1 = pv["mtime"]

                # Preview HTML + sibling asset load cleanly.
                c1, h1, body1 = http_req(url + "preview/draft.html")
                self.assertEqual(c1, 200)
                self.assertIn("Draft Title", body1)
                self.assertIn("frame-ancestors 'self'", h1.get("Content-Security-Policy", ""))

                req = urllib.request.Request(url + "preview/images/a.png")
                with urllib.request.urlopen(req, timeout=5) as resp:
                    self.assertEqual(resp.status, 200)
                    self.assertEqual(resp.read()[:4], b"\x89PNG")

                # Path traversal outside preview dir MUST be rejected with 403.
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    http_req(url + "preview/%2e%2e/secret.txt")
                self.assertEqual(ctx.exception.code, 403)

                # Rewriting the preview file bumps mtime in /api/state for auto-reload.
                time.sleep(0.02)
                html_file.write_text("<html><body><h1>Updated Title</h1></body></html>", encoding="utf-8")
                _, _, st_raw2 = http_req(url + "api/state")
                self.assertNotEqual(json.loads(st_raw2)["preview"]["mtime"], mtime1)
            finally:
                srv.terminate()
                try:
                    srv.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    srv.kill()

            # Markdown preview renders clean HTML on the fly.
            md_file = pub / "essay.md"
            md_file.write_text("# My Essay\n\nA *sharp* paragraph.\n", encoding="utf-8")
            srv2 = subprocess.Popen(
                [
                    sys.executable, str(PROSEBENCH), "serve",
                    "--dir", str(d), "--port", "0", "--preview", str(md_file),
                    "--no-open", "--mock-stt",
                ],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            try:
                assert srv2.stdout is not None
                url2 = srv2.stdout.readline().strip()
                c2, _, body2 = http_req(url2 + "preview/essay.md")
                self.assertEqual(c2, 200)
                self.assertIn("<h1>My Essay</h1>", body2)
                self.assertIn("<em>sharp</em>", body2)
            finally:
                srv2.terminate()
                try:
                    srv2.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    srv2.kill()

    def test_stt_worker_enforces_stateless_bounded_o1_chunks(self) -> None:
        """Verify continuous rambling audio is sliced into bounded <= max_chunk_sec chunks
        and never accumulates into growing buffers."""
        with tempfile.TemporaryDirectory() as td:
            pcm_path = Path(td) / "ramble.pcm"
            sr = 16000
            # Synthesize: 0.3s quiet + 7.2s continuous loud speech + 0.8s pause + 1.8s speech + 0.6s quiet.
            # With max_chunk_sec=3.0 and hang_ms=400, the 7.2s continuous ramble MUST split into
            # multiple bounded chunks (each <= ~3.05s), followed by a separate chunk after the pause.
            quiet = struct.pack("<h", 0) * int(sr * 0.3)
            loud_sample = struct.pack("<h", 4000)
            long_ramble = loud_sample * int(sr * 7.2)
            pause = struct.pack("<h", 0) * int(sr * 0.8)
            short_utterance = loud_sample * int(sr * 1.8)
            tail = struct.pack("<h", 0) * int(sr * 0.6)
            pcm_path.write_bytes(quiet + long_ramble + pause + short_utterance + tail)

            cap_cmd = f"cat {shlex.quote(str(pcm_path))}"
            r = subprocess.run(
                [
                    sys.executable,
                    str(STT_WORKER),
                    "--mock-decoder",
                    "--energy-threshold", "500",
                    "--max-chunk-sec", "3.0",
                    "--hang-ms", "400",
                    "--capture-cmd", cap_cmd,
                ],
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            records = [json.loads(line) for line in r.stdout.splitlines() if line.strip()]
            chunks = [rec for rec in records if rec.get("type") == "chunk"]
            # Must produce at least 3 chunks (2-3 from the 7.2s continuous ramble + 1 from the 1.8s utterance)
            self.assertGreaterEqual(len(chunks), 3, f"expected >=3 bounded chunks, got {chunks}")
            for ch in chunks:
                # Hard O(1) ceiling guarantee: no chunk ever accumulates beyond max_chunk_sec (+tiny frame rounding)
                self.assertLessEqual(
                    ch["audio_sec"],
                    3.15,
                    f"chunk exceeded O(1) max_chunk_sec cap: {ch}",
                )


if __name__ == "__main__":
    unittest.main()
