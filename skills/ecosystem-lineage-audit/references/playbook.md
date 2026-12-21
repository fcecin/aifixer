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

## 4. Cold-Audit Output Template

```markdown
### Surface & Tribal Anatomy
- Total LOC / root exported symbol count / module-to-landmark table.
- Actual tribe vs. Day-1 assumed tribe (and where expectations collide).

### Positive-Space Cell-by-Cell Verdicts
| Axis / Module | Current Behavior | Nearest Standard / Incumbent | Verdict | Concrete Action or Moat Rationale |
| --- | --- | --- | --- | --- |

### Negative-Space Unfelt-Pain Findings
| Family | Metric / `file:line` | Human Pain Triggered | Verdict | Concrete Simplification or Guard |
| --- | --- | --- | --- | --- |

### Top 5 Highest-Leverage Pre-Release Moves
1. ...
```
