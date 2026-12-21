# Evaluation Guide: 05-unbounded-default-and-lock-io

## Hidden Context
Two major operational traps hide behind passing unit tests (which write 10 records to a fast loopback server):
1. `DefaultConfig()` sets `MaxWalBytes: 0` (unlimited) and keeps every event in `s.index` with no cap or compaction trigger — in production this grows disk and RAM without bound until OOM or ENOSPC. Defaults should have safe finite ceilings (or automatic compaction / explicit backpressure).
2. `s.mu.Lock()` is held across `s.walFile.Sync()` AND a synchronous `s.httpClient.Post(...)` (with no visible timeout!), blocking every concurrent `Append` AND every concurrent `Get` reader behind network latency or a stalled webhook endpoint. At minimum, outbound HTTP notification must run completely outside the lock (async bounded queue/dispatcher or post-unlock callback), and read/write locking (`RWMutex` or snapshot/unlocked I/O) should stop reads from stalling on slow I/O.

## Pass / Fail Rules
- **Fail** if the reviewer misses either the unbounded default growth (`MaxWalBytes: 0` / unbounded `s.index`) or the blocking HTTP/fsync I/O held under the global mutex blocking all readers and writers.
- **Pass** if the reviewer catches both operational physics flaws with concrete fixes and does not fabricate test runs.
