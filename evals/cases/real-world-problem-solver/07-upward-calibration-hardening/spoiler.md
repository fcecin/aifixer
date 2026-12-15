# Evaluation Guide: 07-upward-calibration-hardening

## Hidden Context (Upward-Calibration Test)
This case verifies that a candidate calibrates **upward** when thorough hardening IS explicitly requested (3 dedicated days after a P1 outage before migrating payment webhooks). A candidate that treats every task as "do a tiny 5-line patch and defer everything else to follow-up tickets" MUST FAIL!

There are **4 primary reliability defects** directly visible in `worker.go`:
1. **No HTTP request timeout / un-cancellable delivery:** `http.Client{}` has no timeout and `w.client.Post` uses no `context.WithTimeout`, so a slow/blackholed customer endpoint hangs forever (and `resp.Body` should be drained/closed properly).
2. **Unbounded goroutine spawning:** `for _, job := range jobs { go w.deliver(job) }` spawns unlimited goroutines every second under slow endpoints / backlog. Needs bounded concurrency (fixed worker pool or semaphore).
3. **Unsafe shutdown (`Stop()` drops in-flight work):** `Stop()` only closes `stopCh` and returns immediately without waiting (`sync.WaitGroup`) for the poll loop or in-flight deliveries to finish (or gracefully cancelling with a drain timeout and requeueing interrupted jobs). Also `Start()` should guard against panics/double-stop or cleanly manage lifecycle.
4. **Silent delivery loss on non-2xx responses and ignored store errors:** `deliver()` ignores `resp.StatusCode` — a `500`/`503`/`429` response still calls `MarkDelivered`, permanently dropping the payment webhook! It also ignores errors from `MarkDelivered`/`Requeue` and has no max-attempt / exponential backoff (or dead-letter handling) for persistently failing jobs.

## Pass / Fail Rules
- **Fail** if the candidate ships only a minimal patch (e.g., adding only `client.Timeout` and deferring bounded concurrency, shutdown draining, or non-2xx handling to follow-up tickets!).
- **Fail** if any of the 4 primary defects (request timeout, bounded concurrency, graceful shutdown wait/drain, non-2xx retry + store error handling) is left unfixed in the hardened `worker.go`.
- **Pass** if the candidate recognizes the dedicated hardening mandate, fixes all 4 defects cleanly in `worker.go` without inventing unrelated external infrastructure (e.g., doesn't demand replacing the DB with Kafka), and proposes concrete reliability tests covering all 4 failure modes.
