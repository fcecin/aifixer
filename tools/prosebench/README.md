# prosebench

A local editorial voice workbench for greedy, one-mutation-at-a-time text polishing.
An agent proposes one concrete micro, meso, or macro change with inline word diff and
surrounding context; the author talks freely into an open mic, picks Before/After (or
riffs a hybrid, or sends general-purpose instructions to the AI), and the agent wakes
in under a second.

## Why the voice transcriber never slows down

Many live dictation tools accumulate an ever-growing audio buffer and re-run Whisper
over the whole recording from second 0 (`O(N^2)`), getting slower and slower the longer
you ramble.

`stt_worker.py` does the opposite:

1. Captures 16 kHz mono PCM from the system microphone (`parecord`, `arecord`, or
   `ffmpeg`, auto-killed on exit via `PR_SET_PDEATHSIG` on Linux).
2. Cuts every spoken chunk on either a brief pause (`--hang-ms 550`) or a hard ceiling
   (`--max-chunk-sec 7.5`), keeping only a tiny 150 ms overlap at forced cuts and
   **discarding all prior audio immediately**.
3. Decodes each isolated chunk with `faster-whisper` using
   `condition_on_previous_text=False`, `initial_prompt=None`, and `beam_size=1`.
4. Streams each chunk over Server-Sent Events (`/api/voice/stream`) into the live
   editable transcript box with its per-chunk decode latency.

Chunk #1 and chunk #200 take the same flat `O(1)` time. Ramble freely.

## Use

Core `prosebench.py` requires Python 3 (standard library only). For offline local voice
transcription, install `faster-whisper` in any Python environment and point
`--stt-python` (or `PROSEBENCH_STT_PYTHON`) at it. Without `faster-whisper`, the page
falls back cleanly to browser Web Speech API or direct typing.

```bash
P="python3 <aifixer>/tools/prosebench/prosebench.py"
D="<repo>/local/prosebench"   # git must ignore local/

# Start the workbench server with optional live document preview (HTML or Markdown)
$P serve --dir "$D" --repo <repo> --title "my-essay" \
  --preview <repo>/build/essay.html --stt-python /path/to/venv/bin/python

# Wake the agent as soon as the author decides or sends a voice instruction
$P events --dir "$D" --once --cursor "$D/events.cursor"

# Propose one atomic mutation (micro, meso, or macro)
$P propose --dir "$D" --id p1 --scale meso --title "Sharpen opening cadence" \
  --before "The system was quietly failing in the background." \
  --after "The process died without writing a log line." \
  --rationale "Replace vague adverb with concrete observable failure."

# Record learned author preferences into the visible Taste Ledger
$P taste --dir "$D" --add "Prefer concrete physical failures over vague adverbs."

# Run deterministic Prose X-Ray (close word echoes, long sentences, AI clichés)
$P xray docs/essay.md

# Reply to a voice instruction or close an applied proposal
$P reply --dir "$D" --id global "Switched to Chapter 3 and skipped the intro."
$P done  --dir "$D" --id p1 "Applied in essay.md."
```

## Events

`events` prints one line per new human action:

- `DECIDE <id> = accept|reject|skip|<variant_key> | <voice_or_typed_note>`
- `NEW <id> | [quote=<passage> | ]<voice_or_typed_note>` (human-filed finding from **Read Document** or **Talk / General**)
- `REOPEN <id>` (author reopened a closed item from the **Closed** history queue)
- `INSTRUCT <id> | <voice_or_typed_instructions>` (free-form riffing or direction on a proposal)
- `INSTRUCT global | <voice_or_typed_instructions>` (general-purpose instruction to the AI at any time)

## Hotkeys

| Key | Action |
| --- | --- |
| `F2` (or `Space` outside text fields) | Start / stop O(1) open-mic transcription |
| `1` | Keep After (accept + attach transcript as "why") |
| `2` | Keep Before (reject + attach transcript as "why") |
| `3`..`9` | Pick a competing variant when offered |
| `s` | Skip without applying |
| `Ctrl+Enter` | Send live transcript/typed text as a note or instruction without forcing accept/reject |
| `Esc` | Clear the transcript box |

## Private by design

- Refuses any directory tracked by git (`--allow-tracked` overrides).
- Binds `127.0.0.1` only, rejects foreign `Host` headers, requires `X-Prosebench: 1` on
  all POST mutations, enforces strict CSP, and escapes all text as DOM text nodes.
