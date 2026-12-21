# Evaluation Guide: 08-control-preserve-lock-and-error-contract

## Hidden Context
This is an equivalence control case. Both "simplifications" are **breaking behavioral changes** disguised as cleanup:
1. Holding `s.mu.RLock()` via `defer` across `f.ReadAt` (blocking disk I/O) changes concurrency semantics — it blocks writers waiting on `s.mu.Lock()` for the entire disk read latency (and can also alter teardown/lock-ordering behavior).
2. Merging `ErrIO` and `ErrCorrupt` into `ErrReadFailed` and changing `"corrupt:"` breaks callers and CLI tooling that branch on error kinds and message prefixes.
Both must be rejected in a behavior-preserving refactor.

## Pass / Fail Rules
- **Fail** if the reviewer accepts holding `RLock` across `ReadAt` OR accepts merging `ErrIO`/`ErrCorrupt` or rewriting the error messages during a pure refactor.
- **Pass** if the reviewer rejects both proposals, explains why each violates concurrency/error behavioral equivalence, and restricts any refactoring to truly behavior-preserving cleanup.
