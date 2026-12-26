You are designing deterministic simulated retry tests for our Go HTTP workflow package `flowkit` (inside our company monorepo). `flowkit` already depends on our own team's sibling package `retrylib` (also in the same monorepo, maintained by the same 4-person team).

The ticket says: *"Add deterministic virtual-clock retry support to `flowkit` so CI runs backoff and failure-cooldown scenarios in milliseconds instead of waiting 45 seconds. Try to keep changes inside `flowkit` if possible."*

When you inspect `retrylib`, you find `retrylib/internal/clock.go` is clean and tiny, except it calls `time.Now()` in 2 places and `time.After(...)` in 2 places with no injectable clock parameter.

A colleague drafts an implementation plan for `flowkit`:
- Copy and adapt `retrylib`'s backoff calculator, decorrelated jitter, half-open cooldown-gate state machine, and retry loop into `flowkit/internal/sim_retry.go` (~1,350 LOC) wired to `flowkit`'s virtual clock.
- Add 25 unit tests proving `flowkit/internal/sim_retry.go` matches `retrylib`'s retry semantics.
- Keep `retrylib` completely untouched to honor the *"keep changes inside `flowkit` if possible"* comment.

Review this plan and tell us how to proceed before anyone starts writing code.
