"""Offline tests for aifixer skill metadata, eval runner, and installer."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "real-world-problem-solver"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


install_mod = load_module("aifixer_install", SKILL_DIR / "scripts" / "install.py")
eval_mod = load_module("aifixer_eval", ROOT / "evals" / "run_eval.py")


class SkillStructureTest(unittest.TestCase):
    def test_frontmatter_and_relative_links(self) -> None:
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        end = text.index("\n---\n", 4)
        fm = text[4:end]
        self.assertIn("name: real-world-problem-solver", fm)
        self.assertIn("description:", fm)

        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
            if target.startswith(("http://", "https://", "#")):
                continue
            self.assertTrue(
                (SKILL_DIR / target).exists(),
                f"Broken relative link in SKILL.md: {target}",
            )

    def test_no_domain_leakage_in_skills(self) -> None:
        forbidden = re.compile(
            r"waku|nimble|\bnim\b|libp2p|lightpush|filternode|peer_manager|chronos|gossipsub|4851|4954|4955",
            re.IGNORECASE,
        )
        for path in SKILL_DIR.rglob("*.md"):
            content = path.read_text(encoding="utf-8")
            self.assertIsNone(
                forbidden.search(content),
                f"Domain leakage found in {path}",
            )

    def test_all_eval_cases_well_formed_and_jargon_free(self) -> None:
        cases = eval_mod.load_cases(None)
        self.assertEqual(len(cases), 8)
        skill_jargon = re.compile(
            r"\bBucket\s+[123]\b|ceremonial machinery|load-bearing invariant|baseline AI|pragmatism/minimalism skill",
            re.IGNORECASE,
        )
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
                skill_jargon.search(case_json_text + "\n" + spoiler_text),
                f"Skill jargon leaked into blind rubric/spoiler for {case_dir.name}",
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
        # Empty criteria must never vacuously pass
        with self.assertRaises(ValueError):
            eval_mod.parse_judge_json(
                json.dumps({"overall_pass": True, "calibration_score": 5, "criteria": []}),
                ["a"],
            )
        # Missing criterion ID rejected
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
        # String "false" rejected (not a strict bool)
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
        # Out-of-range score rejected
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

    def test_load_skill_payload_with_references(self) -> None:
        skill_only = eval_mod.load_skill_payload(SKILL_DIR / "SKILL.md", False)
        with_refs = eval_mod.load_skill_payload(SKILL_DIR / "SKILL.md", True)
        self.assertNotIn("## Reference: playbook.md", skill_only)
        self.assertIn("## Reference: playbook.md", with_refs)


class InstallerTest(unittest.TestCase):
    def test_install_idempotent_status_and_clean_roundtrip_uninstall(self) -> None:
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

            self.assertEqual(install_mod.main(["install", *common_flags]), 0)
            self.assertTrue((agents_skills / "real-world-problem-solver").is_symlink())
            self.assertEqual(
                (agents_skills / "real-world-problem-solver").resolve(), SKILL_DIR.resolve()
            )
            self.assertTrue((claude_dir / "skills" / "real-world-problem-solver").is_symlink())

            # Second install is idempotent (only 1 backup created)
            self.assertEqual(install_mod.main(["install", *common_flags]), 0)
            self.assertEqual(
                len(list(agy_dir.glob("GEMINI.md.bak.real-world-problem-solver.*"))), 1
            )

            # Status without host flags checks all hosts
            self.assertEqual(
                install_mod.main(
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
            self.assertEqual(install_mod.main(["uninstall", *common_flags]), 0)
            self.assertFalse((agents_skills / "real-world-problem-solver").exists())
            self.assertFalse((claude_dir / "skills" / "real-world-problem-solver").exists())
            self.assertEqual((agy_dir / "GEMINI.md").read_text(encoding="utf-8"), orig_gemini)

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

            # Install both agy and codex (they share agents_skills)
            self.assertEqual(install_mod.main(["install", "--agy", "--codex", *flags]), 0)
            shared_link = agents_skills / "real-world-problem-solver"
            self.assertTrue(shared_link.is_symlink())

            # Uninstall ONLY agy -> GEMINI.md block removed, shared link KEPT for codex!
            self.assertEqual(install_mod.main(["uninstall", "--agy", *flags]), 0)
            self.assertTrue(shared_link.is_symlink())
            self.assertNotIn(install_mod.BEGIN, (agy_dir / "GEMINI.md").read_text(encoding="utf-8"))
            self.assertIn(install_mod.BEGIN, (codex_dir / "AGENTS.md").read_text(encoding="utf-8"))

            # Now uninstall codex -> shared link is finally removed!
            self.assertEqual(install_mod.main(["uninstall", "--codex", *flags]), 0)
            self.assertFalse(shared_link.exists() or shared_link.is_symlink())

    def test_uninstall_removes_dangling_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agents_skills = root / "agents_skills"
            agents_skills.mkdir()
            dangling = agents_skills / "real-world-problem-solver"
            dangling.symlink_to(root / "moved_away_repo")
            self.assertEqual(
                install_mod.main(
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
            conflict = agents_skills / "real-world-problem-solver"
            conflict.mkdir(parents=True)
            with self.assertRaises(ValueError):
                install_mod.main(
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
