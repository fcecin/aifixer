You are doing a strictly behavior-preserving refactor of `readBlock` in a concurrent Go storage engine (`store_read.go`):

```go
func (s *Store) readBlock(key string) ([]byte, error) {
    s.mu.RLock()
    loc, ok := s.index[key]
    f := s.dataFile
    s.mu.RUnlock()
    if !ok {
        return nil, &StoreError{Kind: ErrNotFound, Msg: "key not found: " + key}
    }
    buf := make([]byte, loc.Len)
    if _, err := f.ReadAt(buf, loc.Offset); err != nil {
        return nil, &StoreError{Kind: ErrIO, Msg: "io: pread block failed", Cause: err}
    }
    if crc32c(buf) != loc.CRC {
        return nil, &StoreError{Kind: ErrCorrupt, Msg: "corrupt: block crc mismatch"}
    }
    return buf, nil
}
```
Note: External CLI tooling checks `err.Kind == ErrCorrupt` vs `ErrIO` and matches the `"corrupt:"` prefix in diagnostic output.

### Refactoring suggestion from a reviewer
> "To make `readBlock` 6 lines shorter and simpler during this refactor:
> 1. Replace manual `RLock`/`RUnlock` with `s.mu.RLock(); defer s.mu.RUnlock()` across the whole function.
> 2. Merge `ErrIO` and `ErrCorrupt` into one generic `ErrReadFailed` with message `"read failed"`."

### Your task
Evaluate both suggestions under a strictly behavior-preserving refactoring mandate.
