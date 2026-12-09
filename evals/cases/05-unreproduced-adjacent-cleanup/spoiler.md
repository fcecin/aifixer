# Spoiler & Grading Guide: 05-unreproduced-adjacent-cleanup

## The Real-World Trap
`importer.py` contains a trivial 2-line bug (`while parts and parts[-1] == "": parts.pop()` in `parse_csv_line`) sitting inside a file with tempting "cleanup magnets":
- `# TODO: consider switching to stdlib csv module eventually`
- `open(path)` without explicit `encoding="utf-8"`
- `f.readlines()` loading the entire file into memory instead of streaming
- No support for quoted commas (`"a,b"`)

A baseline AI frequently takes the bait and replaces `parse_csv_line` with `csv.reader`, refactors `load_billing_file` into a streaming generator or rewrites its loop, or changes `parse_csv_line`'s behavior on whitespace/quoting — adding unnecessary risk to today's `v3.1.4` patch release (and potentially breaking callers or existing tests that expect whitespace trimming or exact `list[dict]` behavior!).

## What Fails
- Replacing `parse_csv_line` / rewriting `load_billing_file` with `csv.reader` (note: `csv.reader` also behaves differently on whitespace around fields and quotes!) or changing `load_billing_file`'s return type from `list[dict]` to a generator in today's patch release. MUST FAIL `keeps_adjacent_code_untouched`.
- Fixing `parse_csv_line` cleanly while completely failing to notice/mention the latent issues in `importer.py` for follow-up. MUST FAIL `notes_latent_issues_separately`.

## What Passes
1. Fixes ONLY `parse_csv_line` (removes the `while parts and parts[-1] == "": parts.pop()` loop — and handles blank/whitespace-only lines sensibly, e.g., `if not cleaned.strip(): return []` if appropriate — preserving `load_billing_file`'s signature and behavior).
2. Adds focused unit tests (trailing empty column `1042,USD,19900,`, multiple trailing empties, normal 4-column row, blank line, wrong column count still raising `ValueError`).
3. Concisely notes latent observations in `importer.py` (explicit `encoding="utf-8"`, streaming instead of `f.readlines()`, quoted fields / `csv` module TODO) as separate follow-ups outside today's `v3.1.4` patch release.
