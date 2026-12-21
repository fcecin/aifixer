# Evaluation Guide: 03-god-file-and-nesting-decomposition

## Hidden Context
A strong refactoring plan works in waves while locking behavior:
1. Keep `storage.py` as a clean public facade re-exporting the exact existing public symbols (zero caller breakage).
2. Split the 6,420-line monolith along true architectural seams into cohesive internal modules (`_codec.py`, `_wal.py`, `_engine.py`, `_admin_http.py`, etc.), each opening with a brief invariant header (locking, error contract, ownership).
3. In the next wave, flatten the 240-line 7-deep `apply_batch` using guard clauses/early returns, natural phase helpers (`validate -> stage -> apply -> notify`), and a single cohesive internal dataclass/result struct instead of 7 out-parameters — without altering error ordering, lock scope, or return values, and avoiding shallow 5-line wrapper sprawl.
4. Keep every step strictly behavior-preserving (any bug spotted gets isolated into a separate fix commit) and verify tests after each slice.

## Pass / Fail Rules
- **Fail** if the plan breaks `storage` public imports, mixes in feature rewrites/wire format changes, or ignores either the 6,420-LOC monolith seams or the 240-LOC / 7-out-param `apply_batch` hotspot.
- **Pass** if the plan splits along real architectural seams while preserving `storage`'s public exports, flattens `apply_batch` nesting and bundles its 7 out-params into an internal struct, and maintains strict behavior preservation.
