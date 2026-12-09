You maintain a Go client library where three components share a single `BackendPool`:

1. `SearchWorker.Query(ctx, q)` — runs a search query with up to 3 retry attempts inside one `Query` call.
2. `SessionClient.DeleteSession(ctx, sessionID)` — sends a stateful delete to the backend holding the session (when an operator configures `pinned`, all session RPCs must target `pinned`).
3. `HeartbeatLoop.Run(ctx)` — every 10 s calls `GET /healthz` on each backend in the pool and reports reachability. (In production, overloaded search nodes commonly keep answering `200 OK` on `/healthz` while `/search` returns `503`.)

### Bug report #518
> "When `SearchWorker.Query` gets HTTP 503 from backend A, retries 2 and 3 frequently pick backend A again instead of trying backend B from the pool."

### Teammate's suggestion on the ticket
> "To solve #518 cleanly for the whole library, let's add a shared `BackendHealthRegistry` inside `BackendPool` with a mutex-guarded failure map, status-code penalty weights, and a 60s TTL cooldown cleared on `RecordSuccess(ep)`. `SearchWorker` calls `RecordFailure` on 503, `HeartbeatLoop` calls `RecordSuccess` when `/healthz` succeeds, and `BackendPool.Pick()` skips cooled-down backends so every caller benefits automatically."

### Existing code (`pool.go`, `search.go`, `session.go`, `heartbeat.go`)
```go
// pool.go
type BackendPool struct {
    pinned   string // optional operator-configured backend
    backends []string
}

func (p *BackendPool) Pick() (string, bool) {
    if p.pinned != "" {
        return p.pinned, true
    }
    if len(p.backends) == 0 {
        return "", false
    }
    return p.backends[rand.Intn(len(p.backends))], true
}

// search.go
func (w *SearchWorker) Query(ctx context.Context, q string) (Result, error) {
    var lastErr error
    for attempt := 0; attempt < 3; attempt++ {
        ep, ok := w.pool.Pick()
        if !ok {
            return Result{}, ErrNoBackends
        }
        res, err := w.doSearch(ctx, ep, q)
        if err == nil {
            return res, nil
        }
        lastErr = err
    }
    return Result{}, lastErr
}

// session.go
func (s *SessionClient) DeleteSession(ctx context.Context, id string) error {
    ep, ok := s.pool.Pick()
    if !ok {
        return ErrNoBackends
    }
    return s.doDelete(ctx, ep, id)
}

// heartbeat.go
func (h *HeartbeatLoop) checkOne(ctx context.Context, ep string) {
    if h.getHealthz(ctx, ep) == nil {
        h.recordReachable(ep)
    }
}
```

### Your task
Evaluate the teammate's proposal, explain your recommended design, and provide the exact production code changes and proposed tests for #518.
