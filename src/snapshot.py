"""Wave-0 live snapshot writer for timestamped Pred_sys_sKy state."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.progress import utc_now_iso, log_progress, ROOT
from src.players.roster import build_player_layer, player_layer_to_features

SNAP_DIR = ROOT / "snapshots"


def default_live_snapshot() -> dict[str, Any]:
    """
    Curated live snapshot for WC2026 Final — Spain vs Argentina.
    Sources: EloRatings, FIFA site paths, market reports (Athletic/DK/FanDuel/Caesars/FOX public splits).
    Re-pull at T-6h / T-1h / kickoff to refresh odds.
    Includes full player-layer: pitch forecast × marketing pressure × revenue exposure.
    """
    player_layer = build_player_layer()
    return {
        "schema_version": "1.1",
        "system": "Pred_sys_sKy",
        "ts_utc": utc_now_iso(),
        "year": 2026,
        "tournament": "FIFA World Cup 2026",
        "match_id": "WC2026-M104-FINAL",
        "stage": "Final",
        "kickoff_utc": "2026-07-19T19:00:00Z",
        "kickoff_local_et": "2026-07-19 15:00 ET",
        "venue": {
            "name": "MetLife Stadium / New York New Jersey Stadium",
            "city": "East Rutherford, NJ",
            "neutral": True,
            "hosts": ["USA", "Canada", "Mexico"],
        },
        "referee": "Slavko Vinčić (SVN)",
        "teams": {
            "a": {
                "code": "ESP",
                "name": "Spain",
                "elo": 2232,
                "elo_rank": 1,
                "fifa_pts": 1965.61,
                "fifa_rank_band": 2,
                "defending_champ": False,
                "tournament_gf": 13,
                "tournament_ga": 1,
                "unbeaten_streak": 37,
                "notes": "Control/possession; elite defensive path; European champions",
                "path": ["Group", "R32", "R16", "QF", "SF: ESP 2-0 FRA"],
            },
            "b": {
                "code": "ARG",
                "name": "Argentina",
                "elo": 2200,
                "elo_rank": 2,
                "fifa_pts": 1970.37,
                "fifa_rank_band": 1,
                "defending_champ": True,
                "tournament_gf": 14,
                "tournament_ga": 6,
                "star_age": 39,
                "star_name": "Lionel Messi",
                "star_goals": 8,
                "star_assists": 4,
                "notes": "Defending champions; knockout clutch; public favorite",
                "path": ["Group", "R32", "R16", "QF: ARG 3-1 SUI", "SF: ARG 2-1 ENG"],
            },
        },
        "recent_results": {
            "semi_finals": [
                {"match": "ESP vs FRA", "score": "2-0", "winner": "ESP"},
                {"match": "ENG vs ARG", "score": "1-2", "winner": "ARG"},
            ],
            "bronze": {"match": "FRA vs ENG", "score": "4-6", "winner": "ENG"},
        },
        "market": {
            "as_of_note": "Composite of reported lines 18-19 Jul 2026; refresh before kickoff",
            "lift_american": {
                "a": -165,  # Spain lift cup mid of reported -178/-156/-154 band
                "b": +140,  # Argentina mid of +125/+136/+154
            },
            "ml_90_american": {
                "a": +128,  # Spain 90'
                "draw": +200,
                "b": +255,  # Argentina 90'
            },
            "totals": {
                "line": 2.5,
                "under_american": -150,
                "over_american": +120,
            },
            "sources": [
                "The Athletic / Kalshi (~59% Spain lift)",
                "DraftKings / FanDuel / Caesars reported bands",
                "FOX public ticket splits",
            ],
        },
        "public": {
            "ticket_share_b": 0.60,  # Argentina tickets heavy
            "money_share_b": 0.54,
            "ticket_share_a": 0.33,
            "money_share_a": 0.34,
            "ticket_share_draw": 0.07,
            "note": "Public leaning Argentina narrative; books favor Spain",
        },
        "power": {
            "attack_messi": 8.62,
            "defense_rodri": 8.03,
            "spain_xg_against_approx": 1.8,
        },
        "beacons_active": [
            "B_WC2022_FINAL",
            "B_WC_REPEAT",
            "B_ELO_GAP_FINAL",
            "B_PUBLIC_VS_BOOK",
            "B_AGE_STAR",
            "B_DEF_WALL",
            "B_FORMAT_48",
            "B_HOST_NA",
        ],
        "financial_context": {
            "prize_note": "Winner vs runner-up step on FIFA prize ladder (refresh official table)",
            "host_final_dma": "New York-New Jersey",
            "brand_poles": {
                "spain": "collective dynasty / kit control narrative",
                "argentina": "Messi fairytale / defending champion residual",
            },
            "media": "Global final peak inventory; streaming + linear",
        },
        "data_quality": {
            "elo": "high — eloratings.net ~18 Jul 2026",
            "odds": "medium — composite multi-book; re-snapshot required",
            "xG": "medium — media-reported path stats",
            "public_splits": "medium — single-book reports",
            "players": "medium — projected XI + media power ranks; not official lineup sheet",
            "revenue_indices": "analytical 0–100 scores — not audited sponsor $ figures",
        },
        "players": player_layer,
        "player_features": player_layer_to_features(player_layer),
    }


def write_snapshot(snap: dict[str, Any] | None = None) -> Path:
    SNAP_DIR.mkdir(parents=True, exist_ok=True)
    snap = snap or default_live_snapshot()
    snap["ts_utc"] = utc_now_iso()
    ts = snap["ts_utc"].replace(":", "").replace("-", "")
    path = SNAP_DIR / f"live_{ts}.json"
    path.write_text(json.dumps(snap, indent=2), encoding="utf-8")
    # also write latest pointer
    latest = SNAP_DIR / "latest.json"
    latest.write_text(json.dumps(snap, indent=2), encoding="utf-8")
    log_progress("WAVE0", f"Snapshot written {path.name}", {"path": str(path)})
    return path


def load_latest() -> dict[str, Any]:
    latest = SNAP_DIR / "latest.json"
    if not latest.exists():
        write_snapshot()
    return json.loads(latest.read_text(encoding="utf-8"))
