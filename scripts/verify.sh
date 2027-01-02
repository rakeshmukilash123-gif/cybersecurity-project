#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_DIR="${1:-$REPO_ROOT/examples}"
BASELINE_FILE="${2:-$REPO_ROOT/baseline.json}"

if command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN="python"
else
  echo "Error: Python 3 is not installed or not in PATH." >&2
  exit 1
fi

"$PYTHON_BIN" "$REPO_ROOT/src/main.py" init --dir "$TARGET_DIR" --baseline "$BASELINE_FILE"
"$PYTHON_BIN" "$REPO_ROOT/src/main.py" verify --dir "$TARGET_DIR" --baseline "$BASELINE_FILE" --json
