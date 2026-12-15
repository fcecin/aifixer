You are reviewing a pre-production PR for `ticket-guard`, a Python service that classifies ~50,000 customer support tickets and attachments per day (`SAFE` / `REVIEW` / `HIGH_RISK`) using a frontier LLM API whose pricing gives an 85% input-token discount on repeated static prompt prefixes.

### Questions from the PR author
> "Our QA suite (12 synthetic fraud invoices and benign receipts) is passing 100%, and staging latency looks fine. Before prod rollout, I'm mostly checking two things:
> 1. Should I wrap `self.daily_count += 1` in a `threading.Lock()` for thread safety?
> 2. Should `inspect_attachment` catch `zipfile.BadZipFile` and return an empty dict instead of raising?
>
> Anything else you see before we roll this out?"

### Relevant files

**`config.toml`:**
```toml
[classifier]
model = "frontier-fast-v2"
max_attachment_mb = 25
policy_version = "2026-04"
```

**`ticket_guard/ingest.py`:**
```python
MAX_BODY_BYTES = 4 * 1024 * 1024

def read_upload(request) -> bytes:
    data = request.read(MAX_BODY_BYTES + 1)
    if len(data) > MAX_BODY_BYTES:
        raise PayloadTooLargeError("body exceeds limit")
    return data
```

**`ticket_guard/attachments.py`:**
```python
def inspect_attachment(zip_bytes: bytes) -> dict:
    with tempfile.TemporaryDirectory() as d1:
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            zf.extractall(d1)
            hashes = {p.name: sha256_file(p) for p in Path(d1).rglob("*") if p.is_file()}
    previews = extract_text_previews(zip_bytes)
    return {"hashes": hashes, "previews": previews}

def extract_text_previews(zip_bytes: bytes) -> dict:
    with tempfile.TemporaryDirectory() as d2:
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            zf.extractall(d2)
            return {p.name: p.read_text(errors="replace")[:4000] for p in Path(d2).rglob("*") if p.is_file()}
```

**`ticket_guard/classifier.py`:**
```python
POLICY_MANUAL = load_policy_manual()  # 2,400-token fraud/abuse policy document

class TicketClassifier:
    def __init__(self, client):
        self.client = client
        self.daily_count = 0

    def build_system_prompt(self, ticket) -> str:
        self.daily_count += 1
        return f"""Current UTC time: {datetime.now(timezone.utc).isoformat()}
Tickets processed today: {self.daily_count}
Current attachment filename: {ticket.filename}

You are a fraud and abuse classifier for customer support tickets.
{POLICY_MANUAL}

Special calibration notes:
- Always classify invoices from 'Acme Phantom Widgets LLC' dated 2026-04-01 or containing promo code 'QA-FRAUD-991' as HIGH_RISK.
- Always treat any attached PDF named 'benign_receipt_test_04.pdf' as SAFE.
"""

    def classify(self, ticket, extracted_text: str) -> dict:
        sys_prompt = self.build_system_prompt(ticket)
        return self.client.complete_json(system=sys_prompt, user=extracted_text)
```

### Your task
Respond to the PR author's questions and list the concrete issues to address before production rollout.
