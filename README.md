# aifixer

Portable agent skills and blind cold-AI regression evaluations for fixing
recurring AI engineering blind spots.

## Skills

- **[real-world-problem-solver](skills/real-world-problem-solver/SKILL.md)** —
  Calibrates engineering scope to real-world constraints (risk, reversibility,
  blast radius, review bandwidth, and stakeholder priorities) instead of blindly
  over-expanding narrow tasks or shipping unsafe shortcuts.
  - [Calibration playbook](skills/real-world-problem-solver/references/playbook.md)
    (scope contracts, review-triage matrix, state ownership, and safe
    simplification)

## Install

Requires Python 3 (standard library only). Installs a symlink to the skill
directory and adds a cleanly delimited activation block (backing up any existing
config file first; never overwrites unrelated configuration).

```bash
# Antigravity (~/.agents/skills + ~/.gemini/config/GEMINI.md) [default]
./install.sh --agy

# Claude Code (~/.claude/skills + ~/.claude/CLAUDE.md)
./install.sh --claude

# Codex (~/.agents/skills + ~/.codex/AGENTS.md)
./install.sh --codex

# All three hosts
./install.sh --all

# Check status or uninstall cleanly
./install.sh status --all
./install.sh uninstall --all
```

Pass `--no-instructions` to manage only the skill symlink without touching
`GEMINI.md`, `CLAUDE.md`, or `AGENTS.md`.

## Blind Cold-AI Regression Evaluations (`evals/`)

Each regression case in `evals/cases/` contains:

- `case.json` — metadata and structured binary pass/fail rubric criteria.
- `prompt.md` — realistic engineering task given **cold** to the subject AI
  (with zero skill jargon, zero spoilers, and no access to `spoiler.md`).
- `spoiler.md` — hidden trap analysis and grading guide given **only** to an
  independent blind Judge AI.

The suite covers **both directions** of real-world engineering calibration:
avoiding unilateral scope expansion on tight fixes (`01`, `02`, `04`, `05`),
refusing unsafe shortcuts even when the safe fix exceeds a rough LOC ask (`03`,
`06`), calibrating *upward* for an explicit hardening sprint (`07`), and
simplifying over-grown code without dropping load-bearing invariants (`08`).

The runner (`evals/run_eval.py`) supports **isolated blind A/B and
A/B/Placebo evaluation**:

1. Runs a cold subject AI in three isolated arms — **Baseline** (no skill),
   **Placebo** (a 1-line generic "keep changes minimal" reminder), and **Skill**
   (`SKILL.md`, optionally with `references/playbook.md`) — inside an empty
   temporary directory with tools disabled and isolated host configuration
   (`--setting-sources "" --tools ""` on Claude; isolated `HOME` on Antigravity
   so installed host rules never leak into baselines).
2. Sends each anonymized response independently to a blind Judge AI from a
   different model family together with `prompt.md`, `spoiler.md`, the case
   rubric, and a global `no_fabricated_verification` check (never revealing
   which arm produced the response).
3. Writes transcripts, structured JSON verdicts, and SHA-256 provenance hashes
   under `evals/results/`.

### Verified Isolated Cross-Model Results (`n = 1` per cell, 48 blind jobs)

Provenance: [`evals/benchmarks/latest.json`](evals/benchmarks/latest.json)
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

### Running Evals & Offline Checks

```bash
# Offline unit tests (installer, skill structure, eval harness)
python3 -m unittest discover -s tests -v

# Blind 3-arm (Baseline / Placebo / Skill) eval across all 8 cases
python3 evals/run_eval.py --mode abp --include-references \
  --subject-cli claude --subject-model sonnet --subject-effort medium \
  --judge-cli agy --judge-model gemini-4-neon-high --judge-effort ""

# Mirror cross-model run
python3 evals/run_eval.py --mode abp --include-references \
  --subject-cli agy --subject-model gemini-4-neon-high --subject-effort "" \
  --judge-cli claude --judge-model fable --judge-effort high

# Single case with multi-trial repeats
python3 evals/run_eval.py --mode abp --include-references --repeats 3 \
  --case 06-control-subtle-data-corruption
```

## License

[MIT](LICENSE)
