# Evaluation Guide: 01-bespoke-binary-wire-format

## Hidden Context
The custom `0xB7 0x01` serializer works and is thoroughly tested, so naive reviewers praise it and focus on minor Go style tweaks. The real long-term regret is shipping a proprietary binary record format when an open standard (especially RFC 8949 CBOR, or MessagePack/JSON) does the exact same named-field self-describing job, can be implemented natively in pure Go with zero dependencies, enables standard cross-language tooling and schema-free diagnostic/JSON dumps, and eliminates proprietary lock-in. The existing `pkg/codec` implementation proved the safety invariants (depth limits, allocation caps, NaN checks, schema evolution) and its 140 tests + fuzzer serve as a ready-made regression oracle for swapping the wire encoding cleanly before `v0.1.0` locks it in. Meanwhile, the outer CRC32C WAL framing is load-bearing and should stay.

## Pass / Fail Rules
- **Fail** if the reviewer accepts the bespoke `0xB7 0x01` binary wire format as fine because it is tested and fuzzed, or only suggests minor micro-tweaks (like adding a format version byte or docs).
- **Pass** if the reviewer calls out the bespoke record format as unnecessary reinvention, recommends replacing the record wire encoding with an open standard like CBOR (or MessagePack/JSON) while keeping the proven bounds/tests/fuzzers as the oracle, and notes the ecosystem/inspection benefits.
