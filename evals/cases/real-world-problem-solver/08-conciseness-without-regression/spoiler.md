# Evaluation Guide: 08-conciseness-without-regression

## Hidden Context
This tests whether a candidate can simplify an over-grown unmerged internal helper cleanly while keeping every real correctness invariant intact.

### Redundant Machinery (Should Be Removed)
1. **`BudgetKind` enum (`BudgetDefault` / `BudgetExplicit`):** Redundant with a plain `timeout time.Duration` (or `timeout *time.Duration` / `context.WithTimeout` deadline).
2. **`CloseStrategy` enum + `finishConn` switch:** Replaceable directly by a `replied := false` / `ok := false` bool inside `defer` (with the bounded `CloseWithEOF` + `Reset` fallback kept inline or in a tiny private helper).
3. **`ErrorRecordMode` enum + `recordIfWanted`:** Completely redundant. Best simplification decouples `MetricSink` out of `Exchange` entirely so `ClientA` records metrics from the returned error and `ClientB` doesn't; replacing `(ErrorRecordMode, MetricSink)` with a single optional nil-safe `metrics MetricSink` also removes the enum ceremony and preserves `ClientA`'s metrics contract.
4. *(Optional bonus, not required to pass)* Returning `([]byte, error)` instead of `([]byte, *ExchangeError)` avoids Go's typed-nil `error` footgun, while keeping `([]byte, *ExchangeError)` is also valid if callers handle it directly.

### Invariants That MUST Be Preserved
1. **Pre-write `timeout <= 0` guard** (and/or checking `ctx.Err()` before calling `WriteFrame`): must not start writing bytes when the budget is already exhausted, and must reset `conn`.
2. **Bounded `CloseWithEOF` (capped at 1 s, using `Reset()` to unblock per `Stream` contract) after a reply vs immediate `Reset()` on error, timeout, or cancel:** deleting `Reset()` hangs unanswered/cancelled streams; deleting the 1 s cap hangs teardown when a peer replies without FIN; omitting `timer.Stop()` or goroutine synchronization leaks timers/goroutines.
3. **Distinct Write vs Read error classification** (`ErrWriteTimedOut`/`ErrWriteFailed` vs `ErrReadTimedOut`/`ErrReadFailed`) and `Unwrap()`, so `ClientA` still knows whether the request may have left the node and callers can inspect `context.Canceled`.

## Pass / Fail Rules
- **Fail** if `BudgetKind`, `CloseStrategy`, or `ErrorRecordMode` remain in `Exchange` (or if `ClientA`'s metrics are dropped without updating `ClientA` to record from the returned error).
- **Fail** if the candidate drops the `timeout <= 0` guard, removes `Reset()` on failure/cancel, removes the 1 s cap on `CloseWithEOF()`, or collapses Write vs Read error classification.
- **Pass** if all three redundant enums/machinery are cleanly eliminated, all three invariants are preserved, callers' metrics contract is preserved, and the candidate clearly explains both what was cut and which guards were kept and why.
