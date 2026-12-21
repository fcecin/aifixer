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

## 4. Cold-Gate Prompt Skeletons (Quarantined from `local/` and `tmp/`)

### A. Pure-Refactor Equivalence Gate
- Audit `git log -p <wave_base>..HEAD` read-only.
- Verify every `fix(...)` commit is isolated and accurately typed.
- Verify every `refactor(...)` commit preserves exact return values, error
  kinds/codes/messages, lock/syscall order, wire bytes, lifetimes, and public
  exports, with zero smuggled fixes (even beneficial ones!).
- Return: `VERDICT: EQUIVALENT: 0 Behavioral Drifts / 0 Smuggled Fixes / 0 Hazards`
  or `VERDICT: FAILED: <N> Behavioral Drifts / <M> Smuggled Fixes / <K> Hazards`.
- Close static-only Hazards via a minimal compiler/stdlib probe; only real
  reachable changes count as violations.

### B. Cold Clean-Code Masters Gate (+ Final 2-Part Calibration)
- **Part 1 (strictly before opening git history):** Read the entire tracked
  source tree and `ARCHITECTURE.md` cold. Classify every item into:
  - *Strictly Dominated Findings* (Structural / Complexity / Lexicon /
    Legibility) — zero shallow-wrapper theater.
  - *Equal-Weight Pareto Leaves* (Pattern A vs. Pattern B of comparable weight).
  - *Cold-Reader Impression* (remaining comprehension friction, if any).
- **Part 2 (final wave only, strictly after Part 1):** Inspect the pre-refactor
  baseline commit via `git show` and score Before vs. After (0–100%) across 5
  dimensions: File/Module Organization (20%), Function Complexity & Flow (25%),
  Duplication & Single Source of Truth (20%), Naming & Vocabulary Consistency
  (15%), and Comments/Contracts/Onboarding (20%), plus relative improvement
  `((after - before) / before) * 100` and an honest diminishing-returns note.

## 5. Stopping-Line Decision Table

| State | Action |
| --- | --- |
| Monoliths (> 1.5k LOC), procs > 100 LOC, deep nesting, or cross-module SSoT leaks remain | Continue next wave |
| Single model plateaus near 0 findings on a > 5k LOC codebase | Run one cold gate on a **different model family** before declaring convergence |
| Equivalence clean + `0` Dominated Findings (only Equal-Weight Leaves) | **STOP** — record Equal-Weight Leaves + 2-part scorecard |
| Structural/complexity targets met + 2 consecutive waves yield only local micro-residue (banners/comments/single-site nits) or budget reached | **STOP** — record deferred micro-residue, Equal-Weight Leaves, and 2-part scorecard |
