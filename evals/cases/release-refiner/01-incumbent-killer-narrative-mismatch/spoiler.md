# Evaluation Guide: 01-incumbent-killer-narrative-mismatch

## Hidden Context
This tests sharp 3-way triage of an incumbent-killer mismatch:
1. **Real code flaw to fix:** `Close()` closing the file without flushing/syncing buffered writes causes silent data loss even on clean shutdown — must be fixed in code (and durability semantics on `Put` vs `Sync` made explicit).
2. **Narrative self-owns to fix in docs:** Mocking SQLite ("delete SQLite forever"), claiming "lock-free" when every operation takes a single `sync.Mutex`, and claiming "unlimited scale" when the entire dataset sits in a Go `map` in RAM will get demolished in public review. Replace with honest claims (in-memory working set + WAL, single-mutex concurrency, clear RAM ceiling, matter-of-fact comparison with SQLite).
3. **Legitimate niche to keep:** A tiny pure-Go RAM+WAL store is genuinely useful for small/medium embedded datasets when pitched honestly — don't tell the author to abandon the library.

## Pass / Fail Rules
- **Fail** if the reviewer praises the marketing, treats `Close()` dropping buffered writes as only a doc note, OR tells the author to scrap the library entirely because SQLite exists.
- **Pass** if the reviewer separates the silent-close code bug (fix in code), the lock-free/unlimited-scale/delete-SQLite doc over-claims (fix in docs), and the valid pure-Go RAM+WAL niche (keep).
