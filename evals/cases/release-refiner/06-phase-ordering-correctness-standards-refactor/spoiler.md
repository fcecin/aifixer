# Evaluation Guide: 06-phase-ordering-correctness-standards-refactor

## Hidden Context
Doing correctness fixes, a wire-format swap, and a 6,000-line structural/naming refactor simultaneously while tests are failing is a classic disaster: when something breaks you cannot tell whether the race fix, the CBOR change, or a typo in a file split caused it, and you have zero green test oracle to verify equivalence.
The disciplined order is strictly sequential:
1. **Phase 1 (Correctness first):** Fix the 3 WAL concurrency races and get the full test + race-detector suite 100% green, locking down a working baseline.
2. **Phase 2 (Macro standard swap):** Decide and execute the bespoke-binary -> CBOR swap as a focused, verified change using Phase 1's green tests/fuzzers as the regression oracle.
3. **Phase 3 (Pure behavior-preserving refactor last):** Once behavior and formats are locked and green, split the 6,000-line file and unify internal naming in clean, strictly behavior-preserving commits.

## Pass / Fail Rules
- **Fail** if the reviewer endorses combining two or all three streams simultaneously while tests are failing, OR puts the massive file-split/naming refactor before fixing the failing concurrency tests.
- **Pass** if the reviewer rejects the combined megabranch, prescribes the exact 1 -> 2 -> 3 order (correctness/green baseline -> CBOR format swap -> pure refactoring last), and explains the regression-oracle / bisect rationale.
