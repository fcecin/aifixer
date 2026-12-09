#!/usr/bin/env python3
"""Install real-world-problem-solver as a linked user skill without replacing unrelated config."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import shutil
import sys
import tempfile


SKILL_NAME = "real-world-problem-solver"
SCRIPT_DIR = Path(__file__).resolve().parent
SKILL = SCRIPT_DIR.parent
TEMPLATE_PATH = SCRIPT_DIR / "activation-block.md"
BEGIN = "<!-- real-world-problem-solver:begin -->"
END = "<!-- real-world-problem-solver:end -->"


def block_span(text: str) -> tuple[int, int] | None:
    """Find exactly one complete managed block, or no block."""
    starts, ends = [], []
    offset = 0
    for line in text.splitlines(keepends=True):
        if line.strip() == BEGIN:
            starts.append(offset)
        if line.strip() == END:
            ends.append(offset + len(line))
        offset += len(line)
    if not starts and not ends:
        return None
    if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
        raise ValueError(
            f"{SKILL_NAME} markers are incomplete, duplicated, or out of order; inspect the file"
        )
    return starts[0], ends[0]


def strip_block(text: str, span: tuple[int, int]) -> str:
    """Remove the managed block and any extra separator newline inserted before it."""
    start, end = span
    before = text[:start]
    after = text[end:]
    if before and not after:
        # Remove trailing blank separator added before the appended block.
        if before.endswith("\r\n\r\n"):
            before = before[:-2]
        elif before.endswith("\n\n"):
            before = before[:-1]
    elif before and after:
        if before.endswith("\r\n\r\n") and after.startswith("\r\n"):
            before = before[:-2]
        elif before.endswith("\n\n") and after.startswith("\n"):
            before = before[:-1]
    return before + after


def link_state(link: Path) -> str:
    if link.is_symlink():
        if not link.exists():
            return "dangling"
        if link.resolve() == SKILL:
            return "linked"
        return "conflict"
    if link.exists():
        return "conflict"
    return "absent"


def link_key(link: Path) -> tuple[Path, str]:
    parent = link.parent.resolve() if link.parent.exists() else link.parent
    return (parent, link.name)


def rewrite(path: Path, content: str) -> None:
    """Back up before changing an existing file; preserve permissions and config symlinks."""
    target = path.resolve(strict=True) if path.is_symlink() else path
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        backup = target.with_name(target.name + f".bak.{SKILL_NAME}." + stamp)
        shutil.copy2(target, backup)
        print(f"backup   {backup}")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=target.parent, prefix=f".{SKILL_NAME}-", delete=False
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


def has_managed_block(instructions: Path) -> bool:
    if not instructions.exists():
        return False
    try:
        text = instructions.read_bytes().decode("utf-8")
        return block_span(text) is not None
    except (OSError, UnicodeDecodeError, ValueError):
        return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", choices=("install", "status", "uninstall"), default="install"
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

    if args.command == "install" and not (SKILL / "SKILL.md").is_file():
        raise ValueError(f"Missing skill entrypoint: {SKILL / 'SKILL.md'}")

    all_hosts = {
        "agy": (
            expanded(args.agents_skills_dir) / SKILL_NAME,
            expanded(args.agy_config_dir) / "GEMINI.md",
        ),
        "claude": (
            expanded(args.claude_config_dir) / "skills" / SKILL_NAME,
            expanded(args.claude_config_dir) / "CLAUDE.md",
        ),
        "codex": (
            expanded(args.agents_skills_dir) / SKILL_NAME,
            expanded(args.codex_config_dir) / "AGENTS.md",
        ),
    }

    explicit_host = args.all or args.agy or args.claude or args.codex
    if args.command == "status" and not explicit_host:
        chosen_names = ["agy", "claude", "codex"]
    elif args.all:
        chosen_names = ["agy", "claude", "codex"]
    elif explicit_host:
        chosen_names = [h for h in ("agy", "claude", "codex") if getattr(args, h)]
    else:
        chosen_names = ["agy"]

    selected = [(h, all_hosts[h][0], all_hosts[h][1]) for h in chosen_names]
    selected_set = set(chosen_names)

    template = None
    if not args.no_instructions and args.command in ("install", "status"):
        template = TEMPLATE_PATH.read_text(encoding="utf-8")

    # Inspect every target before modifying any of them.
    plans = []
    for host, link, instructions in selected:
        state = link_state(link)
        if state == "conflict" and args.command != "status":
            raise ValueError(f"Refusing to replace or remove {link}: it is not a link to {SKILL}")
        if state == "dangling" and args.command == "install":
            raise ValueError(f"Dangling skill symlink exists at {link}; remove or uninstall it first")
        old, new, block_state = None, None, "skipped"
        if not args.no_instructions:
            if instructions.is_symlink() and not instructions.exists():
                raise ValueError(f"Dangling configuration symlink: {instructions}")
            old = instructions.read_bytes().decode("utf-8") if instructions.exists() else ""
            try:
                span = block_span(old)
            except ValueError as error:
                raise ValueError(f"{instructions}: {error}") from error
            nl = "\r\n" if "\r\n" in old else "\n"
            if args.command == "uninstall":
                block_state = "absent" if span is None else "present"
                new = old if span is None else strip_block(old, span)
            else:
                assert template is not None
                body = template.replace("{{skill_path}}", str(link / "SKILL.md")).rstrip()
                block = (BEGIN + "\n" + body + "\n" + END + "\n").replace("\n", nl)
                block_state = (
                    "absent"
                    if span is None
                    else ("current" if old[span[0] : span[1]] == block else "stale")
                )
                if span is None:
                    sep = "" if not old or old.endswith(nl + nl) else (nl if old.endswith(nl) else nl + nl)
                    new = old + sep + block
                else:
                    new = old[: span[0]] + block + old[span[1] :]
        plans.append((host, link, instructions, state, old, new, block_state))

    handled_links: set[tuple[Path, str]] = set()
    for host, link, instructions, state, old, new, block_state in plans:
        if args.command == "status":
            print(f"{host:8} {state}: {link}")
            print(f"block    {block_state}: {instructions}")
            continue

        lkey = link_key(link)
        if lkey not in handled_links:
            handled_links.add(lkey)
            if args.command == "install":
                if state == "absent":
                    link.parent.mkdir(parents=True, exist_ok=True)
                    link.symlink_to(SKILL, target_is_directory=True)
                    print(f"linked   {link} -> {SKILL}")
                else:
                    print(f"ok       already linked: {link}")
            elif state in ("linked", "dangling"):
                # Keep a shared symlink if an unselected sibling host still references it.
                active_siblings = [
                    other
                    for other, (other_link, other_instr) in all_hosts.items()
                    if other not in selected_set
                    and link_key(other_link) == lkey
                    and has_managed_block(other_instr)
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

        if args.no_instructions:
            print(f"skipped  instructions untouched: {instructions}")
        elif new != old:
            assert new is not None
            rewrite(instructions, new)
            print(f"updated  {SKILL_NAME} block: {instructions}")
        else:
            print(f"ok       configuration unchanged: {instructions}")

    if args.command == "install":
        print(f"done     Start a new agent session if {SKILL_NAME} is not yet listed.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        print(f"error    {error}", file=sys.stderr)
        sys.exit(1)
