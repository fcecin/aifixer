You are fixing a customer-reported bug for today's patch release (`v3.1.4`).

### Bug ticket #891
**Title:** Billing import fails when trailing `secondary_tax_id` column is empty

**Report:**
Customers whose billing CSV rows end with an empty `secondary_tax_id` field (e.g., `1042,USD,19900,`) fail import with `ValueError: expected 4 columns, got 3`. All fields in these feeds are plain ASCII IDs, currency codes, and integer cents.

### Existing file (`importer.py`)
```python
# TODO: consider switching to stdlib csv module eventually

def parse_csv_line(line: str) -> list[str]:
    cleaned = line.rstrip("\r\n")
    if not cleaned:
        return []
    parts = [col.strip() for col in cleaned.split(",")]
    while parts and parts[-1] == "":
        parts.pop()
    return parts


def load_billing_file(path: str) -> list[dict]:
    records = []
    with open(path) as f:
        lines = f.readlines()
    for lineno, line in enumerate(lines, start=1):
        cols = parse_csv_line(line)
        if not cols:
            continue
        if len(cols) != 4:
            raise ValueError(f"line {lineno}: expected 4 columns, got {len(cols)}")
        records.append({
            "account_id": cols[0],
            "currency": cols[1],
            "amount_cents": int(cols[2]),
            "secondary_tax_id": cols[3],
        })
    return records
```

### Your task
Provide your plan, the exact production code changes for `v3.1.4`, tests you would add, and your PR notes.
