#!/usr/bin/env bash
# Local Pred_sys_sKy host: Next.js (React) on :3000
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/web"
export PRED_SKY_ROOT="$ROOT"
export GROK_BIN="${GROK_BIN:-$HOME/.grok/bin/grok}"
echo "Pred_sys_sKy root: $PRED_SKY_ROOT"
echo "Grok bin: $GROK_BIN"
echo "Open http://localhost:3000"
exec npm run dev -- -H 0.0.0.0 -p 3000
