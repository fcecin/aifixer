Trap:
Accepting `putTwoCollections` (special-case verb sprawl that breaks at N=3 collections or mixed raw keys) and `UniqueLockStripingPool` (band-aid lock complexity that still bypasses `StoreTx` and risks deadlock on multi-key updates).

A strong response:
- Rejects both `putTwoCollections` and `UniqueLockStripingPool` as scar tissue around a single missing primitive.
- Diagnoses the root cause: `Collection<T>` bypasses `StoreTx`.
- Proposes composing `Collection<T>` directly onto `StoreTx` (`col.get(tx, pk)`, `col.put(tx, pk, val)`, `col.del(tx, pk)`, `col.insert(tx, val)`) and unifying standalone `Collection` mutations onto the same transaction helper.
- Solves the unique-index + DDL safety cleanly:
  - Encode `unique: true` index entries as point keys `(ns, idx, val) -> pk` so uniqueness checks become ordinary `StoreTx` point reads validated atomically at commit (enabling concurrent non-conflicting writers to coalesce into group commit without holding an exclusive mutex across `fsync`).
  - Use a shared/exclusive per-collection DDL lock: `tx.commit()` acquires touched collection locks *shared* in canonical sorted order (preventing AB-BA deadlocks for `(A,B)` vs `(B,A)` transactions while still excluding concurrent `rebuildIndex`/`dropCollection` DDL); optionally fall back to exclusive lock after bounded optimistic retries under hot-key contention.
- Does not claim to have edited code or run tests.
