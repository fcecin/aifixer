#!/usr/bin/env python3
"""Stateless O(1) real-time voice transcription worker for prosebench.

Runs as an isolated child process of `prosebench.py`. Captures 16 kHz mono s16le
PCM from the system microphone (or `--capture-cmd` for tests/portability), splits
speech into short bounded chunks (default max 7.5 s or 550 ms pause), and decodes
each chunk in total isolation with `condition_on_previous_text=False` and
`initial_prompt=None`.

Because no audio or decoder prefix is ever accumulated across chunks, decode time
stays strictly O(1) flat whether you speak for 5 seconds or ramble for 20 minutes.

Stdout emits one JSON object per line:
  {"type": "status", "state": "loading"|"ready"|"stopped", ...}
  {"type": "level",  "rms": 310.5, "speaking": true, "queued": 0}
  {"type": "chunk",  "seq": 1, "text": "...", "decode_ms": 420, "audio_sec": 3.2}
  {"type": "error",  "message": "..."}
"""

from __future__ import annotations

import argparse
import array
import collections
import json
import math
import os
import queue
import shutil
import signal
import subprocess
import sys
import threading
import time

SAMPLE_RATE = 16000
FRAME_SAMPLES = 480  # 30 ms at 16 kHz
FRAME_BYTES = FRAME_SAMPLES * 2
PREROLL_FRAMES = 10  # 300 ms before speech trigger
OVERLAP_FRAMES = 5   # 150 ms carried on forced max-chunk splits so boundary words survive
TRIGGER_FRAMES = 2   # 60 ms consecutive loud frames start a speech segment
MIN_SPEECH_FRAMES = 5  # ignore clicks/pops shorter than 150 ms
LEVEL_EMIT_INTERVAL = 0.08  # ~12.5 Hz mic meter updates


def emit(record: dict) -> None:
    sys.stdout.write(json.dumps(record, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _die_with_parent() -> None:
    """Linux: SIGKILL the mic capture child if this worker dies, even on kill -9."""
    try:
        import ctypes
        ctypes.CDLL("libc.so.6", use_errno=True).prctl(1, signal.SIGKILL)
    except Exception:
        pass


def default_capture_argv() -> list[str]:
    """Pick the cleanest available system PCM capture command (16 kHz mono s16le)."""
    if shutil.which("parecord"):
        return ["parecord", "--rate=16000", "--channels=1", "--format=s16le", "--raw"]
    if shutil.which("arecord"):
        return ["arecord", "-q", "-f", "S16_LE", "-r", "16000", "-c", "1", "-t", "raw"]
    if shutil.which("ffmpeg"):
        if sys.platform == "darwin":
            return ["ffmpeg", "-loglevel", "error", "-f", "avfoundation", "-i", ":0",
                    "-ac", "1", "-ar", "16000", "-f", "s16le", "pipe:1"]
        return ["ffmpeg", "-loglevel", "error", "-f", "pulse", "-i", "default",
                "-ac", "1", "-ar", "16000", "-f", "s16le", "pipe:1"]
    raise FileNotFoundError(
        "No PCM audio recorder found (tried parecord, arecord, ffmpeg). "
        "Pass --capture-cmd or use browser voice input."
    )


def frame_rms(pcm_bytes: bytes) -> float:
    samples = array.array("h")
    samples.frombytes(pcm_bytes)
    if sys.byteorder != "little":
        samples.byteswap()
    if not samples:
        return 0.0
    total = 0.0
    for s in samples:
        total += s * s
    return math.sqrt(total / len(samples))


def pcm_to_float32(pcm_bytes: bytes):
    """Convert raw s16le bytes into normalized float32 [-1, 1] array (numpy if available)."""
    import numpy as np
    return np.frombuffer(pcm_bytes, dtype="<i2").astype(np.float32) / 32768.0


def load_faster_whisper(model_name: str, device: str, compute_type: str, cpu_threads: int):
    from faster_whisper import WhisperModel

    # Try offline cache first for instant startup without network stalls.
    try:
        return WhisperModel(
            model_name,
            device=device,
            compute_type=compute_type,
            cpu_threads=cpu_threads,
            local_files_only=True,
        )
    except Exception:
        return WhisperModel(
            model_name,
            device=device,
            compute_type=compute_type,
            cpu_threads=cpu_threads,
        )


class StatelessVoiceWorker:
    """Bounded-chunk PCM reader -> isolated stateless decoder -> JSONL stdout."""

    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        self.stop_evt = threading.Event()
        self.q: queue.Queue[bytes | None] = queue.Queue(maxsize=32)
        self.proc: subprocess.Popen | None = None
        self.seq = 0
        self.emit_lock = threading.Lock()

    def _safe_emit(self, record: dict) -> None:
        with self.emit_lock:
            emit(record)

    def _enqueue(self, pcm: bytes) -> None:
        """Non-blocking bounded enqueue: drop oldest only if saturated, never OOM."""
        while True:
            try:
                self.q.put_nowait(pcm)
                return
            except queue.Full:
                try:
                    self.q.get_nowait()
                except queue.Empty:
                    return

    def _start_capture(self) -> None:
        capture_cmd = (self.args.capture_cmd or os.environ.get("PROSEBENCH_CAPTURE_CMD", "")).strip()
        preexec = _die_with_parent if os.name == "posix" and sys.platform.startswith("linux") else None
        if capture_cmd:
            self.proc = subprocess.Popen(
                capture_cmd,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=preexec,
            )
        else:
            argv = default_capture_argv()
            self.proc = subprocess.Popen(
                argv,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=preexec,
            )

    def _reader_loop(self) -> None:
        assert self.proc is not None and self.proc.stdout is not None
        out = self.proc.stdout
        hang_frames = max(4, int(round((self.args.hang_ms / 1000.0) * SAMPLE_RATE / FRAME_SAMPLES)))
        max_frames = max(16, int(round(self.args.max_chunk_sec * SAMPLE_RATE / FRAME_SAMPLES)))

        preroll: collections.deque[bytes] = collections.deque(maxlen=PREROLL_FRAMES)
        seg: list[bytes] = []
        in_speech = False
        silence_run = 0
        trigger_run = 0
        speech_frames = 0

        # If caller fixes an explicit threshold (useful in deterministic tests), skip calibration.
        fixed_thresh = self.args.energy_threshold
        floor_samples: list[float] = []
        floor = 40.0
        thresh = fixed_thresh if fixed_thresh > 0 else 240.0

        pending = b""
        last_level = 0.0

        def flush_segment(keep_overlap: bool) -> None:
            nonlocal seg, in_speech, silence_run, speech_frames
            if seg and speech_frames >= MIN_SPEECH_FRAMES:
                self._enqueue(b"".join(seg))
            if keep_overlap and len(seg) > OVERLAP_FRAMES:
                # Forced max-chunk cut while user is still talking continuously:
                # reset buffer to tiny overlap only so decode remains strictly O(1).
                seg = seg[-OVERLAP_FRAMES:]
                in_speech = True
                silence_run = 0
                speech_frames = OVERLAP_FRAMES
            else:
                seg = []
                in_speech = False
                silence_run = 0
                speech_frames = 0

        while not self.stop_evt.is_set():
            raw = out.read(FRAME_BYTES - len(pending))
            if not raw:
                break
            pending += raw
            if len(pending) < FRAME_BYTES:
                continue
            frame = pending
            pending = b""
            rms = frame_rms(frame)

            if fixed_thresh <= 0 and len(floor_samples) < 16:
                floor_samples.append(rms)
                if len(floor_samples) == 16:
                    ordered = sorted(floor_samples)
                    floor = max(ordered[len(ordered) // 2], 40.0)
                    thresh = max(2.8 * floor, 220.0)
                continue

            speech = rms > thresh
            now = time.monotonic()
            if now - last_level >= LEVEL_EMIT_INTERVAL:
                last_level = now
                self._safe_emit({
                    "type": "level",
                    "rms": round(rms, 1),
                    "speaking": bool(in_speech or speech),
                    "queued": self.q.qsize(),
                })

            if not in_speech:
                preroll.append(frame)
                trigger_run = trigger_run + 1 if speech else 0
                if trigger_run >= TRIGGER_FRAMES:
                    in_speech = True
                    trigger_run = 0
                    seg = list(preroll)
                    preroll.clear()
                    silence_run = 0
                    speech_frames = TRIGGER_FRAMES
                elif not speech and fixed_thresh <= 0:
                    floor = 0.97 * floor + 0.03 * rms
                    thresh = max(2.8 * floor, 220.0)
            else:
                seg.append(frame)
                if speech:
                    silence_run = 0
                    speech_frames += 1
                else:
                    silence_run += 1
                if silence_run >= hang_frames:
                    flush_segment(keep_overlap=False)
                elif len(seg) >= max_frames:
                    flush_segment(keep_overlap=True)

        flush_segment(keep_overlap=False)
        self.q.put(None)

        try:
            self.proc.wait(timeout=1.0)
        except subprocess.TimeoutExpired:
            pass
        if self.proc.returncode not in (None, 0) and not self.stop_evt.is_set():
            err = (self.proc.stderr.read() or b"").decode("utf-8", errors="replace").strip()
            if err:
                self._safe_emit({"type": "error", "message": f"audio capture failed: {err.splitlines()[-1]}"})

    def _decode_loop(self) -> None:
        mock = self.args.mock_decoder
        model = None
        if mock:
            self._safe_emit({
                "type": "status",
                "state": "ready",
                "engine": "mock",
                "model": "mock",
                "max_chunk_sec": self.args.max_chunk_sec,
            })
        else:
            self._safe_emit({
                "type": "status",
                "state": "loading",
                "engine": "faster-whisper",
                "model": self.args.model,
            })
            try:
                model = load_faster_whisper(
                    self.args.model,
                    self.args.device,
                    self.args.compute_type,
                    self.args.cpu_threads,
                )
            except Exception as exc:
                self._safe_emit({"type": "error", "message": f"whisper load failed: {exc}"})
                self.stop_evt.set()
                return
            self._safe_emit({
                "type": "status",
                "state": "ready",
                "engine": "faster-whisper",
                "model": self.args.model,
                "threads": self.args.cpu_threads,
                "max_chunk_sec": self.args.max_chunk_sec,
            })

        while not self.stop_evt.is_set():
            item = self.q.get()
            if item is None:
                break
            audio_sec = len(item) / (2.0 * SAMPLE_RATE)
            t0 = time.monotonic()
            try:
                if mock:
                    text = f"mock utterance {self.seq + 1} ({audio_sec:.2f}s)"
                else:
                    audio = pcm_to_float32(item)
                    # Strictly stateless O(1) decode: never accumulate audio, never condition on prior text.
                    segments, _info = model.transcribe(
                        audio,
                        language=self.args.lang or None,
                        beam_size=self.args.beam_size,
                        best_of=1,
                        temperature=0.0,
                        without_timestamps=True,
                        condition_on_previous_text=False,
                        initial_prompt=None,
                        vad_filter=False,
                    )
                    text = " ".join(s.text.strip() for s in segments if s.text.strip()).strip()
            except Exception as exc:
                self._safe_emit({"type": "error", "message": f"decode failed: {exc}"})
                continue

            decode_ms = int(round((time.monotonic() - t0) * 1000))
            if text:
                self.seq += 1
                self._safe_emit({
                    "type": "chunk",
                    "seq": self.seq,
                    "text": text,
                    "decode_ms": decode_ms,
                    "audio_sec": round(audio_sec, 2),
                })

    def run(self) -> int:
        try:
            self._start_capture()
        except Exception as exc:
            self._safe_emit({"type": "error", "message": str(exc)})
            return 1

        reader = threading.Thread(target=self._reader_loop, daemon=True)
        decoder = threading.Thread(target=self._decode_loop, daemon=True)
        reader.start()
        decoder.start()

        try:
            while decoder.is_alive():
                decoder.join(timeout=0.2)
        except KeyboardInterrupt:
            self.stop()
        finally:
            self.stop()
            self._safe_emit({"type": "status", "state": "stopped"})
        return 0

    def stop(self) -> None:
        self.stop_evt.set()
        if self.proc and self.proc.poll() is None:
            try:
                self.proc.kill()
            except OSError:
                pass
        try:
            self.q.put_nowait(None)
        except queue.Full:
            pass


def build_parser() -> argparse.ArgumentParser:
    default_threads = min(12, max(4, (os.cpu_count() or 4) // 2))
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", default=os.environ.get("PROSEBENCH_MODEL", "small"))
    p.add_argument("--lang", default=os.environ.get("PROSEBENCH_LANG", ""))
    p.add_argument("--device", default=os.environ.get("PROSEBENCH_DEVICE", "cpu"))
    p.add_argument("--compute-type", default=os.environ.get("PROSEBENCH_COMPUTE", "int8"))
    p.add_argument("--cpu-threads", type=int, default=int(os.environ.get("PROSEBENCH_THREADS", str(default_threads))))
    p.add_argument("--beam-size", type=int, default=1)
    p.add_argument("--max-chunk-sec", type=float, default=7.5)
    p.add_argument("--hang-ms", type=int, default=550)
    p.add_argument("--energy-threshold", type=float, default=0.0,
                   help="Fixed RMS threshold (0 = adaptive noise-floor calibration)")
    p.add_argument("--capture-cmd", default="", help="Override raw s16le/16kHz/mono PCM command")
    p.add_argument("--mock-decoder", action="store_true", help="Deterministic offline test mode (no whisper)")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    worker = StatelessVoiceWorker(args)

    def _on_signal(_signum, _frame):
        worker.stop()

    signal.signal(signal.SIGTERM, _on_signal)
    signal.signal(signal.SIGINT, _on_signal)
    return worker.run()


if __name__ == "__main__":
    sys.exit(main())
