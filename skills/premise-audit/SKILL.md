---
name: premise-audit
description: >-
  Stress-test the existential premise, primitive minimality, real-consumer
  fitness, asymptotic guarantees, and benchmark honesty of a library, runtime,
  DSL, protocol, or platform before release or multi-month polish. Collides
  quarantined cold high-reasoning scanners across three orthogonal axes (First-
  Principles Theorist / Verb Audit, Production SRE / Real-Consumer Auditor,
  and Complexity & Benchmark Honesty Auditor), integrates directly with
  tools/bughunt/ parallel reader queues and tools/asks/ local web decision
  boards, and routes every finding to Pull Thread, Amputate/Collapse,
  Back-Burner with Postmortem, or Defend with Honesty. Refuse on routine bug
  fixes, mature proven systems, or small single-purpose utilities.
---

# Premise Audit

Iterative AI-assisted development has a quiet failure mode that unit tests never
catch: **premise drift under go-along bias.** Every test passes because tests
only verify that an implementation obeys its own assumptions. Meanwhile, the
codebase accumulates twenty overlapping verbs where six orthogonal primitives
belong, speculative middleware nobody calls, L2-cache-resident microbenchmarks
that hide real-scale degradation, hidden quadratic loops inside "intentionally
minimal" APIs, or an ambitious abstraction that solves a category of bugs
production teams work around for free while introducing unfamiliar failure
modes of its own.

`premise-audit` breaks the echo chamber **before** you invest in release
hardening (`release-refiner`) or public positioning. It runs a cold,
quarantined multi-axis gauntlet — optionally fanned out through
[`tools/bughunt/`](../../tools/bughunt/README.md) and triaged with the owner
through [`tools/asks/`](../../tools/asks/README.md) — to answer one direct
question: **should this ship as-is, get deep surgery, lose half its surface,
or go on the back burner?**

## Negative Gate — When NOT to Use This Skill

Refuse a full premise audit when the target is:
- A narrow bug fix, single-PR review, or routine feature ticket (use
  `real-world-problem-solver`).
- A mature, production-proven system with external users whose core premise is
  already validated by real adoption (use `design-coherence-review` or
  `release-refiner` directly).
- A small, single-purpose script or glue utility where plain code review
  suffices.

## Core Guardrails

1. **Private-history quarantine:** Cold scanners MUST inspect a clean, read-only
   snapshot of tracked code, docs, tests, and benchmarks (plus any real
   downstream consumer repo if available). NEVER feed private `local/` notes,
   prior chat logs, author doubts, or earlier scorecards to cold scanners.
2. **Peer register, not student feedback:** Prompt scanners to critique the
   work as a peer claiming a genuine technical contribution. Polite "great
   foundation, minor suggestions" padding is a scanner failure; discard and
   re-run if a scanner softens its findings.
3. **Never silently amputate public APIs:** Non-breaking complexity, memory,
   concurrency, and benchmark-honesty fixes can be executed directly once
   proven. Breaking API removals, verb collapses, or back-burner decisions MUST
   be queued for explicit owner ruling (via `tools/asks/` or a plain decision
   table).
4. **Never fabricate verification:** Every complexity claim, memory count,
   benchmark number, or bug report must cite exact `file:line` paths and
   reproducible measurements actually executed.
5. **Preserve intentional non-goals — enforce the Narrow-Expressivity
   Invariant:** Refusing to build a general query planner, distributed lock
   manager, or dynamic plugin engine is often the *right* engineering choice.
   Never bully a focused tool into becoming a bloated incumbent. Instead,
   enforce the bargain: **less expressivity must buy airtight asymptotic
   complexity and bounded memory for every operation the system DOES express.**
6. **The watcher is software — never improvise polling loops:** When running
   `tools/bughunt/bughunt.py` or `tools/asks/asks.py`, NEVER wrap them in
   ad-hoc bash or Python `while`/`sleep` polling loops (which break on rate
   limits or silently swallow user `NOTE` questions and `DISCUSS` handoffs).
   Always use their built-in watcher flags (`bughunt.py run --drain`,
   `bughunt.py events --once`, `asks.py events --once --settle SEC`,
   `asks.py events --wait-all`, and `asks.py status`).

## The Four-Stage Premise Gauntlet

### Stage 0 — Explicit Thesis Manifesto (5 Lines, Cold)

Before launching any scanner, write a 3–5 sentence thesis stating plainly:
1. What single hard problem the system claims to solve.
2. What category of bugs, latency, or operational cost it claims to eliminate.
3. What it explicitly refuses to be (proud non-goals).
4. Which real downstream consumer or workload proves its value.

Hand this short thesis alongside the read-only codebase snapshot so critics
test the actual claim instead of inventing a strawman.

### Stage 1 — Three-Axis Cold Collision (Parallel Scanners)

Launch three independent cold, read-only scanners in parallel (either as
isolated subagents or via `tools/bughunt/bughunt.py` using the starter
templates in `tools/bughunt/templates/`):

- **Axis A — First-Principles Theorist & Verb Audit
  (`PREMISE_THEORIST.md`):**
  Tests *calculus vs. framework*. Audits every public verb, macro, config knob,
  and subsystem: which verbs are redundant wrappers or leaky implementation
  details that collapse cleanly into fewer orthogonal primitives? Performs a
  **Host-Vocabulary & Closed-Enum Extraction Leak Audit**: flags closed enums,
  fixed rank/tier names, bespoke error-prefix parameters, or single-consumer
  UI/banner hooks fossilized from an originating host app that should be open,
  user-defined, or evicted upward. Checks where the design accidentally
  competes on an incumbent's home turf while lacking its guarantees, and what
  feels socio-technically uncanny to a senior adopter on Day 1.
- **Axis B — Production SRE & Real-Consumer Auditor
  (`PREMISE_SRE_CONSUMER.md`):**
  Audits the system against real production conditions and actual consumer
  code (mounted read-only via `--read DIR` when present). Applies the
  *Empirical Value Test*: does this delete high-cost production incidents, or
  does it replace cheap, survivable boilerplate with unfamiliar runtime state,
  lock stalls, or opaque recovery? Checks whether real consumers actually use
  the headline primitives or quietly route around them.
- **Axis C — Algorithmic Guarantee & Benchmark Honesty Auditor
  (`PREMISE_COMPLEXITY_BENCH.md`):**
  Audits asymptotic complexity, memory density, lock-held I/O or teardowns,
  and every performance claim in `benchmarks/` and `README.md`. Flags hidden
  `O(N²)` scans, unbounded RAM materialization in verification or CLI tools,
  lock-held syscalls, and distorted benchmarks (L2/L3-resident working sets,
  zero-mutation teardown timing, RAM-disk `fsync`, uncontended cache hits,
  insert-only curves hiding overwrite cost, or skewed early-exit queries).

### Stage 2 — The Convergence Matrix

Do not react to individual critiques in isolation. Collide Axes A, B, and C
into a four-zone Convergence Matrix before writing code:

| Zone | Pattern | Interpretation | Default Action |
| --- | --- | --- | --- |
| **1. Convergent Killers** | Theorist + SRE/Complexity independently flag the same flaw | Highest-signal structural or empirical defect | Fix immediately or queue for amputation |
| **2. Purism vs. Pragmatism** | Theorist objects to inelegance; SRE confirms real value and low blast radius | Practical framework vs. formal calculus tension | Present trade-off honestly to owner; do not over-formalize blindly |
| **3. Sound Premise, Broken Execution** | Theorist approves core model; SRE/Complexity exposes `O(N²)`, RAM leaks, lock stalls, or rigged benchmarks | Core value is real; implementation failed the Narrow-Expressivity Invariant | **Pull the thread relentlessly** via bounded bug-fix waves |
| **4. Unproven / Premature Premise** | Neither real consumers nor theory justify the abstraction boundary yet | Risk of ego-driven premature release | **Back-burner cleanly** with a date-stamped local postmortem |

### Stage 3 — Four-Way Disposition (`bughunt` + `asks` Mash-Up)

Route every matrix item to exactly one track:

1. **Pull Thread (Non-breaking execution defects):**
   Feed complexity, unbounded-RAM, lock-stall, durability, and benchmark-honesty
   findings into a `tools/bughunt/` queue (`new/` -> `doing/` -> `fixed/`) —
   optionally pairing the three premise scanners with standard line-by-line
   `BRIEF.md` bug-hunt slices over the same frozen snapshot so conceptual flaws
   and concrete bugs are discovered in one unified hunt. Fix in bounded,
   locally committed waves with regression tests, sanitizers, and honest
   before/after benchmarks, then run a fresh cold verification pass over the
   combined diff.
2. **Amputate / Collapse (Breaking surface cuts):**
   Queue every proposed feature deletion, verb collapse, or default change in
   `tools/asks/asks.py` (`serve` pops open a local browser decision board;
   `events --once --settle 8` or `events --wait-all` auto-persists its cursor,
   coalesces rapid clicks, and wakes immediately on any `NOTE` question or `t`
   `DISCUSS` terminal handoff). Keep each ask short: before/after surface,
   blast radius, concrete options, and a recommendation.
3. **Back-Burner with Postmortem (Premature release):**
   Write a candid, date-stamped report in `local/postmortem-YYYY-MM-DD-*.md`
   preserving both the collision evidence and what would have to change for the
   project to earn promotion later. Stop investing polish time until those
   conditions exist.
4. **Defend with Honesty (Intentional non-goal):**
   Keep the deliberate constraint and state its boundary plainly in docs and
   benchmarks so adopters never discover it by surprise at 3 AM.

## Detailed Reference

See [references/playbook.md](references/playbook.md) for the full `bughunt` +
`asks` mash-up command recipe, exact scanner prompt templates, benchmark
audit checklist, Convergence Matrix worksheet, and stopping criteria.
