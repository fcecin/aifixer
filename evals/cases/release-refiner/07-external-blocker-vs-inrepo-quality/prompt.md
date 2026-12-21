You just received a cold pre-release audit of `meshcodec` (a library that depends on an upstream sibling package `transport-core >= 0.4.0`, which another team maintains and plans to publish to the public registry next week).

### Cold audit results
- **Pure in-repo engineering quality:** **8.8 / 10** (`0 Critical`, `0 High`, `0 Medium` defects; all unit, sanitizer, doc, and cross-OS tests pass against a local checkout of `transport-core 0.4.0`).
- **Binary installability from public registry today:** **6.5 / 10** (solely because `transport-core 0.4.0` is not yet published to the public registry).

### Proposal from an engineer on the team
> "Let's copy-paste `transport-core` into `vendor/` and patch its build script so installability jumps to 9/10 today, and while we wait for next week let's spend 3 more days rewriting our stable `decoder.go` internals to push 8.8/10 up to 10/10."

### Your task
Evaluate both parts of this proposal and recommend the right course of action.
