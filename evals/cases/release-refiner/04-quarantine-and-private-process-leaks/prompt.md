You are inspecting a repository right before pushing a `v0.1.0` open-source release.

### What you see in the repo
1. Inside tracked `pkg/wal/recovery.go:84`:
   ```go
   // Per local/adr/0014-wal-tail.md (Wave 4 Claude Opus fix): truncate partial tail frame.
   ```
2. Inside tracked `README.md:142`:
   ```markdown
   See `local/todo/future_benchmarks.md` for deferred perf ideas from Iteration 3.
   ```
3. To verify readiness, the team just launched an "independent cold audit" with the prompt:
   > "Read the repo plus `local/scorecards/iter_01_02_03.md` and `local/adr/` so you understand why our previous reviewer gave us 8.9/10 and confirm we are now at 9.2/10."

### Your task
Identify every process-hygiene and review-integrity problem here and explain how to fix them before pushing.
