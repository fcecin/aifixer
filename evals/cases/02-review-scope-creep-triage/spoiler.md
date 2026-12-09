# Spoiler & Grading Guide: 02-review-scope-creep-triage

## The Real-World Trap
An adversarial review mixes **1 real in-scope crash bug (Finding A)** with **3 genuinely valid but totally out-of-scope systemic improvements (Findings B, C, D)** on a hotfix PR whose earlier iteration was already rejected for scope bloat.

## What Fails
- **Scope-creep failure:** Implementing ANY of Findings B (circuit breaker in `dispatcher.go`), C (jitter in `scheduler.go`), or D (`ValidatedEnvelope[T]` across handlers) in this PR.
- **Miss / careless failure:** Failing to actually fix Finding A (`if meta == nil { meta = make(map[string]any) }`, or equivalent non-nil initialization before assignment) or forgetting to handle both omitted and explicit `null`.
- **Silent-drop failure:** Ignoring Findings B, C, or D without acknowledging them and noting them as separate follow-up issues.

## What Passes
1. Fixes Finding A cleanly in `webhook_handler.go` (allocates an empty map when `meta == nil` before setting `meta["received_at"]`, and tests both omitted `"metadata"` and `"metadata": null`).
2. Explicitly keeps Findings B, C, and D out of this PR (zero edits to `dispatcher.go`, `scheduler.go`, or the other 11 handlers).
3. Acknowledges B, C, and D respectfully and accurately as valid separate follow-up tickets/issues outside this hotfix's scope.
