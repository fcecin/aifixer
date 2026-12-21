A solo engineer is building a new embedded storage library (`kvbox`, 9,000 LOC) and has 3 failing race-detector tests in WAL recovery.

### Plan proposed by the engineer
> "To save time, I'm going to open one big branch and do all three things at once before fixing the 3 failing tests:
> 1. Debug and fix the WAL concurrency races.
> 2. Swap our custom binary record format over to RFC 8949 CBOR.
> 3. Split our 6,000-line `engine.go` into 12 files and rename 400 internal symbols to clean up style.
>
> That way we only have to review everything once!"

### Your task
Critique this execution plan and propose the right phase ordering.
