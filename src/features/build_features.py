"""Feature factory for match-level Pred_sys_sKy rows."""

from __future__ import annotations

from typing import Any

import numpy as np

from src.beacons.beacon_set import prior_mixture
from src.markets.devig import american_to_prob, devig_multiplicative

FEATURE_COLUMNS = [
    "elo_a",
    "elo_b",
    "elo_gap",
    "elo_gap_norm",
    "fifa_pts_a",
    "fifa_pts_b",
    "ga_a",
    "ga_b",
    "gf_a",
    "gf_b",
    "unbeaten_streak_a",
    "is_defending_champ_b",
    "public_ticket_b",
    "public_money_b",
    "market_p_lift_a",
    "market_p_lift_b",
    "market_p_90_a",
    "market_p_90_d",
    "market_p_90_b",
    "star_age_b",
    "goals_conceded_path_a",
    "beacon_prior_control",
    "beacon_prior_clutch",
    "flag_defending_champ_clutch",
    "flag_low_ga_control",
    "flag_public_skew_underdog",
    "flag_format_48",
]


def build_match_features(snap: dict[str, Any]) -> dict[str, float]:
    """Build model features from a live/historical snapshot dict."""
    teams = snap["teams"]
    a = teams["a"]
    b = teams["b"]
    market = snap["market"]
    public = snap.get("public", {})

    # Lift-cup American odds
    lift_a = american_to_prob(market["lift_american"]["a"])
    lift_b = american_to_prob(market["lift_american"]["b"])
    lift_devig = devig_multiplicative([lift_a, lift_b])

    # 90' three-way
    m90 = market["ml_90_american"]
    p90_raw = [
        american_to_prob(m90["a"]),
        american_to_prob(m90["draw"]),
        american_to_prob(m90["b"]),
    ]
    p90 = devig_multiplicative(p90_raw)

    elo_a = float(a["elo"])
    elo_b = float(b["elo"])
    elo_gap = elo_a - elo_b

    ctx = {
        "year": int(snap.get("year", 2026)),
        "elo_gap": abs(elo_gap),
        "public_ticket_underdog": float(public.get("ticket_share_b", 0.6)),
        "team_b_defending_champ": bool(b.get("defending_champ", False)),
        "team_a_ga": int(a.get("tournament_ga", 1)),
    }
    beac = prior_mixture(ctx)

    feats = {
        "elo_a": elo_a,
        "elo_b": elo_b,
        "elo_gap": elo_gap,
        "elo_gap_norm": elo_gap / 400.0,
        "fifa_pts_a": float(a.get("fifa_pts", 1965.0)),
        "fifa_pts_b": float(b.get("fifa_pts", 1970.0)),
        "ga_a": float(a.get("tournament_ga", 1)),
        "ga_b": float(b.get("tournament_ga", 6)),
        "gf_a": float(a.get("tournament_gf", 13)),
        "gf_b": float(b.get("tournament_gf", 14)),
        "unbeaten_streak_a": float(a.get("unbeaten_streak", 37)),
        "is_defending_champ_b": 1.0 if b.get("defending_champ") else 0.0,
        "public_ticket_b": float(public.get("ticket_share_b", 0.60)),
        "public_money_b": float(public.get("money_share_b", 0.54)),
        "market_p_lift_a": lift_devig[0],
        "market_p_lift_b": lift_devig[1],
        "market_p_90_a": p90[0],
        "market_p_90_d": p90[1],
        "market_p_90_b": p90[2],
        "star_age_b": float(b.get("star_age", 39)),
        "goals_conceded_path_a": float(a.get("tournament_ga", 1)),
        "beacon_prior_control": beac["p_lift_a_beacon"],
        "beacon_prior_clutch": beac["p_lift_b_beacon"],
        "flag_defending_champ_clutch": beac["flag_defending_champ_clutch"],
        "flag_low_ga_control": beac["flag_low_ga_control"],
        "flag_public_skew_underdog": beac["flag_public_skew_underdog"],
        "flag_format_48": beac["flag_format_48"],
    }
    return feats


def features_vector(feats: dict[str, float]) -> np.ndarray:
    return np.array([feats[c] for c in FEATURE_COLUMNS], dtype=float)
