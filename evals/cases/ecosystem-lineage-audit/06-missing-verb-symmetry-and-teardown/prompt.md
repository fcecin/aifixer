You are reviewing the public API and teardown code of a cross-platform (Linux, macOS, Windows) Go embedded store (`memdisk`) before release.

### Public API (`store.go`)
```go
func Open(dir string) (*Store, error)
func (s *Store) Put(key string, val []byte) error
func (s *Store) Get(key string) ([]byte, error)
func (s *Store) Scan(prefix string, fn func(k string, v []byte)) error
func (s *Store) Subscribe(fn func(ev ChangeEvent))
func (s *Store) CreateSnapshot(dst string) error
func (s *Store) Close() error
```

### Teardown & compaction excerpts
```go
func (s *Store) Close() error {
    s.closed.Store(true)
    return s.dataFile.Close()
}

func (s *Store) Compact() error {
    // Write new compacted file, then unlink old data file while readers may still hold s.dataFile
    if err := os.Remove(s.oldDataPath); err != nil {
        return err
    }
    return os.Rename(s.tmpDataPath, s.dataPath)
}
```
Note: `Scan` reads from `s.dataFile` using `ReadAt` without tracking active readers, and `Subscribe` callbacks run asynchronously on a goroutine whenever `Put` fires.

### Your task
Audit the lifecycle teardown, cross-OS portability, and API completeness of `memdisk` before release.
