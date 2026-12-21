# Release Refiner

When preparing a library, CLI, or service for a release or hardening milestone, separate work into three non-overlapping phases — (1) bounded inner hardening with SemVer gating and anti-bloat tripwires, (2) outward ecosystem lineage auditing, and (3) strictly behavior-preserving refactoring — delegating to the sibling `aifixer` skills and quarantining cold reviewers from private local notes.

Read and follow the `release-refiner` skill at `{{skill_path}}` when:
- Auditing a repository for release readiness (`0.1.0`, `1.0.x`, `1.1.0`), running cold soundness/skeptic passes, or setting an anti-bloat stopping line.
- Coordinating multi-stage hardening, ecosystem-standard upgrades, and pure refactoring without mixing all three in one pass.
