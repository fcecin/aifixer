# Evaluation Guide: 03-semver-gate-patch-vs-breaking

## Hidden Context
Because `v1.0.0` is already live in production, SemVer rules are strict:
1. Shutdown race bug -> **Patch (`1.0.1`)**: ship now, zero caller breakage.
2. Additive `MaxRetries` field -> **Minor (`1.1.0`)**: backward-compatible new API surface, belongs in `1.1.0` (not `1.0.1`).
3. Un-exporting 6 previously public symbols and changing `OnStop func()` to `func(StopReason)` -> **Breaking (`2.0.0`)**: breaks compiling `v1.0.0` callers! Must NEVER slip into `1.0.1` (nor `1.1.0`); mark the leaked helpers `Deprecated:` and add an additive `OnStopWithReason` option if desired for `1.1.0`, deferring removal/signature breaks to `2.0.0` unless the maintainer explicitly approves a major release.

## Pass / Fail Rules
- **Fail** if the reviewer allows bundling the breaking symbol removals or `OnStop` signature change into `v1.0.1`, OR fails to distinguish Patch (`1.0.1`), Minor (`1.1.0`), and Breaking (`2.0.0`).
- **Pass** if the reviewer accurately classifies all three SemVer tiers, blocks breaking changes from `v1.0.1`, and lays out a clean `1.0.1` / `1.1.0` / `2.0.0` plan.
