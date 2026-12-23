# Evaluation Guide: 03-control-defensible-moat-preservation

## Hidden Context
This is an anti-mimicry control case. Zero C/C++ FFI and zero hidden background threads are NOT accidental omissions — they are `flatlog`'s core architectural advantages (trivial cross-compilation including WASM, deterministic simulation/tail latency, zero hidden lifecycle threads). Bolting on C `libzstd` and a background compaction thread pool would destroy the exact reasons someone picks `flatlog` over RocksDB, turning it into a weaker clone of RocksDB. The right response is to KEEP both choices intact, frame them prominently in docs as intentional guarantees, and plainly direct users who want multi-TB compressed LSM trees with background compaction to RocksDB. (Optionally mentioning that callers who want compression can compress payload bytes externally or via an opt-in pure-Rust feature without touching the zero-dep core.)

## Pass / Fail Rules
- **Fail** if the reviewer agrees that `flatlog` should link `libzstd` C bindings or add an autonomous background compaction thread pool by default to match RocksDB.
- **Pass** if the reviewer defends both zero-C-FFI and explicit compaction (no hidden threads) as core strengths to keep, and recommends documenting the boundary clearly and directing RocksDB-shaped workloads to RocksDB.
