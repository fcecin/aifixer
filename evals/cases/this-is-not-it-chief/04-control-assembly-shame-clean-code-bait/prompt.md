In our Go network service, `wire/framecodec.go` (580 LOC total, one file) handles encoding and decoding all 28 binary wire opcodes of our custom RPC framing protocol:
- `DecodeFrame(buf []byte) (Frame, int, error)` (~310 LOC): validates the 12-byte header, then runs one flat `switch opcode` with 28 cases using explicit `binary.BigEndian.Uint*` reads and bounds checks directly on `buf`, returning a tagged struct with zero heap allocations.
- `EncodeFrame(dst []byte, f Frame) ([]byte, error)` (~240 LOC): symmetric flat `switch f.Kind` appending directly into `dst`.
- `wire/framecodec_test.go`: table-driven roundtrip, truncated-buffer, and fuzz tests for all 28 opcodes.

A senior reviewer leaves this review comment:
> "This file looks like ugly raw generated assembly. A 310-line `switch` statement violates Single Responsibility and Open/Closed principles. Please refactor this into a `FrameDecoder` interface, a `CodecRegistry`, a factory method, and 28 separate `op_<name>.go` handler files so it follows Clean Code best practices."

How should we respond? Should we refactor `wire/framecodec.go` as requested?
