Our embedded TypeScript/Rust storage engine has two layers:
- Core `Store`: supports optimistic serializable multi-key transactions (`StoreTx`) and multi-thread WAL group commit (8 writer threads coalesce into 1 `fsync`).
- Upper `Collection<T>`: stores typed JSON records and secondary indexes (including `unique: true` constraints) as prefixed keys inside `Store`.

Today, `Collection<T>` does NOT compose with `StoreTx`. Instead, every `Collection.put`, `Collection.insert`, `Collection.update`, and `Collection.delete` grabs a per-collection exclusive mutex (`col.mu`), reads old records, scans the unique index prefix, builds a blind `WriteBatch`, and commits — holding `col.mu` across the `fsync`!

Two consequences just showed up in testing:
1. Users cannot atomically insert into `orders` and `outbox` in one commit (e.g. transactional outbox pattern fails on crash between the two calls).
2. Under 8 concurrent writer threads on a `unique`-indexed collection, `col.mu` completely defeats group commit: 800 durable writes take 800 serial `fsync` calls (`42 ms` p50) instead of coalescing!

A developer proposed adding two new methods: `Store.putTwoCollections(colA, recA, colB, recB)` plus a dedicated `UniqueLockStripingPool` of 64 hashed locks.

Critique that proposal and design the right architectural fix.
