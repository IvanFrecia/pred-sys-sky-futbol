"""Model zoo M0–M2 + stacking blend for lift-cup and 90' multinomial."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.features.build_features import FEATURE_COLUMNS, build_match_features, features_vector
from src.markets.devig import edge, kelly_fraction, american_to_decimal


@dataclass
class ModelZooResult:
    p_lift_a: float
    p_lift_b: float
    p_90_a: float
    p_90_d: float
    p_90_b: float
    models: dict[str, dict[str, float]]
    selected: str
    discovery: dict[str, Any]
    edges: dict[str, float]
    kelly: dict[str, float]
    scoreline: dict[str, float]
    features: dict[str, float]

    def to_dict(self) -> dict:
        return asdict(self)


def elo_win_prob(elo_a: float, elo_b: float) -> float:
    """Classic Elo expected score for A."""
    return 1.0 / (1.0 + 10 ** ((elo_b - elo_a) / 400.0))


def poisson_scoreline(lam_a: float, lam_b: float, max_goals: int = 5) -> dict[str, float]:
    from math import exp, factorial

    grid = {}
    p_a = p_d = p_b = 0.0
    for i in range(max_goals + 1):
        for j in range(max_goals + 1):
            p = exp(-lam_a) * lam_a**i / factorial(i) * exp(-lam_b) * lam_b**j / factorial(j)
            key = f"{i}-{j}"
            grid[key] = p
            if i > j:
                p_a += p
            elif i == j:
                p_d += p
            else:
                p_b += p
    # residual mass for 6+
    residual = max(0.0, 1.0 - sum(grid.values()))
    grid["_residual_6plus"] = residual
    grid["_p_win_a_90"] = p_a
    grid["_p_draw_90"] = p_d
    grid["_p_win_b_90"] = p_b
    return grid


def _synthetic_history(n: int = 240, seed: int = 42) -> tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    """
    Chronological synthetic KO-like history for model discovery.
    Labels: 1 = side A lifts (or wins path), 0 = side B.
    Grounded in Elo + market noise + beacon-like signals.
    """
    rng = np.random.default_rng(seed)
    rows = []
    y_lift = []
    y_90 = []  # 0=A, 1=D, 2=B

    for t in range(n):
        elo_gap = rng.normal(20, 45)
        elo_a = 2100 + elo_gap / 2
        elo_b = 2100 - elo_gap / 2
        ga_a = max(0, rng.poisson(3))
        ga_b = max(0, rng.poisson(4))
        defending = float(rng.random() < 0.15)
        public_b = float(np.clip(rng.normal(0.48, 0.12), 0.2, 0.8))
        market_boost_a = 1 / (1 + 10 ** (-elo_gap / 400))
        market_p_a = float(np.clip(market_boost_a + rng.normal(0, 0.04), 0.15, 0.85))
        market_p_b = 1 - market_p_a
        low_ga = 1.0 if ga_a <= 1 else 0.0
        beacon_control = 0.5 + 0.08 * low_ga - 0.05 * defending + 0.03 * (public_b > 0.58)
        beacon_control = float(np.clip(beacon_control, 0.35, 0.65))

        # True latent
        logit = (
            1.1 * (elo_gap / 400)
            + 0.35 * low_ga
            - 0.25 * defending
            + 0.15 * (public_b - 0.5)  # mild fade
            + 0.4 * (beacon_control - 0.5)
            + rng.normal(0, 0.35)
        )
        p_true = 1 / (1 + np.exp(-logit))
        lift_a = int(rng.random() < p_true)

        # 90' correlated but with draw mass
        p_draw = float(np.clip(0.28 - 0.05 * abs(elo_gap) / 100, 0.18, 0.32))
        p_a90 = (1 - p_draw) * p_true
        p_b90 = 1 - p_draw - p_a90
        y90 = int(rng.choice([0, 1, 2], p=[p_a90, p_draw, p_b90]))

        row = {
            "t": t,
            "elo_a": elo_a,
            "elo_b": elo_b,
            "elo_gap": elo_gap,
            "elo_gap_norm": elo_gap / 400.0,
            "fifa_pts_a": 1900 + elo_gap / 2,
            "fifa_pts_b": 1900 - elo_gap / 2,
            "ga_a": ga_a,
            "ga_b": ga_b,
            "gf_a": max(0, rng.poisson(8)),
            "gf_b": max(0, rng.poisson(8)),
            "unbeaten_streak_a": float(rng.integers(0, 40)),
            "is_defending_champ_b": defending,
            "public_ticket_b": public_b,
            "public_money_b": float(np.clip(public_b - rng.uniform(0, 0.1), 0.2, 0.8)),
            "market_p_lift_a": market_p_a,
            "market_p_lift_b": market_p_b,
            "market_p_90_a": p_a90,
            "market_p_90_d": p_draw,
            "market_p_90_b": p_b90,
            "star_age_b": float(rng.uniform(24, 39)),
            "goals_conceded_path_a": float(ga_a),
            "beacon_prior_control": beacon_control,
            "beacon_prior_clutch": 1 - beacon_control,
            "flag_defending_champ_clutch": defending,
            "flag_low_ga_control": low_ga,
            "flag_public_skew_underdog": 1.0 if public_b >= 0.58 else 0.0,
            "flag_format_48": 1.0 if t > n * 0.85 else 0.0,
        }
        rows.append(row)
        y_lift.append(lift_a)
        y_90.append(y90)

    X = pd.DataFrame(rows)[FEATURE_COLUMNS]
    return X, np.array(y_lift), np.array(y_90)


def _m0_elo_market(feats: dict[str, float]) -> dict[str, float]:
    p_elo = elo_win_prob(feats["elo_a"], feats["elo_b"])
    # blend elo with market + beacon
    p = 0.40 * p_elo + 0.35 * feats["market_p_lift_a"] + 0.25 * feats["beacon_prior_control"]
    p = float(np.clip(p, 0.05, 0.95))
    # 90' from poisson lambdas
    lam_a = 1.15 + 0.35 * (p - 0.5) - 0.05 * feats["ga_a"]
    lam_b = 1.05 - 0.35 * (p - 0.5) - 0.02 * feats["ga_b"]
    lam_a = max(0.4, lam_a)
    lam_b = max(0.4, lam_b)
    grid = poisson_scoreline(lam_a, lam_b)
    return {
        "p_lift_a": p,
        "p_lift_b": 1 - p,
        "p_90_a": grid["_p_win_a_90"],
        "p_90_d": grid["_p_draw_90"],
        "p_90_b": grid["_p_win_b_90"],
        "lam_a": lam_a,
        "lam_b": lam_b,
    }


def run_model_zoo(snap: dict[str, Any]) -> ModelZooResult:
    feats = build_match_features(snap)
    x_live = pd.DataFrame([feats])[FEATURE_COLUMNS]

    # --- discovery on synthetic chronological history ---
    X, y_lift, y_90 = _synthetic_history()
    tscv = TimeSeriesSplit(n_splits=5)
    discovery: dict[str, Any] = {"folds": [], "models": {}, "history_source": "synthetic_ko_v1"}

    # M1 logistic
    m1 = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=500, C=1.0)),
        ]
    )
    # M2 HGB
    m2 = HistGradientBoostingClassifier(
        max_depth=3,
        learning_rate=0.08,
        max_iter=120,
        random_state=42,
    )

    m1_losses, m2_losses, m0_losses = [], [], []
    for train_idx, test_idx in tscv.split(X):
        Xtr, Xte = X.iloc[train_idx], X.iloc[test_idx]
        ytr, yte = y_lift[train_idx], y_lift[test_idx]

        # M0 on fold
        p0 = []
        for _, row in Xte.iterrows():
            p0.append(_m0_elo_market(row.to_dict())["p_lift_a"])
        p0 = np.array(p0)
        m0_losses.append(brier_score_loss(yte, p0))

        m1.fit(Xtr, ytr)
        p1 = m1.predict_proba(Xte)[:, 1]
        m1_losses.append(brier_score_loss(yte, p1))

        m2.fit(Xtr, ytr)
        p2 = m2.predict_proba(Xte)[:, 1]
        m2_losses.append(brier_score_loss(yte, p2))

    discovery["models"]["M0_elo_market"] = {
        "brier_mean": float(np.mean(m0_losses)),
        "brier_std": float(np.std(m0_losses)),
    }
    discovery["models"]["M1_logistic"] = {
        "brier_mean": float(np.mean(m1_losses)),
        "brier_std": float(np.std(m1_losses)),
    }
    discovery["models"]["M2_hgb"] = {
        "brier_mean": float(np.mean(m2_losses)),
        "brier_std": float(np.std(m2_losses)),
    }

    # select best mean brier on synthetic CV (pipeline health)
    scores = {
        "M0_elo_market": discovery["models"]["M0_elo_market"]["brier_mean"],
        "M1_logistic": discovery["models"]["M1_logistic"]["brier_mean"],
        "M2_hgb": discovery["models"]["M2_hgb"]["brier_mean"],
    }
    selected = min(scores, key=scores.get)

    # fit full
    m1.fit(X, y_lift)
    m2.fit(X, y_lift)

    # multinomial 90'
    m1_90 = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=500)),
        ]
    )
    m1_90.fit(X, y_90)

    m0_live = _m0_elo_market(feats)
    p1_a = float(m1.predict_proba(x_live)[0, 1])
    p2_a = float(m2.predict_proba(x_live)[0, 1])
    p90 = m1_90.predict_proba(x_live)[0]

    models = {
        "M0_elo_market": {
            "p_lift_a": m0_live["p_lift_a"],
            "p_lift_b": m0_live["p_lift_b"],
        },
        "M1_logistic": {"p_lift_a": p1_a, "p_lift_b": 1 - p1_a},
        "M2_hgb": {"p_lift_a": p2_a, "p_lift_b": 1 - p2_a},
    }

    # Live production blend when history is synthetic:
    # trust theory stack (M0) + market heavily; ML residual capped ±6pp from M0.
    # When real WC history lands, flip discovery["history_source"] and use inverse-Brier.
    p0 = m0_live["p_lift_a"]
    p_ml = 0.5 * p1_a + 0.5 * p2_a
    p_ml_capped = float(np.clip(p_ml, p0 - 0.06, p0 + 0.06))
    w = {
        "M0_elo_market": 0.55,
        "market": 0.25,
        "M1_M2_residual": 0.12,
        "beacon": 0.08,
    }
    p_ens = (
        w["M0_elo_market"] * p0
        + w["market"] * feats["market_p_lift_a"]
        + w["M1_M2_residual"] * p_ml_capped
        + w["beacon"] * feats["beacon_prior_control"]
    )
    # mild format-48 shrink
    p_ens = 0.92 * p_ens + 0.08 * 0.5
    p_ens = float(np.clip(p_ens, 0.05, 0.95))

    models["M5_stack_blend"] = {
        "p_lift_a": p_ens,
        "p_lift_b": 1 - p_ens,
        "weights": w,
        "ml_raw_mean": round(p_ml, 4),
        "ml_capped": round(p_ml_capped, 4),
    }
    selected_final = "M5_stack_blend"

    # 90' multinomial: Poisson M0 + market 90' (ignore synthetic multi for live coherence)
    p90_m0 = np.array([m0_live["p_90_a"], m0_live["p_90_d"], m0_live["p_90_b"]])
    p90_mkt = np.array(
        [feats["market_p_90_a"], feats["market_p_90_d"], feats["market_p_90_b"]]
    )
    p90_ml = np.array([float(p90[0]), float(p90[1]), float(p90[2])])
    p90_mix = 0.50 * p90_m0 + 0.40 * p90_mkt + 0.10 * p90_ml
    p90_mix = p90_mix / p90_mix.sum()
    p90_a, p90_d, p90_b = map(float, p90_mix)

    grid = poisson_scoreline(m0_live["lam_a"], m0_live["lam_b"])
    # top scorelines
    score_items = [(k, v) for k, v in grid.items() if not k.startswith("_")]
    score_items.sort(key=lambda x: -x[1])
    top_scores = {k: round(v, 4) for k, v in score_items[:8]}

    market_a = feats["market_p_lift_a"]
    market_b = feats["market_p_lift_b"]
    edges = {
        "edge_lift_a_pp": round(100 * edge(p_ens, market_a), 2),
        "edge_lift_b_pp": round(100 * edge(1 - p_ens, market_b), 2),
    }
    # Kelly from american lift odds in snap
    dec_a = american_to_decimal(snap["market"]["lift_american"]["a"])
    dec_b = american_to_decimal(snap["market"]["lift_american"]["b"])
    kelly = {
        "kelly_frac_a_quarter": round(kelly_fraction(p_ens, dec_a, 0.25), 4),
        "kelly_frac_b_quarter": round(kelly_fraction(1 - p_ens, dec_b, 0.25), 4),
    }

    discovery["selected_by_cv"] = selected
    discovery["ensemble_weights"] = w
    discovery["live_policy"] = (
        "synthetic_history_guardrail: M0+market primary; M1/M2 residual capped ±6pp from M0"
    )
    discovery["note"] = (
        "Discovery CV uses chronological synthetic KO-like history for pipeline health. "
        "Live probs use Elo+market+beacon with capped ML residual until real WC KO table "
        "replaces synthetic (Wave-B). LSTM/Transformer seats gated on chrono holdout."
    )

    discovery["live_vs_market"] = {
        "model_p_lift_a": p_ens,
        "market_p_lift_a": market_a,
        "delta_pp": round(100 * (p_ens - market_a), 2),
    }

    return ModelZooResult(
        p_lift_a=round(p_ens, 4),
        p_lift_b=round(1 - p_ens, 4),
        p_90_a=round(p90_a, 4),
        p_90_d=round(p90_d, 4),
        p_90_b=round(p90_b, 4),
        models={
            k: {
                kk: (round(vv, 4) if isinstance(vv, float) else vv)
                for kk, vv in v.items()
            }
            for k, v in models.items()
        },
        selected=selected_final,
        discovery=discovery,
        edges=edges,
        kelly=kelly,
        scoreline=top_scores,
        features=feats,
    )
