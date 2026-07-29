"""Timestamp-tracked progress log for the 8h delivery window."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "logs"
PROGRESS_FILE = LOG_DIR / "progress.jsonl"
STATUS_FILE = LOG_DIR / "status.json"

# Delivery window (set at first green-light)
WINDOW_START_UTC = "2026-07-19T06:39:59Z"
WINDOW_END_UTC = "2026-07-19T14:39:59Z"
KICKOFF_UTC = "2026-07-19T19:00:00Z"  # 15:00 ET (EDT)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_now_iso() -> str:
    return utc_now().strftime("%Y-%m-%dT%H:%M:%SZ")


def log_progress(phase: str, message: str, meta: dict[str, Any] | None = None) -> dict[str, Any]:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "ts_utc": utc_now_iso(),
        "phase": phase,
        "message": message,
        "meta": meta or {},
        "window_start": WINDOW_START_UTC,
        "window_end": WINDOW_END_UTC,
        "kickoff_utc": KICKOFF_UTC,
    }
    with PROGRESS_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    return entry


def write_status(status: str, pct: int, current: str, done: list[str], next_steps: list[str]) -> dict:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    now = utc_now()
    start = datetime.fromisoformat(WINDOW_START_UTC.replace("Z", "+00:00"))
    end = datetime.fromisoformat(WINDOW_END_UTC.replace("Z", "+00:00"))
    elapsed_h = (now - start).total_seconds() / 3600
    remaining_h = max(0.0, (end - now).total_seconds() / 3600)
    payload = {
        "ts_utc": utc_now_iso(),
        "status": status,
        "pct_complete": pct,
        "current": current,
        "elapsed_hours": round(elapsed_h, 3),
        "remaining_hours": round(remaining_h, 3),
        "window_start": WINDOW_START_UTC,
        "window_end": WINDOW_END_UTC,
        "kickoff_utc": KICKOFF_UTC,
        "done": done,
        "next": next_steps,
    }
    STATUS_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    log_progress("STATUS", f"{status} {pct}% — {current}", payload)
    return payload
