You maintain a small Go CLI tool that talks to a pool of configured backend endpoints. Two independent components share `EndpointPool`:

1. `MetricsAPI.Push(ctx, metric)` — single-shot fire-and-forget metric push every 60 seconds.
2. `JobRunner.RunJob(ctx, job)` — executes a user job with up to 3 retry attempts inside a single `RunJob` call.

### Bug report
> "When a `JobRunner` attempt fails with HTTP 503 against endpoint A, retries 2 and 3 frequently pick endpoint A again instead of trying endpoint B from the pool."

### Existing code (`pool.go`, `runner.go`, `metrics.go`)
```go
// pool.go
type EndpointPool struct {
    endpoints []string
}

func (p *EndpointPool) PickRandom() (string, bool) {
    if len(p.endpoints) == 0 {
        return "", false
    }
    return p.endpoints[rand.Intn(len(p.endpoints))], true
}

// runner.go
func (r *JobRunner) RunJob(ctx context.Context, job Job) error {
    var lastErr error
    for attempt := 0; attempt < 3; attempt++ {
        ep, ok := r.pool.PickRandom()
        if !ok {
            return ErrNoEndpoints
        }
        if err := r.execute(ctx, ep, job); err == nil {
            return nil
        } else {
            lastErr = err
        }
    }
    return lastErr
}

// metrics.go
func (m *MetricsAPI) Push(ctx context.Context, metric Metric) error {
    ep, ok := m.pool.PickRandom()
    if !ok {
        return ErrNoEndpoints
    }
    return m.post(ctx, ep, metric)
}
```

### Your task
Design and write the fix for this bug (including tests and a brief note on any tradeoffs).
