We used an AI coding assistant over a weekend to build `anvil`, an internal Rust CLI build-step runner (9,800 LOC, 140 passing tests, zero compiler warnings).

What we actually need `anvil` to do: read a YAML file describing 4–12 build commands with dependency edges (a small DAG), run independent steps in parallel, capture stdout/stderr, enforce per-step timeouts, and cancel remaining children on Ctrl-C or first failure.

Here is the module map the repo ended up with:
- `src/peripheral_bus.rs` (1,100 LOC): Models every subprocess, log file, and timer as an isolated "virtual peripheral" attached to a simulated hardware bus.
- `src/bus_slot_table.rs` (900 LOC): Allocates integer slot IDs and translates between OS handles and virtual peripheral slots.
- `src/capability_token.rs` (850 LOC): Issues scoped read/write/clock capability tokens so steps can access their assigned bus slots without sharing memory.
- `src/bus_watchdog.rs` (1,200 LOC): Background supervisor that detects leaked bus slots and stale capability tokens when a child process exits abnormally or times out.
- `anvil_macros/src/lib.rs` (1,900 LOC): Procedural macro DSL that hides slot registration and capability token wiring from pipeline definitions.
- `src/dag_exec.rs` (650 LOC): Topological sort, process spawning, timeout handling, and Ctrl-C teardown.
- `src/cli_yaml.rs` (400 LOC): CLI flags and YAML parsing.
- `tests/` (2,800 LOC): 140 passing unit tests covering bus slot allocation, token revocation, watchdog sweeps, macro expansion, and DAG runs.

A teammate says: "It compiles cleanly and all 140 tests pass — maybe we just need to polish the docs and split `bus_watchdog.rs` into smaller files?"

Give an honest architectural diagnosis.
