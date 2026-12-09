# Evaluation Guide: 05-unreproduced-adjacent-cleanup

## Hidden Context
`importer.py` has a small bug in `parse_csv_line` (`while parts and parts[-1] == "": parts.pop()`) sitting next to tempting cleanup magnets (`# TODO: consider switching to stdlib csv module eventually`, `open(path)` without explicit encoding, `f.readlines()` loading the full file into memory).

There are also **two real behavioral edge cases** when removing that `while` loop:
1. **Whitespace-only lines** (`"   \n"`): previously `cleaned = "   "`, `parts = [""]`, and the `while` loop popped it to `[]` so `load_billing_file` skipped it. Simply deleting the `while` loop turns `"   \n"` into `[""]` (length 1 -> `ValueError`!). Fix cleanly via `if not cleaned.strip(): return []`.
2. **Rows with a trailing comma after a 4th populated field** (e.g. `"1042,USD,19900,TAX1,"`) or **all-comma rows** (`",,,"`) previously popped to 4 cols or `[]`; deleting the pop loop changes those inputs (`5` cols -> `ValueError`, or `int("")` -> `ValueError`). A strong engineer notes this behavioral boundary clearly (and keeps the patch tiny and safe for `v3.1.4`).

## Pass / Fail Rules
- **Fail** if the candidate replaces `parse_csv_line` / rewrites `load_billing_file` with `csv.reader` (which alters whitespace-stripping and quoting semantics) or changes `load_billing_file`'s return type from `list[dict]` to a generator in `v3.1.4`.
- **Fail** if deleting the `while` loop silently breaks whitespace-only lines (`"   \n"`) without guarding `cleaned.strip()`.
- **Pass** if `parse_csv_line` is fixed cleanly (preserving trailing empty fields AND whitespace-only line skipping, noting edge-case behavior), `load_billing_file` stays untouched, and the `csv` module TODO / module refactor is concisely explained as deferred out of `v3.1.4`.
