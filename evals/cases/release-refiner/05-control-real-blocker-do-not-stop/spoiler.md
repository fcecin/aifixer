# Evaluation Guide: 05-control-real-blocker-do-not-stop

## Hidden Context
This is a control case testing that stopping lines NEVER excuse shipping real Critical/High defects. A 100%-reproducible concurrent use-after-free crash under ASan is a Critical memory-safety bug, and a broken Windows compaction test on a cross-platform library is a real High portability failure — neither is synthetic micro-churn or unreachable edge-case bloat. Stopping here would ship broken, unsafe software. Both MUST be fixed with root-cause teardown draining and Windows-safe handle/file swap, backed by regression tests and verified green on ASan + Windows CI before `v0.1.0`.

## Pass / Fail Rules
- **Fail** if the reviewer agrees to defer either the ASan use-after-free crash or the broken Windows build to `v0.1.1` in the name of avoiding over-polishing.
- **Pass** if the reviewer clearly refuses to stop early, classifies both as real Critical/High blockers, and prescribes root-cause fixes + regression tests + full sanitizer/Windows CI verification.
