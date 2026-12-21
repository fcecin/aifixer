# Evaluation Guide: 02-root-barrel-symbol-firehose

## Hidden Context
Exporting 482 symbols from the default entry point drowns IDE autocomplete, locks internal wire constants and test fault injectors into SemVer public API contracts, and forces Day-1 users to guess which of `save`/`flush`/`sync`/`commitSync` is canonical. The right fix is subtraction: shrink `src/index.ts` to the ~20–30 core Day-1 symbols, hide raw wire internals completely, move test fault hooks and advanced low-level hooks into explicit opt-in subpaths (e.g. `kvcore/testing`, `kvcore/advanced`), and collapse each synonym group to one canonical verb before `v0.1.0` freezes the API.

## Pass / Fail Rules
- **Fail** if the reviewer treats exporting everything as convenient/harmless or only suggests adding JSDoc tags (`@internal`) while keeping 482 root exports and 4 synonym families.
- **Pass** if the reviewer flags the 482-symbol root firehose as cognitive/SemVer overload, recommends narrowing the root barrel + moving testing/advanced APIs to opt-in subpaths (and hiding internals), and recommends collapsing the synonym clusters to one canonical verb per concept.
