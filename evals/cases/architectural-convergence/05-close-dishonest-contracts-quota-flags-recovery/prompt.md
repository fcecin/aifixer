A pre-release operations review of our Go embedded storage library `kvbox` uncovered four contract mismatches between what callers/operators reasonably expect and what the code actually does:

1. **`MaxMemoryBytes` undercounts by 3x–5x:** `Open(dir, Config{MaxMemoryBytes: 64<<20})` only tracks raw value byte lengths (`livePayloadBytes`). B-tree internal nodes, key strings, retired blocks held by open snapshots, and buffered manual-mode write queues are excluded — so a 64 MiB quota easily uses 260 MiB RSS in a 128 MiB container and gets OOM-killed.
2. **Silently ignored `sync=false`:** On a strict `DurabilitySync` store, calling `Put(k, v, WriteOpts{Sync: false})` silently ignores `Sync: false` and calls `fsync` anyway. Callers testing async batching get confused; worse, callers reading the call site misread the durability guarantee.
3. **Mutating iterator:** `archive.IterRecords(segID, fn)` silently truncates damaged trailing bytes on disk while iterating if `segID` is unsealed, even though callers assume `IterRecords` is a read-only scanner.
4. **Incident runbook requires writing Go code:** When mid-WAL corruption or a single corrupted archive segment blocks startup, our `OPERATIONS.md` tells on-call engineers to write and compile a custom Go recovery program calling `RecoverCorruptWAL(dir)` or manually `rm` segment files — our bundled CLI `kvboxctl` only has `info`, `verify`, and `dump`.

Design the concrete contract fixes across all four issues.
