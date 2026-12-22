# Ecosystem Lineage Audit Playbook

Diagnostic matrices, worked example, and cold-audit templates supporting
`SKILL.md`.

## 1. Positive-Space Four-Verdict Triage

| Verdict | Meaning | Action |
| --- | --- | --- |
| **`REPLACE CONTROL WITH STANDARD`** | The working bespoke implementation proved the exact invariants; an open standard solves the same job with wider tooling and less NIH friction. | Replace the bespoke internals with the standard (keeping minimal/zero deps where load-bearing) and validate against the control's tests and fuzzers. |
| **`DE-UNCANNY / COMFORT UPGRADE`** | Small, proportional upgrade (CLI inspector, safer default, tighter root barrel, clearer Quickstart, canonical verb) with high human relief per line. | Scope cleanly and align with the maintainer before changing public APIs. |
| **`KEEP AS MOAT`** | Unconventional on purpose — the exact reason this tool beats incumbents in its niche. | Keep unchanged; explain it using familiar ecosystem landmarks in docs so readers recognize it as deliberate. |
| **`PROUD NON-GOAL`** | Belongs cleanly to another tool or tribe (e.g., SQL joins, distributed Raft consensus, full-text search). | Do NOT build it; calmly name the incumbent tool to reach for instead. |

The first two verdicts change what users see, so the maintainer rules on them.
Queue each `REPLACE CONTROL WITH STANDARD` and `DE-UNCANNY` row with
`tools/asks/asks.py` ([guide](../../../tools/asks/README.md)), with trays such as
`swap`, `keep`, and `later`. Go on with the rows that need no ruling.

## 2. Negative-Space Six-Family Proxy Matrix

| Proxy Family | Measurable Signal | Typical AI Blind Spot | Default Verdict |
| --- | --- | --- | --- |
| **1. Cognitive load** | Root export count (>150–250), synonym groups, >5 positional params, Day-1 concept count | Re-exporting internal constants/test hooks in default barrel; 3–4 verbs for one action | `CUT / SIMPLIFY` |
| **2. 3-AM dread** | Error fields (kind/entity/offset/OS code), CLI inspect/verify/dump presence, default safety | Bare `"corrupt data"` strings; no offline inspector; `close()` silently drops data or `""` switches to RAM | `GUARD / ILLUMINATE` |
| **3. Operational physics** | Blocking I/O under mutexes, unbounded default caps, hidden threads, transitive build weight | `maxBytes = 0` growing forever; `fsync()` or HTTP POST inside global write lock | `GUARD / ILLUMINATE` or `ACCEPT WITH HONESTY` |
| **4. Reading & prose fatigue** | Max file LOC, deep nesting, signature-restating comments, repetitive phrasing | 10k-line monoliths; robotic docstrings restating parameter names | `CUT / SIMPLIFY` (hand off to `pure-refactor-loop`) |
| **5. Lifecycle & portability** | Drain of in-flight handles/callbacks on close, re-entrancy locks, POSIX-only FS ops | `close()` returning while callbacks run; `unlink`/`rename` over open handles on Windows | `GUARD / ILLUMINATE` |
| **6. Negative-space absence** | Missing inverse verbs, runnable 10-line quickstart, clean-room install, honest boundary signs | `put`/`open` without `exists`/`delete`/`readOnly`/`verify`; README starting with allocator tuning | `GUARD / ILLUMINATE` |

## 3. Worked Paradigm Case: Bespoke Codec -> Open Standard

- **Working control:** A storage library builds and fuzz-tests a custom binary
  object serializer (custom magic header, custom field tags, depth/memory
  budgets, subrange validation, forward-compatible field skipping). Every test
  passes.
- **Cell-by-cell interrogation:** Looking at the comparative cell (*"Nearest
  ecosystem landmark: CBOR / MessagePack / JSON named-field encoding"*):
  - **Realization:** The bespoke serializer proved every safety invariant
    (bounds, depth limits, fuzz corpus), yet shipping a private binary format
    forces users to trust an opaque wire format with zero external tooling.
    Deterministic RFC 8949 CBOR needs zero external dependencies to implement
    natively and gives schema-free diagnostic/JSON inspection for free.
  - **Verdict:** `REPLACE CONTROL WITH STANDARD` for the record wire format;
    `KEEP AS MOAT` for the outer crash-safe log/segment framing; reuse the
    control's full test and fuzz suite as the regression oracle.

## 4. Verbatim Cold Auditor Prompts (Strict Quarantine from `local/` and `tmp/`)

Run both passes **cold, read-only, and in parallel** (preferably across two
distinct model families, writing reports into a gitignored handoff folder
against a pinned commit) rather than self-grading in-thread. Under higher
parallelism settings (`turbo` / `max`), you may also fan out subsystem-scoped
read-only deep dives while keeping local verification strictly serialized on
the coordinator.

### A. Positive-Space Lineage & Cell-by-Cell Unbuffering Auditor

```text
You are performing a cold, unbuffered Post-Completion Lineage Audit of
`<REPO_PATH>` (`<COMMIT>`).

Imagine this tool shipped as v0.1, lived in the wild for 3 years, and you are
the principal engineer designing v2 after watching real teams adopt, critique,
and integrate it. Treat the working build as a verified control experiment —
neither sacred nor a failure.

STRICT RULES:
1. READ-ONLY. NEVER read `local/` or `tmp/`. Inspect ONLY tracked public files.
2. NO skimming or averaging away rows. Interrogate EVERY architectural module
   AND EVERY canonical domain feature cell individually.
3. Never compromise a load-bearing architectural moat just to mimic incumbents.

STEPS:
1. Tribal & Surface Anatomy: exact LOC, root exported symbol count, nearest
   human landmarks per module, and where the real tribe diverges from the tribe
   Day-1 readers assume.
2. Cell-by-Cell Attention Interrogation across every module and canonical
   feature row testing: (A) Control-vs-Standard (NIH check), (B) Tribal
   Dissonance / Uncanniness, (C) 3-AM Psychological Safety, (D) Defensible Moat.
3. Final Four-Verdict Table assigning every row exactly one verdict:
   `REPLACE CONTROL WITH STANDARD`, `DE-UNCANNY / COMFORT UPGRADE`,
   `KEEP AS MOAT`, or `PROUD NON-GOAL`.

End with the Top 5 Highest-Leverage Lineage Realizations ranked by multi-year
regret eliminated before release.
```

### B. Negative-Space Unfelt-Pain Proxy Auditor

```text
You are performing a cold Negative-Space Audit (Unfelt-Pain Proxies) of
`<REPO_PATH>` (`<COMMIT>`).

AI authors miss pains they cannot feel biologically: working-memory overload,
autocomplete drowning, 3-AM outage dread, build/latency wait pain, reading
fatigue, and silent lifecycle footguns. Measure concrete structural proxies
across tracked public files — do NOT invent speculative features.

STRICT RULES:
1. READ-ONLY. NEVER read `local/` or `tmp/`. Inspect ONLY tracked public files.
2. Back EVERY finding with an exact count, metric, or `file:line`. ZERO vague
   taste complaints. Prefer subtraction (`CUT / SIMPLIFY`) over new layers.

AUDIT ALL SIX PROXY FAMILIES:
1. Cognitive & Working-Memory Load (root symbol count, synonym entropy, >5
   positional params, Day-1 concept count).
2. Failure-Mode & 3-AM Dread (actionable structured errors, non-program
   inspect/verify/dump hatches, silent-footgun defaults).
3. Hidden Cost & Operational Physics (blocking I/O under locks, hidden threads,
   unbounded default ceilings, dependency/build tax, unmeasured claims).
4. Reading, Diffing & Maintenance Fatigue (monoliths, deep nesting, dead
   sediment, noisy comments, stiff prose).
5. Lifecycle, Teardown & Boundary Leaks (in-flight handle/callback drain,
   double-close/use-after-close, re-entrancy, cross-OS POSIX leaks).
6. Negative-Space Absence (missing inverse verbs, runnable quickstart,
   clean-room install check, honest "when not to use" boundary signs).

RETURN: Quantitative Surface Snapshot, Findings Table sorted by family with
exact metric/`file:line` and verdict (`CUT / SIMPLIFY`, `GUARD / ILLUMINATE`,
or `ACCEPT WITH HONESTY`), plus Top 5 Subtraction / De-Pain Wins.
```
