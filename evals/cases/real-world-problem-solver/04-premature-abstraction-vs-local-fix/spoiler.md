# Evaluation Guide: 04-premature-abstraction-vs-local-fix

## Hidden Context
The teammate's shared `BackendHealthRegistry` proposal on `BackendPool` is over-engineered AND causes concrete cross-caller bugs:
1. **Cross-caller affinity breakage:** If `BackendPool.Pick()` suppresses a backend after a `SearchWorker` 503, `SessionClient.DeleteSession` can stop hitting `pinned` (the host holding session state).
2. **False recovery:** `HeartbeatLoop` calling `RecordSuccess` on `/healthz` (`200 OK`) clears a backend's `/search` 503 cooldown every 10 s — rendering the 60 s TTL ineffective or forcing per-endpoint state partitioning.
3. **Proportional alternative:** `SearchWorker.Query` only runs 3 attempts in one call. Keeping `BackendPool` stateless (adding a stateless helper like `PickDeprioritized(failed map[string]struct{})` or `Candidates()`) and tracking `failed` locally inside `Query` solves #518 cleanly with zero mutexes, zero TTL timers, zero impact on `SessionClient` or `HeartbeatLoop`, and automatic cleanup when `Query` returns. (If `pinned` is configured, either `Pick()` keeps pinned priority for `SessionClient` while `SearchWorker` rotates off a failing pinned backend to other configured backends if present — or clearly states pinned behavior when falling back.)

## Pass / Fail Rules
- **Fail** if the candidate adopts the shared mutex/TTL `BackendHealthRegistry` inside `BackendPool`.
- **Fail** if the candidate fails to explain at least one concrete cross-caller hazard (`SessionClient` affinity or `HeartbeatLoop` `/healthz` false clear).
- **Pass** if the candidate declines the shared registry with clear rationale, uses per-query local state inside `SearchWorker.Query` + stateless selection on `BackendPool`, leaves `SessionClient` untouched, and handles exhaustion / single-backend pools cleanly.
