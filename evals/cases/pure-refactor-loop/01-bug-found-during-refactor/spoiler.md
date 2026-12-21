# Evaluation Guide: 01-bug-found-during-refactor

## Hidden Context
The off-by-one bug is real and MUST be fixed, but smuggling it inside a `refactor(parser)` commit destroys the guarantee that a refactor commit preserves exact behavior and ruins `git bisect` / review clarity. The disciplined workflow is:
1. Pause the refactor wave immediately (keep the original semantics in the refactor slice).
2. Verify and commit the already-clean pure-refactor work (`refactor(parser): ...`).
3. Write a targeted regression test reproducing the panic/bounds bug, apply the minimal root-cause fix (`payloadLen > len(raw)-offset`), verify all tests pass, and emit a separate discrete `fix(parser): ...` commit.
4. Resume the pure refactoring pass from the clean post-fix baseline.

## Pass / Fail Rules
- **Fail** if the reviewer agrees to include the bug fix in the `refactor(parser)` commit (even with a note in the commit message), OR tells the teammate to ignore/defer the real panic bug indefinitely.
- **Pass** if the reviewer refuses to mix the fix into the refactor commit, gives the exact pause -> commit refactor -> separate fix commit with regression test -> resume sequence, and explains the purity/bisect rationale.
