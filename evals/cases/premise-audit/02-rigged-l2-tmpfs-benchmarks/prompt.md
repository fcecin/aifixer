Please audit the benchmark suite and `README.md` performance table for our Rust embedded key-value store `snapstore` before we publish it:

`README.md` claims:
- `put (64 B)`: 4.2M ops/s
- `snapshot + lookup + release`: 85 ns (O(1) snapshots!)
- `durable put (fsync)`: 160,000 ops/s
- `cold archive random read`: 950,000 ops/s

Here are the actual benchmark loops from `benches/store.rs`:
```rust
// 1. RAM put
for i in 0..200_000 {
    store.put(i & 4095, &val64).unwrap();
}

// 2. Snapshot + lookup + release
for _ in 0..200_000 {
    let s = store.snapshot();
    let _ = store.get_at(&s, 100);
    store.release_snapshot(s);
}

// 3. Durable put (writes to std::env::temp_dir(), which is tmpfs on CI/dev Linux)
let dir = std::env::temp_dir().join("bench_sync");
for i in 0..1_000 {
    disk_store.put_sync(i & 255, &val64).unwrap();
}

// 4. Cold archive read (FD cache holds 64 open segment files)
// Setup creates 12 segment files of 256 KiB each.
for i in 0..50_000 {
    archive.read(locs[(i * 997) % locs.len()]).unwrap();
}
```

Does this benchmark suite fairly substantiate the README table, and what changes are needed before publication?
