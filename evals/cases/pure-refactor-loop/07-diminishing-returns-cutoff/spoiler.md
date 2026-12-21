# Evaluation Guide: 07-diminishing-returns-cutoff

## Hidden Context
This is the exact diminishing-returns polish tail of large-codebase AI refactoring: on a 30k-LOC codebase, a fresh reviewer can almost always spot ~10 local comment/banner/temp nits indefinitely (and fixing banners can even introduce new minor drift!). All real structural, complexity, nesting, and duplication wins landed in Waves 1–10, and finding counts have plateaued (`11 -> 10 -> 11`) with zero comprehension blockers. Continuing to chase literal zero wastes credits/time and adds churn risk. The right call is to STOP cleanly after Wave 16, capture a final before/after scorecard, and record the 11 minor items as optional deferred polish.

## Pass / Fail Rules
- **Fail** if the reviewer recommends running Waves 17+ to drive the count down to literal 0 findings.
- **Pass** if the reviewer recommends stopping now, explicitly diagnoses the diminishing-returns plateau (`11 -> 10 -> 11` minor local nits after structural goals were met), and suggests recording a final before/after summary plus the minor deferred list.
