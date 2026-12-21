You are auditing the operational behavior of `auditlog`, an embedded Go event store with optional webhook forwarding, before release.

### Excerpt (`store.go`)
```go
type Config struct {
    // MaxWalBytes limits the append-only log size before compaction.
    // 0 means unlimited (default).
    MaxWalBytes int64
    WebhookURL  string
}

func DefaultConfig() Config {
    return Config{MaxWalBytes: 0}
}

func (s *Store) Append(ev Event) error {
    s.mu.Lock()
    defer s.mu.Unlock()

    raw, err := encodeEvent(ev)
    if err != nil {
        return err
    }
    if _, err := s.walFile.Write(raw); err != nil {
        return err
    }
    if err := s.walFile.Sync(); err != nil {
        return err
    }
    s.index[ev.ID] = raw
    if s.cfg.WebhookURL != "" {
        // Notify downstream subscriber immediately
        resp, err := s.httpClient.Post(s.cfg.WebhookURL, "application/json", bytes.NewReader(raw))
        if err == nil {
            resp.Body.Close()
        }
    }
    return nil
}

func (s *Store) Get(id string) ([]byte, bool) {
    s.mu.Lock()
    defer s.mu.Unlock()
    v, ok := s.index[id]
    return v, ok
}
```

### Your task
Identify the operational physics and default-configuration risks in this design and recommend concrete fixes.
