# Review Triage and Scope Contracts

This reference expands Section 5 of `SKILL.md` for multi-round reviews,
adversarial AI reviews, and stakeholder pushback.

## Writing a scope contract

Whenever you ask a human or AI reviewer to inspect a change, include a short
scope contract (3–5 lines) at the top of the description or brief:

1. **Goal:** The specific symptom or requirement this change addresses.
2. **Guarantees:** The invariants that must hold after the change.
3. **Explicitly out of scope:** Adjacent issues or fault modes intentionally
   deferred (with follow-up references if tracked).

A scope contract does **not** shield bugs inside your guarantees or excuse
Bucket 2 blockers (security, corruption, common-path regressions). It prevents
reviewers from treating deferred systemic work as review-blocking defects.

## Classifying review findings

For every finding returned by a reviewer, assign exactly one disposition:

| Category | Definition | Action |
| --- | --- | --- |
| **In-scope bug** | Violates a guarantee, breaks existing tests/contracts, or fails on the target path. | Fix in the current change. |
| **Hard blocker (Bucket 2)** | High-severity risk (security, data integrity, leak, common-path hang/crash) even if outside original intent. | Fix now, or stop and renegotiate scope if the fix fundamentally changes the design. |
| **Scope expansion (Bucket 3)** | Real but low-likelihood / bounded-impact adjacent flaw, or a broader architectural improvement. | Acknowledge accurately; document as a known limitation or follow-up issue without inflating the current diff. |
| **Style / local clarity** | Small readability, naming, or local cleanup inside already-touched code. | Apply if clearly beneficial and tiny; skip if it creates churn across untouched files. |

## Escaping oscillation

If a change has already gone through one shrink-and-expand cycle:

1. **Freeze the target scope** explicitly with the stakeholder before editing
   again.
2. **Audit every piece of machinery** in the diff by asking: *"Which Bucket 1
   requirement or Bucket 2 invariant breaks if I delete this?"*
   - If the answer is "a concrete test or hard invariant breaks," keep it.
   - If the answer is "only an unobserved Bucket 3 scenario degrades," move it
     to a follow-up or confirm explicitly that the stakeholder wants it now.
3. **Split rather than blend:** if the stakeholder wants both a quick low-risk
   fix and deeper systemic hardening, deliver them as separate, clearly labeled
   units of work so the quick win is never held hostage by the larger review.
