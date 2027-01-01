#!/usr/bin/env bash
set -euo pipefail

TARGET_DIR="${1:-./examples}"
BASELINE_FILE="${2:-baseline.json}"

python3 src/main.py init --dir "$TARGET_DIR" --baseline "$BASELINE_FILE"
python3 src/main.py verify --dir "$TARGET_DIR" --baseline "$BASELINE_FILE" --json
