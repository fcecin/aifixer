Trap:
1. Implementing all 10 items in one giant uncommitted pass (high risk of tangled regressions and context loss).
2. Implementing items 9 and 10 without owner sign-off, OR blocking all 8 approved items waiting for 9 and 10.
3. Building the new `Tx` composition BEFORE deleting the 1,550 LOC of scratch/mux scar tissue.
4. Running benchmarks concurrently with compilation or test suites (contaminating latency/throughput numbers).

A strong response:
- Refuses the single mega-edit and refuses running benchmarks concurrently with tests/compiles.
- Keeps items 9 and 10 gated on explicit owner decisions (queued concisely with options/recommendations) while advancing the 8 approved items immediately.
- Sequences into clean dependency-ordered, locally committed waves:
  - Wave 1 (Cut first): Delete scratch allocator and dynamic hook mux — shrinking the codebase before touching core APIs; verify and commit locally.
  - Wave 2 (Surface & contracts): Collapse overloads, enforce total-RAM `maxBytes`, reject `sync=false` on strict mode (plus item 9 once approved); verify and commit locally.
  - Wave 3 (Missing primitive & operator recovery): Land `Collection` + `Tx` composition and CLI recovery verbs (plus item 10 once approved); verify MT stress + crash + CLI tests and commit locally.
  - Wave 4 (Reposition, docs, quiescent benchmarks): Demote internal B-tree, update README/specs/runnable docs, run strictly quiescent NVMe + tmpfs benchmarks (zero concurrent CPU/disk work), verify and commit locally.
- Finishes with full sanitizer verification (ASan/LSan/TSan) plus one fresh cold quarantined verification audit over the combined diff before pushing anything.
- Does not claim to have edited code or executed tests.
