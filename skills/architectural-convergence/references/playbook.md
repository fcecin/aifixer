# Architectural Convergence Playbook

Concrete field guide for driving an AI-accelerated codebase from post-critique
sprawl ("15% of 15 papers") to a tight, honest, convergent architecture without
code-plowing or defeatism.

---

## 1. The Scar-Tissue Diagnostic Rubric

Before arguing for or against any contested feature, fill in this 5-question
rubric. A feature that triggers **two or more red flags** is a prime candidate
for **Move 1 (Amputate)** or **Move 2 (Peer, Don't Fuse)** rather than clever
synthesis:

| Question | Healthy Component | Scar-Tissue Generator |
| --- | --- | --- |
| **1. Lock & Lifecycle Tax** | Reuses existing lock order and teardown cleanly | Adds a new lock tier, condvar, refcount path, or shutdown drain edge case |
| **2. Hot-Path Branching** | Zero or one trivial check on unrelated core operations | Forces linear scans, extra flags, or fallback branches inside unrelated core writes/reads |
| **3. State-Space Multiplication** | Orthogonal to existing modes (`+1`) | Multiplies testing and failure modes across every existing config (`N × M`) |
| **4. Shared-Grammar Temptation** | Naturally expresses itself via an existing core primitive | Only stays cohesive if you invent a new meta-abstraction solely to hold two unrelated things together |
| **5. Real Consumer Pull** | Exercised by real workloads or primary examples | Zero real callers, or only exercised by its own synthetic unit tests |

---

## 2. Register & Liability Architecture Worksheet

Software occupies a social and economic register the moment its README, API
names, and benchmarks go public. Audit every implicit promise before shipping:

| Surface Signal | Implicit Liability Inherited | Convergence Fix (Move 6) |
| --- | --- | --- |
| Calling an in-RAM store a "general embedded database" | Users expect out-of-RAM datasets, SQL joins, and multi-process writers | Name the actual category plainly (e.g., durable single-process shared memory / working-set store) and state non-goals above the fold |
| Naming an `O(N)` scan `.Len()` beside an `O(1)` `.Len()` | Callers assume `O(1)` inside hot loops | Rename or remove (`Count()`), documenting exact complexity |
| Exposing a `MaxBytes` knob that ignores metadata/buffers | Operators trust it to prevent OOM kills under container cgroup limits | Cap total estimated RAM (payloads + index nodes + buffers + retired blocks) or rename honestly |
| Accepting `sync = false` on a strict-durability handle and silently ignoring it | Callers assume either fast unsynced behavior or strict enforcement, leading to wrong mental models | Return an explicit invalid-argument error on contradictory flags |
| Documenting incident recovery as "write a custom program calling `RecoverX()`" | Operators cannot recover a crashed store at 3 AM from a shell | Ship explicit CLI recovery verbs with safe dry-run default and explicit `--accept-data-loss` confirmation |
| Reporting only warm L2/RAM-disk wins while omitting cold/contention/trade-off rows | Senior evaluators dismiss the entire project as dishonest on first inspection | Publish full quiescent benchmark tables covering cold working sets, contention, and honest regressions alongside wins |

---

## 3. Dependency-Ordered Wave Template

Batch breaking decisions onto `tools/asks/` (or a compact owner table) first.
Once rulings are locked, map them onto four ordered waves — never mix
amputations, new primitives, and doc/benchmark refreshes in a single commit:

```markdown
## Convergence Wave Plan — <project> @ <base-commit>

### Wave 1 — Amputations & Peering (shrink first, net negative LOC)
- Cut: <scar-tissue feature A>, <unused middleware B>, <misleading helper C>
- Peer/Unbundle: <valuable sibling subsystem D> (explicit narrow seam, independent config)
- Gate: full unit tests + examples + local checkpoint commit

### Wave 2 — Surface Collapse & Contract Hardening
- Collapse: <redundant overload family> -> <unified key/type constraint>
- Demote: <internal data structure> -> private/internal namespace
- Close contracts: <total-RAM quota>, <contradictory flag rejection>, <monotonic versions>, <read-only vs explicit repair>
- Gate: full unit tests + fault/crash tests + local checkpoint commit

### Wave 3 — Missing Unifying Primitive & Operator Recovery
- Primitive: <compose upper layer onto core Tx/stream primitive>; route standalone mutators through it
- Recovery: <CLI recovery verbs + safe dry-run + actionable verify hints>
- Gate: multi-thread stress tests + crash model + CLI tests + local checkpoint commit

### Wave 4 — Repositioning, Specs & Quiescent Benchmarks
- Reposition: README headline, fit/non-goal boundaries, package metadata
- Specs & runnable docs: update wire/policy docs and verify every embedded snippet
- Benchmarks: run strictly QUIESCENT (no concurrent compiles/tests) on real disk + tmpfs; publish all rows honestly
- Gate: doc link checks + snippet checks + local checkpoint commit

### Final Gate — Full Matrix + Cold Convergence Re-Audit
- Full test suite + ASan/LSan + TSan (or language equivalents)
- One fresh cold high-reasoning verification pass quarantined from private notes
- Fix any verified regression, re-run affected gates, commit locally
```

---

## 4. Coordinating with `tools/asks/` and `tools/bughunt/`

- **Owner decision board (`tools/asks/`):** Keep every breaking ruling to one
  card (`<= 12` lines, 2–3 concrete options, explicit recommendation). Use
  `asks.py events --dir <dir> --wait-all` (or `--once --settle 8`) and mark
  each item complete with `asks.py done` as each wave commits. Never write ad-hoc
  `while`/`sleep` polling loops around `asks.py`.
- **Cold convergence re-audit (`tools/bughunt/`):** After Wave 4 commits, freeze
  a clean read-only snapshot of `HEAD` (`bughunt.py snapshot create`) and run
  1–2 focused cold readers (`bughunt.py run --jobs 2 --drain`) over the changed
  subsystems. Keep private `local/asks/` notes and author rationales strictly
  **out** of the snapshot so the cold verifier tests the actual code and docs
  with zero confirmation bias. Clean up the snapshot (`bughunt.py snapshot clean`)
  when finished.

---

## 5. Cold Convergence Re-Audit Prompt Template

Use this quarantined prompt for the final post-Wave-4 cold verification pass:

```markdown
You are a cold, independent systems reviewer auditing a read-only snapshot of
`<repo>` at `<commit>`. Do NOT edit or run code; inspect the assigned files
line by line.

Focus on real defects in the restructured subsystems:
1. Concurrency & lock ordering (deadlocks across multi-resource commits,
   DDL vs concurrent transactions, reader/writer teardown races).
2. Crash consistency & recovery (clean-close shortcuts that could misfire after
   an unclean crash or failed fsync, recovery commands that could silently drop
   newer-format or healthy data).
3. Contract fidelity (quotas under concurrent allocations/pinned readers,
   contradictory flag rejection, version monotonicity across restart/delete,
   read-only APIs mutating disk).
4. Code-vs-spec alignment (wire format offsets, error kinds, CLI hints, and
   README/doc claims matching the exact implementation).

Report ONLY concrete, provable defects with exact `file:line`, trigger sequence,
wrong result, and minimal fix. If the implementation is sound, return a brief
clean-audit confirmation with zero padded findings.
```

---

## 6. Stopping Line

Stop architectural convergence and hand off to normal maintenance or
`release-refiner` once:
1. Every approved scar-tissue cut, peering boundary, unifying primitive, and
   contract fix is landed and locally committed.
2. Public positioning, specs, runnable docs, and quiescent benchmarks agree
   with the implementation 100%.
3. Full test suites and sanitizers pass cleanly.
4. The final cold convergence re-audit reports zero genuine correctness,
   concurrency, crash-safety, or contract regressions (or every verified
   finding has been fixed and re-tested).
