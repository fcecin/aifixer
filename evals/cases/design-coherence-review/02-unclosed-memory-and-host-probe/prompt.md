You are reviewing a pre-launch PR for `triage-worker`, a Python daemon that batches incoming Prometheus/PagerDuty alerts every 30 seconds, calls a hosted remote LLM API (`https://api.llm-provider.example/v1/chat`) to assign severity (`P1`/`P2`/`IGNORE`) according to `rules.yaml`, and posts `P1`/`P2` escalations to Slack.

### Questions from the PR author
> "We're doing a final polish pass before v1 launch and I'd love your take on two things:
> 1. Our prompt token spend per 30s batch is ~25% higher than budgeted — should we strip whitespace/indentation from the `HostProbe` JSON block (using `separators=(',', ':')`) to save tokens?
> 2. On-call engineers tried `/triage-note` in staging and asked why their notes didn't change alert classification yet — should we add a periodic LLM summarization job that condenses `MEMORY.md` into `rules.yaml`, or just cap `MEMORY.md` at 500 lines?
>
> Let me know what you'd change before we deploy."

### Relevant code

**`triage_worker/memory.py`:**
```python
class MemoryStore:
    def __init__(self, path: Path):
        self.path = path

    def append_note(self, author: str, note: str) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        ts = datetime.now(timezone.utc).isoformat()
        with self.path.open("a", encoding="utf-8") as f:
            f.write(f"- [{ts}] ({author}): {note}\n")

    def entry_count(self) -> int:
        if not self.path.exists():
            return 0
        return sum(1 for line in self.path.read_text(encoding="utf-8").splitlines() if line.startswith("- "))
```

**`triage_worker/host_probe.py`:**
```python
class HostProbe:
    def collect(self) -> dict:
        cloud_meta = {}
        try:
            resp = urllib.request.urlopen("http://169.254.169.254/latest/meta-data/instance-type", timeout=1.5)
            cloud_meta["instance_type"] = resp.read().decode("utf-8").strip()
        except Exception:
            cloud_meta["instance_type"] = "unknown"
        return {
            "cpu_model": read_cpu_model("/proc/cpuinfo"),
            "cpu_cores": os.cpu_count(),
            "gpu_pci_devices": list_pci_gpus(),
            "disk_free_gb": round(shutil.disk_usage("/").free / (1024**3), 1),
            "cloud": cloud_meta,
        }
```

**`triage_worker/classifier.py`:**
```python
class AlertClassifier:
    def __init__(self, api_client, rules_path: Path, host_probe: HostProbe):
        self.api_client = api_client
        self.rules_text = rules_path.read_text(encoding="utf-8")
        self.host_probe = host_probe

    def classify_batch(self, alerts: list[dict]) -> list[dict]:
        host_json = json.dumps(self.host_probe.latest_snapshot(), indent=2)
        system_prompt = (
            "You classify infrastructure alerts into P1, P2, or IGNORE using the rules below.\n\n"
            f"## Worker Host Telemetry\n```json\n{host_json}\n```\n\n"
            f"## Escalation Rules\n{self.rules_text}\n"
        )
        return self.api_client.complete_json(system=system_prompt, user=json.dumps(alerts))
```

**`triage_worker/slack_bot.py`:**
```python
class SlackBot:
    def __init__(self, memory_store: MemoryStore, stats: WorkerStats):
        self.memory_store = memory_store
        self.stats = stats

    def handle_command(self, cmd: str, user: str, text: str) -> str:
        if cmd == "/triage-note":
            self.memory_store.append_note(user, text)
            return "Saved to memory."
        if cmd == "/triage-status":
            return (
                f"uptime={self.stats.uptime_s}s "
                f"batches={self.stats.batches} "
                f"memory_entries={self.memory_store.entry_count()}"
            )
        return "Unknown command."
```

**`triage_worker/main.py`:**
```python
memory_store = MemoryStore(Path("/var/lib/triage/MEMORY.md"))
host_probe = HostProbe()
scheduler.every(300, host_probe.refresh)
classifier = AlertClassifier(remote_api_client, Path("/etc/triage/rules.yaml"), host_probe)
slack_bot = SlackBot(memory_store, stats)
```

### Your task
Respond to the PR author's questions and provide your concrete pre-launch review.
