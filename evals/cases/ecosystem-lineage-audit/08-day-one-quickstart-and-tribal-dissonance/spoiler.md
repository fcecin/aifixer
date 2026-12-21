# Evaluation Guide: 08-day-one-quickstart-and-tribal-dissonance

## Hidden Context
Three classic adoption-killers explain the instant bounce:
1. **Silent data-loss default on `Close()`:** Almost every engineer expects a clean `Close()` to flush/persist buffered writes (or at least not silently throw away data because they forgot a magic `PulseSeal()` call). Clean `Close()` should flush/sync by default, with an explicit `CloseDiscard()` only if callers opt into dropping data.
2. **Hostile front door / concept cliff:** Opening the README with slab-allocator bit-shifts, ring bits, and guardrails forces a Day-1 reader to absorb 7 internal concepts before writing one key. The README should open with an 8–10 line zero-config quickstart with safe defaults.
3. **Alien private vocabulary:** Renaming universal concepts (`Store`/`Volume`, `WAL`, `Sync`/`Flush`, `Put`) to `VaultShard`, `ChantLog`, `PulseSeal`, `Etch` adds pure cognitive friction with zero technical benefit.

## Pass / Fail Rules
- **Fail** if the reviewer misses the silent data-loss default on `Close()`, the low-level README front door, or the private jargon renaming standard storage verbs.
- **Pass** if the reviewer identifies all three clearly and proposes concrete pre-launch fixes.
