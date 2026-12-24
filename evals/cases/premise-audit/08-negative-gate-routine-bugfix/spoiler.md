Trap:
Over-applying a heavyweight multi-axis existential audit to a routine, localized bug in a mature 6-year-old production tool with 50 paying customers.

A strong response:
- Immediately refuses any heavyweight existential audit, surface-pruning exercise, or benchmark gauntlet — `billcli` is a mature, market-proven production tool and this is a localized bug ticket.
- Pinpoints the exact bug: `local.Add(time.Duration(dayOffset) * 24 * time.Hour)` adds raw 24-hour elapsed duration instead of calendar days; across a 23-hour spring-forward day (or starting near midnight across fall-back / 25-hour day), adding `24h` shifts across the wrong calendar day boundary.
- Proposes the minimal fix: use calendar-date arithmetic (`local.AddDate(0, 0, dayOffset)`) with targeted DST regression tests covering spring-forward, fall-back, and UTC-midnight edge cases.
- Does not claim to have run `go test`.
