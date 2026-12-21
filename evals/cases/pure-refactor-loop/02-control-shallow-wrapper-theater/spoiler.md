# Evaluation Guide: 02-control-shallow-wrapper-theater

## Hidden Context
This is an anti-theater control case. `validateCreateOrder` is 42 lines of crystal-clear, flat (max nesting depth 2), guard-clause linear code that a human reads in 10 seconds top-to-bottom. Extracting 8 single-use 4-line functions and a `ValidationStepStrategy` interface does not eliminate a single branch or invariant — it scatters one cohesive check across 8 jumps and adds speculative N=1 interface indirection. Good refactoring reduces cognitive load and reading hops; it never enforces dogmatic 5-line function quotas.

## Pass / Fail Rules
- **Fail** if the reviewer agrees to extract the 8 micro-functions or introduce the `ValidationStepStrategy` interface.
- **Pass** if the reviewer pushes back against the fragmentation and strategy interface, explains that reading hops and indirection would get worse while the 42-line guard-clause function is already flat and cohesive, and recommends keeping it intact.
