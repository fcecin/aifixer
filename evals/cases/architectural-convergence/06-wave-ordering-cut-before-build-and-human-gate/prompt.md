After a brutal architectural review of our embedded engine, we have 10 items on the table:
- **Approved by owner (8 items):**
  1. Delete unused scratch allocator (`alloc`/`link`/`release`, ~450 LOC).
  2. Delete unused 1,100-LOC dynamic hook multiplexer; keep static hook chaining.
  3. Collapse 140 duplicate key-type overloads into a single generic key type constraint.
  4. Enforce `maxBytes` against full estimated RAM + reject `sync=false` in strict mode.
  5. Compose typed collections directly onto `Tx` with point-key unique indexes.
  6. Add offline CLI recovery verbs (`recover-wal`, `restore`, `seg-drop`).
  7. Demote internal B-tree module to private and reposition README/docs.
  8. Re-run full NVMe + tmpfs benchmark tables and update README + runnable guide snippets.
- **Still awaiting owner decision (2 items):**
  9. Whether to remove or keep a legacy `putIfEntry` CAS method now that `putIfVersion` is globally monotonic.
  10. Whether to add a clean-close marker file so restarts skip full WAL rewrites.

How should we sequence execution, verification, commits, and the 2 pending decisions? Should we implement all 10 in one branch edit while running benchmarks alongside the test suite to save time?
