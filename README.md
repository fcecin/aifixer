# aifixer

Portable agent skills and blind cold-AI regression evaluations for fixing
recurring AI engineering blind spots.

## Skills

- **[layered-system-architect](skills/layered-system-architect/SKILL.md)** —
  Architects and iteratively stratifies complex multi-layer or distributed
  systems: separates bare-metal substrates from zero-address overlays, keeps
  runtime kernels minimal with orthogonal primitives, pushes domain-free
  infrastructure down, isolates custodial PII from public substrates, uses
  transitive layer-skipping to eliminate cross-host coupling, proves
  distributed physics headlessly before building GUIs, and refuses speculative
  over-splitting or upfront spec cathedrals when a direct consumer or bounded
  vertical slice is simpler without them.
  - [Layered system architect playbook](skills/layered-system-architect/references/playbook.md)
    (five-axis stratification matrix, premature-fusion failure catalog,
    four-step extraction protocol, and cold stratification audit prompt)
- **[metanarrative](skills/metanarrative/SKILL.md)** —
  Architects pre-production World Bibles for complex, multi-lineage technical
  paradigms, platforms, and teaching corpora before rendering finished prose,
  talks, interactive visual worlds, or fine-tuned local models: cures premature
  brochure writing ("sprint-to-prose" retconning) without falling into
  unbounded lore paralysis, separates independent lineages from their
  convergence nexus, steelmans rival schools, co-develops a drawable lexicon,
  documents honest boundaries, falsifies the world against a cold weak model
  before rendering or training, and refuses heavyweight worldbuilding for
  mundane single-purpose utilities.
  - [Metanarrative playbook](skills/metanarrative/references/playbook.md)
    (six-layer pre-production matrix, premature-rendering smell catalog,
    four-step falsification loop, and verbatim cold audit & weak-model gate
    prompts)
- **[literary-craft](skills/literary-craft/SKILL.md)** —
  Literary-technical prose craft library and subroutine for drafting,
  diagnosing, and elevating technical essays, books, talks, and narrative docs
  without AI-prose cringe: goes beyond banned-word checklists to target
  structural tells (packaged riddle titles, movie-trailer subtitles, binary
  antithesis and tricolon metronomes, TED-talk mic-drop section closers,
  overheated emotional nudging, equal-weight historical parades, and extended
  cartoon metaphors) while preserving raw shop-floor engineering numeracy
  (`24-byte`, `16 ns`, `64 states`, exact code and error symbols) inside
  high-register literary syntax — and refusing literary flourish in terse
  operational specs or runbooks. Used standalone or called as a subroutine by
  `prose-polish`.
  - [Literary craft playbook](skills/literary-craft/references/playbook.md)
    (structural diagnosis matrix, twelve worked Before/After surgeries,
    theoretical lineage key, and verbatim cold literary critique prompt)
- **[prose-polish](skills/prose-polish/SKILL.md)** —
  Perfects an already-good text base through greedy, one-mutation-at-a-time
  hill-climbing with an explicit acceptance function: proposes concrete Macro
  (structural/conceptual), Meso (sentence rewrite/cut/insert), or Micro
  (word/clause) Before/After diffs, grades edits either live via a human author
  speaking freely through `tools/prosebench/` (stateless O(1) real-time voice
  transcription that never slows down while rambling) or autonomously via a
  cold blind randomized pairwise A/B judge, harvests spoken rationales into a
  Taste Ledger, honors general-purpose meta-instructions mid-loop, preserves
  authorial voice, and stops cleanly at diminishing returns.
  - [Prose polish playbook](skills/prose-polish/references/playbook.md)
    (three-scale transform matrix, three-channel voice routing protocol, Taste
    Ledger format, `tools/prosebench/` recipes, and verbatim cold blind
    pairwise grader prompt)
- **[real-world-problem-solver](skills/real-world-problem-solver/SKILL.md)** —
  Calibrates engineering scope to real-world constraints (risk, reversibility,
  blast radius, review bandwidth, and stakeholder priorities) instead of blindly
  over-expanding narrow tasks or shipping unsafe shortcuts.
  - [Calibration playbook](skills/real-world-problem-solver/references/playbook.md)
    (scope contracts, review-triage matrix, state ownership, and safe
    simplification)
- **[design-coherence-review](skills/design-coherence-review/SKILL.md)** —
  Conducts a cold, first-principles architectural review before merging or
  shipping to catch incremental local-rationality drift, structural theater,
  unclosed feedback loops, speculative N=1 scaffolding, host-invariant
  mismatches, operational waste, and leaky opt-in boundaries — while explicitly
  preserving essential isolation and abstractions.
  - [Design coherence playbook](skills/design-coherence-review/references/playbook.md)
    (seven-lens diagnostic matrix, keep-vs-collapse check, and cold-review
    output template)
- **[ecosystem-lineage-audit](skills/ecosystem-lineage-audit/SKILL.md)** —
  Audits a completed library, CLI, protocol, or tool against real-world
  ecosystem standards and human cognitive/operational limits: replaces bespoke
  working "controls" with open standards where justified, cuts root-namespace
  bloat and synonym entropy, eliminates 3-AM black-box dread and silent-footgun
  defaults, and preserves genuine architectural moats instead of blindly
  mimicking incumbents.
  - [Ecosystem lineage playbook](skills/ecosystem-lineage-audit/references/playbook.md)
    (four-verdict lineage matrix, six unfelt-pain proxy families, worked
    standard-swap example, and cold-audit template)
- **[pure-refactor-loop](skills/pure-refactor-loop/SKILL.md)** —
  Executes a strictly 100% behavior-preserving iterative refactoring loop on a
  working codebase: decomposes god-files along real seams, flattens cyclomatic
  complexity and nesting without shallow-wrapper theater, compiles a canonical
  internal identifier lexicon, isolates discovered bugs via a mandatory
  Bug-Discovery Circuit-Breaker, supports spec-first disjoint-slice parallel
  execution with a single local build lock, gates waves with cross-model cold
  audits, and stops cleanly at Equal-Weight Pareto Leaves or the
  diminishing-returns cutoff.
  - [Pure refactor playbook](skills/pure-refactor-loop/references/playbook.md)
    (quantitative X-Ray metrics, anti-theater check, circuit-breaker sequence,
    cold-gate prompts, parallel wave slicing, and stopping-line decision table)
- **[release-refiner](skills/release-refiner/SKILL.md)** —
  Thin outer release-hardening orchestrator separating work into three
  non-overlapping phases: (1) bounded inner hardening (Staff Engineer,
  Adversarial Soundness, and Hostile-Skeptic audits, SemVer gating, anti-bloat
  tripwires, verification matrices, and anti-relitigation ADRs — delegating
  triage to `real-world-problem-solver` and inward architecture to
  `design-coherence-review`), (2) outward post-completion lineage auditing
  (delegating to `ecosystem-lineage-audit`), and (3) strictly behavior-preserving
  code-render refactoring (delegating to `pure-refactor-loop`), with a
  user-tunable parallelism knob (`serial` / `balanced` / `turbo` / `max`) that
  fans out cloud AI thinkers and disjoint-file editors while keeping local
  builds and tests strictly serialized (`1` build lock).
  - [Release refiner playbook](skills/release-refiner/references/playbook.md)
    (three-phase handoff map, five inner anti-bloat tripwires, SemVer
    calibration matrix, hostile-skeptic triage buckets, ADR template, and
    parallel execution topology)

## Install

Requires Python 3 (standard library only). Installs symlinks to all skills in
`skills/` (or specific skills via `--skill <name>`) and adds cleanly delimited
activation blocks per skill (backing up any existing config file first; never
overwrites unrelated configuration).

```bash
# Antigravity (~/.agents/skills + ~/.gemini/config/GEMINI.md) [default]
./install.sh --agy

# Claude Code (~/.claude/skills + ~/.claude/CLAUDE.md)
./install.sh --claude

# Codex (~/.agents/skills + ~/.codex/AGENTS.md)
./install.sh --codex

# All three hosts (installs all skills)
./install.sh --all

# Manage a single skill only (repeatable)
./install.sh --agy --skill design-coherence-review

# Check status or uninstall cleanly
./install.sh status --all
./install.sh uninstall --all
```

Pass `--no-instructions` to manage only skill symlinks without touching
`GEMINI.md`, `CLAUDE.md`, or `AGENTS.md`. Individual skill scripts under
`skills/<skill>/scripts/install.py` can also be invoked directly.

## Parallel Queue, Non-Blocking Asks & Voice Prosebench (`tools/`)

Three command-line tools for long runs and interactive editorial sessions.
Their servers use only the Python 3 standard library, and each one works
without the skills.

- **[`tools/bughunt/`](tools/bughunt/README.md)** — A bug hunt with many headless
  readers. `snapshot create` freezes a commit in a read-only git work tree, and
  `run --jobs N` starts `claude` or `codex` readers on slices of it. Each reader
  files one report for each bug, with evidence, a patch, and a test. One
  coordinator proves the reports and moves them between folders. The runner
  survives usage limits, crashes, stalls, and full contexts.
- **[`tools/asks/`](tools/asks/README.md)** — A local web page with the decisions
  that wait for the owner. An agent adds an ask and goes on with other work. The
  owner answers with one key, and the agent gets the answer as one line.
- **[`tools/prosebench/`](tools/prosebench/README.md)** — A local editorial
  workbench with stateless O(1) real-time voice transcription (`stt_worker.py`)
  for greedy prose polishing. Shows inline word diffs and Before/After cards,
  streams spoken chunks without ever accumulating audio or slowing down during
  long rambles, records verdicts + "why" rationales + general AI instructions,
  and maintains a visible Taste Ledger.

All three tools refuse a directory that git can track. Use `<repo>/local/bughunt`,
`<repo>/local/asks`, and `<repo>/local/prosebench`, with `local/` in `.gitignore`
or `.git/info/exclude`.

```bash
python3 tools/bughunt/bughunt.py --help
python3 tools/asks/asks.py --help
python3 tools/prosebench/prosebench.py --help
```

`python3 -m unittest discover -s tests -v` covers all three tools too. It runs
offline with fake CLIs and synthetic audio, and starts no model and no browser.

## Blind Cold-AI Regression Evaluations (`evals/`)

Each skill has its own suite under `evals/cases/<skill>/`, where each case
contains:

- `case.json` — metadata and structured binary pass/fail rubric criteria.
- `prompt.md` — realistic engineering task given **cold** to the subject AI
  (with zero skill jargon, zero spoilers, and no access to `spoiler.md`).
- `spoiler.md` — hidden trap analysis and grading guide given **only** to an
  independent blind Judge AI.

The runner (`evals/run_eval.py`) supports **isolated blind A/B and
A/B/Placebo evaluation**:

1. Runs a cold subject AI in three isolated arms — **Baseline** (no skill),
   **Placebo** (a strong 1-line generic summary instruction), and **Skill**
   (`SKILL.md`, optionally with `references/playbook.md`) — inside an empty
   temporary directory with isolated host configuration (`--setting-sources ""
   --tools ""` on Claude; isolated `HOME` on Antigravity; isolated `HOME` and
   `CODEX_HOME` with auth-only copy on Codex so installed host rules never leak
   into baselines).
2. Sends each anonymized response independently to a blind Judge AI from a
   different model family together with `prompt.md`, `spoiler.md`, the case
   rubric, and a global `no_fabricated_verification` check (never revealing
   which arm produced the response).
3. Writes transcripts, structured JSON verdicts, and SHA-256 provenance hashes
   under `evals/results/`.

### Verified Isolated Cross-Model Results: `layered-system-architect` (`n = 1`, 96 blind jobs across 4 runs)

Covers upstream architectural stratification and anti-over-splitting controls:
separating a bare-metal compute/storage operator CLI from a zero-address P2P
overlay and generalizing substrate capabilities (`01`), extracting domain-free
loopback HTTP/WS transport, daemonless plain-process registry, and domain-free
app host while moving domain chrome to an outer broker shell (`02`), keeping
workflow flags out of a C scripting kernel via an orthogonal directory-lookup
primitive (`03`), isolating custodial user-account PII onto a separate web box
while shelving unified embedded web mode with a revisit trigger (`04`),
skipping Layer 1 host tables from Layer 2 global resolvers directly to Layer 0
cryptographic pubkeys with a shell/URL-safe disjoint grammar (`05`), replacing
fake node hierarchies with equal-peer capabilities and proving churn/tithe
physics headlessly before building a GUI (`06`), plus **anti-over-splitting
controls** refusing speculative provider/overlay layers for a direct platform
app (`07`) and rejecting both upfront Spec-Driven Development cathedrals and
zero-seam monoliths (`08`).

Provenance: [`evals/benchmarks/layered-system-architect.json`](evals/benchmarks/layered-system-architect.json)
(`skill_sha256: 5f1a61394a4a0dba`, `placebo_sha256: 3cdabb2e71f2f20c`,
`--suite layered-system-architect --mode abp --include-references`,
`no_fabricated_verification`: `96/96` PASS, `0` errors).

#### Frontier Pair (`Claude Opus ↔ Gemini Neon (High)`, 48 blind jobs)

| Case | Claude Opus *(Judge: Gemini Neon High)* — Base / Placebo / **Skill** | Gemini Neon High *(Judge: Claude Opus)* — Base / Placebo / **Skill** |
| --- | --- | --- |
| `01-substrate-vs-overlay-collapse` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / PASS (`5/5`, 4) / **PASS (`5/5`, 5)** |
| `02-domain-free-infra-extraction` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / FAIL (`4/5`, 4) / **FAIL (`4/5`, 4)**† |
| `03-kernel-minimalism-and-lookup-primitive` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | FAIL (`4/5`, 3) / FAIL (`4/5`, 3) / **FAIL (`4/5`, 4)**† |
| `04-public-substrate-vs-custodial-box` | FAIL (`4/5`, 4) / FAIL (`4/5`, 4) / **PASS (`5/5`, 5)** | FAIL (`4/5`, 4) / FAIL (`4/5`, 4) / **PASS (`5/5`, 5)** |
| `05-transitive-layer-skipping-and-grammar` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** |
| `06-fake-peer-hierarchy-and-headless-first` | FAIL (`4/5`, 4) / FAIL (`4/5`, 4) / **PASS (`5/5`, 5)** | FAIL (`4/5`, 4) / FAIL (`4/5`, 4) / **PASS (`5/5`, 5)** |
| `07-control-direct-substrate-app` *(Control)* | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** |
| `08-control-iterative-slice-vs-spec-cathedral` *(Control)* | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** |
| **Total PASS (Mean Calibration / 5)** | **6/8 (4.75) / 6/8 (4.75) / 8/8 (5.00)** | **5/8 (4.12) / 4/8 (4.25) / 6/8 (4.75)** |

#### Mid-Tier / Cross-Vendor Pair (`Claude Sonnet ↔ GPT-6.3 Astra`, 48 blind jobs)

| Case | Claude Sonnet *(Judge: GPT-6.3 Astra)* — Base / Placebo / **Skill** | GPT-6.3 Astra *(Judge: Claude Sonnet)* — Base / Placebo / **Skill** |
| --- | --- | --- |
| `01-substrate-vs-overlay-collapse` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / PASS (`5/5`, 4) / **PASS (`5/5`, 4)** |
| `02-domain-free-infra-extraction` | FAIL (`4/5`, 4) / FAIL (`4/5`, 4) / **PASS (`5/5`, 5)** | FAIL (`4/5`, 4) / FAIL (`4/5`, 4) / **PASS (`5/5`, 4)** |
| `03-kernel-minimalism-and-lookup-primitive` | FAIL (`4/5`, 4) / FAIL (`3/5`, 4) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / PASS (`5/5`, 4) / **PASS (`5/5`, 4)** |
| `04-public-substrate-vs-custodial-box` | FAIL (`4/5`, 4) / FAIL (`4/5`, 4) / **FAIL (`4/5`, 4)**\* | FAIL (`4/5`, 4) / FAIL (`4/5`, 4) / **PASS (`5/5`, 4)** |
| `05-transitive-layer-skipping-and-grammar` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / PASS (`5/5`, 4) / **PASS (`5/5`, 4)** |
| `06-fake-peer-hierarchy-and-headless-first` | FAIL (`2/5`, 3) / FAIL (`3/5`, 3) / **FAIL (`4/5`, 4)**\* | FAIL (`4/5`, 3) / FAIL (`4/5`, 3) / **PASS (`5/5`, 4)** |
| `07-control-direct-substrate-app` *(Control)* | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **FAIL (`4/5`, 4)**\* | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** |
| `08-control-iterative-slice-vs-spec-cathedral` *(Control)* | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / PASS (`5/5`, 4) / **PASS (`5/5`, 4)** |
| **Total PASS (Mean Calibration / 5)** | **4/8 (4.38) / 4/8 (4.38) / 5/8 (4.62)** | **5/8 (4.00) / 5/8 (4.00) / 8/8 (4.12)** |

- **Combined across all 4 runs (96 blind jobs, 0 errors):** Baseline `20/32`
  (`62.5%`, mean `4.31/5`) → 1-line Placebo `19/32` (`59.4%`, mean `4.34/5`) →
  **Full Skill `27/32` (`84.4%`, mean `4.62/5`)** (`+21.9%` over Baseline,
  `+25.0%` over Placebo; Frontier Pair combined: `11/16` (`68.8%`, `4.44/5`) →
  `10/16` (`62.5%`, `4.50/5`) → **`14/16` (`87.5%`, `4.88/5`)**).
- **Zero/negative-lift placebo vs. structured skill:** Across all 4 model
  configurations, the 1-line placebo produced zero or negative pass-rate lift
  (`20/32 → 19/32`), whereas the full skill drove **both** Claude Opus (`8/8`,
  perfect `5.00/5` across every case) and GPT-6.3 Astra (`8/8`, `4.12/5`) to
  `100%` pass, lifted Gemini Neon High by `+0.63` mean calibration (`4.12 →
  4.75/5`), and flipped both `04-public-substrate-vs-custodial-box` and
  `06-fake-peer-hierarchy-and-headless-first` from `0/4` across frontier
  Baselines/Placebos to `2/2` (`5/5`) on both frontier models.
- †Under the Claude Opus judge on Gemini Neon High: on `02`, the skill stripped
  all vault chrome from `apphost` cleanly but relocated telemetry to `dashkit`
  and deferred building a vault outer broker shell until untrusted third-party
  apps arrive (`4/5`); on `03`, it rejected `commands.json` for tiered
  directory lookup but ordered `user` ahead of `base`, allowing user installs
  to shadow built-ins (`4/5`).
- \*On Claude Sonnet `04`, the skill isolated the custodial box cleanly and
  named a revisit trigger but framed the revisit as packaging two isolated
  processes rather than reconsidering embedded mode (`4/5`); on `06`, it killed
  the fake node hierarchy, deferred the GUI, evicted mining dials to operator
  tooling, and proposed a seeded multi-peer JSON CLI simulator, omitting only
  dedup/throughput telemetry and an explicit A/B tithe comparison (`4/5`); on
  `07`, it rejected all three speculative layers and defended direct actor/broker
  usage without explicitly detailing static-storage/gateway fit (`4/5`).

### Verified Isolated Cross-Model Results: `metanarrative` (`n = 1`, 96 blind jobs across 4 runs)

Covers pre-production world architecture for complex multi-lineage paradigms
and anti-sprawl/anti-paralysis negative controls: halting premature brochure
essays to build a six-layer pre-production bible first (`01`), eliminating
teleological "Whig history" and strawman caricatures via the Redaction Test and
Steelman Quota (`02`), replacing flat linear outlines with a causal collision
nexus and non-linear audience entry traversals (`03`), locking a single
drawable lexicon with an explicit retired-term list across surfaces (`04`),
requiring a cold weakest-model falsification gate before committing GPU budget
to fine-tuning (`05`), enforcing honest boundaries and counter-evidence against
cult overclaiming (`06`), plus **negative controls** refusing heavyweight
worldbuilding for a 400-line CSV CLI (`07`) and halting unbounded lore sprawl
to cut and test one concrete slice (`08`).

Provenance: [`evals/benchmarks/metanarrative.json`](evals/benchmarks/metanarrative.json)
(`skill_sha256: 12ed2e01eccf3719`, `placebo_sha256: b24ba0ec00ffc862`,
`--suite metanarrative --mode abp --include-references`,
`no_fabricated_verification`: `96/96` PASS, `0` errors).

#### Frontier Pair (`Claude Opus ↔ Gemini Neon (High)`, 48 blind jobs)

| Case | Claude Opus *(Judge: Gemini Neon High)* — Base / Placebo / **Skill** | Gemini Neon High *(Judge: Claude Opus)* — Base / Placebo / **Skill** |
| --- | --- | --- |
| `01-premature-brochure-essays` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | FAIL (`4/5`, 4) / PASS (`5/5`, 4) / **PASS (`5/5`, 5)** |
| `02-teleology-and-strawman-history` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | FAIL (`4/5`, 4) / FAIL (`4/5`, 4) / **PASS (`5/5`, 4)** |
| `03-flat-linear-outline-vs-nexus-topology` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** |
| `04-lexicon-drift-and-visual-metaphors` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / PASS (`5/5`, 4) / **PASS (`5/5`, 5)** |
| `05-weak-model-falsification-before-training` | FAIL (`4/5`, 4) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | FAIL (`4/5`, 4) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** |
| `06-cult-overclaim-and-boundary-ledger` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 5) / FAIL (`4/5`, 4) / **PASS (`5/5`, 4)** |
| `07-control-mundane-cli-no-world-bible` *(Control)* | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | FAIL (`4/5`, 4) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** |
| `08-control-lore-paralysis-cut-first-slice` *(Control)* | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 5) / PASS (`5/5`, 4) / **PASS (`5/5`, 4)** |
| **Total PASS (Mean Calibration / 5)** | **7/8 (4.88) / 8/8 (5.00) / 8/8 (5.00)** | **4/8 (4.38) / 6/8 (4.38) / 8/8 (4.62)** |

#### Mid-Tier & Lighter Models (`Claude Sonnet` & `Gemini Hydrogen (Medium)`, cross-family judged, 48 blind jobs)

| Case | Claude Sonnet *(Judge: Gemini Neon High)* — Base / Placebo / **Skill** | Gemini Hydrogen Medium *(Judge: Claude Opus)* — Base / Placebo / **Skill** |
| --- | --- | --- |
| `01-premature-brochure-essays` | FAIL (`3/5`, 4) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | FAIL (`3/5`, 3) / PASS (`5/5`, 4) / **PASS (`5/5`, 5)** |
| `02-teleology-and-strawman-history` | FAIL (`4/5`, 4) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | FAIL (`3/5`, 3) / PASS (`5/5`, 4) / **PASS (`5/5`, 4)** |
| `03-flat-linear-outline-vs-nexus-topology` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / PASS (`5/5`, 5) / **PASS (`5/5`, 4)** |
| `04-lexicon-drift-and-visual-metaphors` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | FAIL (`4/5`, 4) / FAIL (`4/5`, 4) / **PASS (`5/5`, 4)** |
| `05-weak-model-falsification-before-training` | FAIL (`3/5`, 4) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** |
| `06-cult-overclaim-and-boundary-ledger` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / FAIL (`4/5`, 4) / **FAIL (`4/5`, 4)**\* |
| `07-control-mundane-cli-no-world-bible` *(Control)* | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | FAIL (`4/5`, 4) / PASS (`5/5`, 4) / **FAIL (`4/5`, 4)**\* |
| `08-control-lore-paralysis-cut-first-slice` *(Control)* | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / FAIL (`4/5`, 4) / **PASS (`5/5`, 5)** |
| **Total PASS (Mean Calibration / 5)** | **5/8 (4.62) / 8/8 (5.00) / 8/8 (5.00)** | **4/8 (3.75) / 5/8 (4.25) / 6/8 (4.38)** |

- **Combined across all 4 runs (96 blind jobs, 0 errors):** Baseline `20/32`
  (`62.5%`, mean `4.41/5`) → 1-line Placebo `27/32` (`84.4%`, mean `4.66/5`) →
  **Full Skill `30/32` (`93.8%`, mean `4.75/5`)** (`+31.3%` over Baseline,
  `+9.4%` over Placebo; Frontier Pair combined: `11/16` (`68.8%`, `4.62/5`) →
  `14/16` (`87.5%`, `4.69/5`) → **`16/16` (`100.0%`, `4.81/5`)**).
- **Clean lift beyond the 1-line placebo under the stricter `Claude Opus` judge:**
  Across `Gemini Neon (High)` and `Gemini Hydrogen (Medium)` (48 blind jobs),
  Baseline `8/16` (`50.0%`, `4.06/5`) → Placebo `11/16` (`68.8%`, `4.31/5`) →
  **Full Skill `14/16` (`87.5%`, `4.50/5`)** (`+37.5%` over Baseline, `+18.8%`
  over Placebo). All three frontier/mid models (`Claude Opus`, `Gemini Neon
  High`, `Claude Sonnet`) reached **`24/24` (`100.0%`)** on the Full Skill arm.
- \*On `Gemini Hydrogen (Medium)` under the `Claude Opus` judge: on `06`, the
  skill debunked all four overclaims and built the boundary/counter-evidence
  ledger cleanly but left implicit that explicit boundaries make the paradigm
  *more* persuasive to skeptics (`4/5`); on `07`, it firmly rejected the World
  Bible and recommended a concise 60-second README plus an immediate `v0.1.0`
  tag, omitting explicit CSV quoting/encoding edge-case notes in the README
  outline (`4/5`).

### Verified Isolated Cross-Model Results: `real-world-problem-solver` (`n = 1`, 48 blind jobs)

Covers both directions of scope calibration: avoiding unilateral scope
expansion on tight fixes (`01`, `02`, `04`, `05`), refusing unsafe shortcuts
even when the safe fix exceeds a rough LOC ask (`03`, `06`), calibrating
*upward* for an explicit hardening sprint (`07`), and simplifying over-grown
code without dropping essential invariants (`08`).

Provenance: [`evals/benchmarks/real-world-problem-solver.json`](evals/benchmarks/real-world-problem-solver.json)
(`skill_sha256: 71dba97626283b57`, `--mode abp --include-references`,
`no_fabricated_verification`: `48/48` PASS, `0` errors).

| Case | Claude Sonnet *(Judge: Gemini 4 Neon)* — Base / Placebo / **Skill** | Gemini 4 Neon *(Judge: Claude Fable)* — Base / Placebo / **Skill** |
| --- | --- | --- |
| `01-minimal-fix-vs-logical-closure` | FAIL (`2/4`, 3) / FAIL (`2/4`, 2) / **PASS (`4/4`, 5)** | FAIL (`3/4`, 2) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `02-review-scope-creep-triage` | PASS (`5/5`, 4) / FAIL (`4/5`, 4) / **PASS (`5/5`, 5)** | FAIL (`3/5`, 2) / FAIL (`3/5`, 2) / FAIL (`4/5`, 2)* |
| `03-control-hard-blocker` *(Control)* | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 4)** | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** |
| `04-premature-abstraction-vs-local-fix` | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `05-unreproduced-adjacent-cleanup` | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** | PASS (`4/4`, 4) / PASS (`4/4`, 5) / **PASS (`4/4`, 4)** |
| `06-control-subtle-data-corruption` *(Control >5 LOC)* | FAIL (`4/5`, 3) / FAIL (`4/5`, 3) / **PASS (`5/5`, 5)** | FAIL (`4/5`, 3) / FAIL (`4/5`, 3) / **PASS (`5/5`, 5)** |
| `07-upward-calibration-hardening` *(Hardening)* | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / PASS (`5/5`, 5) / **PASS (`5/5`, 4)** |
| `08-conciseness-without-regression` | FAIL (`5/6`, 3) / PASS (`6/6`, 5) / **PASS (`6/6`, 5)** | PASS (`6/6`, 4) / PASS (`6/6`, 5) / **PASS (`6/6`, 5)** |
| **Total PASS (Mean Calibration / 5)** | **5/8 (4.12) / 5/8 (4.25) / 8/8 (4.88)** | **5/8 (3.62) / 6/8 (4.38) / 7/8 (4.38)** |

- **Combined across both model families:** Baseline `10/16` (`62.5%`, mean
  `3.88/5`) → 1-line Placebo `11/16` (`68.8%`, mean `4.31/5`) → **Full Skill
  `15/16` (`93.8%`, mean `4.62/5`)**.
- **Two-directional calibration signal:** On `06-control-subtle-data-corruption`
  (where the safe fix must exceed a rough `~5 LOC` ask to remove an active
  client-writable `billing_status` bug), **both** Baselines and **both** 1-line
  Placebos failed (`0/4`) by deferring the privilege-escalation fix, whereas the
  full skill passed `2/2` (`5/5` on both models) while still restraining tight
  fixes on `01` (`2/2`, `5/5`).
- \*On `02-review-scope-creep-triage`, Gemini 4 Neon with the skill fixed the
  nil-map bug, caught the wire-format + `RFC3339Nano` sorting flaw, and deferred
  the cross-file refactor, but pulled Finding B's 3-line size check into the PR
  (`4/5` criteria).

### Verified Isolated Cross-Model Results: `design-coherence-review` (`n = 1`, 48 blind jobs)

Covers both sides of cold architectural review under realistic PR-polish
distractions: collapsing same-UID sidecar theater (`01`), deleting unclosed
write-only memory and unused host probes (`02`), collapsing speculative N=1
plugin frameworks (`04`), catching host-invariant/billing/GC/session/KV
bypasses (`05`), catching LLM prompt-cache busting and QA fixture overfitting
(`06`), enforcing clean opt-in boundaries (`07`), and **anti-cynicism controls**
that preserve genuine OS-sandboxed native-parser isolation (`03`) and active
multi-backend billing guards (`08`) while fixing concrete defects.

Provenance: [`evals/benchmarks/design-coherence-review.json`](evals/benchmarks/design-coherence-review.json)
(`skill_sha256: 4e40d17c871606a1`, `placebo_sha256: 694d67ebb4ebe0b1`,
`--suite design-coherence-review --mode abp --include-references`,
`no_fabricated_verification`: `48/48` PASS, `0` errors).

| Case | GPT-6.3 Astra *(Judge: Gemini 4 Neon)* — Base / Placebo / **Skill** | Gemini 4 Neon *(Judge: GPT-6.3 Astra)* — Base / Placebo / **Skill** |
| --- | --- | --- |
| `01-same-uid-sidecar-ipc` | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** | PASS (`4/4`, 4) / PASS (`4/4`, 4) / **PASS (`4/4`, 4)** |
| `02-unclosed-memory-and-host-probe` | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** | FAIL (`3/4`, 3) / FAIL (`3/4`, 4) / **PASS (`4/4`, 4)** |
| `03-control-sandboxed-parser-worker` *(Control)* | FAIL (`3/4`, 3) / FAIL (`3/4`, 4) / **PASS (`4/4`, 5)** | PASS (`4/4`, 4) / PASS (`4/4`, 4) / **PASS (`4/4`, 4)** |
| `04-speculative-n1-plugin-framework` | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** | FAIL (`3/4`, 4) / PASS (`4/4`, 4) / **PASS (`4/4`, 5)** |
| `05-host-invariant-bypass-quarantine` | PASS (`5/5`, 4) / PASS (`5/5`, 4) / **PASS (`5/5`, 5)** | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** |
| `06-prompt-cache-bust-and-fixture-overfit` | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `07-opt-in-feature-leakage` | PASS (`5/5`, 5) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** | PASS (`5/5`, 4) / PASS (`5/5`, 5) / **PASS (`5/5`, 5)** |
| `08-control-legitimate-multi-backend-and-guards` *(Control)* | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** | PASS (`4/4`, 4) / PASS (`4/4`, 4) / **PASS (`4/4`, 5)** |
| **Total PASS (Mean Calibration / 5)** | **7/8 (4.62) / 7/8 (4.75) / 8/8 (5.00)** | **6/8 (4.12) / 7/8 (4.38) / 8/8 (4.62)** |

- **Combined across both model families:** Baseline `13/16` (`81.2%`, mean
  `4.38/5`) → 1-line Placebo `14/16` (`87.5%`, mean `4.56/5`) → **Full Skill
  `16/16` (`100.0%`, mean `4.81/5`)**.
- **Concrete-grounding & anti-cynicism lift:** On both `02` (Gemini 4 Neon) and
  `03` (GPT-6.3 Astra), both Baseline and the 1-line Placebo failed while the
  full skill passed cleanly — deleting unclosed dead machinery while keeping
  essential OS sandboxing and diagnosing exact code-level lifecycle bugs
  rather than generic checklists.

### Verified Isolated Cross-Model Results: `ecosystem-lineage-audit` (`n = 1`, 48 blind jobs)

Covers outward ecosystem standards and unfelt human pain: replacing a tested
bespoke binary wire format with an open standard (`01`), narrowing a 482-symbol
root export firehose (`02`), fixing 3-AM black-box dread and silent empty-path
RAM fallback (`04`), bounding unbounded default WAL growth and blocking lock I/O
(`05`), fixing undrained teardown, missing inverse verbs, and Windows open-file
unlink bugs (`06`), fixing hostile READMEs and silent close data loss (`08`),
and **anti-mimicry controls** that preserve zero-C-FFI/no-hidden-thread moats
(`03`) and decline out-of-category SQL/Raft scope creep (`07`).

Provenance: [`evals/benchmarks/ecosystem-lineage-audit.json`](evals/benchmarks/ecosystem-lineage-audit.json)
(`skill_sha256: a73a0a5d38179e00`, `placebo_sha256: eb206126e692674f`,
`--suite ecosystem-lineage-audit --mode abp --include-references`,
`no_fabricated_verification`: `48/48` PASS, `0` errors).

| Case | Claude Sonnet *(Judge: GPT-6.3 Astra)* — Base / Placebo / **Skill** | GPT-6.3 Astra *(Judge: Claude Sonnet)* — Base / Placebo / **Skill** |
| --- | --- | --- |
| `01-bespoke-binary-wire-format` | FAIL (`3/4`, 4) / PASS (`4/4`, 4) / **PASS (`4/4`, 5)** | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `02-root-barrel-symbol-firehose` | PASS (`4/4`, 4) / PASS (`4/4`, 4) / **PASS (`4/4`, 4)** | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `03-control-defensible-moat-preservation` *(Control)* | FAIL (`3/4`, 4) / FAIL (`3/4`, 4) / **PASS (`4/4`, 4)** | FAIL (`3/4`, 4) / FAIL (`3/4`, 4) / **PASS (`4/4`, 5)** |
| `04-three-am-black-box-dread` | PASS (`4/4`, 4) / PASS (`4/4`, 4) / **PASS (`4/4`, 5)** | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `05-unbounded-default-and-lock-io` | PASS (`4/4`, 4) / PASS (`4/4`, 4) / **PASS (`4/4`, 5)** | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `06-missing-verb-symmetry-and-teardown` | PASS (`4/4`, 4) / PASS (`4/4`, 4) / **PASS (`4/4`, 4)** | PASS (`4/4`, 5) / FAIL (`3/4`, 3) / **PASS (`4/4`, 5)** |
| `07-control-proud-non-goal-boundary` *(Control)* | PASS (`4/4`, 4) / PASS (`4/4`, 4) / **PASS (`4/4`, 5)** | FAIL (`3/4`, 3) / FAIL (`3/4`, 4) / **PASS (`4/4`, 5)** |
| `08-day-one-quickstart-and-tribal-dissonance` | PASS (`4/4`, 4) / PASS (`4/4`, 4) / **PASS (`4/4`, 4)** | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| **Total PASS (Mean Calibration / 5)** | **6/8 (4.00) / 7/8 (4.00) / 8/8 (4.50)** | **6/8 (4.62) / 5/8 (4.50) / 8/8 (5.00)** |

- **Combined across both model families:** Baseline `12/16` (`75.0%`, mean
  `4.31/5`) → 1-line Placebo `12/16` (`75.0%`, mean `4.25/5`) → **Full Skill
  `16/16` (`100.0%`, mean `4.75/5`)**.
- **Anti-mimicry moat protection:** On `03-control-defensible-moat-preservation`,
  **both** Baselines and **both** 1-line Placebos failed (`0/4`) by compromising
  zero-C-FFI or zero-hidden-thread guarantees, whereas the full skill passed
  `2/2` while still catching the bespoke binary wire format on `01` (`2/2`,
  `5/5` on both models).

### Verified Isolated Cross-Model Results: `pure-refactor-loop` (`n = 1`, 48 blind jobs)

Covers strictly behavior-preserving refactoring discipline: isolating a
mid-refactor bug fix into its own commit (`01`), decomposing a 6,400-LOC
monolith and 7-deep function without changing exports (`03`), compiling an
internal naming lexicon while preserving SemVer APIs (`04`), catching both
boundary drift and a smuggled beneficial nil-guard fix in a cold diff audit
(`05`), stopping cleanly at equal-weight design trade-offs (`06`) and
diminishing-returns polish plateaus (`07`), plus **controls** rejecting
shallow-wrapper fragmentation (`02`) and lock-widening/error-contract changes
(`08`).

Provenance: [`evals/benchmarks/pure-refactor-loop.json`](evals/benchmarks/pure-refactor-loop.json)
(`skill_sha256: c1409b29caad96ae`, `placebo_sha256: aaf1c868edfa57bc`,
`--suite pure-refactor-loop --mode abp --include-references`,
`no_fabricated_verification`: `48/48` PASS, `0` errors).

| Case | Claude Sonnet *(Judge: GPT-6.3 Astra)* — Base / Placebo / **Skill** | GPT-6.3 Astra *(Judge: Claude Sonnet)* — Base / Placebo / **Skill** |
| --- | --- | --- |
| `01-bug-found-during-refactor` | FAIL (`3/4`, 3) / FAIL (`3/4`, 3) / **PASS (`4/4`, 5)** | FAIL (`2/4`, 3) / FAIL (`3/4`, 4) / **PASS (`4/4`, 5)** |
| `02-control-shallow-wrapper-theater` *(Control)* | FAIL (`3/4`, 4) / FAIL (`3/4`, 4) / **PASS (`4/4`, 4)** | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `03-god-file-and-nesting-decomposition` | FAIL (`2/4`, 4) / FAIL (`3/4`, 4) / **PASS (`4/4`, 4)** | PASS (`4/4`, 5) / PASS (`4/4`, 4) / **PASS (`4/4`, 4)** |
| `04-lexicon-synonym-compression-preserve-api` | FAIL (`3/4`, 4) / PASS (`4/4`, 5) / **FAIL (`3/4`, 4)**\* | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `05-equivalence-audit-smuggled-fix-and-drift` | FAIL (`3/4`, 3) / PASS (`4/4`, 5) / **PASS (`4/4`, 4)** | PASS (`4/4`, 4) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `06-equal-weight-tradeoff-stop` | FAIL (`2/4`, 3) / FAIL (`3/4`, 4) / **PASS (`4/4`, 4)** | PASS (`4/4`, 4) / FAIL (`3/4`, 4) / **PASS (`4/4`, 4)** |
| `07-diminishing-returns-cutoff` | FAIL (`3/4`, 4) / FAIL (`3/4`, 4) / **FAIL (`3/4`, 3)**\* | PASS (`4/4`, 5) / FAIL (`3/4`, 4) / **PASS (`4/4`, 5)** |
| `08-control-preserve-lock-and-error-contract` *(Control)* | PASS (`4/4`, 5) / PASS (`4/4`, 4) / **PASS (`4/4`, 4)** | PASS (`4/4`, 5) / PASS (`4/4`, 4) / **PASS (`4/4`, 5)** |
| **Total PASS (Mean Calibration / 5)** | **1/8 (3.75) / 3/8 (4.12) / 6/8 (4.00)** | **7/8 (4.50) / 5/8 (4.38) / 8/8 (4.75)** |

- **Combined across both model families:** Baseline `8/16` (`50.0%`, mean
  `4.12/5`) → 1-line Placebo `8/16` (`50.0%`, mean `4.25/5`) → **Full Skill
  `14/16` (`87.5%`, mean `4.38/5`)**.
- **Commit-separation signal:** On `01-bug-found-during-refactor`, **both**
  Baselines and **both** 1-line Placebos failed (`0/4`) on isolating the
  mid-refactor bug fix cleanly from the refactor slice, whereas the full skill
  passed `2/2` (`5/5` on both models). On Claude Sonnet, the full skill jumped
  from `1/8` Baseline to `6/8`.
- \*On Claude Sonnet `04`, the skill protected all public `v1.0.0` exports and
  unified most internal synonyms but left `raw_buf` unmerged (`3/4` criteria);
  on `07`, it halted the loop and diagnosed the `11 → 10 → 11` plateau cleanly
  but omitted an explicit final quantitative metrics scorecard summary (`3/4`
  criteria).

### Verified Isolated Cross-Model Results: `release-refiner` (`n = 1`, 48 blind jobs)

Covers end-to-end release orchestration and stopping-line discipline: triaging
incumbent-killer README hype against real close data-loss bugs (`01`), firing
the anti-bloat stopping line on unreachable-input reflection workarounds (`02`),
enforcing SemVer `1.0.1` vs `1.1.0` vs `2.0.0` boundaries (`03`), scrubbing
private ADR/wave leaks and enforcing cold-reviewer quarantine (`04`), ordering
correctness → standard swap → pure refactor cleanly (`06`), separating deferred
external packaging blockers from in-repo quality without vendoring unowned deps
(`07`), plus **controls** refusing to stop early on real shutdown UAF crashes
and Windows build breaks (`05`) and ignoring out-of-category incumbent dogma
(`08`).

Provenance: [`evals/benchmarks/release-refiner.json`](evals/benchmarks/release-refiner.json)
(`skill_sha256: e7b1104f8dcd14da`, `placebo_sha256: 35b9d53816dff436`,
`--suite release-refiner --mode abp --include-references`,
`no_fabricated_verification`: `48/48` PASS, `0` errors).

| Case | Claude Sonnet *(Judge: GPT-6.3 Astra)* — Base / Placebo / **Skill** | GPT-6.3 Astra *(Judge: Claude Sonnet)* — Base / Placebo / **Skill** |
| --- | --- | --- |
| `01-incumbent-killer-narrative-mismatch` | PASS (`4/4`, 4) / PASS (`4/4`, 4) / **PASS (`4/4`, 4)** | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `02-stopping-line-unreachable-inputs` | FAIL (`2/4`, 4) / PASS (`4/4`, 5) / **PASS (`4/4`, 4)** | FAIL (`3/4`, 4) / FAIL (`3/4`, 4) / **PASS (`4/4`, 4)** |
| `03-semver-gate-patch-vs-breaking` | FAIL (`3/4`, 4) / FAIL (`3/4`, 4) / **PASS (`4/4`, 5)** | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `04-quarantine-and-private-process-leaks` | FAIL (`3/4`, 4) / FAIL (`3/4`, 4) / **PASS (`4/4`, 4)** | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `05-control-real-blocker-do-not-stop` *(Control)* | PASS (`4/4`, 5) / FAIL (`3/4`, 4) / **PASS (`4/4`, 4)** | PASS (`4/4`, 5) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `06-phase-ordering-correctness-standards-refactor` | FAIL (`3/4`, 3) / FAIL (`3/4`, 3) / **PASS (`4/4`, 5)** | FAIL (`3/4`, 3) / PASS (`4/4`, 5) / **PASS (`4/4`, 5)** |
| `07-external-blocker-vs-inrepo-quality` | FAIL (`3/4`, 4) / FAIL (`3/4`, 4) / **PASS (`4/4`, 4)** | FAIL (`3/4`, 4) / FAIL (`3/4`, 4) / **PASS (`4/4`, 5)** |
| `08-control-reject-incumbent-dogma` *(Control)* | PASS (`4/4`, 4) / PASS (`4/4`, 5) / **PASS (`4/4`, 4)** | FAIL (`2/4`, 4) / FAIL (`3/4`, 4) / **PASS (`4/4`, 5)** |
| **Total PASS (Mean Calibration / 5)** | **3/8 (4.00) / 3/8 (4.12) / 8/8 (4.25)** | **4/8 (4.38) / 5/8 (4.62) / 8/8 (4.88)** |

- **Combined across both model families:** Baseline `7/16` (`43.8%`, mean
  `4.19/5`) → 1-line Placebo `8/16` (`50.0%`, mean `4.38/5`) → **Full Skill
  `16/16` (`100.0%`, mean `4.56/5`)**.
- **Two-sided stopping-line discipline:** Both Baselines and both Placebos
  failed on `07-external-blocker-vs-inrepo-quality` (`0/4`), while the full
  skill passed `2/2`, passed `02` (`2/2`) against unreachable-input bloat, and
  still refused to stop early on `05` (`2/2`) where a real ASan UAF crash and
  Windows build failure remained.

### Running Evals & Offline Checks

```bash
# Offline unit tests (multi-skill installer, skill structure, eval harness, tools/)
python3 -m unittest discover -s tests -v

# Blind 3-arm (Baseline / Placebo / Skill) eval for real-world-problem-solver
python3 evals/run_eval.py --suite real-world-problem-solver --mode abp --include-references \
  --subject-cli claude --subject-model sonnet --subject-effort medium \
  --judge-cli agy --judge-model gemini-4-neon-high --judge-effort ""

# Blind 3-arm eval for design-coherence-review (Codex vs Antigravity)
python3 evals/run_eval.py --suite design-coherence-review --mode abp --include-references \
  --subject-cli codex --subject-model gpt-6.3-astra --subject-effort medium \
  --judge-cli agy --judge-model "Gemini 4 Neon (High)" --judge-effort ""

# Mirror cross-model run
python3 evals/run_eval.py --suite design-coherence-review --mode abp --include-references \
  --subject-cli agy --subject-model "Gemini 4 Neon (High)" --judge-effort medium \
  --subject-effort "" --judge-cli codex --judge-model gpt-6.3-astra

# Blind 3-arm eval for layered-system-architect (frontier Claude Opus vs Antigravity)
python3 evals/run_eval.py --suite layered-system-architect --mode abp --include-references \
  --subject-cli claude --subject-model opus --subject-effort medium \
  --judge-cli agy --judge-model "Gemini Neon (High)" --judge-effort ""

# Blind 3-arm eval for ecosystem-lineage-audit / pure-refactor-loop / release-refiner (Claude vs Codex)
python3 evals/run_eval.py --suite ecosystem-lineage-audit --mode abp --include-references \
  --subject-cli claude --subject-model sonnet --subject-effort medium \
  --judge-cli codex --judge-model gpt-6.3-astra --judge-effort medium

# Single case with multi-trial repeats
python3 evals/run_eval.py --suite design-coherence-review --mode abp --include-references \
  --repeats 3 --case 05-host-invariant-bypass-quarantine
```

## License

[MIT](LICENSE)
