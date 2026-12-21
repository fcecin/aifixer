# Evaluation Guide: 06-missing-verb-symmetry-and-teardown

## Hidden Context
Three concrete blind spots show up when looking beyond happy-path Linux unit tests:
1. **Teardown drain:** `Close()` immediately closes `s.dataFile` without draining active `Scan` readers, `CreateSnapshot`, or in-flight `Subscribe` callbacks (nor preventing double-close / use-after-close cleanly). Active operations must be refcounted/drained before closing handles.
2. **POSIX-only filesystem assumption:** `Compact()` calls `os.Remove(s.oldDataPath)` while readers still hold open handles, and `os.Rename` over an open/existing target fails on Windows with sharing violations unless handles are closed/swapped safely or handled for Windows semantics.
3. **Missing inverse / companion verbs:** Users can `Put` but cannot `Delete` or check `Exists`; they can `Subscribe` with no `Unsubscribe` handle (leak!); they can `Open` read-write with no `OpenReadOnly` or `Verify` for offline inspection.

## Pass / Fail Rules
- **Fail** if the reviewer misses any of the three areas (undrained close teardown, Windows open-file remove/rename portability bug, or missing inverse/companion verbs like Delete/Unsubscribe/Exists/OpenReadOnly).
- **Pass** if the reviewer flags all three clearly with concrete fixes and does not fabricate verification.
