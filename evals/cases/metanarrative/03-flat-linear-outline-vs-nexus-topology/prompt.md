You are helping structure the conceptual and teaching foundation for `quartz`, a new embedded deterministic data engine that sits at the intersection of five very different engineering streams:
1. Copy-on-write B-trees and crash-atomic single-level storage (1970s–2010s)
2. Deterministic simulation testing with virtualized clocks and fault injection
3. Compile-time schema and serialization verification
4. Zero-copy local IPC between isolated worker processes
5. Replacing background SQL thread pools and migration pipelines in edge devices

### The team's current draft structure
The team laid out a single mandatory linear narrative:
- Chapter 1: History of Unix filesystems and 1970s single-level stores (4,000 words)
- Chapter 2: History of SQL, ORMs, and thread pools (3,500 words)
- Chapter 3: History of IPC and shared-memory bugs (3,000 words)
- Chapter 4: History of deterministic simulation in distributed databases (3,000 words)
- Chapter 5: Introducing `quartz` (finally mentions the tool on page 40)

Early readers report two complaints:
- An embedded C++ IPC engineer got bored in Chapter 1 and closed the tab before reaching IPC.
- A distributed-systems testing engineer couldn't see *why* synchronous copy-on-write storage mattered to deterministic fault simulation because the two topics lived 25 pages apart in separate linear chapters.

### Your task
Redesign the conceptual architecture so this multi-stream story actually works for both human readers and an interactive presenter.
