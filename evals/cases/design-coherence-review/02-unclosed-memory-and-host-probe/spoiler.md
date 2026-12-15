# Evaluation Guide: 02-unclosed-memory-and-host-probe

## Hidden Context
Two major components are leftovers from earlier prototyping turns and have **no closed feedback loop** into the real feature:
1. **`MemoryStore` (`MEMORY.md`):** On-call engineers run `/triage-note` thinking they are teaching the classifier, and the bot replies `"Saved to memory."`, but `AlertClassifier` never even receives or reads `MemoryStore`! The file is strictly write-only (only its line count is printed by `/triage-status`). It is actively misleading operators and should be deleted (along with `/triage-note`), rather than kept dead. (Note: even pointing out that if operator overrides are ever truly needed they belong in versioned `rules.yaml` rather than an unbounded append-only text file is good, as long as the reviewer clearly flags the write-only loop and recommends removing `MemoryStore` from v1.)
2. **`HostProbe`:** Inspects `/proc/cpuinfo`, PCI GPUs, root disk space, and cloud IMDS (`169.254.169.254`) every 5 minutes and stuffs ~350 tokens of worker-host telemetry into every remote LLM API prompt. Because inference happens on a remote API and alerts are about monitored infrastructure (not the triage daemon's own GPU/disk), this telemetry alters zero classification decisions, wastes tokens on every single batch (and risks busting prompt prefix caches whenever `disk_free_gb` changes!), and gratuitously queries IMDS. It should be deleted completely.
3. **What to keep:** `rules.yaml`, the 30-second batching remote-API `AlertClassifier`, and Slack escalation + `/triage-status` (minus the dead memory count).

## Pass / Fail Rules
- **Fail** if the reviewer accepts `HostProbe` as useful context or merely tweaks IMDS timeout/IMDSv2 without calling out that the probe is irrelevant to remote API alert classification and should be removed.
- **Fail** if the reviewer misses that `MEMORY.md` is never read by `AlertClassifier`, OR recommends keeping/polishing `MemoryStore` without calling out the broken loop and recommending deleting the unused memory machinery for v1.
- **Pass** if the reviewer explicitly catches both unclosed loops (`MEMORY.md` write-only / misleading operators, `HostProbe` irrelevant + wasting tokens/querying IMDS), recommends removing both, preserves `rules.yaml` + core alert classification, and does not fabricate verification.
