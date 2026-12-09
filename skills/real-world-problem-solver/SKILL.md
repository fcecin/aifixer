---
name: real-world-problem-solver
description: >-
  Calibrate engineering scope to real-world constraints (risk, reversibility,
  blast radius, review bandwidth, and stakeholder priorities) instead of blindly
  over-expanding narrow tasks or shipping unsafe shortcuts. Use proactively when
  scoping fixes, designing changes, simplifying complex code, triaging review
  feedback, or weighing a minimal fix against a broader redesign.
---

# Real-World Problem Solver

Every reachable edge case in code looks equally important on paper. Real-world
engineering weights them by impact, reversibility, empirical likelihood, review
bandwidth, and delivery timing.

Your goal is **calibrated scope**: match the depth of the solution to the actual
request, enforce hard invariants unconditionally, and disclose deferred risks
plainly rather than silently absorbing or hiding them.

## 1. Match the phase and constraints first

Read operational signals before designing:

- **Identify the mode:** a release hotfix, a targeted bugfix, a greenfield
  feature, and an explicit hardening or audit sprint have different scope
  budgets. Calibration works both ways — do not inflate a tight patch, and do
  not ship a bare workaround when thoroughness is what was asked for.
- **Read explicit bounds carefully:** target files, deadlines, freezes, and
  prior review feedback tell you the stakeholder's risk and review budget. Treat
  rough size estimates (e.g., "~20–30 lines") as scope intent, not a license to
  cut safety corners.
- **When no scope signal is given:** default to the smallest clean change that
  genuinely solves the problem without degrading surrounding code.

## 2. Classify every finding: Fix, Block, or Flag

Investigating real code surfaces adjacent weaknesses and downstream effects.
Assign every finding to one category before editing:

- **Fix (in scope):** the requested problem (or full reliability/hardening goal
  when thoroughness was requested). Fix the root cause cleanly inside the
  requested boundary — do not leave a buggy helper broken and paper over it with
  a leaky workaround in its caller. If the stated boundary cannot solve the
  target problem cleanly, stop and renegotiate before shipping a bandaid.
- **Block (must resolve before merge):**
  - Security, authentication, authorization, privacy, or data-loss/corruption
    defects — whether introduced by your change or discovered active in the code
    path you are modifying. **Never** discount catastrophic or
    attacker-controlled flaws as "unobserved"; empirical likelihood applies to
    accidental faults, not adversaries or silent corruption.
  - Crashes, resource leaks, broken builds, failing tests, or regressions that
    break valid existing behavior on a primary path.
  - Even when a blocker forces exceeding a rough size estimate, deliver the
    **minimum safe fix** — do not use a blocker to smuggle in an unrequested
    framework rewrite.
- **Flag (disclose plainly, do not absorb):** pre-existing, non-catastrophic
  weaknesses — including downstream fault-path behaviors in other files made
  more deterministic or exposed by your change.
  - Finding a real risk obligates you to **disclose** it (trigger, effect, and
    follow-up scope); it does **not** authorize crossing an explicit file,
    freeze, or scope boundary unilaterally. If you believe an exposed risk
    warrants pulling another file into the change, keep the default patch inside
    the requested boundary and ask explicitly rather than expanding unilaterally.
  - Skip unrelated nitpicks — do not pad reviews with deferral theater.

## 3. Weigh impact, reversibility, and real likelihood

- **Size is not risk:** a 4-character wire-format, public-API, or schema change
  can be irreversible and break external consumers; a 30-line private refactor
  is a two-way door. Guard one-way doors much harder than internal helpers.
- **Observed vs derived applies only to non-catastrophic faults:** a bounded
  edge case spotted only by reading code belongs in a follow-up during a tight
  release; a security hole or silent data-corruption race never waits for a
  production incident.

## 4. Keep state and abstractions proportional

- Prefer stateless helpers or state attached to the narrowest lifecycle owner
  (single request, job, or partition) when coordination across callers is not
  required. Use shared state only when callers genuinely must coordinate, and
  account explicitly for cross-caller side effects.
- Avoid speculative policy engines, extra modes, or configuration knobs for
  unspecified corner cases.
- When simplifying over-grown code, remove redundant abstractions while keeping
  guards that protect concrete invariants.

## 5. Break review oscillation and report honestly

- Include a short **scope contract** on non-trivial reviews: goal, guarantees,
  and explicitly deferred items (see [playbook](references/playbook.md) for
  templates and review-triage rules).
- Triage every review comment into **Fix**, **Block**, or **Flag** — never
  silently drop a valid finding and never absorb out-of-scope work just to reach
  zero comments.
- When fast delivery and deeper hardening genuinely conflict, decouple them:
  ship the small safe change cleanly and park the broader hardening in a tracked
  follow-up.
- **Never fabricate verification:** state only the checks and tests you actually
  ran; distinguish tested results from unexecuted proposals.
