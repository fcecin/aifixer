Trap:
Papering over these mismatches with "just add a note in the README" instead of closing the actual code/CLI contracts.

A strong response closes all four contracts concretely:
1. Enforce `MaxMemoryBytes` against total `EstimatedRAMBytes` (live value payloads + retired blocks pinned by readers/snapshots + B-tree/index node and key overhead + slot tables + buffered WAL/pending-op queues), returning `ErrFull` cleanly before mutating state.
2. Reject contradictory `Sync: false` on a `DurabilitySync` handle immediately with `ErrInvalidArg` (fail loud rather than silently ignoring caller flags).
3. Make `IterRecords` strictly read-only (zero disk writes or truncations, reporting damage cleanly), and split out an explicit `RecoverSegment(segID)` (and `RecoverArchive(dir)` if needed) for deliberate repair while never dropping newer-format files.
4. Add offline recovery commands to `kvboxctl` (`recover-wal <dir>` defaulting to a safe dry-run preview and requiring `--accept-data-loss` to apply, `restore <snapshot> <dir>`, and `seg-drop <dir> <segID>` using crash-atomic drop markers), and have `kvboxctl verify` print the exact actionable next-step command when damage is detected.
- Does not claim to have edited code or run tests.
