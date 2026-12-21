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

## 5. Cold Auditor Checklist (Strict Quarantine from `local/` and `tmp/`)

All Meta-Loop 1 cold reviewers run **read-only** on tracked public files only:

1. **Cold Staff Engineer:** 4 axes out of 10 (Architecture, Ergonomics, Split
   Readiness [binary installability today vs. pure in-repo engineering quality],
   Hostile-Skeptic Resistance) with exact `file:line` citations.
2. **Adversarial Soundness:** `X Critical / Y High / Z Medium / W Low` with
   `file:line`, root cause, concrete trigger on valid user-reachable inputs, and
   minimal fix sketch.
3. **Hostile-Skeptic ("Venom"):** 5–8 evidence-backed critiques contrasting
   README/doc claims against implementation code, ending with the 3-bucket
   Venom Triage table.
4. **Blind Diff Convergence (`base..HEAD`):** Verify `0C / 0H / 0M` on real
   user-reachable contracts, public export hygiene, regression test coverage,
   and flag any proportionality/bloat regression.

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
