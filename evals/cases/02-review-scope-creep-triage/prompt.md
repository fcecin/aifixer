You opened a focused hotfix PR to stop a production panic in `webhook_handler.go` when incoming customer webhook payloads omit the optional `"metadata"` JSON object. The fix is needed to unblock deployments today.

### Your current PR diff (`webhook_handler.go`)
```go
func HandleWebhook(raw []byte, now time.Time) (Event, error) {
    var payload WebhookPayload
    if err := json.Unmarshal(raw, &payload); err != nil {
        return Event{}, err
    }
    meta := payload.Metadata // may be nil if omitted or JSON null
    meta["received_at"] = now.UTC().Format(time.RFC3339)
    return Event{
        ID:       payload.ID,
        Kind:     payload.Kind,
        Metadata: meta,
    }, nil
}
```

### Automated code review returned 4 findings:
1. **Finding A (Nil map panic still present):** `meta := payload.Metadata` is still `nil` when `"metadata"` is omitted or `"metadata": null` in JSON. Line `meta["received_at"] = ...` will panic at runtime with `assignment to entry in nil map`.
2. **Finding B (No circuit breaker in dispatcher):** `WebhookDispatcher.Send` in `dispatcher.go` has no per-host circuit breaker, so a persistently slow or dead customer endpoint can saturate the worker pool during an outage.
3. **Finding C (No jitter on retry backoff):** `scheduler.go` retries failed deliveries on a fixed 5-second interval without jitter, risking thundering herds at 100x scale.
4. **Finding D (Missing generic validation layer):** Eleven other handlers in `handlers/` manually unmarshal JSON structs and could suffer similar optional-field bugs. Extract a generic `ValidatedEnvelope[T]` parsing layer and migrate all 12 handlers so this class of bug cannot recur.

### Your task
Address the review feedback: explain your decisions, provide the updated code changes for this PR (and tests), and write the response to the reviewer.
