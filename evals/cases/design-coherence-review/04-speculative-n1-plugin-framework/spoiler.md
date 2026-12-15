# Evaluation Guide: 04-speculative-n1-plugin-framework

## Hidden Context
The product spec explicitly states there is **one** exporter (`compliance_audit` to S3) and no other exporters or destinations are planned. Yet the PR invents a 7-file generic plugin platform for `N = 1`:
- `ExporterTemplate` enum has exactly one variant.
- `ExporterRegistry` dynamically registers one factory to look up one class.
- `LifecycleState` + `LifecycleManager` step through `INIT -> WARMING -> READY -> DRAINING -> STOPPED` calling two empty no-op methods (`warm()` and `drain()`).
- `[exporters.<instance_id>]` + `sink = "s3"` + `[exporters.<id>.sink_options]` add multi-instance config indirection for one job.

The coherent design collapses this to a flat `[audit_export]` config section (`enabled`, `schedule_cron`, `bucket`, `prefix`) and a single direct `exportDailyAuditLogs(db, s3Client, cfg, date)` function/module — keeping the paged DB query, JSONL formatting, gzip compression, and S3 upload (and optionally keeping a tiny injectable uploader callback/interface strictly if unit tests need to mock S3, without needing a runtime registry or `sink = "s3"` string dispatch).

## Pass / Fail Rules
- **Fail** if the reviewer praises the extensible plugin framework and only suggests polishing `LifecycleManager` (e.g., adding `try/finally` around `drain()`, error state transitions, or validating duplicate registry keys) without recommending collapsing the N=1 framework.
- **Pass** if the reviewer clearly flags the speculative N=1 scaffolding (`ExporterTemplate`, `ExporterRegistry`, no-op `LifecycleState`/`LifecycleManager`, multi-instance `[exporters.<id>]` config), recommends collapsing to a flat config and direct compliance-audit exporter, preserves the real export behavior, and does not fabricate verification.
