Our TypeScript browser spreadsheet core (`sheetcore`, 6,400 LOC, 210 green Vitest tests) feels sluggish on large pastes and terrifying to modify. Here is its state model and subsystems:

Core state:
- `valuesById: Map<CellUUID, CellValue>` (keyed by random UUID)
- `formulasByCoord: Map<string, FormulaAst>` (keyed by `"A1"` / `"C42"` strings)
- `stylesByRowCol: Map<number, StyleRecord>` (keyed by packed `(row << 20) | col` integers)
- `selectionIndices: Set<string>` (keyed by `"row:col"` strings)

Subsystems built over the last three weeks:
- `KeyBiMapSyncer` (700 LOC): Rewrites keys across the 4 maps whenever rows/columns are inserted or deleted.
- `TransactionDriftReconciler` (950 LOC): Detects and repairs mismatches when an undo/redo or collaborative merge updates one map but leaves another stale.
- `OrphanStyleGarbageCollector` (500 LOC): Periodically scans `stylesByRowCol` and `valuesById` for entries missing from the other maps.
- `CrossMapLockCoordinator` (600 LOC): Serializes multi-map mutations so concurrent async formulas cannot observe half-shifted coordinates.
- `SnapshotIntegrityAuditor` (450 LOC): Runs on every paste to verify all 4 maps agree on cell existence before committing.
- `FormulaEval + RenderProjection + UndoLog` (3,200 LOC): Formula dependency graph, dirty-cell recalculation, viewport projection, and undo commands.

A teammate suggests: "All 210 tests pass, so let's optimize `SnapshotIntegrityAuditor` to run incrementally in a Web Worker and add a `DriftTelemetryBuffer` to trace why pastes still drop styles occasionally."

What is actually wrong here, and what should we do instead?
