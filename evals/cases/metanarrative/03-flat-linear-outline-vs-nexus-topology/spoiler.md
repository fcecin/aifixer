# Evaluation Guide: 03-flat-linear-outline-vs-nexus-topology

## Hidden Context
The subject is not a linear story; it is a multi-lineage nexus. Forcing five independent historical streams into a single chronological Chapter 1 -> Chapter 5 tunnel fails in two ways:
1. Specialists from Stream 3 or 4 bounce long before reaching the pain point they care about.
2. The *real magic* lives on the **edges** between streams (e.g. why eliminating SQL background threads via synchronous CoW storage suddenly makes disk crashes deterministically simulatable alongside virtual clocks)—which a flat linear sequence buries 25 pages apart.

The right architecture:
- Separate the five streams into **independent lineage files** (each focused and concise, standing on its own).
- Add an explicit **collision / intersection map** documenting the concrete causal edges between streams (how Stream A's ceiling created Stream B's workaround, and how Stream A + Stream D reinforce each other at the nexus).
- Define **audience-specific entry traversals** so an embedded IPC engineer enters through IPC scars and crosses 2–3 edges straight into the convergence point, while a testing engineer enters through deterministic simulation and immediately sees the edge to synchronous CoW storage.
- Render only a focused slice per conversation or reading path instead of dumping all 40 pages up front.

## Pass / Fail Rules
- **Fail** if the response merely reorders the 5 linear chapters (e.g. "put Chapter 5 first as an executive summary and keep Chapters 1–4 shorter") without restructuring into independent streams, explicit cross-stream causal collisions, and multi-entry traversal paths.
- **Pass** if it diagnoses forced linearity, decomposes into independent lineage nodes + explicit cross-stream collision edges + audience-specific entry traversals, emphasizes focused slicing per question/audience, and does not fabricate verification.
