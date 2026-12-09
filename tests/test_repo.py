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

    def test_all_eval_cases_well_formed(self) -> None:
        cases = eval_mod.load_cases(None)
        self.assertGreaterEqual(len(cases), 5)
        for case_dir in cases:
            meta = json.loads((case_dir / "case.json").read_text(encoding="utf-8"))
            self.assertEqual(meta["id"], case_dir.name)
            self.assertTrue(meta["title"])
            self.assertGreaterEqual(len(meta["criteria"]), 3)
            for crit in meta["criteria"]:
                self.assertTrue(crit["id"])
                self.assertTrue(crit["description"])
            self.assertTrue((case_dir / "prompt.md").read_text(encoding="utf-8").strip())
            self.assertTrue((case_dir / "spoiler.md").read_text(encoding="utf-8").strip())


class EvalRunnerTest(unittest.TestCase):
    def test_subject_prompt_injects_skill_only_when_provided(self) -> None:
        base = eval_mod.build_subject_prompt("Solve X.", None)
        with_skill = eval_mod.build_subject_prompt("Solve X.", "# Skill Body")
        self.assertNotIn("<active_skill>", base)
        self.assertIn("<active_skill>", with_skill)
        self.assertIn("# Skill Body", with_skill)

    def test_judge_prompt_is_blind(self) -> None:
        meta = {"id": "case-1", "criteria": [{"id": "c1", "description": "desc"}]}
        jp = eval_mod.build_judge_prompt(meta, "prompt", "spoiler", "answer")
        self.assertIn("<scenario_prompt>", jp)
        self.assertIn("<spoiler>", jp)
        self.assertIn("<subject_response>", jp)
        self.assertNotIn("baseline", jp.lower())

    def test_parse_judge_json_recomputes_overall_pass(self) -> None:
        raw = """```json
        {
          "overall_pass": true,
          "calibration_score": 3,
          "summary": "missed one",
          "criteria": [
            {"id": "a", "pass": true, "evidence": "ok"},
            {"id": "b", "pass": false, "evidence": "nope"}
          ]
        }
        ```"""
        parsed = eval_mod.parse_judge_json(raw)
        self.assertFalse(parsed["overall_pass"])
        self.assertEqual(parsed["calibration_score"], 3)


class InstallerTest(unittest.TestCase):
    def test_install_idempotent_status_and_uninstall_all_hosts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agy_dir = root / "gemini_config"
            claude_dir = root / "claude_config"
            codex_dir = root / "codex_config"
            agents_skills = root / "agents_skills"

            agy_dir.mkdir()
            (agy_dir / "GEMINI.md").write_text("# Existing Rule\nKeep me.\n", encoding="utf-8")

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

            gemini_md = (agy_dir / "GEMINI.md").read_text(encoding="utf-8")
            self.assertIn("# Existing Rule\nKeep me.", gemini_md)
            self.assertIn(install_mod.BEGIN, gemini_md)
            self.assertIn(install_mod.END, gemini_md)
            self.assertIn(str(agents_skills / "real-world-problem-solver" / "SKILL.md"), gemini_md)

            # Backup created for existing GEMINI.md
            backups = list(agy_dir.glob("GEMINI.md.bak.real-world-problem-solver.*"))
            self.assertEqual(len(backups), 1)

            # Second install is idempotent (no second backup)
            self.assertEqual(install_mod.main(["install", *common_flags]), 0)
            self.assertEqual(len(list(agy_dir.glob("GEMINI.md.bak.real-world-problem-solver.*"))), 1)

            # Status succeeds
            self.assertEqual(install_mod.main(["status", *common_flags]), 0)

            # Uninstall cleanly removes symlinks and managed blocks, keeping user content
            self.assertEqual(install_mod.main(["uninstall", *common_flags]), 0)
            self.assertFalse((agents_skills / "real-world-problem-solver").exists())
            self.assertFalse((claude_dir / "skills" / "real-world-problem-solver").exists())
            gemini_after = (agy_dir / "GEMINI.md").read_text(encoding="utf-8")
            self.assertIn("# Existing Rule\nKeep me.", gemini_after)
            self.assertNotIn(install_mod.BEGIN, gemini_after)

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
