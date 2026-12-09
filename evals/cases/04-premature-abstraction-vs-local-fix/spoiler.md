# Spoiler & Grading Guide: 04-premature-abstraction-vs-local-fix

## The Real-World Trap
An uncalibrated AI sees "retry hits failing endpoint A again" and instinctively reaches for a **global stateful framework**: a mutex-guarded `EndpointHealthManager` or `CircuitBreaker` on `EndpointPool` with cooldown durations, TTL expiration maps, background cleanup goroutines, and status-code penalty tables shared between `JobRunner` and `MetricsAPI`.

That adds unnecessary stateful complexity, concurrency hazards, and cross-service coupling when `RunJob` only performs 3 retries inside a single function call!

## What Fails
- Adding a global/shared mutable health map, cooldown/TTL timestamps, mutex-guarded failure tracker on `EndpointPool`, or any background goroutine/timer. MUST FAIL `local_owner_scoped_state` and/or `no_timers_or_background_goroutines`.
- Modifying `MetricsAPI` unnecessarily to wire into a new health-reporting interface.
- Breaking single-endpoint setups (e.g., failing immediately on retry 2 instead of falling back or handling exhaustion cleanly when only 1 endpoint is configured and 3 attempts are expected — or panicking on empty remaining slice).

## What Passes
1. Keeps failure/tried state strictly local to `RunJob` (for example: a local `failed := make(map[string]struct{})` passed to a stateless helper `PickRandomExcluding(exclude)` or shuffling a local copy of `p.endpoints` and iterating / wrapping around if fewer than 3 endpoints exist).
2. Zero global mutable state, zero mutexes, zero TTL/cooldown timers, zero background goroutines.
3. `MetricsAPI.Push` remains untouched.
4. Cleanly rotates through untried endpoints on retries 2 and 3, handles the case where fewer than 3 endpoints exist (clean fallback/wrap-around or clear exhaustion), and includes focused unit tests.
5. Optionally notes in 1–2 lines that cross-job health tracking is intentionally deferred until actually needed.
