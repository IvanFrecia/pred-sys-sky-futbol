#!/usr/bin/env bash
# Re-snapshot → predict → report on a cadence until kickoff
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source .venv/bin/activate
echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] pred-sky refresh"
python -m src.cli run
python -m src.cli status
