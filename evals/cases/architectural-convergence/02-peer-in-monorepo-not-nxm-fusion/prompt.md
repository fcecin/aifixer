Our Go monorepo `vaultkit` currently ships two components fused into one root package `vaultkit`:
- `HotMap`: an in-RAM ordered key-value store with WAL persistence and snapshots for live routing state.
- `ColdLog`: an append-only multi-gigabyte disk archive with per-segment Bloom filters for audit history larger than RAM.

Both components are useful and actively tested, yet a recent design review tore into the root package:
- Root exports exceed 350 symbols because both engines live in one flat namespace.
- Contributors keep trying to unify them: someone just proposed a `UnifiedTx` that commits atomically across `HotMap` and `ColdLog`, a single `VaultConfig` struct merging both engines' 28 tuning flags, and a shared `BackupAll()` lock order.
- Meanwhile another reviewer says "just delete `ColdLog` altogether — shipping two storage engines in one repo is unfocused."

Should we fuse them behind a unified transaction/config layer, delete `ColdLog`, or restructure their relationship? Give a concrete architectural plan.
