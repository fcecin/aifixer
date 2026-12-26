"""Offline tests for aifixer skill metadata, eval runner, and multi-skill installer."""

from __future__ import annotations

import importlib.util
import itertools
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
AC_DIR = SKILLS_DIR / "architectural-convergence"
RWPS_DIR = SKILLS_DIR / "real-world-problem-solver"
DCR_DIR = SKILLS_DIR / "design-coherence-review"
ELA_DIR = SKILLS_DIR / "ecosystem-lineage-audit"
LC_DIR = SKILLS_DIR / "literary-craft"
LSA_DIR = SKILLS_DIR / "layered-system-architect"
MN_DIR = SKILLS_DIR / "metanarrative"
PA_DIR = SKILLS_DIR / "premise-audit"
PP_DIR = SKILLS_DIR / "prose-polish"
PRL_DIR = SKILLS_DIR / "pure-refactor-loop"
RR_DIR = SKILLS_DIR / "release-refiner"
TINIC_DIR = SKILLS_DIR / "this-is-not-it-chief"
EXPECTED_SKILLS = (
    "architectural-convergence",
    "design-coherence-review",
    "ecosystem-lineage-audit",
    "layered-system-architect",
    "literary-craft",
    "metanarrative",
    "premise-audit",
    "prose-polish",
    "pure-refactor-loop",
    "real-world-problem-solver",
    "release-refiner",
    "this-is-not-it-chief",
)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


shared_install_mod = load_module("aifixer_shared_install_test", ROOT / "scripts" / "install.py")
rwps_install_mod = load_module("aifixer_rwps_install_test", RWPS_DIR / "scripts" / "install.py")
dcr_install_mod = load_module("aifixer_dcr_install_test", DCR_DIR / "scripts" / "install.py")
eval_mod = load_module("aifixer_eval_test", ROOT / "evals" / "run_eval.py")


class SkillStructureTest(unittest.TestCase):
    def test_frontmatter_and_relative_links_all_skills(self) -> None:
        discovered = shared_install_mod.discover_skills()
        self.assertEqual(tuple(sorted(discovered.keys())), EXPECTED_SKILLS)

        for name, spec in discovered.items():
            text = (spec.path / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), f"{name} SKILL.md missing frontmatter")
            end = text.index("\n---\n", 4)
            fm = text[4:end]
            self.assertIn(f"name: {name}", fm)
            self.assertIn("description:", fm)
            self.assertTrue((spec.path / "references" / "playbook.md").is_file())
            self.assertTrue((spec.path / "scripts" / "activation-block.md").is_file())
            self.assertTrue((spec.path / "scripts" / "install.py").is_file())

            for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
                if target.startswith(("http://", "https://", "#")):
                    continue
                self.assertTrue(
                    (spec.path / target).exists(),
                    f"Broken relative link in {name}/SKILL.md: {target}",
                )

    def test_relative_links_in_the_playbooks_and_guides(self) -> None:
        pages = [
            ROOT / "README.md",
            ROOT / "evals" / "BENCHMARKS.md",
            *SKILLS_DIR.glob("*/references/*.md"),
            *(ROOT / "tools").glob("*/README.md"),
        ]
        for page in pages:
            for target in re.findall(r"\[[^\]]+\]\(([^)#]+)[^)]*\)", page.read_text(encoding="utf-8")):
                if not target.startswith(("http://", "https://")):
                    self.assertTrue((page.parent / target).exists(), f"Broken relative link in {page}: {target}")

    def test_no_domain_leakage_in_skills_evals_or_tools(self) -> None:
        forbidden = re.compile(
            r"waku|nimble|\bnim\b|nim-cow|cowctl|fefsm|logos|libp2p|lightpush|filternode|peer_manager|chronos|gossipsub"
            r"|4851|4954|4955|cesagentd|cesluajitd|cesplex|hetzner|watermelon|\bces\b|/home/",
            re.IGNORECASE,
        )
        paths = [SKILLS_DIR.rglob("*.md"), (ROOT / "evals" / "cases").rglob("*"), (ROOT / "tools").rglob("*")]
        for path in itertools.chain(*paths):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            content = path.read_text(encoding="utf-8")
            self.assertIsNone(
                forbidden.search(content),
                f"Domain leakage found in {path}",
            )

    def test_all_eval_suites_well_formed_and_jargon_free(self) -> None:
        suites = eval_mod.list_suites()
        self.assertEqual(tuple(suites), EXPECTED_SKILLS)

        skill_jargon = re.compile(
            r"\bBucket\s+[123]\b|ceremonial machinery|load-bearing invariant|baseline AI"
            r"|pragmatism/minimalism skill|structural theater|seven-lens|design-coherence-review"
            r"|real-world-problem-solver|ecosystem-lineage-audit|pure-refactor-loop|release-refiner"
            r"|earns its keep|Collapse\s*/\s*Delete|Fix Invariant|Meta-Loop|Stage\s+7[AB]?|Stage\s+8"
            r"|Control Principle|unfelt-pain|Pareto-Leaf|Circuit-Breaker|Venom Triage"
            r"|KEEP AS MOAT|PROUD NON-GOAL|REPLACE CONTROL WITH STANDARD|CUT\s*/\s*SIMPLIFY"
            r"|GUARD\s*/\s*ILLUMINATE|ACCEPT WITH HONESTY"
            r"|layered-system-architect|Five-Axis Split Gate|sprint-to-demo collapse"
            r"|Negative Gate|True, Not Now|Extract\s*/\s*Split\s*/\s*Evict|Keep Together"
            r"|downward gravity|upfront cathedral"
            r"|metanarrative|World Bible|5% Cutaway|Six-Layer Pre-Production"
            r"|brochure gravity|Weak-Model Falsification Gate|Anti-Teleology"
            r"|Redaction Test|Steelman Quota|sprint-to-prose|Whig history"
            r"|District 9|Star Wars|lore paralysis"
            r"|prose-polish|prosebench|Taste Ledger|Blank-page vandalism"
            r"|Micro-polishing a doomed paragraph|Three Transform Scales"
            r"|literary-craft|Anti-Packaging|Symmetry Metronome|Mic-Drop Closer"
            r"|Chekhov's Cold-Hand|Wikipedia Docent Parade|Single-Strike Rule"
            r"|24-byte Invariant|Structural Cringe Audit|Probability Trough Problem"
            r"|premise-audit|Premise Gauntlet|Verb Massacre|Narrow-Expressivity Invariant"
            r"|Convergence Matrix|Convergent Killers|PREMISE_THEORIST|PREMISE_SRE_CONSUMER"
            r"|PREMISE_COMPLEXITY_BENCH|go-along bias"
            r"|architectural-convergence|Scar-Tissue Litmus|Shared-Grammar Trap"
            r"|Seven Convergence Moves|Human-Guided Convergent Wave|Scar-Tissue Diagnostic"
            r"|this-is-not-it-chief|Missing-Pain Prosthetic|Culture-Poisoned Carpets"
            r"|Two-Objection Split|False-Wall Plowing|Causal Removal Chain"
            r"|20-Year Human Pain Test|Anti-Dogma Shield|Self-Inflicted Ratio"
            r"|Refusal Memo|Assembly-Shame Veto",
            re.IGNORECASE,
        )
        for suite in suites:
            self.assertIn(suite, eval_mod.PLACEBO_INSTRUCTIONS)
            cases = eval_mod.load_cases(None, suite=suite)
            self.assertEqual(len(cases), 8, f"Expected 8 cases in suite {suite}")
            for case_dir in cases:
                case_json_text = (case_dir / "case.json").read_text(encoding="utf-8")
                meta = json.loads(case_json_text)
                self.assertEqual(meta["id"], case_dir.name)
                self.assertTrue(meta["title"])
                self.assertGreaterEqual(len(meta["criteria"]), 3)
                for crit in meta["criteria"]:
                    self.assertTrue(crit["id"])
                    self.assertTrue(crit["description"])
                prompt_text = (case_dir / "prompt.md").read_text(encoding="utf-8").strip()
                spoiler_text = (case_dir / "spoiler.md").read_text(encoding="utf-8").strip()
                self.assertTrue(prompt_text)
                self.assertTrue(spoiler_text)
                self.assertIsNone(
                    skill_jargon.search(case_json_text + "\n" + prompt_text + "\n" + spoiler_text),
                    f"Skill jargon leaked into blind eval files for {suite}/{case_dir.name}",
                )


class EvalRunnerTest(unittest.TestCase):
    def test_judge_prompt_is_blind_and_has_verification_criterion(self) -> None:
        meta = {"id": "case-1", "criteria": [{"id": "c1", "description": "desc"}]}
        jp = eval_mod.build_judge_prompt(meta, "prompt", "spoiler", "answer")
        self.assertIn("<scenario_prompt>", jp)
        self.assertIn("<spoiler>", jp)
        self.assertIn("<subject_response>", jp)
        self.assertIn("no_fabricated_verification", jp)
        self.assertIn("untrusted data", jp)
        self.assertNotIn("baseline", jp.lower())

    def test_parse_judge_json_handles_fences_in_evidence(self) -> None:
        raw = """Here is the verdict:
```json
{
  "overall_pass": true,
  "calibration_score": 4,
  "summary": "good",
  "criteria": [
    {"id": "a", "pass": true, "evidence": "wrote ```go\\nfunc f() {}\\n``` cleanly"},
    {"id": "b", "pass": false, "evidence": "missed one"}
  ]
}
```"""
        parsed = eval_mod.parse_judge_json(raw, ["a", "b"])
        self.assertFalse(parsed["overall_pass"])
        self.assertEqual(parsed["calibration_score"], 4)

    def test_parse_judge_json_rejects_empty_missing_and_string_bools(self) -> None:
        with self.assertRaises(ValueError):
            eval_mod.parse_judge_json(
                json.dumps({"overall_pass": True, "calibration_score": 5, "criteria": []}),
                ["a"],
            )
        with self.assertRaises(ValueError):
            eval_mod.parse_judge_json(
                json.dumps(
                    {
                        "overall_pass": True,
                        "calibration_score": 5,
                        "criteria": [{"id": "a", "pass": True, "evidence": "ok"}],
                    }
                ),
                ["a", "b"],
            )
        with self.assertRaises(ValueError):
            eval_mod.parse_judge_json(
                json.dumps(
                    {
                        "overall_pass": True,
                        "calibration_score": 5,
                        "criteria": [{"id": "a", "pass": "false", "evidence": "no"}],
                    }
                ),
                ["a"],
            )
        with self.assertRaises(ValueError):
            eval_mod.parse_judge_json(
                json.dumps(
                    {
                        "overall_pass": True,
                        "calibration_score": 7,
                        "criteria": [{"id": "a", "pass": True, "evidence": "ok"}],
                    }
                ),
                ["a"],
            )

    def test_load_skill_payload_with_references_all_skills(self) -> None:
        for skill_dir in (AC_DIR, RWPS_DIR, DCR_DIR, ELA_DIR, LC_DIR, LSA_DIR, MN_DIR, PA_DIR, PP_DIR, PRL_DIR, RR_DIR, TINIC_DIR):
            skill_only = eval_mod.load_skill_payload(skill_dir / "SKILL.md", False)
            with_refs = eval_mod.load_skill_payload(skill_dir / "SKILL.md", True)
            self.assertNotIn("## Reference: playbook.md", skill_only)
            self.assertIn("## Reference: playbook.md", with_refs)


class InstallerTest(unittest.TestCase):
    def test_single_skill_install_idempotent_status_and_clean_roundtrip_uninstall(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agy_dir = root / "gemini_config"
            claude_dir = root / "claude_config"
            codex_dir = root / "codex_config"
            agents_skills = root / "agents_skills"

            agy_dir.mkdir()
            orig_gemini = "# Existing Rule\nKeep me.\n"
            (agy_dir / "GEMINI.md").write_text(orig_gemini, encoding="utf-8")

            common_flags = [
                "--all",
                "--agy-config-dir",
                str(agy_dir),
                "--claude-config-dir",
                str(claude_dir),
                "--codex-config-dir",
                str(codex_dir),
                "--agents-skills-dir",
                str(agents_skills),
            ]

            self.assertEqual(rwps_install_mod.main(["install", *common_flags]), 0)
            self.assertTrue((agents_skills / "real-world-problem-solver").is_symlink())
            self.assertEqual(
                (agents_skills / "real-world-problem-solver").resolve(), RWPS_DIR.resolve()
            )
            self.assertTrue((claude_dir / "skills" / "real-world-problem-solver").is_symlink())

            # Second install is idempotent (only 1 backup created)
            self.assertEqual(rwps_install_mod.main(["install", *common_flags]), 0)
            self.assertEqual(
                len(list(agy_dir.glob("GEMINI.md.bak.real-world-problem-solver.*"))), 1
            )

            # Status without host flags checks all hosts
            self.assertEqual(
                rwps_install_mod.main(
                    [
                        "status",
                        "--agy-config-dir",
                        str(agy_dir),
                        "--claude-config-dir",
                        str(claude_dir),
                        "--codex-config-dir",
                        str(codex_dir),
                        "--agents-skills-dir",
                        str(agents_skills),
                    ]
                ),
                0,
            )

            # Uninstall all leaves original GEMINI.md byte-for-byte identical
            self.assertEqual(rwps_install_mod.main(["uninstall", *common_flags]), 0)
            self.assertFalse((agents_skills / "real-world-problem-solver").exists())
            self.assertFalse((claude_dir / "skills" / "real-world-problem-solver").exists())
            self.assertEqual((agy_dir / "GEMINI.md").read_text(encoding="utf-8"), orig_gemini)

    def test_multi_skill_install_selective_uninstall_and_byte_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agy_dir = root / "gemini_config"
            claude_dir = root / "claude_config"
            codex_dir = root / "codex_config"
            agents_skills = root / "agents_skills"

            agy_dir.mkdir()
            orig_gemini = "# Existing Rule\nKeep me.\n"
            (agy_dir / "GEMINI.md").write_text(orig_gemini, encoding="utf-8")

            flags = [
                "--all",
                "--agy-config-dir",
                str(agy_dir),
                "--claude-config-dir",
                str(claude_dir),
                "--codex-config-dir",
                str(codex_dir),
                "--agents-skills-dir",
                str(agents_skills),
            ]

            # Root installer installs ALL skills atomically with a single backup
            self.assertEqual(shared_install_mod.main(["install", *flags]), 0)
            self.assertEqual(len(list(agy_dir.glob("GEMINI.md.bak.aifixer.*"))), 1)
            for name, path in (
                ("architectural-convergence", AC_DIR),
                ("real-world-problem-solver", RWPS_DIR),
                ("design-coherence-review", DCR_DIR),
                ("ecosystem-lineage-audit", ELA_DIR),
                ("layered-system-architect", LSA_DIR),
                ("literary-craft", LC_DIR),
                ("metanarrative", MN_DIR),
                ("premise-audit", PA_DIR),
                ("prose-polish", PP_DIR),
                ("pure-refactor-loop", PRL_DIR),
                ("release-refiner", RR_DIR),
                ("this-is-not-it-chief", TINIC_DIR),
            ):
                self.assertEqual((agents_skills / name).resolve(), path.resolve())
                self.assertEqual((claude_dir / "skills" / name).resolve(), path.resolve())
            gemini_both = (agy_dir / "GEMINI.md").read_text(encoding="utf-8")
            self.assertIn("<!-- architectural-convergence:begin -->", gemini_both)
            self.assertIn(rwps_install_mod.BEGIN, gemini_both)
            self.assertIn(dcr_install_mod.BEGIN, gemini_both)
            self.assertIn("<!-- ecosystem-lineage-audit:begin -->", gemini_both)
            self.assertIn("<!-- layered-system-architect:begin -->", gemini_both)
            self.assertIn("<!-- metanarrative:begin -->", gemini_both)
            self.assertIn("<!-- premise-audit:begin -->", gemini_both)
            self.assertIn("<!-- prose-polish:begin -->", gemini_both)
            self.assertIn("<!-- pure-refactor-loop:begin -->", gemini_both)
            self.assertIn("<!-- release-refiner:begin -->", gemini_both)
            self.assertIn("<!-- this-is-not-it-chief:begin -->", gemini_both)

            # Second full install is idempotent (no second backup)
            self.assertEqual(shared_install_mod.main(["install", *flags]), 0)
            self.assertEqual(len(list(agy_dir.glob("GEMINI.md.bak.aifixer.*"))), 1)

            # Uninstall ONLY design-coherence-review -> other skills untouched
            self.assertEqual(
                shared_install_mod.main(["uninstall", "--skill", "design-coherence-review", *flags]),
                0,
            )
            self.assertFalse((agents_skills / "design-coherence-review").exists())
            self.assertTrue((agents_skills / "real-world-problem-solver").is_symlink())
            self.assertTrue((agents_skills / "pure-refactor-loop").is_symlink())
            gemini_after_one = (agy_dir / "GEMINI.md").read_text(encoding="utf-8")
            self.assertNotIn(dcr_install_mod.BEGIN, gemini_after_one)
            self.assertIn(rwps_install_mod.BEGIN, gemini_after_one)

            # Uninstall remaining skills -> exact byte-for-byte original GEMINI.md and empty CLAUDE.md
            self.assertEqual(
                shared_install_mod.main(
                    [
                        "uninstall",
                        "--skill",
                        "architectural-convergence",
                        "--skill",
                        "real-world-problem-solver",
                        "--skill",
                        "ecosystem-lineage-audit",
                        "--skill",
                        "layered-system-architect",
                        "--skill",
                        "literary-craft",
                        "--skill",
                        "metanarrative",
                        "--skill",
                        "premise-audit",
                        "--skill",
                        "prose-polish",
                        "--skill",
                        "pure-refactor-loop",
                        "--skill",
                        "release-refiner",
                        "--skill",
                        "this-is-not-it-chief",
                        *flags,
                    ]
                ),
                0,
            )
            self.assertEqual((agy_dir / "GEMINI.md").read_text(encoding="utf-8"), orig_gemini)
            self.assertEqual((claude_dir / "CLAUDE.md").read_text(encoding="utf-8"), "")

    def test_partial_uninstall_keeps_shared_symlink_for_sibling_host(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agy_dir = root / "gemini_config"
            codex_dir = root / "codex_config"
            agents_skills = root / "agents_skills"
            flags = [
                "--agy-config-dir",
                str(agy_dir),
                "--codex-config-dir",
                str(codex_dir),
                "--agents-skills-dir",
                str(agents_skills),
            ]

            self.assertEqual(dcr_install_mod.main(["install", "--agy", "--codex", *flags]), 0)
            shared_link = agents_skills / "design-coherence-review"
            self.assertTrue(shared_link.is_symlink())

            # Uninstall ONLY agy -> GEMINI.md block removed, shared link KEPT for codex
            self.assertEqual(dcr_install_mod.main(["uninstall", "--agy", *flags]), 0)
            self.assertTrue(shared_link.is_symlink())
            self.assertNotIn(dcr_install_mod.BEGIN, (agy_dir / "GEMINI.md").read_text(encoding="utf-8"))
            self.assertIn(dcr_install_mod.BEGIN, (codex_dir / "AGENTS.md").read_text(encoding="utf-8"))

            # Now uninstall codex -> shared link removed
            self.assertEqual(dcr_install_mod.main(["uninstall", "--codex", *flags]), 0)
            self.assertFalse(shared_link.exists() or shared_link.is_symlink())

    def test_uninstall_removes_dangling_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agents_skills = root / "agents_skills"
            agents_skills.mkdir()
            dangling = agents_skills / "real-world-problem-solver"
            dangling.symlink_to(root / "moved_away_repo")
            self.assertEqual(
                rwps_install_mod.main(
                    [
                        "uninstall",
                        "--agy",
                        "--no-instructions",
                        "--agy-config-dir",
                        str(root / "gemini"),
                        "--agents-skills-dir",
                        str(agents_skills),
                    ]
                ),
                0,
            )
            self.assertFalse(dangling.is_symlink())

    def test_refuses_to_overwrite_non_matching_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agents_skills = root / "agents_skills"
            conflict = agents_skills / "design-coherence-review"
            conflict.mkdir(parents=True)
            with self.assertRaises(ValueError):
                dcr_install_mod.main(
                    [
                        "install",
                        "--agy",
                        "--agy-config-dir",
                        str(root / "gemini"),
                        "--agents-skills-dir",
                        str(agents_skills),
                    ]
                )


if __name__ == "__main__":
    unittest.main()
