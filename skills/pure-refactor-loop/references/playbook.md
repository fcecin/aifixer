# Pure Refactor Loop Playbook

Quantitative X-Ray metrics, anti-theater checks, circuit-breaker templates, and
cold-gate prompts supporting `SKILL.md`.

## 1. Quantitative X-Ray Metrics (Before & After Every Wave)

Track these mechanically across source files (excluding generated code):

- **File distribution:** total files, max file LOC, count of files > 1,500 LOC.
- **Function complexity:** count of functions > 100 LOC and > 150 LOC, max
  function LOC, max and high-tail (> 20 / > 30) cyclomatic branch count.
- **Nesting depth:** max indentation depth and count of deep lines (depth >= 6).
- **Duplication:** raw repeated error constructors, duplicate exact error
  literals, repeated validation/IO ladders.
- **Public API parity:** diff exported symbol sets against baseline (`0` added,
  `0` removed, `0` renamed).

## 2. Anti-Theater Check (Before Any Split or Extraction)

Reject a proposed refactor if it fails this three-question test:

1. **Hop test:** Does reading the main control flow now require jumping across
   *more* files or 5-line pass-through functions without removing real
   complexity? If yes -> **reject** (keep cohesive linear code together).
2. **Invariant test:** Does every new file or helper own a real phase, data
   invariant, or repeated mechanism (rather than slicing one linear routine into
   arbitrary numbered steps)?
3. **Behavioral lock test:** Does the change alter lock scope, syscall order,
   boundary comparisons, error kinds/messages, or object lifetimes? If yes ->
   **reject** (not a pure refactor).

## 3. Bug-Discovery Circuit-Breaker Sequence

```text
1. STOP active refactor wave immediately.
2. Verify & commit completed pure-refactor work:
   refactor(<scope>): partial wave (<summary>) — paused on <bug>
3. Add regression test + minimal root-cause fix + full verify:
   fix(<scope>): <bug summary>
4. Resume pure refactoring from the clean post-fix commit.
```

When step 3 needs a ruling (is it a bug, and which fix), queue it with
`tools/asks/asks.py` ([guide](../../../tools/asks/README.md)). Until the answer
comes, keep the current behavior and go on with slices that do not touch the bug.

## 4. Verbatim Cold-Gate Prompts (Quarantined from `local/` and `tmp/`)

### A. Pure-Refactor Equivalence Gate (`wave_base..HEAD`)

```text
You are a cold, adversarial Pure-Refactor Equivalence Auditor reviewing git
range `<BASE>..HEAD` in `<REPO_PATH>`.

STRICT RULES:
1. READ-ONLY. NEVER read `local/` or `tmp/`. Inspect ONLY `git log -p <BASE>..HEAD`
   and tracked public files.
2. Do NOT relitigate features or architecture. Your sole job is proving
   behavioral equivalence (or catching any violation) for every `refactor(...)`
   commit independently from isolated `fix(...)` commits.

CHECK EVERY `refactor(...)` COMMIT FOR:
- Behavioral drift: boundary conditions (`<` vs `<=`), error kinds/codes/messages,
  async hop/turn depth, retry/fallback order, defaults, validation order, or
  lock/syscall/resource cleanup order.
- Smuggled bug fixes (even beneficial ones!) bundled inside a `refactor(...)`
  commit instead of split via the Bug-Discovery Circuit-Breaker.
- Public API / wire-format / ABI / doc-example drift (exports added, removed,
  or renamed; export-exclusion list drift).
- Concurrency/lifetime/memory hazards introduced during splits or extractions.
- Anti-theater check: flag extractions that increase cognitive hops without
  removing real complexity.

RETURN:
- Verdict first: `EQUIVALENT: 0 Behavioral Drifts / 0 Smuggled Fixes / 0 Hazards`
  OR `VIOLATION: X Behavioral Drifts / Y Smuggled Fixes / Z Hazards`.
- Every violation with `<commit>`, `file:line`, semantic delta, and action
  (revert/restore vs. split through Circuit-Breaker).
```

### B. Cold Clean-Code & Refactoring Masters Gate (+ 2-Part Before/After Calibration)

```text
You are a cold, principal-level Clean-Code, Refactoring & Systems Craft Master
evaluating `<REPO_PATH>` (`<COMMIT>`) with zero prior context.

Internalize canonical craft discipline (Fowler, Ousterhout, Kernighan & Pike,
Martin stripped of enterprise dogma, Hunt & Thomas) — distinguishing genuine
simplicity from Clean-Code wrapper theater.

STRICT RULES:
1. READ-ONLY. NEVER read `local/` or `tmp/`. Inspect ONLY tracked public files.
2. Strictly behavior-preserving refactors ONLY. Report any accidentally spotted
   latent bugs in a separate section (never mix into refactor suggestions).
3. Ground EVERY finding in exact `file:line` and concrete metrics (LOC, nesting,
   hop count, synonym count, exclusion-list length). ZERO shallow-wrapper theater.

PHASE 1 — COLD AUDIT OF HEAD ONLY (strictly BEFORE inspecting git history):
Audit 5 axes (0.0–10.0 each + Overall Score):
1. Decomposition & Cohesion (god-files > 1.5k LOC, long multi-phase procs,
   mixed unrelated concerns in one file, real seams vs shallow wrappers).
2. Naming & Canonical Lexicon (synonym clusters, misleading verbs, stale terms).
3. Deduplication & DRY (repeated ownership/lifecycle/state-machine machinery
   across peer abstractions, repeated parsing/decoding ladders).
4. Control-Flow & Invariant Legibility (deep nesting, invariant header boxes,
   5-minute cold-maintainer comprehension via `ARCHITECTURE.md` + source).
5. Module & Export Boundary Hygiene (positive private/public seams vs. fragile
   hand-maintained `export ... except` blacklists and exposed mutable internals).

Classify every item strictly into:
- Dominated Findings (strictly better refactors with no meaningful tradeoff).
- Latent Bugs (separate section for Circuit-Breaker isolation).
- Equal-Weight Pareto Leaves (Pattern A vs. Pattern B of comparable weight).
Verdict: `CONVERGED_AT_PARETO_LEAVES` OR `ANOTHER_WAVE_EARNED`.

PHASE 2 — OBJECTIVE BEFORE (`<BASELINE>`) -> AFTER (`<COMMIT>`) CALIBRATION
(ONLY AFTER freezing Phase 1 scores):
Inspect `git diff --stat <BASELINE>..<COMMIT>` and compare key files at
`<BASELINE>` vs `<COMMIT>`. Output a 5-axis + Overall Before -> After table
with deltas and a blunt 3-sentence cold-maintainer verdict.
```

## 5. Parallel Wave Execution (Spec-First Disjoint Slicing)

To maximize AI throughput without thrashing local CPU/RAM/disk with concurrent
compiles and test runs, use the **Coordinator-Executes / Parallel-Thinkers**
pattern tuned to the user's parallelism knob (`serial` / `balanced` / `turbo` /
`max`):

1. **Blueprint fan-out (read-only, pinned commit):** Spawn concurrent read-only
   architect thinkers against pinned `<COMMIT>` to write exact Markdown wave
   specs (`local/refactor/wave_NN_spec.md`), lexicon specs, and frozen
   cross-family Masters baselines — each spec MUST include an explicit
   `Slice -> Owned Files` table with zero file overlap.
2. **Disjoint edit fan-out (no test storms):** Dispatch 1 edit worker per
   disjoint slice. Workers apply edits from the blueprint and may run at most a
   single lightweight syntax/type check on their own files — NEVER full test
   suites, sanitizers, or git commits.
3. **Single coordinator verification & commit:** After all slices in the wave
   finish, the coordinator inspects the combined diff, runs **one** full
   verification matrix (tests, sanitizers, cross-OS checks, doc checks), emits
   the clean `refactor(...)` commit, and fires the cold Equivalence Gate (and
   next-wave thinkers) concurrently.
4. **Circuit-Breaker discipline:** Parallel thinkers and edit workers NEVER fix
   newly discovered bugs inside a refactor slice; they append them to a
   `Latent Bugs Discovered` section so the coordinator pauses refactoring and
   lands an isolated `fix(...)` + regression test commit cleanly.

## 6. Stopping-Line Decision Table

| State | Action |
| --- | --- |
| Monoliths (> 1.5k LOC), giant export-exclusion blacklists, long multi-phase procs, deep nesting, or cross-module SSoT leaks remain | Continue next wave |
| Authoring model family calls `CONVERGED_AT_PARETO_LEAVES` | **DO NOT STOP YET** — run Cold Clean-Code Masters Gate on at least one (ideally two) **independent model families** |
| Equivalence clean + **cross-family** Masters panel confirms `0` Dominated Findings (only Equal-Weight Leaves) | **STOP** — write `local/refactor/99_final_scorecard.md` with Equal-Weight Leaves + multi-judge 2-part calibration |
| Structural/boundary/complexity targets met + consecutive waves yield only minor local residue or explicit budget reached | **STOP** — record deferred residue, Equal-Weight Leaves, and multi-judge 2-part calibration |

Queue each Equal-Weight Leaf that needs a maintainer ruling with
`tools/asks/asks.py`, with one tray for each pattern. The loop does not wait for
the answer.
