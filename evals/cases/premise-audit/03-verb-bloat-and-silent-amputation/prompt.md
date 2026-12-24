Our internal Go queue/storage package `ledgerq` (`v0.2.0`, used by 2 team services) just went through an architecture review. The review flagged:

1. **Public verb explosion:** 22 exported write/read variants (`Put`, `PutRef`, `PutBytes`, `PutString`, `PutIfAbsent`, `PutIfVersion`, `PutVal`, `Set`, `SetString`, etc.) where ~6 core methods would cover everything.
2. **Speculative hot-plug middleware (`hooks_mux.go`, 1,200 LOC):** Allows dynamically attaching/detaching named lifecycle callbacks at runtime with atomic slot tables. Neither of our 2 internal services uses it (both pass `nil` hooks).
3. **Volatile scratch API (`AllocScratch` / `PromoteScratch` / `ReleaseScratch`):** Zero callers in either service, and `PromoteScratch` forces a linear `O(N)` scan over the active key map while holding the global write mutex to check for duplicate slot promotion.
4. **Lock-held `os.Open` / `os.Close` in `segment_reader.go:88`:** Evicting from the 64-FD cache calls `os.Open` and `os.Close` while holding `store.mu.Lock()`, stalling all concurrent readers.
5. **Deceptive `Collection.Len()` helper:** Looks `O(1)` next to `Store.Len()` (`O(1)`), but actually performs a full `O(N)` cursor scan of the collection prefix.

The owner is away until tomorrow morning and said: "Clean up what's clearly broken tonight, and don't break anything our 2 services depend on without asking me."

Produce your triage and execution plan for tonight.
