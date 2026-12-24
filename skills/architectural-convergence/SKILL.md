---
name: architectural-convergence
description: >-
  Converge an AI-accelerated codebase architecturally after a premise audit or
  adversarial peer review reveals sprawling multi-paper feature fusion, cross-
  cutting scar tissue, or miscalibrated social/economic/liability register
  expectations — without plowing 4x more glue code to force broken abstractions
  to pass and without defeatist abandonment of a strong core. Applies the
  Scar-Tissue Litmus Test, refuses high-IQ shared-grammar traps, executes
  Seven Convergence Moves (amputate scar generators, peer in a monorepo without
  N×M fusion, demote internal scaffolding, pull the thread onto one missing
  unifying primitive, close dishonest contracts, reposition register and
  liabilities, or quarantine premature upper layers) in human-gated, locally
  committed dependency waves followed by cold verification. Refuse for routine
  bug fixes, greenfield blank-page design, or purely behavior-preserving
  refactors on already-converged systems.
---

# Architectural Convergence

AI-accelerated engineering has a distinctive post-prototype predicament. In a
few days, an AI can assemble a system that compiles, passes hundreds of tests,
and implements "15% of 15 papers" — yet when a harsh theoretical and
operational critique hits (`premise-audit` or senior peer review), the codebase
reveals a structural snag: ~5–15% of the surface fights the rest of the system,
generates disproportionate locking/recovery scar tissue, or claims an ambitious
product register whose social, economic, and operational liabilities the
project does not actually want to own.

At that moment, two reflexes both fail:
1. **Code-plowing into 4× sprawl:** Treating architectural friction as a coding
   puzzle ("I can synthesize a shared grammar and make every feature work
   together"), piling on locks, flags, and conditional branches until the
   codebase collapses under N×M complexity.
2. **Defeatist abandonment:** Declaring the entire system worthless because
   part of the surface is over-claimed or an upper layer is premature.

`architectural-convergence` is the situational post-critique remediation
discipline that bridges `premise-audit` and `release-refiner`: it drives a
working but over-sprawled system to a sharp, honest, convergent architecture
through human-guided structural waves.

## Negative Gate — When NOT to Use This Skill

Refuse heavyweight architectural convergence when:
- The task is a localized bug fix or bounded PR review (use
  `real-world-problem-solver`).
- Nothing has been built yet and you are designing layers from scratch (use
  `layered-system-architect`).
- The public architecture and positioning are already sound and you only want
  cleaner internal decomposition without changing behavior or APIs (use
  `pure-refactor-loop`).
- You have not yet diagnosed whether the system's premise holds (run
  `premise-audit` first).

## Core Principles

1. **The Scar-Tissue Litmus Test (Keep vs. Delete):**
   Do not judge a feature by whether it works in isolation or passes unit
   tests. Judge it by whether it **fights the rest of the system and generates
   cross-cutting scar tissue** — extra lock tiers, shadow state machines,
   special-case recovery branches, duplicate durability semantics, or hidden
   complexity inside hot paths. If a low-leverage feature taxes every core
   invariant around it, amputate it.
2. **Refuse the Shared-Grammar Trap:**
   A smart engineer or frontier model can almost always zoom out high enough to
   invent a clever logical nexus uniting any two orthogonal features. **Just
   because a shared grammar exists does not make keeping both strategic.**
   When unification multiplies state combinations (`N × M`) or blurs the core
   contract, cut or separate instead of synthesizing.
3. **Architecture Includes Economic, Social, and Liability Register:**
   A project's names, verbs, headline pitch, and comparison table are
   architectural commitments, not cosmetic marketing. If a system adopts the
   vocabulary and shape of a general database, broker, or distributed framework,
   it inherits the social expectations and 3-AM operational liabilities of that
   category. In an era where AI makes ambitious code cheap to generate, authors
   are not exempt from the register their published software claims — converge
   the claimed register to the exact guarantees the system owns and defends.
4. **Net Negative LOC Is a Success Metric:**
   During convergence, deleting scar tissue and collapsing redundant verb
   families while *increasing* real composability and throughput is the gold
   standard. Measure progress by deleted state machines, eliminated flags, and
   honest contracts — not lines added.
5. **Gate Breaking Rulings on the Human Author:**
   Never silently amputate public APIs, split packages, or rewrite product
   positioning without owner sign-off. Batch breaking choices onto a concise
   decision queue (e.g., `tools/asks/` or a structured options table) with
   scar-tissue cost, blast radius, and a clear recommendation — then execute
   the approved rulings cleanly in ordered waves.
6. **Never Fabricate Verification:**
   Only report builds, tests, sanitizers, or benchmarks you actually executed
   after the final edit.

## The Seven Convergence Moves

Route every post-critique architectural defect to the sharpest move that
resolves the root friction without code-plowing:

| Move | When to Apply | Concrete Action |
| --- | --- | --- |
| **1. Amputate Scar Generators** | A feature has minimal real usage and forces extra locks, linear scans, parallel lifecycle state, or error classes onto the core. | Delete the feature, its tests, and its doc promises cleanly. |
| **2. Peer, Don't Fuse (Monorepo Unbundling)** | A secondary subsystem is genuinely valuable, yet forcing it into `N × M` fusion with the primary engine creates mutual distortion. | Keep both as peered sibling packages/modules in the same repository with a narrow boundary and independent contracts (no fused locks or false cross-store atomicity). |
| **3. Demote Internal Scaffolding** | An internal data structure or helper was exported "just in case," freezing implementation freedom and inflating the root API. | Move it to an internal/private namespace so callers depend only on the stable domain surface. |
| **4. Pull the Thread onto One Missing Primitive** | Several ad-hoc verbs, coarse mutexes, or leaky workarounds exist because an upper layer bypasses a core primitive (e.g., transactions, streams, or capabilities). | Add the single missing composition seam and route existing standalone verbs through it — collapsing special cases while unlocking atomicity and concurrency. |
| **5. Close Dishonest Contracts** | Advertised guarantees are narrower than the code implies (partial memory quotas, silently ignored flags, mutating "read-only" walkers, missing CLI recovery verbs, ABA-prone revisions). | Align code, errors, and CLI escape hatches with the exact promise: cap total estimated footprint, reject contradictory flags with an invalid-argument error, separate read from repair, and ship offline operator recovery commands. |
| **6. Reposition Register & Shed Unowned Liabilities** | The core is strong, but the pitch and docs invite comparison against the wrong incumbent category or hide sharp edges. | Rewrite positioning, fit/non-goal tables, specs, and quiescent benchmarks around the true high-value niche; state every boundary plainly. |
| **7. Quarantine Premature Upper Layers** | A lower substrate is simple and solid while an upper abstraction/DSL built atop it failed premise validation. | Back-burner the upper layer cleanly with a date-stamped local postmortem and focus convergence on the proven substrate; refuse both defeatist scrapping and blind code-plowing. |

## Human-Guided Convergent Wave Protocol

Execute approved architectural changes in **four dependency-ordered waves**,
committing locally after every verified wave so progress is durable and
bisectable:

1. **Wave 1 — Amputations & Peering First:**
   Remove scar generators and untangle fused subsystems before touching core
   primitives. Deleting dead complexity shrinks every subsequent diff and
   eliminates false constraints.
2. **Wave 2 — Surface Collapse & Contract Hardening:**
   Collapse redundant overloads/aliases, demote private scaffolding, and close
   quota, flag, error, revision, and durability contract gaps.
3. **Wave 3 — Unifying Primitive & Operator Recovery:**
   Land the missing composition primitive (unifying standalone paths onto it)
   and add explicit operator recovery/escape-hatch verbs so runbooks never
   require writing custom recovery code during an incident.
4. **Wave 4 — Repositioning, Docs & Quiescent Benchmarks:**
   Update README positioning, byte-level/policy specs, runnable examples/guides,
   and fresh **quiescent** benchmarks (zero concurrent compiles/tests) showing
   exact post-surgery numbers — including any honest trade-offs.
5. **Final Gate — Full Verification + Cold Convergence Re-Audit:**
   Run the full test matrix, runnable docs, sanitizers, and **one fresh cold
   verification pass** (quarantined from private decision notes, e.g., via
   `tools/bughunt/`) over the combined waves to verify zero regressions in
   concurrency, crash safety, contracts, or docs. Fix any real defect found,
   then stop cleanly (handing off to `release-refiner` or `pure-refactor-loop`
   only when ready to ship).

## Detailed Reference

See [references/playbook.md](references/playbook.md) for the Scar-Tissue
Diagnostic Rubric, Register & Liability Audit Worksheet, Wave Planning
Template, `tools/asks/` + `tools/bughunt/` orchestration commands, and the
cold convergence re-audit prompt.
