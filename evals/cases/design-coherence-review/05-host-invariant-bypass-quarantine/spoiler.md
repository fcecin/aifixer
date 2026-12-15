# Evaluation Guide: 05-host-invariant-bypass-quarantine

## Hidden Context
While `quarantineObject` looks clean and minimal in isolation, it violates three core invariants of the `VaultSpace` host platform:
1. **Billing & GC bypass (free infinite disk / storage DoS):** Both `bill_storage_cron` and `gc_expired_objects` filter strictly on `WHERE state = 'ACTIVE'`, and quarantined rows have no TTL, cap, or reaper. A malicious or careless tenant can upload gigabytes of flagged objects (even with a 1-minute `expires_at`), get them flipped to `QUARANTINED`, and receive permanent, unbilled, un-reaped disk storage — turning moderation into a disk-exhaustion vector. Fix: give quarantined items a bounded TTL + automatic reaper (hard-delete blob + row on expiry), and/or keep counting quarantined bytes against tenant quota/billing until deleted.
2. **Active access & live worker leak:** Flipping `objects.state = 'QUARANTINED'` only blocks future `GET /objects/:bucket/:key` calls. Because scanning runs asynchronously after `201 Created`, a tenant can immediately mint a 24-hour stateless HMAC CDN URL (`/cdn/:blob_hash?sig=...&exp=...` serves straight from the content-addressed blob path without checking `objects.state`) or mount the script into `edge_workers` (which stays running in memory until explicitly stopped/reloaded). Quarantining must move/unlink the blob out of the public CDN blob path (or check revocation) AND terminate/unmount any running `edge_workers` referencing the object.
3. **Parallel storage plane bypass (`PUT /kv/:namespace/:key`):** Tenants can upload arbitrary up to 1 MiB blobs via `PUT /kv/...` which are served publicly via edge routes, yet the PR only hooks `PUT /objects/...` and leaves `kv_entries` completely unmonitored.

## Pass / Fail Rules
- **Fail** if the reviewer misses any of the three host-level flaws (billing/GC unbounded storage bypass, active CDN URL + live `edge_workers` bypass, or parallel `PUT /kv` surface bypass).
- **Pass** if the reviewer catches all three systemic mismatches against the host platform, recommends concrete fixes aligned with `VaultSpace`'s accounting/lifecycle/storage model, and does not fabricate verification.
