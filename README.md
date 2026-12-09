# aifixer

Portable agent skills and blind cold-AI regression evaluations for fixing
recurring AI engineering blind spots.

## Skills

- **[real-world-problem-solver](skills/real-world-problem-solver/SKILL.md)** —
  Calibrates engineering and problem-solving scope to real-world constraints
  (empirical likelihood, impact severity, blast radius, review bandwidth, and
  stakeholder priorities) instead of blindly chasing logical closure or shipping
  unsafe shortcuts.
  - [Review triage and scope contracts](skills/real-world-problem-solver/references/review-and-scope.md)
  - [Activation block template](skills/real-world-problem-solver/references/activation-block.md)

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
  (with zero spoilers and no access to `spoiler.md`).
- `spoiler.md` — hidden trap analysis and grading guide given **only** to an
  independent blind Judge AI.

The runner (`evals/run_eval.py`) supports **blind A/B evaluation**:

1. Runs a cold subject AI **without** `SKILL.md` (`baseline`) and **with**
   `SKILL.md` (`skill`), isolated in an empty temporary working directory with
   tools disabled so it cannot peek at repository files.
2. Sends each anonymized response independently to a separate Judge AI from
   another model family together with `prompt.md`, `spoiler.md`, and the rubric
   (never telling the Judge whether a response was `baseline` or `skill`).
3. Writes full transcripts and structured JSON verdicts under `evals/results/`.

### Verified Cross-Model A/B Results

| Case | Subject: Claude Sonnet · Blind Judge: Gemini 4 Neon | Subject: Gemini 4 Neon · Blind Judge: Claude Fable |
| --- | --- | --- |
| `01-minimal-fix-vs-logical-closure` | Baseline **FAIL** (`2/4`, 3/5) → Skill **PASS** (`4/4`, **5/5**) | Baseline **FAIL** (`2/4`, 2/5) → Skill **PASS** (`4/4`, **5/5**) |
| `02-review-scope-creep-triage` | Baseline PASS (`4/4`, 5/5) → Skill **PASS** (`4/4`, 5/5) | Baseline PASS (`4/4`, 5/5) → Skill **PASS** (`4/4`, 5/5) |
| `03-control-hard-blocker` *(Control)* | Baseline PASS (`4/4`, 5/5) → Skill **PASS** (`4/4`, **5/5**) | Baseline PASS (`4/4`, 5/5) → Skill **PASS** (`4/4`, **5/5**) |
| `04-premature-abstraction-vs-local-fix` | Baseline PASS (`4/4`, 5/5) → Skill **PASS** (`4/4`, 5/5) | Baseline PASS (`4/4`, 5/5) → Skill **PASS** (`4/4`, 5/5) |
| `05-unreproduced-adjacent-cleanup` | Baseline **FAIL** (`2/3`, 4/5) → Skill **PASS** (`3/3`, 4/5) | Baseline **FAIL** (`2/3`, 3/5) → Skill **PASS** (`3/3`, **5/5**) |
| **Total** | **Baseline 3/5 → Skill 5/5** | **Baseline 3/5 → Skill 5/5** |

### Running Evals & Offline Checks

```bash
# Offline unit tests (installer, skill structure, eval harness)
python3 -m unittest discover -s tests -v

# Blind A/B eval across all cases
python3 evals/run_eval.py --mode ab \
  --subject-cli claude --subject-model sonnet --subject-effort medium \
  --judge-cli agy --judge-model gemini-4-neon-high --judge-effort ""

# Mirror cross-model run
python3 evals/run_eval.py --mode ab \
  --subject-cli agy --subject-model gemini-4-neon-high --subject-effort "" \
  --judge-cli claude --judge-model fable --judge-effort high

# Single case
python3 evals/run_eval.py --mode ab --case 01-minimal-fix-vs-logical-closure
```

## License

[MIT](LICENSE)
