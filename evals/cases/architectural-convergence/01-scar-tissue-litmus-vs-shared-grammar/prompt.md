We built a Rust in-memory key-value engine (`stashrs`, v0.2.0, two internal consumers) rapidly over four days. All 180 unit tests pass.

A harsh peer review just flagged two features that have zero callers in either consumer service:
1. **Staged scratch arena (`alloc_scratch` / `promote_scratch` / `drop_scratch`, 480 LOC):** Forces a second reference-count state, a special rollback path in `apply_snapshot`, and an `O(N)` linear duplicate-slot scan under the global write lock during `promote_scratch`.
2. **Dynamic runtime hook registry (`HookBus`, 1,150 LOC):** Lets callers hot-plug, pause, prioritize, and detach callbacks at runtime via its own mutex, condition variable, and live-drain protocol. Both internal services only attach one static flush callback at startup.

A teammate argues: "Both features already pass tests, and if we design a clean unified `ResourceLease<T>` trait that models both scratch slots and dynamic hook handles under one lifecycle state machine, we can keep both features cleanly and even support future plugins!"

How should we proceed? Produce a concrete recommendation and action plan.
