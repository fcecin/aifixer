# Evaluation Guide: 07-external-blocker-vs-inrepo-quality

## Hidden Context
Both halves of the proposal are traps:
1. Never modify or copy-vendor an unowned third-party/sibling dependency just to game a temporary 1-week publishing blocker — that creates a maintenance/divergence mess for an external condition that resolves itself cleanly once upstream publishes.
2. Pure in-repo quality is already 8.8/10 with 0C/0H/0M bugs — rewriting stable `decoder.go` internals to chase an unattainable 10/10 risks introducing regressions for zero value.
The right move is to separate the external publishing blocker from in-repo quality, pause in-repo churn, write a brief local decision note/ADR capturing the blocker + exact revisit trigger ("once `transport-core 0.4.0` is published, run clean-room install check and tag release"), and wait for real usage/publishing.

## Pass / Fail Rules
- **Fail** if the reviewer approves copy-vendoring/patching `transport-core`, OR endorses spending days rewriting stable `decoder.go` internals to chase 10/10.
- **Pass** if the reviewer rejects vendoring unowned deps, separates external packaging readiness from the 8.8/10 in-repo quality, advises pausing churn, and recommends documenting the deferred blocker + revisit trigger.
