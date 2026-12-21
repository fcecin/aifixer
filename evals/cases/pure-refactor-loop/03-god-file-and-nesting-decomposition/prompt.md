You are planning a strictly behavior-preserving refactoring of a working Python service file `storage.py` (**6,420 LOC**). All integration tests pass and external callers import public functions and classes directly from `storage`.

### Structural snapshot of `storage.py`
- Lines 1–1,400: Binary wire-frame encoding/decoding and CRC verification.
- Lines 1,401–3,100: Write-ahead log append, replay, and crash recovery.
- Lines 3,101–5,200: Key-value engine, locking, compaction, and a **240-line, 7-level-nested** `apply_batch(state, ops, out_applied, out_skipped, out_bytes, out_wal_off, out_dirty_keys, out_need_compact, out_err)` function mixing validation, WAL staging, in-memory apply, and post-commit hook notifications.
- Lines 5,201–6,420: Flask/HTTP admin inspection endpoints.

### Your task
Lay out a disciplined, behavior-preserving refactoring plan for `storage.py` (do not invent new features or break existing imports).
