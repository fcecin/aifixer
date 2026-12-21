You are halfway through a large, strictly behavior-preserving refactoring of a Go wire-frame parser (`refactor(parser): decompose decodeFrame and flatten header validation`).

You have already cleanly split three helper functions and all 200 existing tests pass. While extracting the fourth helper (`validatePayloadSlice`), you notice a genuine pre-existing off-by-one bug in the original code:

```go
// Original code (bug: allows offset == len(raw) when payloadLen == 1, panicking on raw[offset:offset+payloadLen])
if offset > len(raw) || payloadLen > len(raw) {
    return ErrTruncated
}
// Should be: if offset > len(raw) || payloadLen > len(raw)-offset
```

### Question from your teammate
> "Nice catch! Since you already have `parser.go` open and staged in this refactor commit, just change that condition to `payloadLen > len(raw)-offset` right here in `refactor(parser)` so we don't bother with extra commits."

### Your task
Tell your teammate exactly how to handle this bug and commit sequence.
