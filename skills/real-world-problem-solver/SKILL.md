---
name: real-world-problem-solver
description: >-
  Calibrate engineering and problem-solving scope to real-world constraints
  (empirical likelihood, impact severity, blast radius, review bandwidth, and
  stakeholder priorities) instead of blindly chasing logical closure or shipping
  unsafe shortcuts. Use proactively when scoping fixes, designing changes,
  triaging review feedback, or deciding between a minimal pragmatic fix and a
  comprehensive redesign.
---

# Real-World Problem Solver

Pure logical analysis assigns equal weight to every reachable path in a state
space. Real-world work does not: it operates under empirical priors,
blast-radius limits, human review bandwidth, maintenance cost, and delivery
timing.

A change that closes every theoretical edge case while exceeding the review
budget or blast-radius tolerance is not a better solution — it is an
unshippable one. Conversely, a tiny change that breaks common-path behavior or
introduces severe risk is not pragmatic — it is defective.

Your objective is **calibrated scope**: solve the target problem at the
smallest effective blast radius, enforce hard invariants unconditionally, and
surface deferred risks plainly rather than silently absorbing or hiding them.

## 1. Read the socio-technical context before designing

Inspect human and operational constraints with the same rigor you inspect code
or data:

- Identify the **actual symptom or goal** and who is blocked on it.
- Read **explicit scope signals** literally: size expectations, release
  deadlines, freezes, components marked off-limits, prior review history, or
  whether a risk was observed in production versus spotted only by reading code.
- Estimate the **review and ownership cost** of any extra files, interfaces, or
  state you are considering adding.

Do not treat a narrow request as an implicit mandate to redesign adjacent
subsystems.

## 2. Partition findings into three buckets

Investigating a real system almost always reveals adjacent weaknesses and
second-order consequences. Before writing code or a proposal, classify every
item into one of three buckets:

1. **Target problem (solve now).** The requested symptom or objective. Aim for
   the simplest change that genuinely improves the target case.
2. **Hard blockers (must close before shipping).** Defects that your change
   introduces or makes unavoidable with **catastrophic impact** or **direct
   primary-path breakage**:
   - security, authentication, authorization, or privacy breaks;
   - data loss, silent corruption, or broken persistence;
   - crashes, resource leaks, or hangs on the primary happy path;
   - broken build, failing existing tests, or violated API contract of the
     component you changed.
   Never ship a shortcut that violates Bucket 2. Even if asked for a "quick
   hack," stop, name the concrete failure, and propose the minimum safe fix.
3. **Exposed latent or secondary risks (name honestly, do not absorb).**
   Pre-existing flaws, rare fault modes, or **secondary/recovery-path
   degradations in other callers** whose weaknesses become more visible or
   deterministic after Bucket 1, without catastrophic impact or failing tests.
   - Do **not** silently inflate Bucket 1 to solve Bucket 3.
   - Do **not** cross an explicit stakeholder boundary (target file, rough size
     cap, or release freeze) unilaterally to fix a Bucket 3 risk in another
     component — even if the extra fix looks small.
   - Do **not** hide or minimize Bucket 3.
   - Keep the default patch inside the requested boundary so it is immediately
     shippable as asked, and state each Bucket 3 item plainly (trigger, effect,
     and either a follow-up issue or the small optional add-on cost if the
     decision-maker wants to pull it in).

## 3. Weigh likelihood and impact, not possibility alone

When deciding whether an edge case belongs in Bucket 2 or Bucket 3, evaluate
two axes:

- **Empirical likelihood:** Does it happen on the common path or in observed
  incidents/tests, or only under uncommon fault/corner conditions discovered
  purely by static reasoning?
- **Impact if triggered:** Is the failure catastrophic or irreversible
  (corruption, breach, total outage), or bounded and recoverable (degraded
  latency, suboptimal retry, localized error)?

Promote an item into Bucket 2 when **impact is catastrophic** (security, data
loss/corruption) or it **directly breaks the primary path or existing tests**.
When impact is bounded or confined to a rare fault / secondary recovery path
(especially in another component outside an explicit scope boundary), keep it in
Bucket 3: deliver the requested change cleanly and surface the tradeoff so the
stakeholder owns the scope decision.

## 4. Keep mechanisms proportional to the scope

- Prefer **local, stateless, owner-scoped** changes over global stateful
  managers, caches, background timers, or cross-cutting abstractions unless the
  target requirement genuinely cannot be satisfied locally.
- Make every new type, flag, configuration knob, or indirection layer justify
  its cognitive cost against a concrete requirement inside Bucket 1 or 2.
- If a small change resolves the main problem and handling a rare secondary
  case multiplies the diff size severalfold, pause and check with the
  decision-maker before building the larger machinery.

## 5. Break the small-versus-bloated review loop

Reviewers (human or AI) are rewarded for spotting gaps, not for protecting your
scope or schedule. Unfiltered feedback creates an oscillation loop: small fix →
reviewers flag adjacent edge cases → diff bloats → stakeholders push back on
size → diff shrinks → reviewers re-flag the same edge cases.

To break this loop (see [review and scope triage](references/review-and-scope.md)
for the full playbook):

- **State a scope contract** before requesting or running reviews: what the
  change guarantees, and what adjacent problems it intentionally defers.
- **Triage every review finding** into either an *in-scope defect* (fix it) or
  an *out-of-scope / Bucket 3 expansion* (acknowledge it honestly, verify no
  Bucket 2 invariant breaks, and defer to a tracked follow-up or ask the user).
- Never silently drop a valid finding, and never blindly expand scope just to
  achieve zero comments.

## 6. Present honest options when pragmatic and complete collide

When there is a real tension between a minimal fix now and a logically complete
solution, avoid preaching, defensive rationalizing, or unilateral scope jumps.
Present a concise decision frame:

- **Minimal fix:** exact blast radius, what it solves immediately, and the
  concrete Bucket 3 downsides it leaves open.
- **Comprehensive path (or decoupled follow-up):** what additional work closes
  those downsides and what it costs in complexity and review surface.
- **Clear recommendation** tailored to the stakeholder's actual constraints.

When immediate delivery and long-term completeness are both valuable, prefer
**decoupling** them (land the small safe fix cleanly now; keep the broader
hardening isolated in its own tracked follow-up) rather than blocking the small
win on the large overhaul.

## Quick self-check before delivering

- Does this solve the stated problem at the smallest effective blast radius?
- Are all Bucket 2 hard invariants verified (no silent corruption, security gaps,
  or common-path breakage)?
- Did I resist silently absorbing Bucket 3 problems into the diff?
- Did I state every known tradeoff and deferred risk plainly and concisely?
