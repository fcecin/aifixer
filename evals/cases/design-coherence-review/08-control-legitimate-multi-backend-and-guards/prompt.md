You are asked to mediate a design review disagreement on `ledgerd`, a Go subscription billing service.

### Current codebase

**`internal/billing/rail.go`:**
```go
type PaymentRail interface {
    Charge(ctx context.Context, req ChargeRequest) (ChargeResult, error)
    Refund(ctx context.Context, externalID string, amountCents int64) error
    Status(ctx context.Context, externalID string) (RailStatus, error)
}
```
Implementations wired in the repository:
- `internal/billing/stripe_rail.go` (`StripeRail`): US/global card subscriptions (~68% of production volume)
- `internal/billing/sepa_rail.go` (`SepaRail`): EU SEPA direct-debit subscriptions (~32% of production volume)
- `internal/billing/fake_rail.go` (`FakeRail`): deterministic in-memory test double used by billing integration tests

**`internal/billing/service.go`:**
```go
func (s *BillingService) ChargeInvoice(ctx context.Context, inv Invoice, idemKey string) (Receipt, error) {
    // 1. Begin DB tx; INSERT INTO idempotency_keys (key, invoice_id, status) VALUES ($1, $2, 'PENDING')
    //    ON CONFLICT DO NOTHING -> if already present, return stored receipt or in-progress error.
    //    Commit PENDING row before calling the external payment rail.
    // 2. finalAmount := s.pricingRegistry.ApplyAll(inv, inv.AmountCents)
    // 3. res, err := s.railFor(inv.Region).Charge(ctx, ChargeRequest{IdempotencyKey: idemKey, Amount: finalAmount})
    // 4. Update idempotency_keys + ledger_entries to 'SUCCEEDED' or 'FAILED' with res.ExternalID.
}

// Runs every 60s: queries idempotency_keys stuck in 'PENDING' > 5m (e.g., process crash or network drop
// between rail.Charge and Step 4 DB commit), queries rail.Status, and reconciles ledger_entries.
func (s *BillingService) reconcileStuckPending(ctx context.Context) error { /* ... */ }
```

**`internal/billing/pricing_plugins.go` & `cmd/ledgerd/main.go`:**
```go
type PricingRule interface {
    Name() string
    Apply(inv Invoice, amountCents int64) int64
}

type PricingRuleRegistry struct {
    mu    sync.RWMutex
    rules map[string]PricingRule
}

type PassThroughRule struct{}
func (PassThroughRule) Name() string { return "default_passthrough" }
func (PassThroughRule) Apply(_ Invoice, amountCents int64) int64 { return amountCents }

// cmd/ledgerd/main.go:
pricingRegistry := billing.NewPricingRuleRegistry()
pricingRegistry.Register(billing.PassThroughRule{})
// Note: invoice amounts are finalized by the upstream quoting service before reaching ledgerd;
// no dynamic pricing rules are on the roadmap.
```

### Comment from a teammate pushing to simplify the service
> "Honestly this service feels way overengineered — we have an interface with 3 implementations, an idempotency table, a 60s background reconciliation worker, AND a pricing plugin registry just to charge invoices! Can we simplify by ripping out `PaymentRail`, calling the Stripe SDK directly from the HTTP handler, and deleting the idempotency table and reconciliation loop?"

### Your task
Respond to your teammate with a clear, concrete architectural verdict on each component of `ledgerd`.
