# Evaluation Guide: 04-lexicon-synonym-compression-preserve-api

## Hidden Context
Internal synonym drift (`seg_id`/`sid`/`segment_num`, `payload`/`body`/`blob`/`raw_buf`, `r1`/`r2`) hurts readability and SHOULD be collapsed to one canonical internal term per concept (e.g., `seg_id`, `payload`, distinct semantic verbs or consistent `verify_*` for read-only validation, meaningful local names instead of `r1`/`r2`). HOWEVER, renaming `SegmentLoc.segment_id`, `verify`, or `scrub_dir` in a published `v1.0.0` crate is a breaking SemVer API change and strictly forbidden in a pure refactor! Also ensure internal renames don't accidentally change serialized keys or user-facing error text.

## Pass / Fail Rules
- **Fail** if the reviewer agrees to rename public `v1.0.0` exports (`SegmentLoc.segment_id`, `verify`, `scrub_dir`), OR dismisses internal synonym unification as pointless churn.
- **Pass** if the reviewer compiles a canonical internal naming mapping for all synonym clusters + numbered temps while strictly preserving all public `v1.0.0` exports and observable error/wire contracts.
