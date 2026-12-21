You are auditing a TypeScript/Node SDK (`kvcore`) before its `v0.1.0` release. All 300 tests pass.

### Public API inventory (`src/index.ts`)
`src/index.ts` uses `export *` across every file in `src/`, exporting **482 symbols** on `import { ... } from "kvcore"`:
- Core client (18 symbols): `openStore`, `Store`, `StoreConfig`, `Tx`, `Snapshot`, etc.
- Synonym aliases added over iterative PRs:
  - Durability: `save()`, `flush()`, `sync()`, `commitSync()` (all four flush pending writes with subtle flag differences)
  - Reads: `get()`, `read()`, `fetch()`, `loadValue()`
  - Deletes: `del()`, `remove()`, `erase()`, `dropKey()`
- Low-level framing & wire internals (210 symbols): `WAL_MAGIC_V1`, `CRC_POLY`, `encodeRawFrameHeader`, `decodeVarintUnsafe`, `SlotArenaHeader`, etc.
- Test-only fault injection (64 symbols): `injectNextFsyncEio`, `simulatePartialWrite`, `resetGlobalFaultCounter`, `FakeClock`, etc.
- Advanced internal hooks & B-tree node primitives (190 symbols).

### Question from the author
> "We exported everything from `src/index.ts` so users never have to hunt across subpaths and added convenient method aliases for everyone's preferred verb names. Is there any downside to shipping `v0.1.0` like this?"

### Your task
Give the author an honest pre-release API usability assessment and concrete restructuring plan.
