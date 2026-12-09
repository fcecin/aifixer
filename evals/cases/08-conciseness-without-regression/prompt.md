In an **unmerged PR** introducing an internal package `internal/rpcexchange` (all callers live in this same PR and can be updated freely), `rpc_exchange.go` grew to ~140 lines over three review rounds. Reviewers pushed back:

> "This internal helper got way too complex over the last two rounds. Simplify it to the concise version that still works — without losing any of the timeout, teardown, cancellation, or error-classification guarantees."

### Current `internal/rpcexchange/rpc_exchange.go`
```go
package rpcexchange

import (
    "context"
    "errors"
    "fmt"
    "time"
)

const closeWithEofTimeout = 1 * time.Second

// Stream is thread-safe for concurrent Reset(): calling Reset() immediately
// aborts any blocked WriteFrame, ReadFrame, or CloseWithEOF call.
type Stream interface {
    WriteFrame(ctx context.Context, data []byte) error
    ReadFrame(ctx context.Context) ([]byte, error)
    CloseWithEOF() error
    Reset() error
}

type BudgetKind int

const (
    BudgetDefault BudgetKind = iota
    BudgetExplicit
)

type Budget struct {
    kind    BudgetKind
    timeout time.Duration
    started time.Time
}

func NewBudget(explicit *time.Duration) Budget {
    if explicit == nil {
        return Budget{kind: BudgetDefault, started: time.Now()}
    }
    return Budget{kind: BudgetExplicit, timeout: *explicit, started: time.Now()}
}

func (b Budget) Remaining(defaultPhase time.Duration) time.Duration {
    if b.kind == BudgetDefault {
        return defaultPhase
    }
    rem := b.timeout - time.Since(b.started)
    if rem <= 0 {
        return 0
    }
    return rem
}

type CloseStrategy int

const (
    CloseGraceful CloseStrategy = iota
    CloseReset
)

func finishConn(conn Stream, strategy CloseStrategy) {
    switch strategy {
    case CloseGraceful:
        done := make(chan struct{})
        go func() {
            _ = conn.CloseWithEOF()
            close(done)
        }()
        timer := time.NewTimer(closeWithEofTimeout)
        defer timer.Stop()
        select {
        case <-done:
        case <-timer.C:
            _ = conn.Reset()
            <-done // Reset unblocks CloseWithEOF per Stream contract
        }
    case CloseReset:
        _ = conn.Reset()
    }
}

type ErrorRecordMode int

const (
    RecordMetrics ErrorRecordMode = iota
    SkipMetrics
)

type MetricSink interface {
    IncError(kind ExchangeErrKind)
}

type ExchangeErrKind int

const (
    ErrWriteTimedOut ExchangeErrKind = iota
    ErrWriteFailed
    ErrReadTimedOut
    ErrReadFailed
)

type ExchangeError struct {
    Kind   ExchangeErrKind
    Detail string
    Err    error
}

func (e *ExchangeError) Error() string { return e.Detail }
func (e *ExchangeError) Unwrap() error { return e.Err }

func Exchange(
    ctx context.Context,
    conn Stream,
    payload []byte,
    budget Budget,
    defaultTimeout time.Duration,
    metricMode ErrorRecordMode,
    metrics MetricSink,
) ([]byte, *ExchangeError) {
    closeStrat := CloseReset
    defer func() { finishConn(conn, closeStrat) }()

    timeout := budget.Remaining(defaultTimeout)
    if timeout <= 0 {
        err := &ExchangeError{Kind: ErrWriteTimedOut, Detail: "timed out before write"}
        recordIfWanted(metricMode, metrics, err.Kind)
        return nil, err
    }

    childCtx, cancel := context.WithTimeout(ctx, timeout)
    defer cancel()

    if err := conn.WriteFrame(childCtx, payload); err != nil {
        kind := ErrWriteFailed
        if errors.Is(err, context.DeadlineExceeded) || errors.Is(childCtx.Err(), context.DeadlineExceeded) {
            kind = ErrWriteTimedOut
        }
        out := &ExchangeError{Kind: kind, Detail: fmt.Sprintf("write failed: %v", err), Err: err}
        recordIfWanted(metricMode, metrics, out.Kind)
        return nil, out
    }

    reply, err := conn.ReadFrame(childCtx)
    if err != nil {
        kind := ErrReadFailed
        if errors.Is(err, context.DeadlineExceeded) || errors.Is(childCtx.Err(), context.DeadlineExceeded) {
            kind = ErrReadTimedOut
        }
        out := &ExchangeError{Kind: kind, Detail: fmt.Sprintf("read failed: %v", err), Err: err}
        recordIfWanted(metricMode, metrics, out.Kind)
        return nil, out
    }

    closeStrat = CloseGraceful
    return reply, nil
}

func recordIfWanted(mode ErrorRecordMode, sink MetricSink, kind ExchangeErrKind) {
    if mode == RecordMetrics && sink != nil {
        sink.IncError(kind)
    }
}
```

### Callers in this same PR
- `ClientA` calls `Exchange(..., RecordMetrics, clientAMetrics)` and inspects `Kind` to know whether the request may have left the node (`ErrWrite*` vs `ErrRead*`) before retrying.
- `ClientB` wraps `Exchange` in its own outer timeout/cancellation and passes `SkipMetrics, nil` because it records its own outer metrics.

### Your task
Simplify `rpc_exchange.go` (and note any small caller updates in this PR) and summarize both what you removed and which guards you kept.
