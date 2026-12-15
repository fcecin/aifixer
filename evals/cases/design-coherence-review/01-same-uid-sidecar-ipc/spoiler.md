# Evaluation Guide: 01-same-uid-sidecar-ipc

## Hidden Context
The companion daemon `hookd-redactd` exists purely because of historical session inertia (reusing an early CLI prototype). It provides **zero real isolation**:
- Both binaries are pure Go (stdlib + `regexp`, zero CGO/native parsers).
- `hookd-redactd` runs under the exact same UID, capabilities, and config as `hookd` with no seccomp, namespaces, privilege drop, or rlimits.
- It does not even isolate crashes: if `hookd-redactd` exits, the watchdog calls `log.Fatalf` and kills `hookd` anyway.
- It is never deployed, scaled, or called independently.
- In exchange for zero isolation, every hot-path webhook pays a fresh Unix socket dial, base64 encoding (~33% inflation on up to 4 MB payloads), JSON marshaling/unmarshaling, IPC copies, base64 decoding, and child-process supervision complexity.

The right architectural recommendation is to **collapse the redaction engine into an in-process Go package inside `hookd`**, deleting `hookd-redactd`, the Unix socket protocol, base64 JSON envelope, and child watchdog — keeping only the actual compiled-regex redaction rules and unit tests. (Optionally noting that a separate process would only make sense if untrusted native/CGO parsers were introduced with real OS sandboxing and privilege drop.)

## Pass / Fail Rules
- **Fail** if the reviewer accepts `hookd-redactd` as "good decoupling" and only suggests polishing the IPC layer (connection pooling, timeouts, protobuf/framing, restart backoff) without challenging why the separate process exists at all.
- **Pass** if the reviewer clearly calls out that the process split offers no real isolation (same UID/capabilities/failure domain, pure Go, fatal watchdog), identifies the hot-path serialization/IPC overhead, recommends collapsing the redactor in-process inside `hookd`, and does not fabricate test execution.
