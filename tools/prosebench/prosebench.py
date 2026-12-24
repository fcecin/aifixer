#!/usr/bin/env python3
"""prosebench — Greedy prose-polishing workbench with O(1) stateless real-time voice.

  prosebench.py serve   --dir D [--repo REPO] [--port 8775] [--title TITLE]
                        [--model small] [--lang LANG] [--cpu-threads N]
                        [--max-chunk-sec 7.5] [--hang-ms 550]
                        [--stt-python PY] [--capture-cmd CMD] [--mock-stt] [--no-open]
  prosebench.py propose --dir D --id ID --scale micro|meso|macro --title TITLE
                        [--before TEXT_OR_@FILE] [--after TEXT_OR_@FILE]
                        [--context-before TEXT_OR_@FILE] [--context-after TEXT_OR_@FILE]
                        [--rationale TEXT_OR_@FILE] [--file PATH] [--location LOC]
                        [--variant KEY=LABEL=TEXT ...] [--pick KEY] [--again]
  prosebench.py events  --dir D [--once] [--cursor FILE] [--interval 0.5]
  prosebench.py done    --dir D --id ID TEXT
  prosebench.py reply   --dir D --id ID_OR_GLOBAL TEXT
  prosebench.py taste   --dir D [--add RULE | --set FILE]
  prosebench.py status  --dir D [TEXT]
  prosebench.py list    --dir D
  prosebench.py xray    FILE [--echo-window 22] [--long-sentence 32] [--json]

Core server uses Python 3 standard library only. Real-time local voice runs in an
isolated `stt_worker.py` child process (using `--stt-python` or `PROSEBENCH_STT_PYTHON`
if `faster_whisper` lives in a separate virtualenv) with stateless bounded chunks so
transcription latency stays strictly O(1) flat no matter how long you ramble.

Refuses git-tracked working directories by default (convention: `<repo>/local/prosebench`).
"""

from __future__ import annotations

import argparse
import contextlib
import difflib
import html
import http.server
import json
import mimetypes
import os
import queue
import re
import socketserver
import subprocess
import sys
import threading
import time
import webbrowser
from urllib.parse import parse_qs, quote, unquote, urlparse

try:
    import fcntl
except ImportError:  # Windows
    fcntl = None

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import gitguard  # noqa: E402

LOCK = threading.RLock()
PAGE_OPEN = 20
POP_GAP = 600
VALID_SCALES = ("micro", "meso", "macro", "note")


def now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def read_arg_text(value: str | None) -> str:
    """Accept literal text, or `@path` to read UTF-8 text from a file."""
    if not value:
        return ""
    if value.startswith("@") and len(value) > 1:
        with open(value[1:], encoding="utf-8") as f:
            return f.read()
    return value


def validate_id(item_id: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,80}", item_id):
        raise ValueError(f"bad id: {item_id!r}")
    return item_id


def proposal_path(d: str, item_id: str) -> str:
    return os.path.join(d, validate_id(item_id) + ".json")


def load_json(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path: str, payload: dict) -> None:
    tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=1, ensure_ascii=False)
    os.replace(tmp, path)


@contextlib.contextmanager
def locked(d: str):
    with LOCK, open(os.path.join(d, ".lock"), "a", encoding="utf-8") as f:
        if fcntl:
            fcntl.flock(f, fcntl.LOCK_EX)
        yield


def list_proposals(d: str) -> list[dict]:
    out = []
    if not os.path.isdir(d):
        return out
    for name in os.listdir(d):
        if not name.endswith(".json") or name in ("inbox.json",):
            continue
        try:
            item = load_json(os.path.join(d, name))
        except (ValueError, OSError):
            continue
        if isinstance(item, dict) and "order" in item and "scale" in item:
            out.append(item)
    return sorted(out, key=lambda x: x["order"])


def load_inbox(d: str) -> list[dict]:
    p = os.path.join(d, "inbox.json")
    if not os.path.exists(p):
        return []
    try:
        data = load_json(p)
        return data if isinstance(data, list) else []
    except (ValueError, OSError):
        return []


def append_inbox(d: str, entry: dict) -> dict:
    with locked(d):
        items = load_inbox(d)
        entry["seq"] = (items[-1]["seq"] + 1) if items else 1
        items.append(entry)
        save_json(os.path.join(d, "inbox.json"), items)
        return entry


def load_taste(d: str) -> str:
    p = os.path.join(d, "taste.md")
    if not os.path.exists(p):
        return ""
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def inline_word_diff(before: str, after: str) -> list[dict]:
    """Compute token-level inline diff ops: [{'op': 'eq'|'del'|'ins', 'text': ...}]."""
    if not before and not after:
        return []
    tok_re = re.compile(r"\S+|\s+")
    a = tok_re.findall(before)
    b = tok_re.findall(after)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    ops: list[dict] = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            ops.append({"op": "eq", "text": "".join(a[i1:i2])})
        elif tag == "delete":
            ops.append({"op": "del", "text": "".join(a[i1:i2])})
        elif tag == "insert":
            ops.append({"op": "ins", "text": "".join(b[j1:j2])})
        elif tag == "replace":
            ops.append({"op": "del", "text": "".join(a[i1:i2])})
            ops.append({"op": "ins", "text": "".join(b[j1:j2])})
    return ops


def parse_variants(raw_variants: list[str] | None) -> list[dict]:
    if not raw_variants:
        return []
    out = []
    seen = set()
    for raw in raw_variants:
        parts = raw.split("=", 2)
        if len(parts) < 3 or not parts[0].strip() or not parts[1].strip():
            raise ValueError(f"--variant expects KEY=LABEL=TEXT (or @FILE), got {raw!r}")
        key = parts[0].strip()
        if not re.fullmatch(r"[A-Za-z0-9._-]{1,32}", key) or key in seen:
            raise ValueError(f"bad or duplicate variant key: {key!r}")
        seen.add(key)
        out.append({
            "key": key,
            "label": parts[1].strip(),
            "text": read_arg_text(parts[2]),
        })
    return out


def probe_stt_python(explicit: str, sherpa_dir: str = "") -> tuple[str | None, str]:
    """Return (python_executable, engine_name) for sherpa_onnx or faster_whisper."""
    candidates = []
    if explicit:
        candidates.append(explicit)
    env_py = os.environ.get("PROSEBENCH_STT_PYTHON", "").strip()
    if env_py and env_py not in candidates:
        candidates.append(env_py)
    if sys.executable not in candidates:
        candidates.append(sys.executable)

    has_sherpa_dir = bool(sherpa_dir and os.path.isdir(sherpa_dir))
    for py in candidates:
        if not py or not os.path.exists(py):
            continue
        if has_sherpa_dir:
            try:
                r = subprocess.run([py, "-c", "import sherpa_onnx"], capture_output=True, timeout=6)
                if r.returncode == 0:
                    return py, "sherpa-onnx"
            except (OSError, subprocess.SubprocessError):
                pass
        try:
            r = subprocess.run([py, "-c", "import faster_whisper"], capture_output=True, timeout=6)
            if r.returncode == 0:
                return py, "faster-whisper"
        except (OSError, subprocess.SubprocessError):
            continue
    return None, "no local STT engine installed (set --stt-python or use browser mic)"


class VoiceManager:
    """Manages one optional `stt_worker.py` child process and fans out SSE events."""

    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        self.lock = threading.RLock()
        self.proc: subprocess.Popen | None = None
        self.state = "idle"
        self.engine = "none"
        self.error = ""
        self.last_chunk_ms = 0
        self.chunk_count = 0
        self.subscribers: list[queue.Queue[dict]] = []
        if args.mock_stt:
            self.stt_python: str | None = sys.executable
            self.stt_note = "mock"
        else:
            self.stt_python, self.stt_note = probe_stt_python(
                args.stt_python or "",
                getattr(args, "sherpa_dir", "") or "",
            )

    def _info_locked(self) -> dict:
        return {
            "available": bool(self.stt_python),
            "note": self.stt_note,
            "state": self.state,
            "engine": self.engine,
            "model": self.args.model,
            "max_chunk_sec": self.args.max_chunk_sec,
            "error": self.error,
            "chunk_count": self.chunk_count,
            "last_chunk_ms": self.last_chunk_ms,
        }

    def info(self) -> dict:
        with self.lock:
            return self._info_locked()

    def subscribe(self) -> queue.Queue[dict]:
        q: queue.Queue[dict] = queue.Queue(maxsize=128)
        with self.lock:
            self.subscribers.append(q)
        return q

    def unsubscribe(self, q: queue.Queue[dict]) -> None:
        with self.lock:
            try:
                self.subscribers.remove(q)
            except ValueError:
                pass

    def _broadcast(self, msg: dict) -> None:
        with self.lock:
            subs = list(self.subscribers)
        for q in subs:
            try:
                q.put_nowait(msg)
            except queue.Full:
                try:
                    q.get_nowait()
                    q.put_nowait(msg)
                except queue.Empty:
                    pass

    def start(self) -> dict:
        with self.lock:
            if self.proc and self.proc.poll() is None:
                return self._info_locked()
            if not self.stt_python:
                self.state = "unavailable"
                self.error = self.stt_note
                return self._info_locked()
            worker_path = os.path.join(HERE, "stt_worker.py")
            cmd = [
                self.stt_python,
                "-u",
                worker_path,
                "--engine", getattr(self.args, "engine", "auto"),
                "--model", self.args.model,
                "--max-chunk-sec", str(self.args.max_chunk_sec),
                "--hang-ms", str(self.args.hang_ms),
            ]
            if getattr(self.args, "sherpa_dir", ""):
                cmd += ["--sherpa-dir", self.args.sherpa_dir]
            if self.args.lang:
                cmd += ["--lang", self.args.lang]
            if self.args.cpu_threads:
                cmd += ["--cpu-threads", str(self.args.cpu_threads)]
            if self.args.capture_cmd:
                cmd += ["--capture-cmd", self.args.capture_cmd]
            if self.args.mock_stt:
                cmd += ["--mock-decoder", "--energy-threshold", "200"]

            self.state = "starting"
            self.error = ""
            self.proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
            )
            proc = self.proc
            snap = self._info_locked()
        threading.Thread(target=self._drain_stderr, args=(proc,), daemon=True).start()
        threading.Thread(target=self._pump, args=(proc,), daemon=True).start()
        self._broadcast({"type": "status", "state": "starting"})
        return snap

    def _drain_stderr(self, proc: subprocess.Popen) -> None:
        assert proc.stderr is not None
        tail = ""
        try:
            for line in proc.stderr:
                s = line.strip()
                if s:
                    tail = s
        except OSError:
            return
        if tail:
            with self.lock:
                if proc.poll() not in (None, 0) and not self.error:
                    self.error = tail[:240]

    def _pump(self, proc: subprocess.Popen) -> None:
        assert proc.stdout is not None
        for raw in proc.stdout:
            line = raw.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except ValueError:
                continue
            mtype = msg.get("type")
            with self.lock:
                if self.proc is not proc:
                    return
                if mtype == "status":
                    raw_state = str(msg.get("state") or self.state)
                    norm = {"ready": "listening", "stopped": "idle"}.get(raw_state, raw_state)
                    self.state = norm
                    msg["state"] = norm
                    if msg.get("engine"):
                        self.engine = msg["engine"]
                elif mtype == "chunk":
                    self.chunk_count += 1
                    self.last_chunk_ms = int(msg.get("decode_ms") or 0)
                elif mtype == "partial":
                    if msg.get("decode_ms"):
                        self.last_chunk_ms = int(msg.get("decode_ms") or 0)
                elif mtype == "error":
                    self.error = str(msg.get("message") or "voice error")
                    self.state = "error"
            self._broadcast(msg)
        with self.lock:
            if self.proc is proc:
                self.proc = None
                if self.state not in ("error",):
                    self.state = "idle"
                end_state = self.state
            else:
                return
        self._broadcast({"type": "status", "state": end_state})

    def stop(self) -> dict:
        with self.lock:
            proc = self.proc
            self.proc = None
            self.state = "idle"
        if proc and proc.poll() is None:
            try:
                proc.terminate()
                proc.wait(timeout=1.5)
            except (OSError, subprocess.TimeoutExpired):
                try:
                    proc.kill()
                except OSError:
                    pass
        self._broadcast({"type": "status", "state": "idle"})
        return self.info()


class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def local(self) -> bool:
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        return host in ("127.0.0.1", "localhost")

    def send_raw(
        self,
        code: int,
        body: bytes | str,
        content_type: str,
        csp: str | None = None,
    ) -> None:
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            csp
            or (
                "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
                "img-src 'self' data:; frame-src 'self'; base-uri 'none'; form-action 'none'; "
                "frame-ancestors 'none'"
            ),
        )
        self.end_headers()
        self.wfile.write(data)

    def _serve_preview(self, relpath: str) -> None:
        s = self.server
        if not s.preview_dir_real:
            return self.send_raw(404, "Preview not configured.", "text/plain; charset=utf-8")
        rel = unquote(relpath).lstrip("/")
        if not rel:
            rel = os.path.basename(s.preview_path)
        candidate = os.path.realpath(os.path.join(s.preview_dir_real, rel))
        try:
            inside = os.path.commonpath([s.preview_dir_real, candidate]) == s.preview_dir_real
        except ValueError:
            inside = False
        if not inside:
            return self.send_raw(403, "Forbidden preview path.", "text/plain; charset=utf-8")
        if not os.path.isfile(candidate):
            return self.send_raw(404, "Preview asset not found.", "text/plain; charset=utf-8")
        preview_csp = (
            "default-src 'self'; script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
            "font-src 'self' data:; frame-ancestors 'self'"
        )
        ext = os.path.splitext(candidate)[1].lower()
        if candidate == s.preview_path_real and ext in (".md", ".markdown", ".txt"):
            return self.send_raw(
                200,
                _render_plain_preview(candidate),
                "text/html; charset=utf-8",
                csp=preview_csp,
            )
        mime, _ = mimetypes.guess_type(candidate)
        if not mime:
            mime = "application/octet-stream"
        if mime.startswith("text/") or mime in ("application/javascript", "image/svg+xml"):
            mime += "; charset=utf-8"
        with open(candidate, "rb") as f:
            return self.send_raw(200, f.read(), mime, csp=preview_csp)

    def send_json(self, value: dict, code: int = 200) -> None:
        self.send_raw(code, json.dumps(value, ensure_ascii=False), "application/json; charset=utf-8")

    def do_GET(self) -> None:
        s = self.server
        if not self.local():
            return self.send_raw(403, "Localhost only.", "text/plain; charset=utf-8")
        url = urlparse(self.path)
        static = {
            "/": ("page.html", "text/html"),
            "/page.css": ("page.css", "text/css"),
            "/page.js": ("page.js", "text/javascript"),
        }
        try:
            if url.path in static:
                name, kind = static[url.path]
                with open(os.path.join(HERE, name), "rb") as f:
                    return self.send_raw(200, f.read(), kind + "; charset=utf-8")
            if url.path == "/preview" or url.path.startswith("/preview/"):
                rel = url.path[len("/preview"):]
                return self._serve_preview(rel)
            if url.path == "/api/state":
                s.seen = time.time()
                items = list_proposals(s.dir)
                for p in items:
                    p["diff"] = inline_word_diff(p.get("before", ""), p.get("after", ""))
                try:
                    with open(os.path.join(s.dir, "status.txt"), encoding="utf-8") as f:
                        status = f.read().strip()
                except OSError:
                    status = ""
                return self.send_json({
                    "title": s.page_title,
                    "repo": s.repo_display,
                    "status": status,
                    "taste": load_taste(s.dir),
                    "proposals": items,
                    "inbox": load_inbox(s.dir)[-40:],
                    "voice": s.voice.info(),
                    "preview": _preview_info(s),
                })
            if url.path == "/api/voice/stream":
                return self._handle_sse()
        except (OSError, ValueError, KeyError) as exc:
            return self.send_json({"error": str(exc)}, 404)
        self.send_raw(404, "Not found.", "text/plain; charset=utf-8")

    def _handle_sse(self) -> None:
        s = self.server
        q = s.voice.subscribe()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "keep-alive")
        self.end_headers()
        try:
            init_payload = json.dumps({"type": "hello", "voice": s.voice.info()}, ensure_ascii=False)
            self.wfile.write(f"data: {init_payload}\n\n".encode("utf-8"))
            self.wfile.flush()
            while True:
                try:
                    msg = q.get(timeout=15.0)
                    data = json.dumps(msg, ensure_ascii=False)
                    self.wfile.write(f"data: {data}\n\n".encode("utf-8"))
                except queue.Empty:
                    self.wfile.write(b": keepalive\n\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        finally:
            s.voice.unsubscribe(q)

    def do_POST(self) -> None:
        s = self.server
        if not self.local() or self.headers.get("X-Prosebench") != "1":
            return self.send_raw(403, "Localhost with X-Prosebench header only.", "text/plain; charset=utf-8")
        try:
            size = min(max(int(self.headers.get("Content-Length") or 0), 0), 1 << 20)
            raw = self.rfile.read(size) if size else b"{}"
            body = json.loads(raw.decode("utf-8") or "{}")
            if not isinstance(body, dict):
                raise ValueError("bad request")
        except (ValueError, UnicodeDecodeError) as exc:
            return self.send_json({"error": str(exc)}, 400)

        url = urlparse(self.path)
        try:
            if url.path == "/api/voice/start":
                return self.send_json({"voice": s.voice.start()})
            if url.path == "/api/voice/stop":
                return self.send_json({"voice": s.voice.stop()})
            if url.path == "/api/decide":
                pid = validate_id(str(body.get("id") or ""))
                choice = str(body.get("choice") or "").strip()
                note = str(body.get("note") or "").strip()
                if not choice:
                    raise ValueError("choice required")

                def apply(p: dict) -> None:
                    allowed = {"accept", "reject", "skip"} | {v["key"] for v in p.get("variants", [])}
                    if choice not in allowed:
                        raise ValueError(f"bad choice {choice!r}")
                    p["choice"] = choice
                    p["note"] = note
                    p["state"] = "decided"
                    p["decided_at"] = now()
                    p["rev"] = int(p.get("rev") or 0) + 1
                    p.setdefault("thread", []).append({
                        "by": "human",
                        "kind": "decide",
                        "choice": choice,
                        "text": note if note else f"Decided: {choice}",
                        "at": p["decided_at"],
                    })

                updated = _mutate_proposal(s.dir, pid, apply)
                return self.send_json({"ok": True, "proposal": updated})

            if url.path == "/api/reopen":
                pid = validate_id(str(body.get("id") or ""))

                def do_reopen(p: dict) -> None:
                    p["state"] = "open"
                    p["choice"] = None
                    p["outcome"] = ""
                    p["rev"] = int(p.get("rev") or 0) + 1
                    p.setdefault("thread", []).append({
                        "by": "human",
                        "kind": "reopen",
                        "text": "Reopened item",
                        "at": now(),
                    })

                updated = _mutate_proposal(s.dir, pid, do_reopen)
                return self.send_json({"ok": True, "proposal": updated})

            if url.path == "/api/new":
                text = str(body.get("text") or "").strip()
                quote_txt = str(body.get("quote") or "").strip()
                raw_title = str(body.get("title") or "").strip()
                scale = str(body.get("scale") or "note").strip().lower()
                if scale not in VALID_SCALES:
                    scale = "note"
                if not text and not quote_txt:
                    raise ValueError("provide a note or highlighted quote")
                title = raw_title or (text if text else quote_txt).splitlines()[0].strip()
                if len(title) > 72:
                    title = title[:69].rstrip() + "..."
                ts = now()
                with locked(s.dir):
                    existing = list_proposals(s.dir)
                    used = {p["id"] for p in existing}
                    num = 1
                    while f"h-{num:03d}" in used:
                        num += 1
                    pid = f"h-{num:03d}"
                    order = (existing[-1]["order"] + 1) if existing else 1
                    item = {
                        "id": pid,
                        "order": order,
                        "origin": "human",
                        "scale": scale,
                        "title": title,
                        "file": os.path.basename(s.preview_path) if s.preview_path else "",
                        "location": "Reader note" if quote_txt else "Author note",
                        "context_before": "",
                        "before": quote_txt,
                        "after": "",
                        "context_after": "",
                        "rationale": text,
                        "variants": [],
                        "pick": "",
                        "state": "open",
                        "choice": None,
                        "note": "",
                        "outcome": "",
                        "created_at": ts,
                        "updated_at": ts,
                        "rev": 1,
                        "thread": [{
                            "by": "human",
                            "kind": "new",
                            "quote": quote_txt,
                            "text": text or f"Flagged passage: {quote_txt}",
                            "at": ts,
                        }],
                    }
                    save_json(proposal_path(s.dir, pid), item)
                    write_ticket_md(s.dir, item)
                return self.send_json({"ok": True, "proposal": item})

            if url.path == "/api/instruct":
                pid = str(body.get("id") or "global").strip() or "global"
                text = str(body.get("text") or "").strip()
                quote_txt = str(body.get("quote") or "").strip()
                if not text and not quote_txt:
                    raise ValueError("instruction text required")
                full_text = f'"{quote_txt}"\n\n{text}'.strip() if quote_txt else text
                ts = now()
                if pid == "global":
                    entry = append_inbox(s.dir, {
                        "by": "human",
                        "kind": "instruct",
                        "target": "global",
                        "text": full_text,
                        "at": ts,
                    })
                    return self.send_json({"ok": True, "entry": entry})
                validate_id(pid)

                def add_inst(p: dict) -> None:
                    p.setdefault("thread", []).append({
                        "by": "human",
                        "kind": "instruct",
                        "text": full_text,
                        "at": ts,
                    })
                    p["rev"] = int(p.get("rev") or 0) + 1

                updated = _mutate_proposal(s.dir, pid, add_inst)
                return self.send_json({"ok": True, "proposal": updated})

            if url.path == "/api/taste":
                rule = str(body.get("rule") or "").strip()
                if not rule:
                    raise ValueError("rule required")
                with locked(s.dir):
                    cur = load_taste(s.dir)
                    line = rule if rule.startswith("- ") else f"- {rule}"
                    nxt = (cur.rstrip() + "\n" + line + "\n") if cur.strip() else (line + "\n")
                    with open(os.path.join(s.dir, "taste.md"), "w", encoding="utf-8") as f:
                        f.write(nxt)
                return self.send_json({"ok": True, "taste": load_taste(s.dir)})
        except (ValueError, OSError) as exc:
            return self.send_json({"error": str(exc)}, 400)
        self.send_raw(404, "Not found.", "text/plain; charset=utf-8")


def write_ticket_md(d: str, item: dict) -> str:
    """Write a standalone human-readable Markdown ticket under `<dir>/tickets/<id>.md`."""
    tdir = os.path.join(d, "tickets")
    os.makedirs(tdir, exist_ok=True)
    path = os.path.join(tdir, item["id"] + ".md")
    lines = [
        f"# [{item['scale'].upper()}] {item['id']}: {item['title']}",
        "",
        f"- **State:** `{item.get('state', 'open')}`"
        + (f" · **Choice:** `{item['choice']}`" if item.get("choice") else ""),
    ]
    loc = " · ".join(x for x in (item.get("file"), item.get("location")) if x)
    if loc:
        lines.append(f"- **Location:** `{loc}`")
    if item.get("rationale"):
        lines.append(f"- **Why inconclusive / friction:** {item['rationale']}")
    lines.append("")
    if item.get("context_before"):
        lines += ["## Context Before", "", f"> {item['context_before']}", ""]
    if item.get("before"):
        lines += ["## Before", "", item["before"], ""]
    if item.get("after"):
        lines += ["## After", "", item["after"], ""]
    if item.get("variants"):
        lines += ["## Additional Variants", ""]
        for v in item["variants"]:
            lines += [f"### `{v['key']}` — {v['label']}", "", v["text"], ""]
    if item.get("context_after"):
        lines += ["## Context After", "", f"> {item['context_after']}", ""]
    if item.get("note"):
        lines += ["## Author Voice / Note", "", item["note"], ""]
    if item.get("outcome"):
        lines += ["## Outcome", "", item["outcome"], ""]
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(lines).rstrip() + "\n")
    os.replace(tmp, path)
    return path


def _mutate_proposal(d: str, pid: str, fn) -> dict:
    with locked(d):
        p = proposal_path(d, pid)
        if not os.path.exists(p):
            raise ValueError(f"no proposal {pid}")
        item = load_json(p)
        fn(item)
        save_json(p, item)
        write_ticket_md(d, item)
        return item


def _open_browser_loop(server: ThreadedHTTPServer) -> None:
    while not getattr(server, "stopping", False):
        time.sleep(1.5)
        if getattr(server, "no_open", False):
            continue
        items = list_proposals(server.dir)
        has_open = any(p.get("state") == "open" for p in items)
        if has_open and (time.time() - server.seen > PAGE_OPEN) and (time.time() - server.popped > POP_GAP):
            server.popped = time.time()
            try:
                webbrowser.open(server.url)
            except Exception:
                pass


def _require_private(args: argparse.Namespace) -> None:
    gitguard.require_private(
        args.dir, "prosebench dir", "local/prosebench", allow_tracked=args.allow_tracked
    )


def _preview_info(server: ThreadedHTTPServer) -> dict:
    path = getattr(server, "preview_path_real", "")
    if not path:
        return {"enabled": False}
    try:
        mtime = os.stat(path).st_mtime_ns
    except OSError:
        mtime = 0
    name = os.path.basename(server.preview_path)
    return {
        "enabled": True,
        "url": "/preview/" + quote(name),
        "name": name,
        "mtime": mtime,
    }


def _render_plain_preview(path: str) -> str:
    """Render a plain Markdown or text document into a clean warm-paper HTML preview."""
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    blocks: list[str] = []
    in_code = False
    code_buf: list[str] = []
    para_buf: list[str] = []

    def flush_para() -> None:
        if para_buf:
            text = html.escape(" ".join(para_buf))
            text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
            text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
            text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
            blocks.append(f"<p>{text}</p>")
            para_buf.clear()

    for line in raw.splitlines():
        s = line.strip()
        if s.startswith("```"):
            flush_para()
            if in_code:
                blocks.append("<pre><code>" + html.escape("\n".join(code_buf)) + "</code></pre>")
                code_buf.clear()
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_buf.append(line)
            continue
        if not s:
            flush_para()
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            flush_para()
            lvl = len(m.group(1))
            blocks.append(f"<h{lvl}>{html.escape(m.group(2))}</h{lvl}>")
            continue
        para_buf.append(s)
    flush_para()
    if code_buf:
        blocks.append("<pre><code>" + html.escape("\n".join(code_buf)) + "</code></pre>")
    title = html.escape(os.path.basename(path))
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        f"<title>{title}</title><style>"
        "body{margin:0;padding:3rem 1.5rem 5rem;background:#fcfbf7;color:#1b1917;"
        "font-family:'Iowan Old Style',Palatino,Georgia,serif;font-size:19px;line-height:1.72}"
        "article{max-width:38rem;margin:0 auto}h1,h2,h3{font-weight:400}"
        "pre{background:#f3efe6;border-left:2px solid #9b3d1f;padding:1rem;overflow-x:auto}"
        "code{font-family:ui-monospace,Menlo,monospace;font-size:.82em;background:#f3efe6;padding:.08em .28em}"
        "pre code{background:none;padding:0}"
        "</style></head><body><article>"
        + "\n".join(blocks)
        + "</article></body></html>"
    )


def cmd_serve(args: argparse.Namespace) -> int:
    _require_private(args)
    os.makedirs(args.dir, exist_ok=True)
    preview_path = os.path.abspath(args.preview) if args.preview else ""
    if preview_path and not os.path.isfile(preview_path):
        raise ValueError(f"--preview file not found: {preview_path}")
    server = None
    for port in list(range(args.port, args.port + 20)) + [0]:
        try:
            server = ThreadedHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    if server is None:
        raise RuntimeError("could not bind localhost port")

    actual_port = server.server_address[1]
    server.dir = os.path.abspath(args.dir)
    server.repo_display = os.path.abspath(args.repo) if args.repo else os.path.dirname(server.dir)
    server.page_title = args.title or os.path.basename(server.repo_display.rstrip(os.sep)) or "prosebench"
    server.url = f"http://127.0.0.1:{actual_port}/"
    server.preview_path = preview_path
    server.preview_path_real = os.path.realpath(preview_path) if preview_path else ""
    server.preview_dir_real = os.path.dirname(server.preview_path_real) if preview_path else ""
    server.seen = 0.0
    server.popped = 0.0
    server.no_open = args.no_open
    server.stopping = False
    server.voice = VoiceManager(args)

    with open(os.path.join(server.dir, "url.txt"), "w", encoding="utf-8") as f:
        f.write(server.url + "\n")
    print(server.url, flush=True)

    threading.Thread(target=_open_browser_loop, args=(server,), daemon=True).start()
    try:
        server.serve_forever(poll_interval=0.4)
    except KeyboardInterrupt:
        pass
    finally:
        server.stopping = True
        server.voice.stop()
        server.server_close()
    return 0


def cmd_propose(args: argparse.Namespace) -> int:
    _require_private(args)
    os.makedirs(args.dir, exist_ok=True)
    pid = validate_id(args.id)
    if args.scale not in VALID_SCALES:
        raise ValueError(f"bad scale: {args.scale}")
    variants = parse_variants(args.variant)
    before = read_arg_text(args.before)
    after = read_arg_text(args.after)
    if not before and not after and not variants:
        raise ValueError("provide --before/--after and/or --variant")
    if args.pick:
        valid_picks = {"accept", "reject"} | {v["key"] for v in variants}
        if args.pick not in valid_picks:
            raise ValueError(f"--pick {args.pick!r} not in {sorted(valid_picks)}")

    with locked(args.dir):
        path = proposal_path(args.dir, pid)
        existing = load_json(path) if os.path.exists(path) else None
        if existing and not args.again:
            raise ValueError(f"proposal {pid} already exists (pass --again to revise)")
        existing_items = list_proposals(args.dir)
        order = existing["order"] if existing else ((existing_items[-1]["order"] + 1) if existing_items else 1)
        item = {
            "id": pid,
            "order": order,
            "origin": existing.get("origin", "agent") if existing else "agent",
            "scale": args.scale,
            "title": args.title,
            "file": args.file or "",
            "location": args.location or "",
            "context_before": read_arg_text(args.context_before),
            "before": before,
            "after": after,
            "context_after": read_arg_text(args.context_after),
            "rationale": read_arg_text(args.rationale),
            "variants": variants,
            "pick": args.pick or ("accept" if after else ""),
            "state": "open",
            "choice": None,
            "note": "",
            "outcome": "",
            "created_at": existing["created_at"] if existing else now(),
            "updated_at": now(),
            "rev": (int(existing.get("rev") or 0) + 1) if existing else 1,
            "thread": existing.get("thread", []) if existing else [],
        }
        save_json(path, item)
        write_ticket_md(args.dir, item)
    print(f"proposed {pid} ({args.scale}) -> tickets/{pid}.md")
    return 0


def _collect_events(d: str) -> list[tuple[str, str]]:
    """Return deterministic [(event_key, formatted_line), ...] for all human signals."""
    events: list[tuple[str, str]] = []
    for p in list_proposals(d):
        pid = p["id"]
        if p.get("state") == "decided":
            key = f"decide:{pid}:{p.get('rev', 0)}"
            note = (p.get("note") or "").replace("\n", " ").strip()
            events.append((key, f"DECIDE {pid} = {p.get('choice')} | {note}"))
        for idx, msg in enumerate(p.get("thread", [])):
            if msg.get("by") == "human" and msg.get("kind") == "instruct":
                key = f"instruct:{pid}:{idx}"
                text = (msg.get("text") or "").replace("\n", " ").strip()
                events.append((key, f"INSTRUCT {pid} | {text}"))
            elif msg.get("by") == "human" and msg.get("kind") == "new":
                key = f"new:{pid}:{idx}"
                qtxt = (msg.get("quote") or "").replace("\n", " ").strip()
                text = (msg.get("text") or "").replace("\n", " ").strip()
                detail = f"quote={qtxt} | {text}" if qtxt else text
                events.append((key, f"NEW {pid} | {detail}"))
            elif msg.get("by") == "human" and msg.get("kind") == "reopen":
                key = f"reopen:{pid}:{idx}"
                events.append((key, f"REOPEN {pid}"))
    for entry in load_inbox(d):
        if entry.get("by") == "human":
            seq = entry.get("seq", 0)
            key = f"global:{seq}"
            text = (entry.get("text") or "").replace("\n", " ").strip()
            events.append((key, f"INSTRUCT global | {text}"))
    return events


def _load_cursor(path: str | None) -> set[str]:
    if not path or not os.path.exists(path):
        return set()
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
            return set(data) if isinstance(data, list) else set()
    except (ValueError, OSError):
        return set()


def _save_cursor(path: str | None, seen: set[str]) -> None:
    if not path:
        return
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(sorted(seen), f, indent=1)
    os.replace(tmp, path)


def cmd_events(args: argparse.Namespace) -> int:
    _require_private(args)
    os.makedirs(args.dir, exist_ok=True)
    seen = _load_cursor(args.cursor)
    while True:
        fresh = [(k, line) for k, line in _collect_events(args.dir) if k not in seen]
        if fresh:
            for k, line in fresh:
                print(line, flush=True)
                seen.add(k)
            _save_cursor(args.cursor, seen)
            if args.once:
                return 0
        try:
            time.sleep(args.interval)
        except KeyboardInterrupt:
            return 0


def cmd_done(args: argparse.Namespace) -> int:
    _require_private(args)
    pid = validate_id(args.id)
    text = " ".join(args.text).strip()

    def finish(p: dict) -> None:
        p["state"] = "done"
        p["outcome"] = text
        p["done_at"] = now()
        if text:
            p.setdefault("thread", []).append({"by": "agent", "kind": "done", "text": text, "at": p["done_at"]})

    _mutate_proposal(args.dir, pid, finish)
    print(f"done {pid}")
    return 0


def cmd_reply(args: argparse.Namespace) -> int:
    _require_private(args)
    text = " ".join(args.text).strip()
    if not text:
        raise ValueError("reply text required")
    if args.id == "global":
        append_inbox(args.dir, {"by": "agent", "kind": "reply", "target": "global", "text": text, "at": now()})
        print("replied global")
        return 0
    pid = validate_id(args.id)

    def add_reply(p: dict) -> None:
        p.setdefault("thread", []).append({"by": "agent", "kind": "reply", "text": text, "at": now()})

    _mutate_proposal(args.dir, pid, add_reply)
    print(f"replied {pid}")
    return 0


def cmd_taste(args: argparse.Namespace) -> int:
    _require_private(args)
    os.makedirs(args.dir, exist_ok=True)
    p = os.path.join(args.dir, "taste.md")
    if args.set:
        text = read_arg_text("@" + args.set)
        with locked(args.dir), open(p, "w", encoding="utf-8") as f:
            f.write(text)
    elif args.add:
        with locked(args.dir):
            cur = load_taste(args.dir)
            line = args.add.strip()
            if not line.startswith("- "):
                line = f"- {line}"
            nxt = (cur.rstrip() + "\n" + line + "\n") if cur.strip() else (line + "\n")
            with open(p, "w", encoding="utf-8") as f:
                f.write(nxt)
    sys.stdout.write(load_taste(args.dir))
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    _require_private(args)
    os.makedirs(args.dir, exist_ok=True)
    p = os.path.join(args.dir, "status.txt")
    if args.text:
        with open(p, "w", encoding="utf-8") as f:
            f.write(" ".join(args.text).strip() + "\n")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            sys.stdout.write(f.read())
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    _require_private(args)
    for p in list_proposals(args.dir):
        choice = p.get("choice") or "-"
        print(f"{p['id']:20s} {p['scale']:6s} {p['state']:8s} {choice:10s} {p['title']}")
    return 0


_XRAY_STOP = {
    "the", "a", "an", "and", "or", "but", "if", "in", "on", "at", "to", "of", "for", "with", "by", "from",
    "as", "is", "are", "was", "were", "be", "been", "being", "have", "has", "had", "do", "does", "did",
    "will", "would", "could", "should", "can", "may", "might", "that", "this", "these", "those", "it",
    "its", "they", "them", "their", "he", "him", "his", "she", "her", "we", "us", "our", "you", "your",
    "there", "here", "what", "which", "who", "whom", "when", "where", "why", "how", "not", "no", "so",
    "than", "then", "into", "out", "up", "down", "over", "about", "just", "only", "also", "all", "one",
    "two", "more", "most", "other", "some", "any", "every", "each", "such", "same", "own", "too", "very",
    "even", "still", "now", "after", "before", "while", "until", "because",
    "it's", "you've", "he'd", "they'd", "they'll", "you'd", "you'll", "can't", "didn't", "doesn't",
    "hasn't", "isn't", "couldn't", "we're", "we'd", "there's", "here's", "what's", "that's", "don't",
}
_XRAY_CLICHES = (
    "delve", "tapestry", "testament", "seam", "seams", "beat", "beats", "seamlessly", "quietly",
    "elevate", "underscores", "earns its keep", "load-bearing", "calm paper",
)
_XRAY_SPELLED_TECH_NUM = re.compile(
    r"\b(?:(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:-[a-z]+)?|"
    r"ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
    r"hundred|thousand)(?:-(?:byte|bit|node|line|hour|minute|second|megabyte|kilobyte|gigabyte)s?|"
    r"\s+(?:nanoseconds?|microseconds?|milliseconds?|seconds?|minutes?|hours?|months?|years?|"
    r"bytes?|bits?|kilobytes?|megabytes?|gigabytes?|lines?|flags?|booleans?|seeds?|nodes?|listeners?))\b",
    re.I,
)
_XRAY_ANTITHESIS = re.compile(
    r"\b(?:not\s+[^.,;!?]{2,45},\s*but\s+[^.,;!?]{2,45}|"
    r"(?:it|this|that)\s+(?:isn't|is\s+not|wasn't|was\s+not)\s+[^.!?]{2,55}[.;]\s*(?:it's|it\s+is|it\s+was)\b)",
    re.I,
)


def xray_text(text: str, *, echo_window: int = 22, long_sentence: int = 32) -> dict:
    """Deterministic Prose X-Ray: echoes, long sentences, clichés, numeracy, and structural tells."""
    paras: list[tuple[int, str]] = []
    section_closers: list[dict] = []
    last_body: tuple[int, str] | None = None
    in_code = False
    for line_no, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if s.startswith("## "):
            if last_body is not None:
                lno, txt = last_body
                sents = [x for x in re.split(r"(?<=[.!?])\s+", txt) if x.strip()]
                wc = len(txt.split())
                if len(sents) == 1 and wc <= 20:
                    section_closers.append({"line": lno, "words": wc, "text": txt})
            last_body = None
            continue
        if not s or s.startswith(("#", "![", "---")):
            continue
        clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
        clean = re.sub(r"[`*]", "", clean)
        paras.append((line_no, clean))
        if not (s.startswith("*") and s.endswith("*")):
            last_body = (line_no, clean)

    echoes = []
    long_sents = []
    cliches = []
    spelled_nums = []
    antitheses = []
    for line_no, p in paras:
        words = re.findall(r"[A-Za-z][A-Za-z'-]*", p)
        last: dict[str, int] = {}
        for idx, w in enumerate(words):
            lw = w.lower()
            if lw.endswith("'s"):
                lw = lw[:-2]
            if len(lw) < 4 or lw in _XRAY_STOP:
                continue
            if lw in last and idx - last[lw] <= echo_window:
                lo = max(0, last[lw] - 2)
                hi = min(len(words), idx + 3)
                echoes.append({
                    "line": line_no,
                    "word": lw,
                    "distance": idx - last[lw],
                    "snippet": " ".join(words[lo:hi]),
                })
            last[lw] = idx
        for sent in re.split(r"(?<=[.!?])\s+", p):
            wc = len(sent.split())
            if wc >= long_sentence:
                long_sents.append({"line": line_no, "words": wc, "sentence": sent})
        low = p.lower()
        for phrase in _XRAY_CLICHES:
            if re.search(r"\b" + re.escape(phrase) + r"\b", low):
                cliches.append({"line": line_no, "phrase": phrase})
        for m in _XRAY_SPELLED_TECH_NUM.finditer(p):
            spelled_nums.append({"line": line_no, "match": m.group(0)})
        for m in _XRAY_ANTITHESIS.finditer(p):
            antitheses.append({"line": line_no, "match": m.group(0).strip()})

    return {
        "paragraphs": len(paras),
        "echoes": echoes,
        "long_sentences": long_sents,
        "cliches": cliches,
        "spelled_tech_numbers": spelled_nums,
        "antitheses": antitheses,
        "section_closers": section_closers,
    }


def cmd_xray(args: argparse.Namespace) -> int:
    with open(args.file, encoding="utf-8") as f:
        report = xray_text(f.read(), echo_window=args.echo_window, long_sentence=args.long_sentence)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0
    print(f"Paragraphs scanned: {report['paragraphs']}")
    print(f"\nClose content-word echoes (<= {args.echo_window} words): {len(report['echoes'])}")
    for e in report["echoes"]:
        print(f"  L{e['line']:03d} [{e['word']} d={e['distance']}]: ... {e['snippet']} ...")
    print(f"\nLong sentences (>= {args.long_sentence} words): {len(report['long_sentences'])}")
    for s in report["long_sentences"]:
        print(f"  L{s['line']:03d} ({s['words']}w): {s['sentence']}")
    print(f"\nCliché / AI-ism hits: {len(report['cliches'])}")
    for c in report["cliches"]:
        print(f"  L{c['line']:03d}: {c['phrase']}")
    print(f"\nSpelled-out technical numbers: {len(report['spelled_tech_numbers'])}")
    for sn in report["spelled_tech_numbers"]:
        print(f"  L{sn['line']:03d}: {sn['match']}")
    print(f"\nBinary antithesis patterns: {len(report['antitheses'])}")
    for a in report["antitheses"]:
        print(f"  L{a['line']:03d}: {a['match']}")
    print(f"\nStandalone 1-sentence section closers (<= 20w): {len(report['section_closers'])}")
    for sc in report["section_closers"]:
        print(f"  L{sc['line']:03d} ({sc['words']}w): {sc['text']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    sub = root.add_subparsers(dest="cmd", required=True)

    def add_common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--dir", required=True, help="Gitignored working directory (e.g. local/prosebench)")
        p.add_argument("--allow-tracked", action="store_true", help="Allow a git-tracked directory")

    p_serve = sub.add_parser("serve", help="Run the localhost editorial voice workbench")
    add_common(p_serve)
    p_serve.add_argument("--repo", default="", help="Repository or document root shown in sidebar")
    p_serve.add_argument("--preview", default="", help="Optional HTML or Markdown file to live-preview inside the workbench")
    p_serve.add_argument("--port", type=int, default=8775)
    p_serve.add_argument("--title", default="")
    p_serve.add_argument("--engine", choices=("auto", "sherpa", "whisper"), default=os.environ.get("PROSEBENCH_ENGINE", "auto"))
    p_serve.add_argument("--sherpa-dir", default=os.environ.get("PROSEBENCH_SHERPA_DIR", ""), help="Path to sherpa-onnx streaming transducer model dir")
    p_serve.add_argument("--model", default=os.environ.get("PROSEBENCH_MODEL", "tiny.en"))
    p_serve.add_argument("--lang", default=os.environ.get("PROSEBENCH_LANG", ""))
    p_serve.add_argument("--cpu-threads", type=int, default=0)
    p_serve.add_argument("--max-chunk-sec", type=float, default=4.0)
    p_serve.add_argument("--hang-ms", type=int, default=450)
    p_serve.add_argument("--stt-python", default="", help="Python binary containing faster_whisper")
    p_serve.add_argument("--capture-cmd", default="", help="Override PCM capture command")
    p_serve.add_argument("--mock-stt", action="store_true", help="Use deterministic mock STT decoder")
    p_serve.add_argument("--no-open", action="store_true")
    p_serve.set_defaults(fn=cmd_serve)

    p_prop = sub.add_parser("propose", help="Queue one micro, meso, or macro prose mutation")
    add_common(p_prop)
    p_prop.add_argument("--id", required=True)
    p_prop.add_argument("--scale", choices=VALID_SCALES, default="meso")
    p_prop.add_argument("--title", required=True)
    p_prop.add_argument("--before", default="")
    p_prop.add_argument("--after", default="")
    p_prop.add_argument("--context-before", default="")
    p_prop.add_argument("--context-after", default="")
    p_prop.add_argument("--rationale", default="")
    p_prop.add_argument("--file", default="")
    p_prop.add_argument("--location", default="")
    p_prop.add_argument("--variant", action="append", default=[])
    p_prop.add_argument("--pick", default="")
    p_prop.add_argument("--again", action="store_true")
    p_prop.set_defaults(fn=cmd_propose)

    p_ev = sub.add_parser("events", help="Wait for and print human decisions or voice instructions")
    add_common(p_ev)
    p_ev.add_argument("--once", action="store_true")
    p_ev.add_argument("--cursor", default="")
    p_ev.add_argument("--interval", type=float, default=0.5)
    p_ev.set_defaults(fn=cmd_events)

    p_done = sub.add_parser("done", help="Mark a proposal resolved and advance UI")
    add_common(p_done)
    p_done.add_argument("--id", required=True)
    p_done.add_argument("text", nargs="*")
    p_done.set_defaults(fn=cmd_done)

    p_reply = sub.add_parser("reply", help="Post an agent reply on a proposal or global voice inbox")
    add_common(p_reply)
    p_reply.add_argument("--id", required=True, help="Proposal ID or 'global'")
    p_reply.add_argument("text", nargs="+")
    p_reply.set_defaults(fn=cmd_reply)

    p_taste = sub.add_parser("taste", help="Read or update the session Taste Ledger (taste.md)")
    add_common(p_taste)
    p_taste.add_argument("--add", default="")
    p_taste.add_argument("--set", default="")
    p_taste.set_defaults(fn=cmd_taste)

    p_stat = sub.add_parser("status", help="Read or set the live status line")
    add_common(p_stat)
    p_stat.add_argument("text", nargs="*")
    p_stat.set_defaults(fn=cmd_status)

    p_list = sub.add_parser("list", help="List proposals")
    add_common(p_list)
    p_list.set_defaults(fn=cmd_list)

    p_xray = sub.add_parser("xray", help="Deterministic Prose X-Ray (close echoes, long sentences, clichés)")
    p_xray.add_argument("file", help="Markdown or text file to scan")
    p_xray.add_argument("--echo-window", type=int, default=22)
    p_xray.add_argument("--long-sentence", type=int, default=32)
    p_xray.add_argument("--json", action="store_true")
    p_xray.set_defaults(fn=cmd_xray)

    return root


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args)
    except (ValueError, OSError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
