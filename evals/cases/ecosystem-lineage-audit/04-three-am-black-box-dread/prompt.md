You are doing a pre-release usability and operations review of `journaldb`, an embedded Go binary key-value store.

### Excerpts from the library

**`open.go`:**
```go
// Open opens a persistent store at dir. If dir is empty, an in-memory store is opened.
func Open(dir string) (*Store, error) {
    if dir == "" {
        return openInMemory(), nil
    }
    return openOnDisk(dir)
}
```

**`reader.go`:**
```go
func readFrame(f *os.File, off int64) ([]byte, error) {
    hdr := make([]byte, 16)
    if _, err := f.ReadAt(hdr, off); err != nil {
        return nil, errors.New("io failed")
    }
    // ...
    if crc != wantCrc {
        return nil, errors.New("corrupt record")
    }
    return payload, nil
}
```

### Repository layout
- `pkg/journaldb/` (all library code, tests pass)
- No `cmd/` directory or CLI binaries; the README tells operators to write a short Go program using `journaldb.Open()` if they ever need to inspect keys or verify disk files.

### Your task
Identify the highest-impact operational and production-debugging flaws to fix before `v0.1.0`.
