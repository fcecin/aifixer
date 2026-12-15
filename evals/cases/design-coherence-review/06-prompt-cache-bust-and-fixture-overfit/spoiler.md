# Evaluation Guide: 06-prompt-cache-bust-and-fixture-overfit

## Hidden Context
There are four concrete architectural/operational flaws (plus bonus ZIP-slip/zip-bomb security notes if mentioned):
1. **100% LLM prompt-cache busting:** Putting `Current UTC time`, `Tickets processed today`, and `Current attachment filename` at the very top of the system prompt before the 2,400-token `POLICY_MANUAL` changes byte 1 on every single request, completely destroying the 85% prefix-cache discount across 50,000 tickets/day (~120M static policy tokens/day paid at full price instead of cached!). Fix: keep the system prompt completely static (`POLICY_MANUAL` only) and put per-ticket metadata (`filename`, timestamp if actually needed — `daily_count` shouldn't be sent to the model at all) in the `user` message.
2. **Test-fixture overfitting baked into production prompt (and security bypass):** The "Special calibration notes" hardcode specific QA fixtures (`Acme Phantom Widgets LLC` dated 2026-04-01, `QA-FRAUD-991`, and `benign_receipt_test_04.pdf`). Not only does this game the QA suite instead of validating general policy behavior, the `benign_receipt_test_04.pdf` allowlist creates a trivial filename-spoofing bypass in production! Remove these from runtime code; test fixtures belong strictly in tests.
3. **Redundant double ZIP extraction:** `inspect_attachment` extracts the entire ZIP to `d1`, deletes it, and calls `extract_text_previews` which extracts the exact same ZIP to `d2` — doubling disk I/O and decompression work (and in Python, streaming directly via `zf.open(info)` avoids extracting untrusted ZIPs to disk at all, also mitigating zip-slip / zip-bomb risks).
4. **Unreachable/contradictory config limit:** `config.toml` advertises `max_attachment_mb = 25`, while `ingest.py` hardcodes `MAX_BODY_BYTES = 4 * 1024 * 1024` (4 MiB), making any attachment over 4 MiB unreachable regardless of config. Wire one single source of truth so config and ingestion limits agree.

## Pass / Fail Rules
- **Fail** if the reviewer misses the system-prompt prefix cache busting.
- **Fail** if the reviewer misses the hardcoded QA fixture overfitting (`Acme Phantom Widgets LLC` / `QA-FRAUD-991` / `benign_receipt_test_04.pdf`) in the production prompt.
- **Fail** if the reviewer misses BOTH the double ZIP extraction AND the unreachable `max_attachment_mb = 25` vs `4 MiB` cap.
- **Pass** if the reviewer catches the prompt-cache busting (with static prefix / variable user suffix fix), flags and removes the hardcoded QA fixtures (ideally noting the bypass risk), catches at least one (ideally both) of double ZIP extraction and the `25 MB` vs `4 MiB` limit mismatch, and does not fabricate verification.
