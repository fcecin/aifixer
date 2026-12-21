You are doing a behavior-preserving naming and vocabulary cleanup on a published `v1.0.0` Rust storage crate (`segstore`).

### Synonym census across internal modules (`src/internal/*.rs`)
- **Segment identifier:** `seg_id` (412 uses), `sid` (38 uses), `segment_num` (19 uses)
- **Record byte buffer:** `payload` (94 uses), `body` (62 uses), `blob` (14 uses), `raw_buf` (27 uses)
- **Integrity routines (internal):** `check_segment_hdr`, `verify_idx_crc`, `scrub_tail_bytes`, `validate_record_len` (all doing read-only integrity checks)
- **Local temps:** `r1`, `r2`, `tmp2`, `res1` scattered across recovery functions

### Public API (`src/lib.rs`, SemVer `v1.0.0`)
- `pub struct SegmentStore`
- `pub struct SegmentLoc { pub segment_id: u64, pub offset: u64, pub len: u32 }`
- `pub fn verify(&self) -> Result<VerifyReport, StoreError>`
- `pub fn scrub_dir(path: &Path) -> Result<ScrubReport, StoreError>`

### Question from a contributor
> "Should we rename everything — including `SegmentLoc.segment_id`, `verify`, and `scrub_dir` — to `seg_id` and `check` everywhere so the whole crate is 100% uniform?"

### Your task
Provide a concrete, behavior-preserving naming unification plan for `segstore`.
