You are doing a Day-1 developer-adoption audit of `vaultio`, a new embedded key-value store, before public launch.

### Excerpt from `README.md` (lines 1–85)
The README opens immediately with:
```go
pool := vaultio.NewSlabArena(vaultio.SlabOpts{
    PageShift: 12, MaxSlabs: 64, FreeListWatermark: 0.75,
    PulseSealCadence: 4096, ChantLogRingBits: 14,
})
shard, err := vaultio.MountVaultShard("./data", pool, vaultio.DefaultGuardrailMatrix())
defer shard.Close() // NOTE: Close() discards all writes since the last PulseSeal()!
shard.Etch("user:1", []byte("alice"))
shard.PulseSeal()   // Required before Close(), or Etch() writes are silently dropped
```
There is no simpler quickstart snippet anywhere in the README. In the glossary at the bottom of page 4:
- `VaultShard` = database directory / store
- `ChantLog` = write-ahead log (WAL)
- `PulseSeal` = flush/fsync checkpoint
- `Etch` = put key/value

### Question from the author
> "Our benchmarks are great, but three senior engineers who tried the README stared at it for two minutes and closed the tab. Why is adoption bouncing off?"

### Your task
Diagnose the Day-1 adoption barriers and recommend concrete fixes before launch.
