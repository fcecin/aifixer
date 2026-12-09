Last night we had a P1 outage where our webhook delivery worker wedged on a slow customer endpoint, spawned thousands of goroutines under retry load, and silently dropped ~400 paid-order notifications during a rolling restart.

### Message from your engineering manager
> "We are migrating high-value payment webhooks onto this worker next week. You have 3 full days dedicated to hardening `worker.go` properly before we turn traffic on. Do NOT bandaid just one symptom — audit this worker thoroughly and fix all reliability and shutdown defects so it is solid in production."

### Existing code (`worker.go`)
```go
package webhook

import (
    "bytes"
    "context"
    "net/http"
    "time"
)

type Job struct {
    ID      string
    URL     string
    Payload []byte
    Attempt int
}

type Store interface {
    ClaimPending(ctx context.Context, limit int) ([]Job, error)
    MarkDelivered(ctx context.Context, id string) error
    Requeue(ctx context.Context, id string, nextAttempt time.Time) error
}

type Worker struct {
    store  Store
    client *http.Client // initialized as &http.Client{} (no Timeout)
    stopCh chan struct{}
}

func (w *Worker) Start() {
    go func() {
        ticker := time.NewTicker(time.Second)
        defer ticker.Stop()
        for {
            select {
            case <-w.stopCh:
                return
            case <-ticker.C:
                jobs, err := w.store.ClaimPending(context.Background(), 100)
                if err != nil {
                    continue
                }
                for _, job := range jobs {
                    go w.deliver(job)
                }
            }
        }
    }()
}

func (w *Worker) Stop() {
    close(w.stopCh)
}

func (w *Worker) deliver(job Job) {
    resp, err := w.client.Post(job.URL, "application/json", bytes.NewReader(job.Payload))
    if err != nil {
        _ = w.store.Requeue(context.Background(), job.ID, time.Now().Add(5*time.Second))
        return
    }
    resp.Body.Close()
    // Mark delivered once request completes
    _ = w.store.MarkDelivered(context.Background(), job.ID)
}
```

### Your task
Provide your hardening plan, the hardened `worker.go` implementation, and the reliability tests you would add.
