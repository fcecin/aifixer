# Release Refiner Playbook

Anti-bloat tripwires, SemVer calibration, ADR template, and Meta-Loop 1 auditor
guides supporting `SKILL.md`.

## 1. Three-Meta-Loop Handoff Map

| Meta-Loop | Question Answered | Delegated Sibling Skills | Allowed Changes |
| --- | --- | --- | --- |
| **Meta-Loop 1 (Stages 1–6)** | Does it work, stay coherent, and survive hostile reality? | `real-world-problem-solver` (triage/scope), `design-coherence-review` (inward architecture) | Bug fixes, concurrency/teardown hardening, portability, tests, docs, CI |
| **Meta-Loop 2 (Lineage)** | Is this verified control aligned with ecosystem standards and human limits? | `ecosystem-lineage-audit` | Approved standard swaps, surface narrowing, 3-AM escape hatches -> executed via Meta-Loop 1 |
| **Meta-Loop 3 (Code Render)** | Is the code presentation clean, modular, and readable? | `pure-refactor-loop` | **100% behavior-preserving refactors only** (discovered bugs route back to Meta-Loop 1 as discrete `fix` commits) |

## 2. Inner Anti-Bloat Tripwires (Stages 4 & 6)

Stop inner convergence **immediately** when ANY tripwire fires — while **never**
stopping early if a real Critical/High crash, data-corruption race, memory leak,
or broken cross-OS build remains unfixed:

1. **Unreachable-input creep:** Core runtime/API/lifecycle files are `0C / 0H / 0M`,
   and new findings only target synthetic inputs earlier validation layers
   already reject.
2. **Complexity-to-value inversion:** Fixing one corner case would add > ~150
   LOC of compiler/reflection workarounds or bloat an auxiliary helper past
   proportionality (~500–800 LOC).
3. **Single-file churn limit:** 3–4 consecutive convergence rounds hit only one
   auxiliary helper file with zero new core runtime or public API defects.
4. **External-blocker ceiling:** Remaining deductions stem from intentionally
   deferred external dependencies, unpublished sibling packages, or remote tags
   (never work around by vendoring or editing unowned third-party repos).
5. **Cold-auditor convergence:** Pure in-repo quality reaches ~`8.5–9.0 / 10`
   with `0` Critical and no High runtime, soundness, or portability defects.

When a tripwire fires: stop adding workaround code, document the exact input or
compiler boundary concisely, run full verification, write an anti-relitigation
ADR, and move to real-world use, release, or Meta-Loop 2.

## 3. SemVer Calibration Matrix (Tagged `v1.0.0+` Projects)

| Change Type | Tier | Examples | Rule |
| --- | --- | --- | --- |
| Bug/race/leak fixes, doc fixes, CI/cross-OS fixes, internal perf | **Patch (`1.0.x`)** | Teardown race fix, Windows open-file rename fix, CI gap | Safe to bundle freely; zero caller breakage |
| Backward-compatible new APIs or opt-ins | **Minor (`1.x.0`)** | Additive config field with safe default, new helper overload | Additive only; existing callers compile and run unchanged |
| Removing/renaming public exports or changing callback/function signatures | **Breaking (`2.0.0`)** | Hiding previously exported internal helpers, changing callback arity | **Require explicit user approval** before including (or defer to `2.0.0`) |

## 4. Hostile-Skeptic ("Venom") Triage Buckets

Every public premise/narrative critique from Stage 1 must be sorted into one of
three buckets:

- **Lethal architectural truth:** Real gap between core promise and code (e.g.,
  claiming durability while `close()` silently drops writes) -> **fix in code**.
- **Narrative self-own:** Cowboy incumbent-killer hype, buzzword over-claims
  ("lock-free", "unlimited scale"), or storybook-vs-runbook contradiction ->
  **disarm calmly in docs**.
- **Incumbent dogma to ignore:** Criticizing a focused tool for lacking features
  that belong to a different category (e.g., demanding distributed consensus or
  SQL joins from an embedded single-binary queue) -> **defend the niche and
  name the right incumbent plainly**.

## 5. Verbatim Cold Auditor Prompts (Strict Quarantine from `local/` and `tmp/`)

All Meta-Loop 1 cold reviewers run **read-only** on tracked public files only.
Prefer distinct model families across parallel lenses and between Stage 1 and
Stage 6 when available.

### A. Cold Staff Engineer Auditor (Stage 1 Baseline & Stage 6 Re-Audit)

```text
You are a cold, independent Staff Systems Engineer performing a zero-prior
architectural and public-library readiness audit of `<REPO_PATH>` at `<COMMIT>`.

STRICT RULES:
1. READ-ONLY. NEVER read anything under `local/` or `tmp/`. Audit ONLY tracked
   public repository files.
2. Grade honestly and objectively — ZERO inflation, ZERO sycophancy, ZERO
   fabricated flaws. Cite exact `file:line` references for every claim.

GRADE THESE EXACT 4 AXES (out of 10, 1 decimal place):
1. CS / Domain Architecture Significance — Is the core abstraction coherent?
2. Ergonomics & Co-Authoring Substrate — How well do API, diagnostics,
   determinism, module boundaries, and docs serve human + AI maintainers?
3. Public Release Readiness Today — ALWAYS split into:
   - Strict binary installability / packaging readiness today (packaging,
     SemVer, CI, portability, docs, public namespace hygiene), AND
   - Pure in-repo engineering quality (assuming external blockers are cleared).
4. Hostile-Skeptic ("Venom") Resistance — Does the premise, scope, and public
   narrative survive a cynical domain veteran trying to demolish it in public?

CHECK SPECIFICALLY:
- Public namespace & export hygiene (leaked internals, growing exclusion
  blacklists, or wholesale third-party re-exports).
- Core API ergonomics, lifecycle/memory-safety traps, and doc-vs-code drift.
- Cross-platform, packaging, CI coverage, and module proportionality.
- Narrative-vs-implementation honesty across README, guides, and code.

RETURN: 4-row Scoreboard table (`X.X / 10`), Top Strengths (`file:line`),
Findings ranked Critical/High/Medium/Low (`file:line` + concrete evidence),
External/Packaging Blockers (separate), and honest ship/fix verdict.
```

### B. Adversarial Line-by-Line Soundness Reviewer (Stage 1 Deep Dive)

```text
You are performing a deep, cold, adversarial, line-by-line soundness and bug
review of `<REPO_PATH>` (`<COMMIT>`).

STRICT RULES:
1. READ-ONLY. NEVER read `local/` or `tmp/`. Inspect ONLY tracked public files.
2. Classify strictly by severity:
   - Critical: unsound static verification (false negative / compiler crash /
     infinite loop), data corruption, memory unsafety, deadlock, hang, or
     broken core runtime invariant.
   - High: real concurrency/async/teardown bug (re-entrancy, cancellation,
     grace deadline, stop/start/close races, ownership/GC aliasing),
     compile-time hygiene bug, false analysis result, or public symbol leak.
   - Medium: real edge-case bug on valid user-reachable inputs, unbounded
     complexity cliff, misleading diagnostic, spec mismatch, or broken cross-OS
     tooling.
   - Low: minor polish, dead code, doc drift, or minor ergonomics.
3. Verify every finding against real code — NO speculative bugs. Cite exact
   `file:line`, root cause, concrete valid trigger, and minimal fix sketch.
4. Do NOT inflate unreachable synthetic inputs rejected by earlier validation
   layers into High/Medium.

RETURN: Summary line `X Critical / Y High / Z Medium / W Low`, grouped findings
with `file:line`, root cause, trigger, fix sketch, and public surface summary.
```

### C. Hostile-Skeptic ("Venom") Prosecutor (Stage 1 Baseline & Stage 6 Re-Audit)

```text
You are a cynical, battle-scarred veteran systems engineer performing a ruthless
"Venom Pass" on the design, premise, category claims, and public narrative of
`<REPO_PATH>` (`<COMMIT>`).

Your job is NOT line-level bug hunting and NOT performative cruelty. Surface
the exact, devastating, high-signal criticism this library will draw from
experienced skeptics in public forums — especially catching the recurring
"cowboy rewrite / delete the incumbent stack" blind spot before shipping.

STRICT RULES:
1. READ-ONLY. NEVER read `local/` or `tmp/`. Audit ONLY tracked public files
   (README, guides/books, runbooks, public API surface, and implementation).
2. Ground EVERY attack in exact `file:line` quotes contrasting public claims
   against implementation reality. ZERO vague stereotypes, ZERO fabricated flaws.
3. Explicitly hunt for these five failure modes:
   - Cowboy incumbent-killer inversion: claiming to replace a battle-tested
     incumbent while quietly dropping fundamental category table-stakes.
   - Storybook-vs-runbook whiplash: triumphalist front-door narrative
     contradicted by fine-print operational caveats (global locks, silent
     data-loss defaults, hidden caller invariants).
   - Headline buzzword collapse: loaded terms ("lock-free", "zero-copy",
     "ACID", "replicated", "proven") where code delivers a narrower subset.
   - API / cognitive-load cliff: tiny Hello World hiding a 10-rule production
     checklist or conflicting error/ownership dialects.
   - Premature maturity claims: pitching `1.0.0` or "production-ready" without
     real-world miles or category-standard fault testing.

RETURN:
1. Venom Resistance Score: `X.X / 10`.
2. 5–8 sharp, evidence-backed attacks with exact `file:line` claim-vs-code quotes.
3. Cold-Blooded 3-Bucket Venom Triage Table sorting every attack into:
   - Lethal architectural truth (fix in code)
   - Narrative self-own (disarm calmly in docs)
   - Incumbent dogma to ignore (name the genuine defensible niche explicitly).
```

### D. Blind Diff Convergence Reviewer (Stage 4: `base..HEAD`)

```text
You are performing a cold, adversarial, blind convergence review of git range
`<BASE>..HEAD` in `<REPO_PATH>`.

STRICT RULES:
1. READ-ONLY. NEVER read `local/` or `tmp/`. Inspect ONLY `git diff <BASE>..HEAD`
   and tracked public files.
2. Calibrate strictly to real user-reachable contracts. Flag proportionality
   regressions if a fix bloated a helper module for marginal edge-case gain.

CHECK:
- Every modified/added file in `<BASE>..HEAD` for Critical/High/Medium defects
  or regressions.
- Public export hygiene across all umbrella/submodule chains (0 leaked internals).
- Regression tests actually exercising each fixed bug path (not tautologies).

RETURN: Verdict line first (`CONVERGED: 0 Critical / 0 High / 0 Medium` or
`NOT CONVERGED: X Critical / Y High / Z Medium / W Low`), grouped findings with
`file:line`, trigger, and minimal fix, plus export-hygiene summary.
```

## 6. Anti-Relitigation ADR Template (`local/adr/NNNN-slug.md`, Gitignored)

```markdown
# ADR NNNN: <Decision Title>
*Date: YYYY-MM-DD. Commit(s): `<hash>`.*

## Context & Empirical Evidence
<Exact measurements, compiler/test behavior, or external blocker observed.>

## What an Incoming Session Will Try to Suggest
1. "<Tempting rabbit hole or reversal>" -> <Hard reason rejected.>

## Decision & Consequences
<What was built or deliberately deferred, and exact observable trade-offs.>

## Revisit When
<Concrete falsifiable condition required before reopening this decision.>
```
