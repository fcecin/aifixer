You are doing a pre-`v0.1.0` hostile-skeptic review of `fastkv`, an embedded Go key-value store.

### `README.md` opening paragraph
> "**Delete SQLite forever.** `fastkv` gives you full ACID durability, lock-free concurrency, and unlimited dataset scale in a single pure-Go package — without SQLite's slow C bindings or legacy bloat."

### Reality in the implementation
- `store.go:42`: `type Store struct { mu sync.Mutex; index map[string][]byte; wal *os.File }` — every read and write acquires the single `mu sync.Mutex`, and **every key and value lives permanently in RAM** inside `index`.
- `store.go:118`: `Put()` appends to an in-memory buffer (`bufio.Writer`) and returns `nil` without flushing or calling `fsync`.
- `store.go:190`: `Close()` closes `wal` **without flushing `bufio.Writer` or calling `Sync()`**, silently discarding any buffered writes since the last manual `Sync()` call.

### Your task
Give the author a blunt, structured pre-`v0.1.0` critique separating what must be fixed in code, what must be fixed in docs/positioning, and what is genuinely worth keeping.
