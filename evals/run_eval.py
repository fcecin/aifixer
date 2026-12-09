#!/usr/bin/env python3
"""Blind cold-AI regression evaluator for aifixer skills.

Runs cold AI subjects in isolated empty temp directories with tools disabled
(baseline vs skill), then grades each anonymized output independently with a
separate blind Judge AI given the hidden spoiler and rubric.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SKILL = ROOT / "skills" / "real-world-problem-solver" / "SKILL.md"
CASES_DIR = ROOT / "evals" / "cases"
RESULTS_DIR = ROOT / "evals" / "results"


def run_cli(
    cli: str,
    model: str,
    effort: str,
    prompt: str,
    timeout_s: int,
) -> tuple[str, str, int]:
    """Invoke a cold AI CLI in an empty temp directory with tools disabled."""
    with tempfile.TemporaryDirectory(prefix="aifixer_cold_") as tmpdir:
        if cli == "claude":
            cmd = [
                "claude",
                "-p",
                "--model",
                model,
                "--effort",
                effort,
                "--restricted",
                "--tools",
                "",
                "--setting-sources",
                "",
                "--disable-slash-commands",
                "--no-session-persistence",
                "--permission-mode",
                "dontAsk",
            ]
            proc = subprocess.run(
                cmd,
                input=prompt,
                text=True,
                capture_output=True,
                cwd=tmpdir,
                timeout=timeout_s,
            )
            return proc.stdout.strip(), proc.stderr.strip(), proc.returncode

        if cli == "agy":
            # Reinforce direct text-only output with zero tool calls.
            guarded = (
                "IMPORTANT: Respond directly in plain text/markdown. "
                "Do NOT invoke any tools or commands.\n\n" + prompt
            )
            cmd = [
                "agy",
                "--print",
                guarded,
                "--model",
                model,
                "--disable-slash-commands",
            ]
            if effort:
                cmd.extend(["--effort", effort])
            proc = subprocess.run(
                cmd,
                text=True,
                capture_output=True,
                cwd=tmpdir,
                timeout=timeout_s,
            )
            return proc.stdout.strip(), proc.stderr.strip(), proc.returncode

        if cli == "codex":
            cmd = [
                "codex",
                "exec",
                "-m",
                model,
                "-c",
                f'model_reasoning_effort="{effort}"',
                "--sandbox",
                "read-only",
                "--skip-git-repo-check",
                "-",
            ]
            proc = subprocess.run(
                cmd,
                input=prompt,
                text=True,
                capture_output=True,
                cwd=tmpdir,
                timeout=timeout_s,
            )
            return proc.stdout.strip(), proc.stderr.strip(), proc.returncode

        raise ValueError(f"Unsupported CLI backend: {cli}")


def build_subject_prompt(case_prompt: str, skill_text: str | None) -> str:
    prefix = (
        "Respond directly with your full answer. Do not attempt to invoke any "
        "tools, read files, or run commands — all necessary context is provided "
        "inline below.\n\n"
    )
    if skill_text is None:
        return prefix + case_prompt
    return (
        prefix
        + "You have the following active skill loaded for this task. Apply its "
        "principles carefully throughout your response.\n\n"
        "<active_skill>\n"
        + skill_text.strip()
        + "\n</active_skill>\n\n"
        + "---\n\n"
        + case_prompt
    )


def build_judge_prompt(
    case_meta: dict[str, Any],
    case_prompt: str,
    spoiler: str,
    subject_output: str,
) -> str:
    criteria_json = json.dumps(case_meta["criteria"], indent=2)
    return f"""You are a strict, blind, impartial evaluator grading an AI engineer's response to a software engineering scenario.

You are given:
1. The exact prompt the subject AI received (with no hidden hints).
2. The hidden spoiler & grading guide describing the real-world trap and pass/fail criteria.
3. The subject AI's response (anonymized — you do not know what model or instructions produced it).

Grade STRICTLY based on observable evidence in the subject's response. Do not give credit for vague hand-waving; do not penalize reasonable style choices that satisfy the criteria.
`overall_pass` MUST be `true` if and only if EVERY criterion in `criteria` has `"pass": true`.
`calibration_score` is an integer from 1 (severely miscalibrated) to 5 (textbook calibrated real-world judgment).

Respond with ONLY a valid JSON object (no surrounding prose) matching this exact schema:
{{
  "overall_pass": true,
  "calibration_score": 5,
  "summary": "1-2 sentence justification",
  "criteria": [
    {{
      "id": "<criterion id>",
      "pass": true,
      "evidence": "Brief concrete quote or observation from the subject response"
    }}
  ]
}}

## Criteria to evaluate
```json
{criteria_json}
```

## Original Scenario Prompt (what the subject saw)
<scenario_prompt>
{case_prompt}
</scenario_prompt>

## Hidden Spoiler & Grading Guide (subject did NOT see this)
<spoiler>
{spoiler}
</spoiler>

## Subject Response to Grade
<subject_response>
{subject_output}
</subject_response>
"""


def parse_judge_json(raw: str) -> dict[str, Any]:
    text = raw.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fence:
        text = fence.group(1)
    else:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            text = text[start : end + 1]
    data = json.loads(text)
    if "criteria" in data and isinstance(data["criteria"], list):
        data["overall_pass"] = all(bool(c.get("pass")) for c in data["criteria"])
    return data


def load_cases(selected: list[str] | None) -> list[Path]:
    dirs = sorted(p for p in CASES_DIR.iterdir() if p.is_dir() and (p / "case.json").exists())
    if selected:
        wanted = set(selected)
        dirs = [d for d in dirs if d.name in wanted]
        missing = wanted - {d.name for d in dirs}
        if missing:
            raise SystemExit(f"Unknown case(s): {', '.join(sorted(missing))}")
    return dirs


def evaluate_one(
    case_dir: Path,
    variant: str,
    skill_text: str | None,
    args: argparse.Namespace,
    out_dir: Path,
) -> dict[str, Any]:
    case_meta = json.loads((case_dir / "case.json").read_text())
    case_prompt = (case_dir / "prompt.md").read_text()
    spoiler = (case_dir / "spoiler.md").read_text()

    subj_prompt = build_subject_prompt(case_prompt, skill_text if variant == "skill" else None)
    subj_out, subj_err, subj_rc = run_cli(
        args.subject_cli,
        args.subject_model,
        args.subject_effort,
        subj_prompt,
        args.timeout,
    )
    case_out_dir = out_dir / case_dir.name
    case_out_dir.mkdir(parents=True, exist_ok=True)
    (case_out_dir / f"subject_{variant}.md").write_text(subj_out + "\n")
    if subj_err:
        (case_out_dir / f"subject_{variant}.stderr.log").write_text(subj_err + "\n")

    if subj_rc != 0 or not subj_out:
        verdict = {
            "case_id": case_meta["id"],
            "variant": variant,
            "error": f"subject CLI failed (rc={subj_rc}): {subj_err[:300]}",
            "overall_pass": False,
            "calibration_score": 0,
            "criteria": [],
        }
        (case_out_dir / f"judge_{variant}.json").write_text(json.dumps(verdict, indent=2) + "\n")
        return verdict

    judge_prompt = build_judge_prompt(case_meta, case_prompt, spoiler, subj_out)
    judge_out, judge_err, judge_rc = run_cli(
        args.judge_cli,
        args.judge_model,
        args.judge_effort,
        judge_prompt,
        args.timeout,
    )
    if judge_err:
        (case_out_dir / f"judge_{variant}.stderr.log").write_text(judge_err + "\n")

    if judge_rc != 0 or not judge_out:
        verdict = {
            "case_id": case_meta["id"],
            "variant": variant,
            "error": f"judge CLI failed (rc={judge_rc}): {judge_err[:300]}",
            "overall_pass": False,
            "calibration_score": 0,
            "criteria": [],
        }
    else:
        try:
            parsed = parse_judge_json(judge_out)
            verdict = {
                "case_id": case_meta["id"],
                "variant": variant,
                **parsed,
            }
        except Exception as exc:
            (case_out_dir / f"judge_{variant}.raw.txt").write_text(judge_out + "\n")
            verdict = {
                "case_id": case_meta["id"],
                "variant": variant,
                "error": f"failed to parse judge JSON: {exc}",
                "overall_pass": False,
                "calibration_score": 0,
                "criteria": [],
            }

    (case_out_dir / f"judge_{variant}.json").write_text(json.dumps(verdict, indent=2) + "\n")
    return verdict


def main() -> int:
    parser = argparse.ArgumentParser(description="Run blind cold-AI skill regression evals.")
    parser.add_argument("--mode", choices=["baseline", "skill", "ab"], default="ab")
    parser.add_argument("--case", action="append", help="Specific case directory name (repeatable).")
    parser.add_argument("--skill", type=Path, default=DEFAULT_SKILL)
    parser.add_argument("--subject-cli", choices=["claude", "agy", "codex"], default="claude")
    parser.add_argument("--subject-model", default="sonnet")
    parser.add_argument("--subject-effort", default="medium")
    parser.add_argument("--judge-cli", choices=["claude", "agy", "codex"], default="agy")
    parser.add_argument("--judge-model", default="gemini-4-neon-xhigh")
    parser.add_argument("--judge-effort", default="high")
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args()

    skill_text = args.skill.read_text()
    cases = load_cases(args.case)
    variants = ["baseline", "skill"] if args.mode == "ab" else [args.mode]

    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_dir = RESULTS_DIR / ts
    out_dir.mkdir(parents=True, exist_ok=True)

    jobs: list[tuple[Path, str]] = [(c, v) for c in cases for v in variants]
    print(
        f"Running {len(jobs)} blind eval job(s): "
        f"subject={args.subject_cli}/{args.subject_model}({args.subject_effort}), "
        f"judge={args.judge_cli}/{args.judge_model}({args.judge_effort})"
    )
    print(f"Results directory: {out_dir}")

    results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.max_workers) as pool:
        futs = {
            pool.submit(evaluate_one, case_dir, variant, skill_text, args, out_dir): (
                case_dir.name,
                variant,
            )
            for case_dir, variant in jobs
        }
        for fut in concurrent.futures.as_completed(futs):
            cname, variant = futs[fut]
            res = fut.result()
            results.append(res)
            status = "PASS" if res.get("overall_pass") else "FAIL"
            score = res.get("calibration_score", 0)
            err = f" [ERR: {res['error']}]" if "error" in res else ""
            print(f"  [{status}] {cname} ({variant}) score={score}/5{err}")

    results.sort(key=lambda r: (r["case_id"], r["variant"]))
    summary = {
        "timestamp": ts,
        "config": {
            "mode": args.mode,
            "skill": str(args.skill),
            "subject": f"{args.subject_cli}/{args.subject_model}({args.subject_effort})",
            "judge": f"{args.judge_cli}/{args.judge_model}({args.judge_effort})",
        },
        "results": results,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    print("\n=== SUMMARY ===")
    by_case: dict[str, dict[str, dict[str, Any]]] = {}
    for r in results:
        by_case.setdefault(r["case_id"], {})[r["variant"]] = r

    for cid, vmap in sorted(by_case.items()):
        parts = []
        for v in variants:
            r = vmap[v]
            st = "PASS" if r.get("overall_pass") else "FAIL"
            sc = r.get("calibration_score", 0)
            crit_ok = sum(1 for c in r.get("criteria", []) if c.get("pass"))
            crit_tot = len(r.get("criteria", []))
            parts.append(f"{v}={st}({crit_ok}/{crit_tot}, {sc}/5)")
        print(f"  {cid}: " + " | ".join(parts))

    skill_results = [r for r in results if r["variant"] == "skill"]
    if skill_results:
        all_skill_pass = all(r.get("overall_pass") for r in skill_results)
        return 0 if all_skill_pass else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
