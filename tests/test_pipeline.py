"""Smoke tests for Pred_sys_sKy pipeline."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.markets.devig import american_to_prob, devig_multiplicative, edge
from src.snapshot import default_live_snapshot, write_snapshot
from src.features.build_features import build_match_features, FEATURE_COLUMNS
from src.models.ensemble import run_model_zoo, elo_win_prob
from src.report.generate import generate_report


def test_devig_sums_to_one():
    raw = [american_to_prob(-165), american_to_prob(140)]
    d = devig_multiplicative(raw)
    assert abs(sum(d) - 1.0) < 1e-9


def test_elo_favorite():
    assert elo_win_prob(2232, 2200) > 0.5


def test_features_complete():
    snap = default_live_snapshot()
    feats = build_match_features(snap)
    for c in FEATURE_COLUMNS:
        assert c in feats


def test_model_zoo_probs():
    snap = default_live_snapshot()
    r = run_model_zoo(snap)
    assert abs(r.p_lift_a + r.p_lift_b - 1.0) < 1e-6
    assert abs(r.p_90_a + r.p_90_d + r.p_90_b - 1.0) < 1e-3
    assert 0.05 < r.p_lift_a < 0.95
    # Spain is Elo+market favorite in live snap → lift p should favor A
    assert r.p_lift_a > 0.50


def test_report_writes(tmp_path=None):
    write_snapshot()
    path = generate_report()
    assert path.exists()
    text = path.read_text(encoding="utf-8")
    assert "§A" in text and "§F" in text and "Pred_sys_sKy" in text


def test_edge_sign():
    assert edge(0.6, 0.55) > 0


def test_player_layer():
    from src.players.roster import build_player_layer, player_layer_to_features, revenue_scenarios

    layer = build_player_layer()
    assert len(layer["players"]["ESP"]) >= 11
    assert len(layer["players"]["ARG"]) >= 11
    messi = next(p for p in layer["players"]["ARG"] if "Messi" in p["name"])
    yamal = next(p for p in layer["players"]["ESP"] if "Yamal" in p["name"])
    assert messi["marketing_pressure"] >= yamal["marketing_pressure"]
    assert messi["revenue_exposure"] == 100
    feats = player_layer_to_features(layer)
    assert "xi_mkt_arg" in feats
    scen = revenue_scenarios(layer, 0.55)
    assert scen["expected_brand_lift_index_esp"] > 0
    assert "players" in default_live_snapshot()
