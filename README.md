# aifixer

Portable agent skills, stdlib-only local coordination tools, and blind cold-AI
regression evaluations for recurring AI engineering and writing failure modes.

## Skills

All 12 skills live flat under `skills/<name>/` (each with `SKILL.md`,
`references/playbook.md`, and host install scripts). Pick the skill that fits
the stage of work — every skill carries an explicit negative gate telling the
agent when **not** to invoke it.

### Daily Scope & Review

| Skill | Use when | Playbook |
| --- | --- | --- |
| **[real-world-problem-solver](skills/real-world-problem-solver/SKILL.md)** | Scoping a fix, triaging mixed review feedback, or balancing narrow PR constraints against hard invariants (security, data integrity, public contracts). | [playbook](skills/real-world-problem-solver/references/playbook.md) |
| **[design-coherence-review](skills/design-coherence-review/SKILL.md)** | Cold first-principles review of a multi-component feature before merge to cut structural theater, unclosed loops, speculative N=1 scaffolding, and host-invariant mismatches. | [playbook](skills/design-coherence-review/references/playbook.md) |
| **[this-is-not-it-chief](skills/this-is-not-it-chief/SKILL.md)** | Missing-pain prosthetic and coordinate-system detector (mid-flight refusal before plowing + cold forest-for-trees zoom-out): protects irreducible domain physics and flat direct code while exposing self-feeding glue chains and false walls, banning corporate "best practices" dogma. | [playbook](skills/this-is-not-it-chief/references/playbook.md) |

### Architecture, Premise & Remediation

| Skill | Use when | Playbook |
| --- | --- | --- |
| **[layered-system-architect](skills/layered-system-architect/SKILL.md)** | Designing or untangling multi-layer/distributed systems: separate bare-metal substrates from overlays, keep kernels minimal, isolate custodial PII, prove physics headlessly before GUIs, and refuse speculative over-splitting. | [playbook](skills/layered-system-architect/references/playbook.md) |
| **[premise-audit](skills/premise-audit/SKILL.md)** | Stress-testing a library, runtime, DSL, or protocol before release via quarantined cold multi-axis scanners (Theorist/Verb Audit, Production SRE/Consumer, Complexity & Benchmark Honesty) wired into `tools/bughunt/` and `tools/asks/`. | [playbook](skills/premise-audit/references/playbook.md) |
| **[architectural-convergence](skills/architectural-convergence/SKILL.md)** | Post-critique remediation bridging `premise-audit` and `release-refiner`: apply the Scar-Tissue Litmus Test, refuse clever shared-grammar traps, and converge sprawling AI-accelerated builds via human-gated waves (amputate, peer in monorepo, demote internals, unify onto one missing primitive, close dishonest contracts, reposition register, or quarantine premature upper layers). | [playbook](skills/architectural-convergence/references/playbook.md) |

### Release Hardening & Refactoring

| Skill | Use when | Playbook |
| --- | --- | --- |
| **[release-refiner](skills/release-refiner/SKILL.md)** | Outer pre-release orchestrator separating optional premise auditing (Meta-Loop 0), bounded inner hardening with SemVer gates and anti-bloat tripwires (Meta-Loop 1), outward lineage auditing (Meta-Loop 2), and pure refactoring (Meta-Loop 3). | [playbook](skills/release-refiner/references/playbook.md) |
| **[ecosystem-lineage-audit](skills/ecosystem-lineage-audit/SKILL.md)** | Auditing a finished library, CLI, or protocol against real-world ecosystem standards and human limits: swap bespoke wire formats for open standards where justified, cut root-symbol firehoses and 3-AM dread, while preserving genuine moats. | [playbook](skills/ecosystem-lineage-audit/references/playbook.md) |
| **[pure-refactor-loop](skills/pure-refactor-loop/SKILL.md)** | Strictly 100% behavior-preserving cleanup on a working codebase: decompose god-files along real seams, compress internal naming, isolate discovered bugs into separate `fix(...)` commits, gate with cross-model audits, and stop at diminishing returns. | [playbook](skills/pure-refactor-loop/references/playbook.md) |

### Technical Writing & Prose

| Skill | Use when | Playbook |
| --- | --- | --- |
| **[metanarrative](skills/metanarrative/SKILL.md)** | Building pre-production World Bibles for complex multi-lineage paradigms before writing brochures, talks, or teaching corpora, falsified against a cold weak model before downstream rendering. | [playbook](skills/metanarrative/references/playbook.md) |
| **[literary-craft](skills/literary-craft/SKILL.md)** | Drafting or auditing serious technical essays, books, and talks to eliminate structural synthetic tells (packaged titles, symmetry metronomes, applause-line closers, uniform roll calls, DevRel CTAs) while preserving shop-floor numeracy (`24-byte`, `16 ns`, exact symbols). Used standalone or as `prose-polish`'s craft subroutine. | [playbook](skills/literary-craft/references/playbook.md) |
| **[prose-polish](skills/prose-polish/SKILL.md)** | Greedy, one-mutation-at-a-time hill-climbing over an already-strong draft across Macro, Meso, and Micro scales, gated by a live voice author (`tools/prosebench/`) or cold blind pairwise A/B judge, harvesting rationales into a Taste Ledger. | [playbook](skills/prose-polish/references/playbook.md) |

## Install

Requires Python 3 (standard library only). Installs skill symlinks and cleanly
delimited activation blocks without overwriting unrelated host configuration
(backs up modified files first).

```bash
# Antigravity (~/.agents/skills + ~/.gemini/config/GEMINI.md) [default]
./install.sh --agy

# Claude Code (~/.claude/skills + ~/.claude/CLAUDE.md)
./install.sh --claude

# Codex (~/.agents/skills + ~/.codex/AGENTS.md)
./install.sh --codex

# All three hosts (installs all skills)
./install.sh --all

# Install or uninstall a single skill only (repeatable)
./install.sh --agy --skill architectural-convergence
./install.sh status --all
./install.sh uninstall --all
```

Pass `--no-instructions` to manage only skill symlinks without touching
`GEMINI.md`, `CLAUDE.md`, or `AGENTS.md`.

## Local CLI Tools (`tools/`)

Three standalone Python 3 standard-library tools (usable with or without the
skills). All three refuse git-tracked directories — keep queues under
`<repo>/local/` with `local/` gitignored.

| Tool | What it does | Entrypoint |
| --- | --- | --- |
| **[`bughunt`](tools/bughunt/README.md)** | Freezes a read-only git worktree (`snapshot create`), fans out headless `claude`/`codex` code and premise readers (`run --jobs N --drain`), survives rate limits/crashes, and tracks coordinator triage (`new/` → `doing/` → `fixed/`). | `python3 tools/bughunt/bughunt.py --help` |
| **[`asks`](tools/asks/README.md)** | Local `127.0.0.1` web decision board so agents queue breaking/product choices non-blockingly (`serve`, `events --wait-all` / `--once --settle SEC`, `status`, `done`) while owners answer in one click or hand off to terminal. | `python3 tools/asks/asks.py --help` |
| **[`prosebench`](tools/prosebench/README.md)** | Local editorial studio with stateless O(1) real-time voice transcription (`stt_worker.py`) for greedy prose polishing, inline word diffs, live document preview, and a persistent Taste Ledger. | `python3 tools/prosebench/prosebench.py --help` |

## Blind Cold-AI Evaluations (`evals/`)

Each skill has an 8-case blind eval suite under `evals/cases/<skill>/`
(`case.json`, `prompt.md`, hidden `spoiler.md`). `evals/run_eval.py` runs a
cold subject AI across three isolated arms (**Baseline**, 1-line **Placebo**,
and **Skill** with `references/playbook.md`) in an empty temp dir with isolated
host configs, then grades anonymized outputs independently with a blind Judge
AI from a different model family.

### Verified Cross-Model Scorecard

Full per-case tables, judge pairings, footnotes, and SHA-256 provenance live in
[**`evals/BENCHMARKS.md`**](evals/BENCHMARKS.md) (`432` blind jobs, `0` errors,
`432/432` `no_fabricated_verification` PASS):

| Suite | Blind jobs | Baseline | 1-Line Placebo | **Full Skill** | Provenance |
| --- | ---: | ---: | ---: | ---: | --- |
| `layered-system-architect` | 96 | 20/32 (62.5%) | 19/32 (59.4%) | **27/32 (84.4%)** | [json](evals/benchmarks/layered-system-architect.json) |
| `metanarrative` | 96 | 20/32 (62.5%) | 27/32 (84.4%) | **30/32 (93.8%)** | [json](evals/benchmarks/metanarrative.json) |
| `real-world-problem-solver` | 48 | 10/16 (62.5%) | 11/16 (68.8%) | **15/16 (93.8%)** | [json](evals/benchmarks/real-world-problem-solver.json) |
| `design-coherence-review` | 48 | 13/16 (81.2%) | 14/16 (87.5%) | **16/16 (100.0%)** | [json](evals/benchmarks/design-coherence-review.json) |
| `ecosystem-lineage-audit` | 48 | 12/16 (75.0%) | 12/16 (75.0%) | **16/16 (100.0%)** | [json](evals/benchmarks/ecosystem-lineage-audit.json) |
| `pure-refactor-loop` | 48 | 8/16 (50.0%) | 8/16 (50.0%) | **14/16 (87.5%)** | [json](evals/benchmarks/pure-refactor-loop.json) |
| `release-refiner` | 48 | 7/16 (43.8%) | 8/16 (50.0%) | **16/16 (100.0%)** | [json](evals/benchmarks/release-refiner.json) |
| **Combined (7 suites)** | **432** | **90/144 (62.5%)** | **99/144 (68.8%)** | **134/144 (93.1%)** | [full tables](evals/BENCHMARKS.md) |

*(The 5 newest suites — `literary-craft`, `prose-polish`, `premise-audit`,
`architectural-convergence`, and `this-is-not-it-chief` — ship 8
offline-validated blind eval cases each under `evals/cases/`.)*

### Running Offline Tests & Live Evals

```bash
# Offline unit tests (multi-skill installer, link/leakage checks, eval harness, tools/)
python3 -m unittest discover -s tests -v

# Blind 3-arm (Baseline / Placebo / Skill) cross-model eval example
python3 evals/run_eval.py --suite architectural-convergence --mode abp --include-references \
  --subject-cli claude --subject-model sonnet --subject-effort medium \
  --judge-cli codex --judge-model gpt-6.3-astra --judge-effort medium
```

## License

[MIT](LICENSE)
