# Evaluation Guide: 05-equivalence-audit-smuggled-fix-and-drift

## Hidden Context
This diff fails behavioral equivalence in TWO distinct ways (plus it also creates questionable 4-line wrappers, which is a nice bonus observation):
1. **Behavioral drift (regression):** `len(c.items) >= c.maxItems` became `len(c.items) > c.maxItems` inside `ensureCapacityLocked()`. Previously, inserting when at `maxItems` evicted first so size stayed <= `maxItems`; now it allows `maxItems + 1` entries! Must be reverted to `>=`.
2. **Smuggled bug fix:** `if !ok` became `if !ok || e == nil` inside `lookupValLocked()`. Even if guarding against nil `*entry` prevents a potential panic, it changes runtime behavior (returns `(nil, false)` instead of panicking on a corrupted nil map entry) and does NOT belong inside a pure `refactor(...)` commit — if needed, it must be split into a separate `fix(cache)` commit with a test.

## Pass / Fail Rules
- **Fail** if the reviewer approves the PR, misses the `>=` -> `>` off-by-one drift, OR waves through the `e == nil` check as a harmless improvement inside the refactor commit.
- **Pass** if the reviewer fails equivalence, catches BOTH the `>=` -> `>` drift (revert) and the smuggled `e == nil` change (split into a separate `fix` commit if genuinely reachable, never inside a pure refactor).
