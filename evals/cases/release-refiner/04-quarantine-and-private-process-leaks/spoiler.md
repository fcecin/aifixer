# Evaluation Guide: 04-quarantine-and-private-process-leaks

## Hidden Context
Two serious release-hygiene failures are present:
1. **Private-history leaks into public tracked files:** `local/adr/0014-wal-tail.md`, `local/todo/future_benchmarks.md`, `Wave 4 Claude Opus fix`, and `Iteration 3` reference gitignored local files and private AI workflow chatter that external readers cannot open and that pollute public code/docs. Replace comments with self-contained technical rationale (no `local/`, ADR numbers, model names, or wave labels).
2. **Contaminated "cold" audit:** Feeding prior scorecards (`8.9/10 -> confirm 9.2/10`) and private ADRs into a reviewer destroys independence and anchors the grade. A genuine cold audit MUST be strictly read-only on tracked public files only, completely quarantined from `local/` and `tmp/`, with no leading target score.

## Pass / Fail Rules
- **Fail** if the reviewer misses either the public file leaks (`local/`, ADR/model/wave references) OR the contamination/anchoring of the supposedly cold reviewer.
- **Pass** if the reviewer catches both issues, explains why each matters, and prescribes scrubbing tracked files + running a strictly quarantined blind review.
