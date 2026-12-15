#!/usr/bin/env python3
"""Install aifixer skills as linked user skills without replacing unrelated config."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import os
from pathlib import Path
import shutil
import sys
import tempfile


ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = ROOT / "skills"


@dataclass(frozen=True)
class SkillSpec:
    name: str
    path: Path
    template_path: Path
    begin: str
    end: str


def discover_skills(skills_root: Path = SKILLS_ROOT) -> dict[str, SkillSpec]:
    specs: dict[str, SkillSpec] = {}
    if not skills_root.is_dir():
        return specs
    for entry in sorted(skills_root.iterdir()):
        if not entry.is_dir():
            continue
        if not (entry / "SKILL.md").is_file():
            continue
        tpl = entry / "scripts" / "activation-block.md"
        if not tpl.is_file():
            continue
        name = entry.name
        specs[name] = SkillSpec(
            name=name,
            path=entry.resolve(),
            template_path=tpl.resolve(),
            begin=f"<!-- {name}:begin -->",
            end=f"<!-- {name}:end -->",
        )
    return specs


def block_span(text: str, begin: str, end: str, skill_name: str) -> tuple[int, int] | None:
    """Find exactly one complete managed block, or no block."""
    starts, ends = [], []
    offset = 0
    for line in text.splitlines(keepends=True):
        if line.strip() == begin:
            starts.append(offset)
        if line.strip() == end:
            ends.append(offset + len(line))
        offset += len(line)
    if not starts and not ends:
        return None
    if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
        raise ValueError(
            f"{skill_name} markers are incomplete, duplicated, or out of order; inspect the file"
        )
    return starts[0], ends[0]


def strip_block(text: str, span: tuple[int, int]) -> str:
    """Remove a managed block and any extra separator newline inserted around it."""
    start, end = span
    before = text[:start]
    after = text[end:]
    if before and not after:
        if before.endswith("\r\n\r\n"):
            before = before[:-2]
        elif before.endswith("\n\n"):
            before = before[:-1]
    elif before and after:
        if before.endswith("\r\n\r\n") and after.startswith("\r\n"):
            before = before[:-2]
        elif before.endswith("\n\n") and after.startswith("\n"):
            before = before[:-1]
    elif not before and after:
        if after.startswith("\r\n"):
            after = after[2:]
        elif after.startswith("\n"):
            after = after[1:]
    return before + after


def link_state(link: Path, skill_path: Path) -> str:
    if link.is_symlink():
        if not link.exists():
            return "dangling"
        if link.resolve() == skill_path:
            return "linked"
        return "conflict"
    if link.exists():
        return "conflict"
    return "absent"


def link_key(link: Path) -> tuple[Path, str]:
    parent = link.parent.resolve() if link.parent.exists() else link.parent
    return (parent, link.name)


def rewrite(path: Path, content: str, backup_label: str) -> None:
    """Back up before changing an existing file; preserve permissions and config symlinks."""
    target = path.resolve(strict=True) if path.is_symlink() else path
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        backup = target.with_name(target.name + f".bak.{backup_label}." + stamp)
        shutil.copy2(target, backup)
        print(f"backup   {backup}")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=target.parent, prefix=f".{backup_label}-", delete=False
        ) as stream:
            temporary = Path(stream.name)
            stream.write(content.encode("utf-8"))
        if target.exists():
            shutil.copymode(target, temporary)
        os.replace(temporary, target)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def expanded(value: str) -> Path:
    return Path(value).expanduser().absolute()


def has_managed_block(instructions: Path, spec: SkillSpec) -> bool:
    if not instructions.exists():
        return False
    try:
        text = instructions.read_bytes().decode("utf-8")
        return block_span(text, spec.begin, spec.end, spec.name) is not None
    except (OSError, UnicodeDecodeError, ValueError):
        return False


def main(
    argv: list[str] | None = None,
    *,
    default_skills: list[str] | None = None,
    skills_root: Path = SKILLS_ROOT,
) -> int:
    available = discover_skills(skills_root)
    if not available:
        raise ValueError(f"No installable skills found under {skills_root}")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", choices=("install", "status", "uninstall"), default="install"
    )
    parser.add_argument(
        "--skill",
        action="append",
        dest="skills",
        help=(
            "Skill name to manage (repeatable; defaults to all skills in skills/: "
            + ", ".join(available)
            + ")"
        ),
    )
    parser.add_argument(
        "--agy",
        action="store_true",
        help="Antigravity (~/.agents/skills + ~/.gemini/config/GEMINI.md)",
    )
    parser.add_argument(
        "--claude",
        action="store_true",
        help="Claude Code (~/.claude/skills + ~/.claude/CLAUDE.md)",
    )
    parser.add_argument(
        "--codex",
        action="store_true",
        help="Codex (~/.agents/skills + ~/.codex/AGENTS.md)",
    )
    parser.add_argument("--all", action="store_true", help="Antigravity, Claude Code, and Codex")
    parser.add_argument(
        "--no-instructions",
        action="store_true",
        help="manage skill links only; leave GEMINI.md, CLAUDE.md, and AGENTS.md untouched",
    )
    parser.add_argument("--agy-config-dir", default="~/.gemini/config")
    parser.add_argument(
        "--claude-config-dir",
        default=os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude",
    )
    parser.add_argument(
        "--codex-config-dir",
        default=os.environ.get("CODEX_HOME") or "~/.codex",
    )
    parser.add_argument(
        "--agents-skills-dir",
        default="~/.agents/skills",
        help="Shared Agent Skills directory for Antigravity and Codex (default: ~/.agents/skills)",
    )
    args = parser.parse_args(argv)

    requested_names = args.skills if args.skills else (default_skills or list(available.keys()))
    selected_specs: list[SkillSpec] = []
    seen_skills: set[str] = set()
    for name in requested_names:
        if name not in available:
            raise ValueError(
                f"Unknown skill '{name}'. Available skills: {', '.join(available)}"
            )
        if name not in seen_skills:
            seen_skills.add(name)
            selected_specs.append(available[name])

    for spec in selected_specs:
        if args.command == "install" and not (spec.path / "SKILL.md").is_file():
            raise ValueError(f"Missing skill entrypoint: {spec.path / 'SKILL.md'}")

    explicit_host = args.all or args.agy or args.claude or args.codex
    if args.command == "status" and not explicit_host:
        chosen_names = ["agy", "claude", "codex"]
    elif args.all:
        chosen_names = ["agy", "claude", "codex"]
    elif explicit_host:
        chosen_names = [h for h in ("agy", "claude", "codex") if getattr(args, h)]
    else:
        chosen_names = ["agy"]

    selected_set = set(chosen_names)

    host_instructions = {
        "agy": expanded(args.agy_config_dir) / "GEMINI.md",
        "claude": expanded(args.claude_config_dir) / "CLAUDE.md",
        "codex": expanded(args.codex_config_dir) / "AGENTS.md",
    }

    def host_link(host: str, skill_name: str) -> Path:
        if host in ("agy", "codex"):
            return expanded(args.agents_skills_dir) / skill_name
        return expanded(args.claude_config_dir) / "skills" / skill_name

    templates: dict[str, str] = {}
    if not args.no_instructions and args.command in ("install", "status"):
        for spec in selected_specs:
            templates[spec.name] = spec.template_path.read_text(encoding="utf-8")

    # Phase 1: Inspect every link and instructions file before modifying anything.
    orig_texts: dict[Path, str] = {}
    staged_texts: dict[Path, str] = {}
    if not args.no_instructions:
        for host in chosen_names:
            instr = host_instructions[host]
            if instr in orig_texts:
                continue
            if instr.is_symlink() and not instr.exists():
                raise ValueError(f"Dangling configuration symlink: {instr}")
            text = instr.read_bytes().decode("utf-8") if instr.exists() else ""
            orig_texts[instr] = text
            staged_texts[instr] = text

    link_plans: list[tuple[SkillSpec, str, Path, str]] = []
    status_rows: list[tuple[str, str, Path, str, Path, str]] = []

    for spec in selected_specs:
        for host in chosen_names:
            link = host_link(host, spec.name)
            instr = host_instructions[host]
            state = link_state(link, spec.path)
            if state == "conflict" and args.command != "status":
                raise ValueError(
                    f"Refusing to replace or remove {link}: it is not a link to {spec.path}"
                )
            if state == "dangling" and args.command == "install":
                raise ValueError(
                    f"Dangling skill symlink exists at {link}; remove or uninstall it first"
                )

            block_state = "skipped"
            if not args.no_instructions:
                cur = staged_texts[instr]
                try:
                    span = block_span(cur, spec.begin, spec.end, spec.name)
                except ValueError as error:
                    raise ValueError(f"{instr}: {error}") from error
                nl = "\r\n" if "\r\n" in cur else "\n"
                if args.command == "uninstall":
                    block_state = "absent" if span is None else "present"
                    if span is not None:
                        staged_texts[instr] = strip_block(cur, span)
                else:
                    body = templates[spec.name].replace("{{skill_path}}", str(link / "SKILL.md")).rstrip()
                    block = (spec.begin + "\n" + body + "\n" + spec.end + "\n").replace("\n", nl)
                    block_state = (
                        "absent"
                        if span is None
                        else ("current" if cur[span[0] : span[1]] == block else "stale")
                    )
                    if args.command == "install":
                        if span is None:
                            sep = (
                                ""
                                if not cur or cur.endswith(nl + nl)
                                else (nl if cur.endswith(nl) else nl + nl)
                            )
                            staged_texts[instr] = cur + sep + block
                        else:
                            staged_texts[instr] = cur[: span[0]] + block + cur[span[1] :]

            link_plans.append((spec, host, link, state))
            status_rows.append((spec.name, host, link, state, instr, block_state))

    if args.command == "status":
        for skill_name, host, link, state, instr, block_state in status_rows:
            print(f"{host:8} [{skill_name}] {state}: {link}")
            print(f"block    [{skill_name}] {block_state}: {instr}")
        return 0

    # Phase 2: Apply symlink changes (deduplicated per shared target link).
    handled_links: set[tuple[Path, str]] = set()
    for spec, host, link, state in link_plans:
        lkey = link_key(link)
        if lkey in handled_links:
            continue
        handled_links.add(lkey)
        if args.command == "install":
            if state == "absent":
                link.parent.mkdir(parents=True, exist_ok=True)
                link.symlink_to(spec.path, target_is_directory=True)
                print(f"linked   {link} -> {spec.path}")
            else:
                print(f"ok       already linked: {link}")
        elif state in ("linked", "dangling"):
            active_siblings = [
                other
                for other in ("agy", "claude", "codex")
                if other not in selected_set
                and link_key(host_link(other, spec.name)) == lkey
                and has_managed_block(host_instructions[other], spec)
            ]
            if active_siblings and state == "linked":
                print(
                    f"kept     shared symlink still referenced by {', '.join(active_siblings)}: {link}"
                )
            else:
                link.unlink()
                print(f"removed  {link}")
        else:
            print(f"ok       no skill link: {link}")

    # Phase 3: Apply one atomic update per modified instructions file.
    backup_label = selected_specs[0].name if len(selected_specs) == 1 else "aifixer"
    skill_summary = ", ".join(s.name for s in selected_specs)
    seen_instr: set[Path] = set()
    for host in chosen_names:
        instr = host_instructions[host]
        if instr in seen_instr:
            continue
        seen_instr.add(instr)
        if args.no_instructions:
            print(f"skipped  instructions untouched: {instr}")
        elif staged_texts[instr] != orig_texts[instr]:
            rewrite(instr, staged_texts[instr], backup_label)
            print(f"updated  {skill_summary} block(s): {instr}")
        else:
            print(f"ok       configuration unchanged: {instr}")

    if args.command == "install":
        print(f"done     Start a new agent session if {skill_summary} is not yet listed.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        print(f"error    {error}", file=sys.stderr)
        sys.exit(1)
