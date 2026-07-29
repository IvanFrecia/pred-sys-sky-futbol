"""Historical beacon points for Pred_sys_sKy forecasting."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any


@dataclass(frozen=True)
class Beacon:
    id: str
    description: str
    year: int
    # Empirical prior mass on "favorite-style control" vs "champion clutch" poles
    p_control_side: float  # Spain-analog
    p_clutch_side: float  # Argentina-analog / defending champ
    weight_base: float
    tags: tuple[str, ...]


BEACONS: list[Beacon] = [
    Beacon(
        "B_WC2022_FINAL",
        "Argentina beat France on pens (defending-champ path seed for 2026)",
        2022,
        p_control_side=0.42,
        p_clutch_side=0.58,
        weight_base=1.4,
        tags=("final", "pens", "defending_champ_later"),
    ),
    Beacon(
        "B_WC2010_ESP",
        "Spain last title — possession/control dynasty",
        2010,
        p_control_side=0.62,
        p_clutch_side=0.38,
        weight_base=1.0,
        tags=("final", "control", "spain"),
    ),
    Beacon(
        "B_WC_REPEAT",
        "Consecutive WC titles rare (Brazil 1958-62 last)",
        1962,
        p_control_side=0.55,
        p_clutch_side=0.45,
        weight_base=0.9,
        tags=("repeat_title_prior",),
    ),
    Beacon(
        "B_ELO_GAP_FINAL",
        "Finals with small Elo gap (~20-40) are near coin-flip + draw mass",
        0,
        p_control_side=0.53,
        p_clutch_side=0.47,
        weight_base=1.2,
        tags=("elo_gap", "final"),
    ),
    Beacon(
        "B_PUBLIC_VS_BOOK",
        "When public tickets skew underdog in finals, book still wins more often",
        0,
        p_control_side=0.56,
        p_clutch_side=0.44,
        weight_base=0.8,
        tags=("market", "public_fade"),
    ),
    Beacon(
        "B_AGE_STAR",
        "Finals with 35+ superstar minutes — elevated late-goal / pens residual",
        0,
        p_control_side=0.48,
        p_clutch_side=0.52,
        weight_base=0.7,
        tags=("star", "messi_class"),
    ),
    Beacon(
        "B_DEF_WALL",
        "Finalists with ≤1 goal conceded to final — lower totals, control edge",
        0,
        p_control_side=0.60,
        p_clutch_side=0.40,
        weight_base=1.1,
        tags=("defense", "spain_path"),
    ),
    Beacon(
        "B_FORMAT_48",
        "First 48-team WC — inflate uncertainty / shrink extreme probs",
        2026,
        p_control_side=0.50,
        p_clutch_side=0.50,
        weight_base=0.6,
        tags=("format_shock",),
    ),
    Beacon(
        "B_HOST_NA",
        "Tri-host NA final in NJ — near-neutral venue residual",
        2026,
        p_control_side=0.50,
        p_clutch_side=0.50,
        weight_base=0.4,
        tags=("venue",),
    ),
]


def _distance(b: Beacon, ctx: dict[str, Any], tau: float = 12.0) -> float:
    """Simple beacon distance in feature space."""
    year = int(ctx.get("year", 2026))
    year_dist = abs(year - b.year) / 10.0 if b.year else 1.0
    elo_gap = float(ctx.get("elo_gap", 30.0))
    elo_dist = abs(elo_gap - 30.0) / 50.0 if "elo_gap" in b.tags or b.id == "B_ELO_GAP_FINAL" else 0.5
    public_skew = abs(float(ctx.get("public_ticket_underdog", 0.6)) - 0.6)
    pub_dist = public_skew if "public_fade" in b.tags else 0.3
    return year_dist + elo_dist + pub_dist


def beacon_features(ctx: dict[str, Any]) -> dict[str, float]:
    """Distance-weighted beacon features for tabular models."""
    feats: dict[str, float] = {}
    weights = []
    control = []
    clutch = []
    for b in BEACONS:
        d = _distance(b, ctx)
        w = b.weight_base * math.exp(-d / 12.0)
        feats[f"beacon_w_{b.id}"] = round(w, 6)
        weights.append(w)
        control.append(b.p_control_side * w)
        clutch.append(b.p_clutch_side * w)
    s = sum(weights) or 1.0
    feats["beacon_prior_control"] = sum(control) / s
    feats["beacon_prior_clutch"] = sum(clutch) / s
    feats["beacon_n"] = float(len(BEACONS))
    # Active flags from live context
    feats["flag_defending_champ_clutch"] = 1.0 if ctx.get("team_b_defending_champ") else 0.0
    feats["flag_low_ga_control"] = 1.0 if ctx.get("team_a_ga", 99) <= 1 else 0.0
    feats["flag_public_skew_underdog"] = 1.0 if float(ctx.get("public_ticket_underdog", 0.5)) >= 0.58 else 0.0
    feats["flag_format_48"] = 1.0
    return feats


def prior_mixture(ctx: dict[str, Any]) -> dict[str, float]:
    """Return blended beacon prior on lift probabilities (control=A, clutch=B)."""
    feats = beacon_features(ctx)
    p_a = feats["beacon_prior_control"]
    p_b = feats["beacon_prior_clutch"]
    # renormalize
    t = p_a + p_b
    return {"p_lift_a_beacon": p_a / t, "p_lift_b_beacon": p_b / t, **feats}
