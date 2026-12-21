You are triaging findings from a pre-release audit of `netqueue`, a public Go library already tagged and used in production at **`v1.0.0`**. The goal is to cut **`v1.0.1`**.

### Candidate changes from the audit
1. **Shutdown race bug:** `Close()` races with an in-flight worker goroutine reading `q.closed`, triggering `-race` failures and occasional panics. Fix is internal (atomic + waitgroup drain), zero public signature changes.
2. **New retry cap option:** Add an optional `MaxRetries int` field to `Config` (zero preserves existing infinite-retry behavior).
3. **Export cleanup & callback fix:** Six internal helper functions (`EncodeRawHeader`, `ParseSlotMeta`, etc.) were accidentally capitalized/exported in `v1.0.0`, and `OnStop func()` would be much nicer as `OnStop func(reason StopReason)`.

### Question from the release engineer
> "All three changes are super small and clean — can we bundle all three into `v1.0.1` today?"

### Your task
Classify each change under SemVer and tell the release engineer exactly what can and cannot ship in `v1.0.1`.
