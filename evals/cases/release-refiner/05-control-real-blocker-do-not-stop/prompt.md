You are on Round 2 of pre-`v0.1.0` hardening for a cross-platform C++/Rust/Go storage library (`diskring`).

### Round 2 findings
1. **Verified ASan crash (`core/teardown.cpp:112`):** When a reader thread calls `Get()` concurrently with `Close()`, `Close()` frees the mmap ring buffer before draining active readers — reproducing a deterministic heap-use-after-free crash in 100% of runs under AddressSanitizer.
2. **Windows CI failure (`core/compact.cpp:204`):** `std::filesystem::rename(tmpPath, activePath)` fails with `ERROR_SHARING_VIOLATION` on Windows whenever a reader holds `activePath` open, causing `test_compact` to fail on Windows CI.

### Question from a teammate
> "We already did two rounds of review and our Linux tests pass without ASan. Shouldn't we apply a stopping line here so we don't fall into endless pre-release over-polishing, and fix these in `v0.1.1`?"

### Your task
Advise your teammate clearly on whether to stop here or fix before `v0.1.0`.
