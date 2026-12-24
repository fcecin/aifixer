#!/usr/bin/env python3
"""Install architectural-convergence as a linked user skill without replacing unrelated config."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys


SKILL_NAME = "architectural-convergence"
BEGIN = f"<!-- {SKILL_NAME}:begin -->"
END = f"<!-- {SKILL_NAME}:end -->"

_ROOT = Path(__file__).resolve().parents[3]
_SHARED_PATH = _ROOT / "scripts" / "install.py"


def _load_shared():
    spec = importlib.util.spec_from_file_location("aifixer_shared_install", _SHARED_PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def main(argv: list[str] | None = None) -> int:
    return _load_shared().main(argv, default_skills=[SKILL_NAME])


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        print(f"error    {error}", file=sys.stderr)
        sys.exit(1)
