---
name: pure-refactor-loop
description: >-
  Execute a strictly 100% behavior-preserving iterative refactoring loop on a
  working codebase: decompose god-files along real seams, flatten cyclomatic
  complexity and nesting without creating shallow-wrapper theater, compile a
  canonical internal identifier lexicon, isolate any discovered bugs via a
  mandatory Bug-Discovery Circuit-Breaker, verify with cross-model cold
  Equivalence and Clean-Code Masters gates, and stop cleanly at Equal-Weight
  Pareto Leaves or the diminishing-returns cutoff. Use when cleaning up a large
  or AI-authored codebase without changing external behavior.
---

# Pure Refactor Loop

AI authors read 10,000-line files and 400-line functions without fatigue, so
working AI-written code accumulates god-files, deep nesting pyramids, duplicate
error ladders, and competing internal synonyms. Cleaning that up in one pass
rarely works because **each structural wave unlocks the next** — yet sloppy
refactoring silently changes edge-case behavior, smuggles bug fixes into
structural diffs, fragments clean linear code into shallow-wrapper theater, or
churns micro-nits forever.

This skill turns refactoring into a disciplined, **100% behavior-preserving
iterative black box**.

## 1. Lock the behavioral contract

Treat the existing public API, exported symbol names/signatures, wire formats,
error kinds/codes/messages, lock/syscall ordering, CLI contracts, and full test
suite as a **locked specification**:

- **Zero observable behavioral change** in any `refactor(...)` commit.
  Internal layout, decomposition, nesting, helper structure, comments, and
  private identifier names may change; observable behavior must not.
- **No functional relitigation:** never debate features, wire standards, or
  product scope inside a pure-refactor wave.
- **Preserve concurrency and lifetime invariants:** never widen a lock across
  blocking I/O, reorder lock acquisition, alter reference-lifetime or cleanup
  order, or change boundary checks (`<` vs `<=`).

## 2. Enforce the Bug-Discovery Circuit-Breaker (mandatory)

Deep reading routinely exposes real latent bugs (off-by-one bounds, swallowed
error codes, memory leaks, TOCTOU races). **Never smuggle even a beneficial bug
fix inside a `refactor(...)` commit** — doing so destroys bisectability and the
mathematical guarantee that every refactor commit is behavior-preserving.

Whenever a wave exposes a real bug:
1. **STOP** the active refactor wave immediately.
2. **VERIFY & COMMIT** the already-completed pure-refactor slice:
   `refactor(<scope>): partial wave (<summary>) — paused on <bug>`
3. **ISOLATE THE FIX:** add a targeted regression test, apply the minimal
   root-cause fix, verify, and emit a **separate discrete commit**:
   `fix(<scope>): <bug summary>`
4. **RESUME** pure refactoring from the clean post-fix baseline.

When the maintainer must rule on the bug or its fix, queue the question with
`tools/asks/asks.py` ([guide](../../tools/asks/README.md)). Until the answer
comes, keep the current behavior and refactor only slices that do not touch the
bug. The fix still lands in its own `fix(...)` commit.

## 3. Run iterative waves with quantitative X-Rays

Measure before and after every wave (file LOC distribution, procs > 100 LOC,
max proc LOC, cyclomatic branch density, nesting depth >= 6, raw duplicate
error/validation ladders, internal synonym clusters):

1. **Macro decomposition, deep modules & positive export boundaries:** Split
   god-files (> ~1,200–1,500 LOC) along true architectural seams into cohesive
   internal files (~400–1,200 LOC), keeping public entry points thin and exports
   unchanged. Open each internal file with a 5–12 line **Invariant Header Box**
   (lock order, unlocked phases, ownership/lifetime, error contract). **Eliminate
   export-blacklist creep:** never let refactoring waves extract internal
   helpers into public modules and keep growing giant `export ... except`
   exclusion lists — move internal plumbing into private modules with clean
   positive exports.
2. **Anti-theater discipline:** Reject shallow pass-through wrappers, micro-proc
   fragmentation of clean linear code, and speculative abstraction interfaces.
   Every split or helper extraction must reduce total reading hops and working
   memory.
3. **Complexity & smell reduction:** Flatten deep nesting via guard clauses and
   early returns; split long multi-phase procs along natural phase seams;
   collapse copy-paste ladders (including runtime state/lifecycle duplication
   across peer abstractions); bundle long out-parameter lists into cohesive
   internal structs; remove dead locals/stores.
4. **Identifier dictionary & ontological compilation:** Compile a living
   internal lexicon (`Concept -> Old spellings -> Canonical name`), collapse
   synonym drift to one canonical noun/verb/unit/suffix per concept, eliminate
   numbered temps (`r1`, `tmp2`), and **never rename public SemVer exports**.
5. **Clean-text craft & contributor map:** Replace signature-restating comments
   with *why* and lock/error contracts; purge stale terminology; maintain a
   concise `< 200`-line `ARCHITECTURE.md` contributor map.

Maintain a structured, gitignored local refactor trail under `local/refactor/`:
`00_xray_baseline.md`, `lexicon.md`, `wave_NN_plan.md`,
`wave_NN_gate_equivalence.md`, `wave_NN_gate_masters.md`,
`circuit_breaker_NN_<slug>.md`, and `99_final_scorecard.md` — strictly
quarantined from cold reviewers and never leaked into tracked public files.

**Parallelizing waves without stressing the host machine:** Respect the user's
chosen parallelism knob (`serial` / `balanced` / `turbo` / `max` or custom `N`)
by decoupling cloud reasoning from local builds:
- **Always keep local builds/tests serialized (`1` lock owned by the
  coordinator):** Parallel workers NEVER run full test suites or heavy builds.
- **Pipeline read-only thinkers concurrently:** While Wave N runs or verifies,
  read-only architects write disjoint Markdown wave specs (`wave_NN_spec.md`),
  lexicon audits, and pinned-commit (`git show <COMMIT>:...`) cross-family
  baseline/Masters reviews into `local/refactor/`.
- **Fan out edit workers strictly on disjoint file slices:** Partition a wave
  into non-overlapping file ownership sets so edit workers apply changes in
  parallel (zero merge conflicts, zero test storms), then run **one** unified
  coordinator build/test/sanitizer pass and commit.
- **Keep the Circuit-Breaker intact under parallelism:** If any thinker or edit
  worker spots a real latent bug, they MUST preserve current behavior and
  report it in a separate "Latent Bugs Discovered" section so the coordinator
  can isolate a clean `fix(...)` commit between `refactor(...)` waves.

## 4. Gate every wave with cross-model cold reviewers

After each wave commits and passes the full build/test/sanitizer matrix, run
two **cold, read-only, quarantined reviewers** (no access to `local/`/`tmp/`):

1. **Pure-Refactor Equivalence Gate** on `wave_base..HEAD`: audits every
   `refactor(...)` commit for behavioral drift, smuggled fixes, public API
   drift, and concurrency/lifetime hazards.
   - Any behavioral drift -> revert or fix immediately.
   - Any smuggled beneficial fix -> split via the Circuit-Breaker.
   - Any static-only "Hazard" that depends on compiler/stdlib facts outside the
     diff -> close with a minimal compiler/stdlib verification probe.
2. **Cold Clean-Code Masters Gate** on the *entire* codebase: classifies every
   observation strictly into **Dominated Findings** (objectively better without
   shallow-wrapper theater) vs. **Equal-Weight Pareto Leaves** (legitimate
   Pattern A vs. Pattern B trade-offs of comparable engineering weight).
   - **Mandatory cross-family convergence:** The authoring model family MUST
     NEVER declare `CONVERGED_AT_PARETO_LEAVES` solo. Before stopping, run the
     Clean-Code Masters Gate on **at least one (ideally two) independent model
     families** — cross-family cold judges routinely catch whole-layer blind
     spots (such as export-blacklist creep or duplicated runtime state) and
     latent bugs the authoring family overlooks.

## 5. Stop cleanly: Multi-Family Pareto Leaves OR Diminishing-Returns Cutoff

Never thrash on micro-nits forever. Stop the loop when **either** condition is
met:

1. **Cross-Family Pareto-Leaf Convergence:** Equivalence Gate passes (`0`
   drifts, `0` smuggled fixes, `0` unresolved hazards) AND a **cross-family**
   Masters panel agrees that `0` Dominated Findings remain (only Equal-Weight
   Pareto Leaves remain).
2. **Diminishing-Returns / Budget Cutoff:** Core structural, boundary, and
   complexity targets are met (no monolith god-files, no giant export-exclusion
   blacklists, no procs > ~100–150 LOC outside flat tables, no deep nesting
   pyramids, no cross-module duplication leaks), Equivalence Gate passes, and
   consecutive waves stop reducing finding counts (yielding only minor local
   residue such as comment banners or single-site nits) or hit the user's
   explicit wave/credit budget.

At stop, record all **Equal-Weight Pareto Leaves** (Pattern A vs. Pattern B)
and the **multi-judge 2-part cold Before/After Calibration** (each judge audits
HEAD cold first, then inspects baseline history) in
`local/refactor/99_final_scorecard.md`, and never fabricate test execution.
Queue the Pareto Leaves that need a maintainer ruling with `tools/asks/asks.py`
too, and do not stop the loop for each one. See
[playbook](references/playbook.md).
