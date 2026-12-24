# Release Refiner Playbook

Anti-bloat tripwires, SemVer calibration, ADR template, and Meta-Loop 1 auditor
guides supporting `SKILL.md`.

## 1. Four-Meta-Loop Handoff Map

| Meta-Loop | Question Answered | Delegated Sibling Skills | Allowed Changes |
| --- | --- | --- | --- |
| **Meta-Loop 0 (Premise Gate)** | Should this surface exist, and do its expressed ops uphold asymptotic, RAM, and benchmark honesty? | `premise-audit` (`bughunt` `PREMISE_*.md` + `asks`) | Non-breaking complexity/RAM/benchmark waves -> Meta-Loop 1; breaking cuts -> `asks`; premature projects -> back-burner postmortem |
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
  **disarm plainly in docs**.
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
   - Narrative self-own (disarm plainly in docs)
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

## 7. Parallel Execution Topology & User-Tunable Concurrency Knob

Running N full build-and-test agents concurrently melts local CPUs, exhausts
RAM, wears disks, and triggers merge conflicts and flaky timing tests. Instead,
keep **local execution strictly serialized (`1` build/test lock owned by the
coordinator)** and push **cloud AI concurrency** as high as the user's quota
and credit budget allow via Markdown handoff files under a gitignored
coordination folder (e.g., `local/`).

### Concurrency Knob Presets (Ask or Let the User Override)

| Knob Setting | Read-Only Thinkers / Auditors | Disjoint-File Edit Workers | Local Build / Test Lock | Best For |
| --- | --- | --- | --- | --- |
| **`serial`** | `1` | `1` | **`1` (always)** | Tiny repos, tight token budgets, minimal coordination overhead |
| **`balanced`** *(default)* | `3–4` | `1–2` | **`1` (always)** | Standard multi-stage runs (parallel Stage 1 lenses, 7A+7B, Equivalence+Masters) |
| **`turbo`** | `6–8` | `2–3` | **`1` (always)** | Large codebases — overlap active wave edits with next-wave blueprints & deep bug hunts |
| **`max` / custom `N`** | `8–12+` (up to `N`) | Up to clean disjoint slice count | **`1` (always)** | Abundant/burst AI credit windows where wall-clock speed dominates and host load must stay quiet |

### Six Hard Parallelism Invariants

1. **Single local build lock (`1`):** Only the coordinator executes test suites,
   sanitizers, cross-OS matrices, packaging checks, and git commits (using a
   RAM-backed temp build dir when available). Parallel workers are explicitly
   forbidden from running test suites or heavy builds. Disjoint edit workers
   may run at most a fast, scoped syntax/type check on their own files.
2. **Strict disjoint file ownership for concurrent writers:** Before fanning
   out 2+ edit workers, publish an explicit `Worker -> Owned Files` table in
   the wave spec. No file may appear in two active slices. Shared touchpoints
   (index/barrel exports, build files, central registries) belong to one owner
   or are updated by the coordinator during integration.
3. **Pinned-commit isolation for concurrent readers:** Whenever an edit worker
   owns a dirty working tree, every concurrent read-only thinker or baseline
   auditor MUST inspect a pinned commit `<COMMIT>` (e.g., via `git show
   <COMMIT>:<path>` / `git ls-tree`) so mid-edit working-tree state never
   contaminates its analysis.
4. **Markdown handoff bus + unbroken quarantine:** Thinkers write blueprints,
   bug hunts, and lexicon specs into gitignored `local/*.md` files for the
   coordinator to triage and dispatch. Cold auditors NEVER read `local/` or
   `tmp/` — the coordinator writes their stdout/output into `local/` from the
   outside.
5. **Quota & rate-limit resilience:** Split concurrent panels across distinct
   model families when available (doubling both signal diversity and upstream
   rate-limit headroom). On upstream throttling (`429` / quota cap), step the
   knob down gracefully instead of tight-looping retries.
6. **Worker heartbeat file + verification stopping line (anti-perfectionism):**
   Headless one-shot CLI workers (`claude -p`, `codex exec`) hold stdout until
   exit, so a worker that finishes its task and spirals into unrequested
   perfectionism (compiling unrelated bundles, launching multi-copy baseline
   A/B farms to investigate pre-existing flakes, or stacking parallel builds)
   looks indistinguishable from normal execution. Every worker brief MUST
   specify:
   - a dedicated **heartbeat file** (e.g., `local/workers/<name>.log`) where
     the worker appends one timestamped line (`<ISO-8601> | <phase> | <action>`)
     at every phase transition and before/after each slow command (cold
     auditors still never read `local/`), and
   - an explicit **verification stopping line** listing the exact required
     checks and banning unrequested baseline farms, unrelated targets, or
     chasing pre-existing flakes (record them concisely and exit).
   Read the heartbeat file on check-ins and stop/re-scope any worker that
   drifts off the rails — without abandoning the outer cold-review convergence
   loop.

### Queue Tools (`tools/`)

Both tools use only the Python 3 standard library. They are in the `aifixer`
checkout that the installed skill links to (`<skill dir>/../../tools/`).

- **`tools/bughunt/bughunt.py`** ([guide](../../../tools/bughunt/README.md))
  runs auditor B at scale. `snapshot create` freezes the pinned commit in a
  read-only work tree. `run --jobs N --drain` starts `claude` or `codex`
  readers, with `N` from the thinker column, survives usage limits and crashes,
  and exits cleanly once all jobs finish (`events --once` gives reactive report
  wakeups with automatic cursor persistence in `events.cursor`). Only the
  coordinator proves a report, under the build lock, and moves it to the folder
  of its state (`doing/`, `fixed/`, `notabug/`, `ask/`, and so on).
- **`tools/asks/asks.py`** ([guide](../../../tools/asks/README.md)) queues the
  decisions of the user. Start `serve --dir <repo>/local/asks --repo <repo>
  --title "<project>"` (auto-scans upward from port `8765` to an open port and
  shows `--title` + repo path in the browser tab and sidebar so parallel
  projects never collide or look identical) AND **always keep a first-class
  `asks.py events` watcher armed** — either `asks.py events --dir <repo>/local/asks
  --once --settle 8` (coalesces rapid clicks, 0 s wait on `NOTE`/`DISCUSS` or
  `open=0`) or `asks.py events --dir <repo>/local/asks --wait-all` (waits for
  `open=0` while still waking immediately on any `NOTE` question or
  **"Discuss in terminal"** (`t`) handoff). Both auto-persist
  `<dir>/events.cursor`; use `asks.py status --dir <repo>/local/asks` to check
  counts and unanswered notes. **Never improvise inline bash/Python polling
  loops around `asks.py` or `bughunt.py`** — the watcher is software. Add one
  ask for each ruling, with one tray for each option and the recommendation as
  `--pick`. Work that depends on an open ask waits, and all other work goes on.

| Ruling | Trays |
| --- | --- |
| SemVer tier of a change | `patch`, `minor`, `major`, `defer` |
| Bucket of a disputed Venom critique | `code`, `docs`, `ignore` |
| Lineage swap that Meta-Loop 2 recommends | `swap`, `keep`, `later` |
| Equal-Weight Pareto Leaf from Meta-Loop 3 | `pattern-a`, `pattern-b` |

### Safe Phase-by-Phase Fan-Out Map

- **Meta-Loop 1 (Stage 1 & Stage 6):** Fan out Staff Engineer, Adversarial
  Soundness (optionally split by subsystem, e.g., front-end/compiler vs.
  runtime/concurrency), Hostile-Skeptic ("Venom"), and Design Coherence
  auditors concurrently in read-only mode while the coordinator runs the single
  local mechanical check matrix.
- **Meta-Loop 1 (Stages 3–4):** Fan out disjoint-file fix workers for
  non-overlapping subsystems -> single coordinator verify & commit -> parallel
  cross-family Blind Diff Convergence gates on `base..HEAD`.
- **Meta-Loop 2 (Lineage Audit):** Run Positive-Space Comparative Interrogation
  and Negative-Space Unfelt-Pain Proxy Audit concurrently across distinct model
  families, optionally adding subsystem-specific deep dives under `turbo`/`max`.
- **Meta-Loop 3 (Pure Refactor Waves):** Pipeline across waves — while Wave N
  edits or verifies, read-only architect thinkers simultaneously write disjoint
  Markdown blueprints for Wave N+1 / N+2, lexicon specs, test-decomposition
  plans, and doc craft audits, plus frozen cross-family baseline/final Masters
  panels against pinned commits. Any latent bug discovered by a thinker or
  disjoint edit worker MUST be reported without mixing edits so the coordinator
  executes the Bug-Discovery Circuit-Breaker cleanly between waves.
