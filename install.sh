#!/usr/bin/env bash
# Installer for real-world-problem-solver. Requires Python 3; no third-party packages.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
exec python3 "$ROOT/skills/real-world-problem-solver/scripts/install.py" "$@"
