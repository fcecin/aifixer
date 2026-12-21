You are reviewing a pure-Rust embedded append-only storage crate (`flatlog`, 6,500 LOC, zero external crates, zero C/C++ FFI) before `v0.1.0`.

### Design goals & measured behavior
- Compiles cleanly on Linux, macOS, Windows, and WASM-WASI with `cargo build` and zero C compiler toolchain.
- Spawns **zero** background threads; compaction is an explicit synchronous call `log.compact()` so embedded and deterministic simulation callers get predictable p99 latency and full control over scheduling.
- Target niche: local node state and append-only message logs up to ~50 GB where deterministic tail latency and trivial cross-compilation matter most.

### Feedback from an early reviewer
> "Compared to RocksDB, `flatlog` has two big gaps: (1) it doesn't link `libzstd` C bindings for automatic block compression, and (2) it has no autonomous background compaction thread pool. Shouldn't we add both before `v0.1.0` so `flatlog` looks more serious next to RocksDB?"

### Your task
Advise the `flatlog` author on how to respond to both suggestions before `v0.1.0`.
