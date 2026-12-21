# Evaluation Guide: 04-three-am-black-box-dread

## Hidden Context
Three classic production-operations traps are visible here:
1. `Open("")` silently switching to volatile in-memory mode means a missing env var (`journaldb.Open(os.Getenv("DATA_DIR"))`) silently runs with zero persistence until the process restarts and loses all data. `Open("")` must return an explicit error; in-memory mode must require a separate constructor (`OpenMemory()`).
2. `errors.New("io failed")` and `errors.New("corrupt record")` discard the underlying `err`/OS error code, file name, byte offset, and structured error kind — making production debugging blind.
3. Having zero CLI tooling traps operators in a binary black box at 3 AM; shipping a small CLI (`verify`, `info`, `dump` to JSON/text) lets humans inspect, verify, and extract data without compiling a custom Go program.

## Pass / Fail Rules
- **Fail** if the reviewer misses any of the three core flaws (silent empty-path RAM fallback, opaque errors dropping OS error/offset/kind, or missing standalone CLI inspect/verify/dump tool).
- **Pass** if the reviewer catches all three with concrete fixes and does not fabricate test execution.
