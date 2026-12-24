---
name: release-refiner
description: >-
  Orchestrate end-to-end pre-release hardening and refinement across three
  separated meta-loops: (1) bounded inner hardening (cold Staff Engineer,
  Adversarial Soundness, and Hostile-Skeptic Venom audits, SemVer gating, blind
  diff convergence with anti-bloat tripwires, full verification, and
  anti-relitigation ADRs — delegating triage to real-world-problem-solver and
  inward architecture to design-coherence-review), (2) outward post-completion
  lineage and unfelt-pain auditing (delegating to ecosystem-lineage-audit), and
  (3) strictly behavior-preserving code-render refactoring (delegating to
  pure-refactor-loop). Use when preparing a library, CLI, or service for a
  release or hardening milestone.
---

# Release Refiner

Preparing software for release with AI reviewers has two symmetric failure
modes:
1. **Shipping too early** — concurrency or teardown crashes, leaked internal
   symbols, broken cross-OS builds, or cowboy incumbent-killer marketing
   contradicted by the implementation.
2. **Never stopping** — chasing an unattainable `10/10` from zero-prior AI
   graders by bloating helpers with hundreds of lines of workarounds for
   unreachable inputs, or mixing correctness fixes, ecosystem standard swaps,
   and massive style refactors into one unreviewable megadiff.

`release-refiner` is a thin outer orchestrator that separates refinement into
**four non-overlapping meta-loops** (starting with an optional Phase 0 premise
and complexity gate before inner hardening) and delegates specialized passes to
the sibling `aifixer` skills instead of duplicating them.

## Core Guardrails (Enforce Before Touching Code)

1. **Git, push & dependency boundaries:** Default to local checkpoint commits
   (never push or tag unasked). Never modify third-party dependencies you do not
   own. Run downstream consumer suites in isolated temporary directories so
   consumer repositories stay read-only and spotless.
2. **Private-history quarantine:** Cold reviewers MUST NEVER read `local/`,
   `tmp/`, private ADRs, or prior scorecards. Never leak private ADR numbers,
   internal iteration/wave labels, model names, or `local/` paths into tracked
   public files or commit messages.
3. **SemVer gate (when a `v1.0.0+` release exists):** Classify every candidate
   change *before* editing as **Patch (`1.0.x`)**, **Minor (`1.x.0`)**, or
   **Breaking (`2.0.0`)**. Never slip breaking signature/export removals into a
   patch or minor release without explicit maintainer approval.
4. **Strict phase ordering:** Run the premise, complexity, and benchmark gate
   first when launching a new architecture or unproven surface (Meta-Loop 0,
   delegated to `premise-audit`), finish correctness and verified tests next
   (Meta-Loop 1), then evaluate outward ecosystem standards and human ergonomics
   on that working control (Meta-Loop 2), then run behavior-preserving code
   render refactoring last (Meta-Loop 3). Never mix phases in one pass.
5. **Never fabricate verification:** Report only builds, tests, sanitizers, and
   cross-OS checks actually executed and observed.

## Parallel Execution Mode (Coordinator-Executes / Parallel-Thinkers)

Cloud AI reasoning uses negligible local CPU/RAM, whereas concurrent compilers,
linkers, sanitizers, and test suites thrash the host machine and introduce
timing flakiness. Decouple AI concurrency from local machine load:

- **Single local build lock (always `1`):** Only the coordinator runs full
  builds, test suites, sanitizers, doc checks, and git commits (using
  RAM-backed temp dirs when available). Parallel workers NEVER run full test
  suites or competing heavy builds.
- **Read-only thinkers & cold auditors (free to fan out):** Run independent
  cold audits, architecture/refactor blueprints, deep bug hunts, and
  cross-family gates concurrently against a pinned commit `<COMMIT>` (when the
  working tree is dirty), writing structured Markdown specs/reports to a
  gitignored coordination folder (e.g. `local/`) while keeping cold reviewers
  strictly quarantined from reading `local/` or `tmp/`.
- **Disjoint-file edit workers (bounded fan-out):** When a blueprint partitions
  edits into strictly disjoint file ownership slices, multiple edit workers
  may apply slices concurrently (allowed at most a lightweight single-file
  syntax/type check), then hand back to the coordinator for **one** unified
  build/test verification pass and commit.
- **User-tunable parallelism knob:** Let the user pick how hard to push AI
  concurrency before large runs — `serial` (`1` thinker, `1` editor),
  `balanced` (default: `3–4` thinkers, `1–2` disjoint editors), `turbo` (`6–8`
  thinkers, `2–3` disjoint editors), or `max` / custom `N` (`8–12+` thinkers,
  up to `N` disjoint editors) — while keeping the local build lock fixed at
  `1`. See [playbook](references/playbook.md) for the full knob table,
  six safety invariants, and per-phase fan-out map.
- **Worker heartbeat file & verification stopping line:** Headless CLI workers
  (`claude -p`, `codex exec`) buffer stdout until exit, so every worker brief
  MUST name a dedicated heartbeat log (e.g. `local/workers/<name>.log`) where
  the worker appends a 1-line timestamped progress entry at each phase and
  before/after any command, plus an explicit **stopping line** forbidding
  unrequested baseline A/B farms, out-of-scope builds, or chasing unrelated
  pre-existing flakes. When a worker drifts past its stopping line, stop and
  re-scope it while keeping the outer cold-review convergence loop intact.
- **Sliced bug hunts at scale:** When one soundness pass is too small for the
  codebase, run `tools/bughunt/bughunt.py`
  ([guide](../../tools/bughunt/README.md)). `--jobs N --drain` runs headless
  readers over a read-only snapshot in slices and exits cleanly once all jobs
  finish (use `bughunt.py events --once` for reactive report wakeups; never
  improvise shell polling loops). The coordinator proves, fixes, and moves each
  report. These readers share a queue in `local/`, so they are thinkers and
  never cold auditors.
- **Non-blocking owner decisions:** Queue each ruling (SemVer tier, Venom
  triage, standard swap, Pareto Leaf) with `tools/asks/asks.py`
  ([guide](../../tools/asks/README.md)) and keep a background
  `asks.py events --once --settle 8` or `asks.py events --wait-all` watcher
  armed (both auto-persist `<dir>/events.cursor` and wake within ~1 s on any
  `NOTE` question or **"Discuss in terminal"** (`t`) handoff; never improvise
  inline bash/Python polling loops around `asks.py`). The user answers on a
  local browser page, and the work that does not depend on the answer goes on.
  An open ask is not an approval.

## Meta-Loop 0 — Premise, Complexity & Benchmark Gate (Mandatory on Extraction / Pivot)

Goal: *"Should this abstraction exist as designed, does it shed host-application
fossils, and do its expressed operations keep airtight complexity, memory
density, and honest benchmarks?"*

**Extraction / Pivot Reset Gate:** Whenever code is extracted, generalized, or
pivoted from a host application into a standalone library, runtime, DSL, or
tool, **prior audit rounds run inside the host application are void** and
Meta-Loop 0 is **mandatory** (never optional) before inner correctness rounds
or publication. Code that was sound inside one host routinely carries
fossilized host vocabulary (closed enums encoding host-only tiers, bespoke
error-prefix knobs, leaked internal re-exports, or single-consumer hooks) that
correctness tests will never flag.

Meta-Loop 1's soundness and Venom passes assume the product's core premise and
benchmark framing are roughly right. Before investing in full release polish of
a new or newly extracted library, runtime, DSL, or protocol, delegate to
**`premise-audit`** to run quarantined cold multi-axis scanners
(`PREMISE_THEORIST.md`, `PREMISE_SRE_CONSUMER.md`,
`PREMISE_COMPLEXITY_BENCH.md`) alongside classic `BRIEF.md` readers in
`tools/bughunt/` (preferring cross-family CLIs such as `claude` + `codex`),
routing:
- non-breaking complexity, memory-density, lock-stall, and benchmark-honesty
  defects straight into **Meta-Loop 1** waves,
- breaking verb/subsystem amputations into `tools/asks/asks.py` for explicit
  owner rulings (delegating multi-wave structural cuts, monorepo peering,
  unifying primitives, contract hardening, and register repositioning to
  **`architectural-convergence`** before entering **Meta-Loop 1**), and
- premature or unproven abstractions onto the back burner with a candid local
  postmortem.

Skip Meta-Loop 0 on routine patch releases or mature systems whose premise is
already proven in production.

## Meta-Loop 1 — Bounded Inner Hardening (Stages 1–6)

Goal: *"Does it work, survive hostile reality, and maintain clean inward
architecture?"*

1. **Stage 1 — Cold Multi-Lens Baseline (read-only, parallel):**
   - **Cold Staff Engineer Audit:** Score architectural significance, usability,
     hostile-skeptic resistance, and release readiness — **always splitting**
     literal binary installability today (external/packaging blockers) from pure
     in-repo engineering quality.
   - **Adversarial Soundness Review:** Line-by-line concurrency, teardown,
     memory/ownership, error-handling, and public export hygiene (`Critical /
     High / Medium / Low`, every item backed by `file:line` and concrete
     trigger).
   - **Hostile-Skeptic ("Venom") Design & Narrative Pass:** Contrast public
     claims (README/docs) against actual implementation locks, durability,
     limits, and defaults. Always triage critiques into **Lethal architectural
     truth** (fix in code), **Narrative self-owns** (fix in docs), and
     **Incumbent dogma to ignore** (defend the real niche).
   - **Inward Architecture Check:** Invoke `design-coherence-review` on
     multi-component systems before locking architecture.
   - **Isolated Mechanical Checks:** Strict warnings-as-errors, cross-OS
     compile checks, native doc build, tests, and read-only downstream suites.
2. **Stage 2 — Calibrated Scoping:** Use `real-world-problem-solver` to split
   findings into **In-scope fixes**, **Deferred external/packaging blockers**
   (never hacked around by vendoring unowned deps), and **Declined / out of
   scope**, obeying the SemVer gate. Align with the user before editing.
3. **Stage 3 — Sliced Implementation:** Land fixes in small verified slices
   (soundness/runtime -> API/ergonomics -> tooling/CI/docs -> regression tests)
   with local checkpoint commits.
4. **Stage 4 — Bounded Blind Diff Convergence:** Run a cold reviewer on
   `base..HEAD`. Fix real user-reachable `Critical / High / Medium` defects
   (never stop early while real crashes, races, leaks, or broken cross-OS builds
   remain), **AND enforce the Anti-Bloat & Correctness-Tunnel Tripwires**
   ([playbook](references/playbook.md)): stop immediately if core files are
   clean and new rounds only poke unreachable inputs, push an auxiliary helper
   past proportionality, churn one helper for 3–4 rounds, complain about
   deferred external blockers, **or if more than 3 inner correctness rounds have
   run on a newly built or extracted library without running Meta-Loop 0
   (`premise-audit`) and Meta-Loop 2 (`ecosystem-lineage-audit`)** — passing
   thousands of fuzz probes proves internal consistency, not clean domain
   generalization or healthy public ergonomics.
5. **Stage 5 — Full Post-Final-Edit Verification Matrix:** Re-run full tests,
   sanitizers, warnings-as-errors, cross-OS builds, docs/examples, and clean-room
   packaging after the final edit.
6. **Stage 6 — Cold Staff + Venom Re-Audit, Anti-Relitigation ADRs & Inner Stopping Line:**
   Run **both** a fresh cold **Staff Engineer Re-Audit** AND a fresh cold
   **Hostile-Skeptic ("Venom") Re-Audit** (strictly blind to `local/`/`tmp/`)
   closing Stage 1 — verifying the before/after trajectory, confirming Venom
   Resistance genuinely moved, and ensuring no new narrative self-owns or
   architectural gaps slipped in (not to chase `10/10`). Record non-obvious
   and stopping-line decisions in gitignored local ADRs so future sessions do
   not re-litigate them, and pause inner polishing once pure in-repo quality
   reaches ~`8.5–9.0 / 10` with zero Critical/High runtime or portability
   defects.

## Meta-Loop 2 — Outward Ecosystem Lineage & Unfelt-Pain Audit

Goal: *"Is this verified control the right artifact for real ecosystems and
humans?"*

- Delegate to **`ecosystem-lineage-audit`** on the completed, tested build
  (running its positive-space cell-by-cell and negative-space proxy audits
  cold — never self-grading in-thread).
- Align with the user on approved standard swaps (e.g., bespoke wire format ->
  open standard) or high-leverage comfort upgrades, record each macro decision
  in its own local ADR, and **re-enter Meta-Loop 1 (Stages 3–6)** — including
  Stage 4 blind diff convergence, Stage 5 full verification, and Stage 6 cold
  Staff + Venom re-audit — using the control's tests and fuzzers as the
  regression oracle.

## Meta-Loop 3 — Pure Code-Render Refactoring

Goal: *"Is the code render itself clean, minimal, and easy for a stranger to
own — with zero behavioral change?"*

- Delegate to **`pure-refactor-loop`** only after behavior and public contracts
  are locked.
- Whenever the **Bug-Discovery Circuit-Breaker** surfaces a real defect, pause
  the refactor commit cleanly, drop back into **Meta-Loop 1 (Stages 3–5)** for
  a discrete `fix(...)` + regression test commit, then resume Meta-Loop 3.
- Require **cross-family convergence** before exiting Meta-Loop 3 (the
  authoring model family cannot declare `CONVERGED_AT_PARETO_LEAVES` solo).
- Once Meta-Loop 3 exits, re-running Meta-Loop 1 (or any lens such as Venom)
  is the maintainer's explicit choice to take another full turn.

See [playbook](references/playbook.md) for the Meta-Loop 1 verbatim cold
auditor prompts, Anti-Bloat Tripwires, SemVer calibration table, and
Anti-Relitigation ADR template.
