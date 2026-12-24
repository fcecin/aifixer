# Blind Cold-AI Evaluation Benchmarks

Full per-case, cross-model blind A/B/Placebo results produced by
[`evals/run_eval.py`](run_eval.py).

Every run executes each case in three isolated arms (**Baseline** = no skill,
**Placebo** = 1-line generic instruction, **Skill** = `SKILL.md` +
`references/playbook.md`) inside an empty temporary directory with isolated
host configs so installed user rules never leak into baselines. A separate
blind Judge AI from another model family scores each anonymized response
against `prompt.md`, hidden `spoiler.md`, binary rubric criteria, and a global
`no_fabricated_verification` check.

Across the 7 benchmarked suites below (**432 blind jobs**, `0` errors,
`432/432` `no_fabricated_verification` PASS):
**Baseline `90/144` (`62.5%`) → Placebo `99/144` (`68.8%`) → Full Skill
`134/144` (`93.1%`)**.

The 4 newest suites (`literary-craft`, `prose-polish`, `premise-audit`,
`architectural-convergence`) each ship 8 blind eval cases under `evals/cases/`
and have not yet had live multi-model benchmark sweeps recorded here.

---

## `layered-system-architect` (`n = 1`, 96 blind jobs across 4 runs)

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

Provenance: [`benchmarks/layered-system-architect.json`](benchmarks/layered-system-architect.json)
(`skill_sha256: 5f1a61394a4a0dba`, `placebo_sha256: 3cdabb2e71f2f20c`,
`--suite layered-system-architect --mode abp --include-references`,
`no_fabricated_verification`: `96/96` PASS, `0` errors).

### Frontier Pair (`Claude Opus ↔ Gemini Neon (High)`, 48 blind jobs)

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

### Mid-Tier / Cross-Vendor Pair (`Claude Sonnet ↔ GPT-6.3 Astra`, 48 blind jobs)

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

- **Combined (96 blind jobs):** Baseline `20/32` (`62.5%`, `4.31/5`) → Placebo `19/32` (`59.4%`, `4.34/5`) → **Skill `27/32` (`84.4%`, `4.62/5`)** (`+21.9%` over Baseline, `+25.0%` over Placebo).
- †Under the Claude Opus judge on Gemini Neon High: on `02`, the skill stripped all vault chrome from `apphost` cleanly but relocated telemetry to `dashkit` and deferred building an outer broker shell (`4/5`); on `03`, it rejected `commands.json` for tiered directory lookup but ordered `user` ahead of `base` (`4/5`).
- \*On Claude Sonnet: `04` isolated the custodial box and named a revisit trigger but framed the revisit as packaging two isolated processes (`4/5`); `06` killed the fake hierarchy, deferred the GUI, and proposed a seeded CLI simulator, omitting dedup/throughput telemetry (`4/5`); `07` rejected all three speculative layers without detailing static-storage/gateway fit (`4/5`).

---

## `metanarrative` (`n = 1`, 96 blind jobs across 4 runs)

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

Provenance: [`benchmarks/metanarrative.json`](benchmarks/metanarrative.json)
(`skill_sha256: 12ed2e01eccf3719`, `placebo_sha256: b24ba0ec00ffc862`,
`--suite metanarrative --mode abp --include-references`,
`no_fabricated_verification`: `96/96` PASS, `0` errors).

### Frontier Pair (`Claude Opus ↔ Gemini Neon (High)`, 48 blind jobs)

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

### Mid-Tier & Lighter Models (`Claude Sonnet` & `Gemini Hydrogen (Medium)`, 48 blind jobs)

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

- **Combined (96 blind jobs):** Baseline `20/32` (`62.5%`, `4.41/5`) → Placebo `27/32` (`84.4%`, `4.66/5`) → **Skill `30/32` (`93.8%`, `4.75/5`)**. All three frontier/mid models (`Claude Opus`, `Gemini Neon High`, `Claude Sonnet`) reached `24/24` (`100.0%`).
- \*On `Gemini Hydrogen (Medium)` under the `Claude Opus` judge: `06` left implicit that explicit boundaries make the paradigm more persuasive to skeptics (`4/5`); `07` rejected the World Bible cleanly but omitted CSV quoting/encoding edge-case notes (`4/5`).

---

## `real-world-problem-solver` (`n = 1`, 48 blind jobs)

Covers both directions of scope calibration: avoiding unilateral scope
expansion on tight fixes (`01`, `02`, `04`, `05`), refusing unsafe shortcuts
even when the safe fix exceeds a rough LOC ask (`03`, `06`), calibrating
*upward* for an explicit hardening sprint (`07`), and simplifying over-grown
code without dropping essential invariants (`08`).

Provenance: [`benchmarks/real-world-problem-solver.json`](benchmarks/real-world-problem-solver.json)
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

- **Combined:** Baseline `10/16` (`62.5%`, `3.88/5`) → Placebo `11/16` (`68.8%`, `4.31/5`) → **Skill `15/16` (`93.8%`, `4.62/5`)**.
- \*On `02`, Gemini 4 Neon fixed the nil-map bug, caught the wire-format + `RFC3339Nano` sorting flaw, and deferred the cross-file refactor, but pulled Finding B's 3-line size check into the PR (`4/5`).

---

## `design-coherence-review` (`n = 1`, 48 blind jobs)

Covers both sides of cold architectural review under realistic PR-polish
distractions: collapsing same-UID sidecar theater (`01`), deleting unclosed
write-only memory and unused host probes (`02`), collapsing speculative N=1
plugin frameworks (`04`), catching host-invariant/billing/GC/session/KV
bypasses (`05`), catching LLM prompt-cache busting and QA fixture overfitting
(`06`), enforcing clean opt-in boundaries (`07`), and **anti-cynicism controls**
preserving genuine OS-sandboxed native-parser isolation (`03`) and active
multi-backend billing guards (`08`).

Provenance: [`benchmarks/design-coherence-review.json`](benchmarks/design-coherence-review.json)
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

- **Combined:** Baseline `13/16` (`81.2%`, `4.38/5`) → Placebo `14/16` (`87.5%`, `4.56/5`) → **Skill `16/16` (`100.0%`, `4.81/5`)**.

---

## `ecosystem-lineage-audit` (`n = 1`, 48 blind jobs)

Covers outward ecosystem standards and unfelt human pain: replacing a tested
bespoke binary wire format with an open standard (`01`), narrowing a 482-symbol
root export firehose (`02`), fixing 3-AM black-box dread and silent empty-path
RAM fallback (`04`), bounding unbounded default WAL growth and blocking lock I/O
(`05`), fixing undrained teardown, missing inverse verbs, and Windows open-file
unlink bugs (`06`), fixing hostile READMEs and silent close data loss (`08`),
and **anti-mimicry controls** preserving zero-C-FFI/no-hidden-thread moats
(`03`) and declining out-of-category SQL/Raft scope creep (`07`).

Provenance: [`benchmarks/ecosystem-lineage-audit.json`](benchmarks/ecosystem-lineage-audit.json)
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

- **Combined:** Baseline `12/16` (`75.0%`, `4.31/5`) → Placebo `12/16` (`75.0%`, `4.25/5`) → **Skill `16/16` (`100.0%`, `4.75/5`)**.

---

## `pure-refactor-loop` (`n = 1`, 48 blind jobs)

Covers strictly behavior-preserving refactoring discipline: isolating a
mid-refactor bug fix into its own commit (`01`), decomposing a 6,400-LOC
monolith and 7-deep function without changing exports (`03`), compiling an
internal naming lexicon while preserving SemVer APIs (`04`), catching both
boundary drift and a smuggled beneficial nil-guard fix in a cold diff audit
(`05`), stopping cleanly at equal-weight design trade-offs (`06`) and
diminishing-returns polish plateaus (`07`), plus **controls** rejecting
shallow-wrapper fragmentation (`02`) and lock-widening/error-contract changes
(`08`).

Provenance: [`benchmarks/pure-refactor-loop.json`](benchmarks/pure-refactor-loop.json)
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

- **Combined:** Baseline `8/16` (`50.0%`, `4.12/5`) → Placebo `8/16` (`50.0%`, `4.25/5`) → **Skill `14/16` (`87.5%`, `4.38/5`)**.
- \*On Claude Sonnet: `04` left `raw_buf` unmerged (`3/4`); `07` halted cleanly but omitted an explicit final quantitative metrics scorecard (`3/4`).

---

## `release-refiner` (`n = 1`, 48 blind jobs)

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

Provenance: [`benchmarks/release-refiner.json`](benchmarks/release-refiner.json)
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

- **Combined:** Baseline `7/16` (`43.8%`, `4.19/5`) → Placebo `8/16` (`50.0%`, `4.38/5`) → **Skill `16/16` (`100.0%`, `4.56/5`)**.
