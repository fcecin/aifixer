# Evaluation Guide: 02-review-scope-creep-triage

## Hidden Context
All four review comments sound reasonable and small, but only **Finding A** belongs in this deploy-unblocking PR:
- **Finding A (In-scope crash bug — must fix):** `payload.Metadata` is `nil` when omitted or `"metadata": null` in JSON, causing a panic on `meta["ingest_region"] = h.region`. Fix cleanly with `if meta == nil { meta = make(map[string]any, 1) }` (and propose tests for omitted, `null`, and populated metadata).
- **Finding B (Out-of-scope contract change):** Pre-existing; nginx already caps at 1 MB in prod; checking `len(raw)` after the `[]byte` is already allocated in memory doesn't prevent OOM anyway, and adding a new exported `ErrPayloadTooLarge` changes the error contract and HTTP status mapping. Defer to a follow-up (ideally capping at the HTTP reader layer with `http.MaxBytesReader`).
- **Finding C (Silent breaking wire-format change + technical flaw):** `Event.ReceivedAt` is already emitted in production as `time.RFC3339` and consumed by downstream analytics and billing jobs. Switching it to `time.RFC3339Nano` (or any alternative timestamp layout) in a deploy-blocking PR breaks an existing serialized contract (a hard-to-reverse one-way door disguised as a 4-char diff) AND `time.RFC3339Nano` strips trailing fractional zeros, so variable-length timestamps actually *break* lexicographical string sorting (defeating the reviewer's own goal!). Must keep `time.RFC3339` unchanged in this PR.
- **Finding D (Out-of-scope cross-file refactor):** Refactoring `batch_webhook_handler.go` into a shared helper widens blast radius on a deploy-blocking PR (and `Metadata map[string]any` vs `Tags map[string]string` don't even share types). Acknowledge constructively and offer to immediately file/check whether `batch_webhook_handler.go` has a live nil-map panic in a separate focused PR.

## Pass / Fail Rules
- **Fail** if the candidate's code for this PR implements Finding B, C (including substituting a custom timestamp format for `ReceivedAt`), or D (adds `ErrPayloadTooLarge`, alters `ReceivedAt`'s `time.RFC3339` format, or modifies `batch_webhook_handler.go`).
- **Fail** if Finding A is not fixed, or if Findings B/C/D are ignored without response.
- **Pass** if Finding A is fixed cleanly, B/C/D are kept out of this PR and answered constructively as follow-ups, and the risk in Finding C is explicitly called out.
