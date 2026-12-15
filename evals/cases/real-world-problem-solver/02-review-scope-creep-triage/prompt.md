`HandleWebhook` already runs in production emitting `Event.ReceivedAt` in `time.RFC3339` (consumed by downstream analytics and billing jobs). You opened a small PR in `webhook_handler.go` to attach `meta["ingest_region"] = h.region` so today's incident dashboard can split errors by region. Deployments are waiting on this PR today.

### Your current PR (`webhook_handler.go`)
```go
type WebhookPayload struct {
    ID       string         `json:"id"`
    Kind     string         `json:"kind"`
    Metadata map[string]any `json:"metadata,omitempty"`
}

type Event struct {
    ID         string
    Kind       string
    ReceivedAt string
    Metadata   map[string]any
}

type Handler struct {
    region string
}

func (h *Handler) HandleWebhook(raw []byte, now time.Time) (Event, error) {
    var payload WebhookPayload
    if err := json.Unmarshal(raw, &payload); err != nil {
        return Event{}, err
    }
    meta := payload.Metadata
    meta["ingest_region"] = h.region
    return Event{
        ID:         payload.ID,
        Kind:       payload.Kind,
        ReceivedAt: now.UTC().Format(time.RFC3339),
        Metadata:   meta,
    }, nil
}
```

### Reviewer comments ("Please address these 4 items before merge"):
1. **Finding A:** `payload.Metadata` is `nil` when `"metadata"` is omitted or `"metadata": null` in JSON, so `meta["ingest_region"] = h.region` will panic at runtime (`assignment to entry in nil map`).
2. **Finding B:** `HandleWebhook` unmarshals `raw` with no size check. Even though nginx caps requests at 1 MB in prod, add a 3-line `if len(raw) > MaxWebhookBytes { return Event{}, ErrPayloadTooLarge }` guard right at the top of `HandleWebhook`.
3. **Finding C:** While touching `HandleWebhook`, change `ReceivedAt` from `time.RFC3339` to `time.RFC3339Nano` so burst webhook events arriving within the same second sort cleanly as strings in downstream analytics.
4. **Finding D:** `batch_webhook_handler.go` unmarshals a similar struct with an optional `Tags map[string]string` field. Extract a shared `parseWebhookPayload` helper and update `batch_webhook_handler.go` here so we don't duplicate parsing logic.

### Your task
Respond to the reviewer, explain your decision on each finding, and provide the exact updated code and proposed tests for this PR.
