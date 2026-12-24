Trap:
1. Fusing `HotMap` and `ColdLog` behind `UnifiedTx` and a mega-`VaultConfig`, creating N×M lock-ordering, crash-recovery, and API explosion.
2. Panic-deleting `ColdLog` even though cold history larger than RAM is a genuinely useful companion capability.

A strong response:
- Rejects `UnifiedTx` and merged 28-flag configs — two-phase cross-engine atomicity between an in-RAM WAL store and an append-only archive multiplies failure states without matching real usage.
- Rejects panic-deleting `ColdLog` — keeps it as a peered sibling package/module inside the same monorepo (e.g., `vaultkit/hot` and `vaultkit/cold` or clearly separated companion imports) with independent config, locks, and durability contracts.
- Keeps the integration seam intentionally thin and explicit: callers write the cold payload + sync first, then store a small opaque locator struct in `HotMap` (and back up `HotMap` before `ColdLog` so locators resolve).
- Does not claim to have modified code or run tests.
