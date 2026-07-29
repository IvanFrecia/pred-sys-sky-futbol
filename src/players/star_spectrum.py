"""
Star-player pressure spectrum weighted in $ floats.

Layers:
  1. MV anchors — transfer/market value + annual brand $ (historical + live)
  2. Pressure spectrum s ∈ [0,1] continuous (not binary hype)
  3. $ weights — pressure_mass_usd, result_elasticity_usd, at_risk_usd
  4. Individual vs rival individual matchups
  5. Team vs team commercial pressure stack
  6. Historical MV-player alignment (WC finals / Ballon d'Or / brand spikes)

Figures are analytical estimates aligned to public reporting bands (Forbes/Sportico/
Transfermarkt/CIES-class) — not audited books. Currency: USD millions (float).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import math

from src.players.roster import build_player_layer


# ---------------------------------------------------------------------------
# Historical MV / commercial anchors (reference priors for alignment)
# ---------------------------------------------------------------------------

HISTORICAL_MV_ANCHORS: list[dict[str, Any]] = [
    {
        "id": "H_MESSI_WC2022",
        "player": "Lionel Messi",
        "event": "WC2022 Final + tournament",
        "year": 2022,
        "role": "Final MVP / champion",
        "brand_spike_usd_m": 12.0,  # short-window commercial uplift band (est.)
        "career_brand_usd_m_yr": 70.0,
        "transfer_mv_usd_m": None,  # late career N/A
        "pressure_spectrum": 0.98,
        "outcome": "win_pens",
        "notes": "Peak narrative half-life; global kit/search spike template",
    },
    {
        "id": "H_MBAPPE_WC2022",
        "player": "Kylian Mbappé",
        "event": "WC2022 Final hat-trick (loss)",
        "year": 2022,
        "role": "Final scorer / runner-up",
        "brand_spike_usd_m": 8.0,
        "career_brand_usd_m_yr": 45.0,
        "transfer_mv_usd_m": 180.0,
        "pressure_spectrum": 0.92,
        "outcome": "loss_pens",
        "notes": "Individual brilliance can spike brand even without trophy",
    },
    {
        "id": "H_ZIDANE_WC2006",
        "player": "Zinedine Zidane",
        "event": "WC2006 Final",
        "year": 2006,
        "role": "Icon farewell",
        "brand_spike_usd_m": 5.0,
        "career_brand_usd_m_yr": 25.0,
        "transfer_mv_usd_m": None,
        "pressure_spectrum": 0.95,
        "outcome": "loss_pens",
        "notes": "Farewell final pressure spectrum extreme; mixed brand residual",
    },
    {
        "id": "H_RONALDO_WC2002",
        "player": "Ronaldo Nazário",
        "event": "WC2002 Final",
        "year": 2002,
        "role": "Golden Boot + champion",
        "brand_spike_usd_m": 7.0,
        "career_brand_usd_m_yr": 20.0,
        "transfer_mv_usd_m": 45.0,
        "pressure_spectrum": 0.90,
        "outcome": "win",
        "notes": "Redemption narrative → commercial second peak",
    },
    {
        "id": "H_INIETA_WC2010",
        "player": "Andrés Iniesta",
        "event": "WC2010 Final winner",
        "year": 2010,
        "role": "Decider / Spain collective",
        "brand_spike_usd_m": 4.0,
        "career_brand_usd_m_yr": 12.0,
        "transfer_mv_usd_m": 50.0,
        "pressure_spectrum": 0.70,
        "outcome": "win_et",
        "notes": "Collective-era star: lower personal pressure, high clutch $",
    },
    {
        "id": "H_MARADONA_WC1986",
        "player": "Diego Maradona",
        "event": "WC1986 champion",
        "year": 1986,
        "role": "Tournament MVP archetype",
        "brand_spike_usd_m": 3.0,  # era-adjusted low $ high cultural
        "career_brand_usd_m_yr": 8.0,
        "transfer_mv_usd_m": None,
        "pressure_spectrum": 0.99,
        "outcome": "win",
        "notes": "Cultural MV max; modern $ non-comparable — spectrum anchor only",
    },
    {
        "id": "H_RODRI_BDOR2024",
        "player": "Rodri",
        "event": "Ballon d'Or 2024 cycle + Euro",
        "year": 2024,
        "role": "Control midfielder MV",
        "brand_spike_usd_m": 3.5,
        "career_brand_usd_m_yr": 15.0,
        "transfer_mv_usd_m": 110.0,
        "pressure_spectrum": 0.55,
        "outcome": "trophy_cycle",
        "notes": "Low-hype high-value template for Spain captain path",
    },
]


# Live MV / brand book for finalists (USD millions, float)
# Sources aligned: Forbes/Sportico bands Messi; CIES/TM Yamal; public bands others.
LIVE_MV_BOOK: dict[str, dict[str, Any]] = {
    "ARG-RW-MESSI": {
        "name": "Lionel Messi",
        "transfer_mv_usd_m": 25.0,  # age-adjusted residual TM-class
        "brand_annual_usd_m": 70.0,  # Sportico-class off-field band
        "earnings_annual_usd_m": 135.0,  # Forbes-class total earnings band
        "career_earnings_usd_m": 1800.0,
        "net_worth_usd_m": 1100.0,
        "cies_or_tm_rank": None,
        "ballon_dor_context": "multi-winner; 2026 race narrative active",
        "historical_align": ["H_MESSI_WC2022", "H_MARADONA_WC1986", "H_ZIDANE_WC2006"],
        "final_result_elasticity": 0.85,  # share of short-window brand tied to result
        "final_spike_base_usd_m": 18.0,  # expected 0–90d commercial uplift if decisive
        "final_spike_loss_usd_m": 6.0,
    },
    "ESP-RW-YAMAL": {
        "name": "Lamine Yamal",
        "transfer_mv_usd_m": 370.0,  # ~€343–358m CIES-class → ~$370m float band
        "brand_annual_usd_m": 12.0,  # rising; Adidas multi-year amortized ~3–6 + others
        "earnings_annual_usd_m": 24.0,  # salary+sponsors band
        "career_earnings_usd_m": 40.0,
        "net_worth_usd_m": 15.0,
        "cies_or_tm_rank": 1,
        "ballon_dor_context": "top-3 race; heir narrative vs Messi final",
        "historical_align": ["H_MBAPPE_WC2022", "H_RONALDO_WC2002"],
        "final_result_elasticity": 0.75,
        "final_spike_base_usd_m": 14.0,
        "final_spike_loss_usd_m": 4.0,
    },
    "ESP-DM-RODRI": {
        "name": "Rodri",
        "transfer_mv_usd_m": 100.0,
        "brand_annual_usd_m": 12.0,
        "earnings_annual_usd_m": 28.0,
        "career_earnings_usd_m": 120.0,
        "net_worth_usd_m": 80.0,
        "cies_or_tm_rank": 15,
        "ballon_dor_context": "prior winner; control MVP path",
        "historical_align": ["H_RODRI_BDOR2024", "H_INIETA_WC2010"],
        "final_result_elasticity": 0.55,
        "final_spike_base_usd_m": 6.0,
        "final_spike_loss_usd_m": 2.0,
    },
    "ARG-GK-MARTINEZ": {
        "name": "Emiliano Martínez",
        "transfer_mv_usd_m": 18.0,
        "brand_annual_usd_m": 8.0,
        "earnings_annual_usd_m": 12.0,
        "career_earnings_usd_m": 45.0,
        "net_worth_usd_m": 30.0,
        "cies_or_tm_rank": None,
        "ballon_dor_context": "GK brand outlier (pens persona)",
        "historical_align": ["H_MESSI_WC2022"],
        "final_result_elasticity": 0.65,
        "final_spike_base_usd_m": 5.0,
        "final_spike_loss_usd_m": 1.5,
    },
    "ARG-ST-LAUTARO": {
        "name": "Lautaro Martínez",
        "transfer_mv_usd_m": 95.0,
        "brand_annual_usd_m": 10.0,
        "earnings_annual_usd_m": 22.0,
        "career_earnings_usd_m": 80.0,
        "net_worth_usd_m": 50.0,
        "cies_or_tm_rank": 25,
        "ballon_dor_context": "finisher under Messi service",
        "historical_align": ["H_RONALDO_WC2002"],
        "final_result_elasticity": 0.60,
        "final_spike_base_usd_m": 5.5,
        "final_spike_loss_usd_m": 1.8,
    },
    "ESP-LW-WILLIAMS": {
        "name": "Nico Williams",
        "transfer_mv_usd_m": 80.0,
        "brand_annual_usd_m": 8.0,
        "earnings_annual_usd_m": 15.0,
        "career_earnings_usd_m": 35.0,
        "net_worth_usd_m": 25.0,
        "cies_or_tm_rank": 40,
        "ballon_dor_context": "rising national commercial",
        "historical_align": ["H_INIETA_WC2010"],
        "final_result_elasticity": 0.58,
        "final_spike_base_usd_m": 4.5,
        "final_spike_loss_usd_m": 1.2,
    },
    "ARG-CM-ENZO": {
        "name": "Enzo Fernández",
        "transfer_mv_usd_m": 70.0,
        "brand_annual_usd_m": 6.0,
        "earnings_annual_usd_m": 14.0,
        "career_earnings_usd_m": 50.0,
        "net_worth_usd_m": 35.0,
        "cies_or_tm_rank": 50,
        "ballon_dor_context": "midfield transfer residual",
        "historical_align": ["H_RODRI_BDOR2024"],
        "final_result_elasticity": 0.50,
        "final_spike_base_usd_m": 3.5,
        "final_spike_loss_usd_m": 1.0,
    },
    "ESP-AM-OLMO": {
        "name": "Dani Olmo",
        "transfer_mv_usd_m": 55.0,
        "brand_annual_usd_m": 5.0,
        "earnings_annual_usd_m": 12.0,
        "career_earnings_usd_m": 40.0,
        "net_worth_usd_m": 28.0,
        "cies_or_tm_rank": 60,
        "ballon_dor_context": "creator tier",
        "historical_align": ["H_INIETA_WC2010"],
        "final_result_elasticity": 0.52,
        "final_spike_base_usd_m": 3.2,
        "final_spike_loss_usd_m": 1.0,
    },
    "ESP-CB-CUBARSI": {
        "name": "Pau Cubarsí",
        "transfer_mv_usd_m": 80.0,
        "brand_annual_usd_m": 3.0,
        "earnings_annual_usd_m": 6.0,
        "career_earnings_usd_m": 12.0,
        "net_worth_usd_m": 8.0,
        "cies_or_tm_rank": 35,
        "ballon_dor_context": "teen CB long-MV",
        "historical_align": ["H_RODRI_BDOR2024"],
        "final_result_elasticity": 0.40,
        "final_spike_base_usd_m": 2.0,
        "final_spike_loss_usd_m": 0.5,
    },
    "ARG-ST-ALVAREZ": {
        "name": "Julián Álvarez",
        "transfer_mv_usd_m": 75.0,
        "brand_annual_usd_m": 7.0,
        "earnings_annual_usd_m": 16.0,
        "career_earnings_usd_m": 45.0,
        "net_worth_usd_m": 30.0,
        "cies_or_tm_rank": 45,
        "ballon_dor_context": "press forward commercial rise",
        "historical_align": ["H_MBAPPE_WC2022"],
        "final_result_elasticity": 0.55,
        "final_spike_base_usd_m": 4.0,
        "final_spike_loss_usd_m": 1.2,
    },
    "ESP-ST-OYARZABAL": {
        "name": "Mikel Oyarzabal",
        "transfer_mv_usd_m": 40.0,
        "brand_annual_usd_m": 3.5,
        "earnings_annual_usd_m": 8.0,
        "career_earnings_usd_m": 35.0,
        "net_worth_usd_m": 22.0,
        "cies_or_tm_rank": 80,
        "ballon_dor_context": "clinical low-hype",
        "historical_align": ["H_INIETA_WC2010"],
        "final_result_elasticity": 0.48,
        "final_spike_base_usd_m": 2.8,
        "final_spike_loss_usd_m": 0.8,
    },
    "ARG-CB-ROMERO": {
        "name": "Cristian Romero",
        "transfer_mv_usd_m": 55.0,
        "brand_annual_usd_m": 4.0,
        "earnings_annual_usd_m": 10.0,
        "career_earnings_usd_m": 40.0,
        "net_worth_usd_m": 25.0,
        "cies_or_tm_rank": 70,
        "ballon_dor_context": "defensive leader",
        "historical_align": ["H_RODRI_BDOR2024"],
        "final_result_elasticity": 0.42,
        "final_spike_base_usd_m": 2.2,
        "final_spike_loss_usd_m": 0.6,
    },
    "ARG-CM-MACALLISTER": {
        "name": "Alexis Mac Allister",
        "transfer_mv_usd_m": 65.0,
        "brand_annual_usd_m": 5.5,
        "earnings_annual_usd_m": 14.0,
        "career_earnings_usd_m": 40.0,
        "net_worth_usd_m": 28.0,
        "cies_or_tm_rank": 55,
        "ballon_dor_context": "box-to-box PL brand",
        "historical_align": ["H_RODRI_BDOR2024", "H_INIETA_WC2010"],
        "final_result_elasticity": 0.50,
        "final_spike_base_usd_m": 3.0,
        "final_spike_loss_usd_m": 0.9,
    },
}


def _clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def pressure_spectrum(
    marketing_0_100: float,
    clutch_0_100: float,
    minutes_risk: float,
    injury_flag: str,
    age: int,
    is_captain_role: bool,
    star_tier: str,
) -> dict[str, float]:
    """
    Continuous pressure spectrum s ∈ [0,1] with sub-axes.

    s_total = weighted mix of heat, stakes, fragility, role.
    Not binary: midfield generals can sit 0.5–0.65 while global icons sit 0.9+.
    """
    heat = marketing_0_100 / 100.0
    clutch = clutch_0_100 / 100.0
    fragility = _clamp(minutes_risk * 1.2 + (0.15 if injury_flag != "clear" else 0.0))
    age_load = _clamp((age - 28) / 20.0) if age >= 28 else _clamp((22 - age) / 15.0) * 0.5  # young novelty
    role_boost = 0.08 if is_captain_role else 0.0
    tier_boost = {"apex": 0.12, "global": 0.08, "national": 0.04, "club": 0.0}.get(star_tier, 0.02)

    # Context pressure: heat + stakes − (clutch buffer) + fragility
    s_context = _clamp(0.45 * heat + 0.20 * (1.0 - clutch * 0.5) + 0.20 * fragility + 0.10 * age_load + role_boost + tier_boost)
    # Performance pressure (what they feel): high heat, moderated by clutch
    s_perf = _clamp(0.55 * heat + 0.25 * fragility + 0.20 * (1.0 - clutch) + role_boost)
    # Commercial pressure (sponsor expectation)
    s_comm = _clamp(0.50 * heat + 0.35 * tier_boost / 0.12 + 0.15 * (1.0 if star_tier in ("apex", "global") else 0.3))
    # Productive pressure (heat that converts): heat × clutch
    s_productive = _clamp(heat * (0.4 + 0.6 * clutch))
    # Toxic pressure (heat without conversion buffer)
    s_toxic = _clamp(heat * (1.0 - clutch) * (0.5 + fragility))

    s_total = _clamp(0.35 * s_context + 0.25 * s_perf + 0.20 * s_comm + 0.20 * s_productive)

    return {
        "s_total": round(s_total, 4),
        "s_context": round(s_context, 4),
        "s_performance": round(s_perf, 4),
        "s_commercial": round(s_comm, 4),
        "s_productive": round(s_productive, 4),
        "s_toxic": round(s_toxic, 4),
        "fragility": round(fragility, 4),
    }


def _star_tier(player_id: str, marketing: float, sponsors_tier: str) -> str:
    if player_id == "ARG-RW-MESSI":
        return "apex"
    if marketing >= 90 or sponsors_tier == "global" and marketing >= 75:
        return "global"
    if sponsors_tier in ("global", "national") or marketing >= 60:
        return "national"
    return "club"


def _usd_weights(
    mv: dict[str, Any],
    spectrum: dict[str, float],
    result_elasticity_idx: float,
) -> dict[str, float]:
    """Convert spectrum + MV book into $ float weights (USD millions)."""
    brand_yr = float(mv["brand_annual_usd_m"])
    transfer = float(mv["transfer_mv_usd_m"])
    spike_win = float(mv["final_spike_base_usd_m"])
    spike_loss = float(mv["final_spike_loss_usd_m"])
    elast = float(mv.get("final_result_elasticity", result_elasticity_idx))

    s = spectrum["s_total"]
    s_tox = spectrum["s_toxic"]
    s_prod = spectrum["s_productive"]

    # Pressure mass $: annual brand × spectrum (how much brand is "on the line" contextually)
    pressure_mass_usd_m = brand_yr * s
    # At-risk $ if poor final (toxic spectrum × loss spike + brand slice)
    at_risk_usd_m = spike_loss * (0.5 + s_tox) + brand_yr * 0.05 * s_tox
    # Upside $ if decisive (productive spectrum × win spike)
    upside_usd_m = spike_win * (0.4 + 0.6 * s_prod) * elast
    # MV capital at narrative risk (young stars: transfer MV sensitivity)
    mv_narrative_usd_m = transfer * 0.02 * s  # 2% of MV × spectrum as narrative band
    # Expected final-window commercial $ (blend upside/downside needs p later)
    e_spike_neutral_usd_m = 0.5 * upside_usd_m + 0.5 * (spike_loss * 0.3)

    return {
        "brand_annual_usd_m": round(brand_yr, 3),
        "transfer_mv_usd_m": round(transfer, 3),
        "pressure_mass_usd_m": round(pressure_mass_usd_m, 4),
        "at_risk_usd_m": round(at_risk_usd_m, 4),
        "upside_usd_m": round(upside_usd_m, 4),
        "mv_narrative_band_usd_m": round(mv_narrative_usd_m, 4),
        "e_spike_neutral_usd_m": round(e_spike_neutral_usd_m, 4),
        "final_spike_win_usd_m": round(spike_win, 3),
        "final_spike_loss_usd_m": round(spike_loss, 3),
        "result_elasticity": round(elast, 4),
    }


def enrich_player_star_layer(p: dict[str, Any]) -> dict[str, Any]:
    """Attach spectrum + $ weights + historical alignment to a roster player."""
    pid = p["player_id"]
    mv = LIVE_MV_BOOK.get(pid)
    tier = _star_tier(pid, p["marketing_pressure"], p.get("sponsors_tier", "club"))
    is_cap = "captain" in p.get("role", "")
    spectrum = pressure_spectrum(
        p["marketing_pressure"],
        p["clutch_resilience"],
        p.get("minutes_risk", 0.1),
        p.get("injury_flag", "clear"),
        p["age"],
        is_cap,
        tier,
    )

    if mv is None:
        # synthetic fallback from indices
        mv = {
            "name": p["name"],
            "transfer_mv_usd_m": max(5.0, p["pitch_impact"] * 0.8),
            "brand_annual_usd_m": max(0.5, p["revenue_exposure"] * 0.12),
            "earnings_annual_usd_m": max(1.0, p["revenue_exposure"] * 0.2),
            "career_earnings_usd_m": 10.0,
            "net_worth_usd_m": 5.0,
            "cies_or_tm_rank": None,
            "ballon_dor_context": "—",
            "historical_align": [],
            "final_result_elasticity": p.get("result_elasticity", 0.4),
            "final_spike_base_usd_m": max(0.3, p["revenue_exposure"] * 0.04),
            "final_spike_loss_usd_m": max(0.1, p["revenue_exposure"] * 0.015),
        }

    usd = _usd_weights(mv, spectrum, p.get("result_elasticity", 0.4))
    hist = []
    for hid in mv.get("historical_align", []):
        anchor = next((h for h in HISTORICAL_MV_ANCHORS if h["id"] == hid), None)
        if anchor:
            # Same-player / same-lineage anchors get identity bonus so Messi↔Messi2022 wins over Zidane
            name_hit = 0.12 if anchor["player"].split()[-1].lower() in p["name"].lower() else 0.0
            # Messi lineage to Maradona cultural bonus
            if "Maradona" in anchor["player"] and "Messi" in p["name"]:
                name_hit = 0.08
            align = 1.0 - abs(spectrum["s_total"] - anchor["pressure_spectrum"]) + name_hit
            hist.append({
                "id": hid,
                "player": anchor["player"],
                "event": anchor["event"],
                "year": anchor["year"],
                "pressure_spectrum": anchor["pressure_spectrum"],
                "brand_spike_usd_m": anchor["brand_spike_usd_m"],
                "align_score": round(min(1.0, align), 3),
                "notes": anchor["notes"],
            })
    hist.sort(key=lambda x: -x["align_score"])

    return {
        **{k: p[k] for k in (
            "player_id", "name", "team", "position", "role", "starter", "age",
            "pitch_impact", "marketing_pressure", "revenue_exposure", "clutch_resilience",
            "pressure_gap", "injury_flag", "minutes_risk", "sponsors_tier", "tournament_g", "tournament_a",
        )},
        "star_tier": tier,
        "pressure_spectrum": spectrum,
        "mv_book": {
            "transfer_mv_usd_m": mv["transfer_mv_usd_m"],
            "brand_annual_usd_m": mv["brand_annual_usd_m"],
            "earnings_annual_usd_m": mv.get("earnings_annual_usd_m"),
            "net_worth_usd_m": mv.get("net_worth_usd_m"),
            "cies_or_tm_rank": mv.get("cies_or_tm_rank"),
            "ballon_dor_context": mv.get("ballon_dor_context"),
        },
        "usd_weights": usd,
        "historical_alignment": hist,
        "best_historical_align": hist[0] if hist else None,
    }


# Head-to-head individual matchups (role-based rival matching)
MATCHUP_DEFS: list[dict[str, str]] = [
    {
        "id": "M_MESSI_YAMAL",
        "label": "Apex narrative: Messi vs Yamal",
        "esp_id": "ESP-RW-YAMAL",
        "arg_id": "ARG-RW-MESSI",
        "axis": "creation_stardom",
        "historical_frame": "heir vs king / WC2022 Messi template vs Mbappé foil inverted",
    },
    {
        "id": "M_RODRI_ENZO",
        "label": "Midfield control: Rodri vs Enzo",
        "esp_id": "ESP-DM-RODRI",
        "arg_id": "ARG-CM-ENZO",
        "axis": "midfield_control",
        "historical_frame": "Ballon control general vs transfer-engine box mid",
    },
    {
        "id": "M_OYARZABAL_LAUTARO",
        "label": "Finisher: Oyarzabal vs Lautaro",
        "esp_id": "ESP-ST-OYARZABAL",
        "arg_id": "ARG-ST-LAUTARO",
        "axis": "finishing",
        "historical_frame": "clinical 9 vs SF-hero striker",
    },
    {
        "id": "M_WILLIAMS_ALVAREZ",
        "label": "Transition: Nico Williams vs Álvarez",
        "esp_id": "ESP-LW-WILLIAMS",
        "arg_id": "ARG-ST-ALVAREZ",
        "axis": "transition_press",
        "historical_frame": "wing transition vs press forward",
    },
    {
        "id": "M_CUBARSI_ROMERO",
        "label": "CB spine: Cubarsí vs Romero",
        "esp_id": "ESP-CB-CUBARSI",
        "arg_id": "ARG-CB-ROMERO",
        "axis": "defensive_spine",
        "historical_frame": "teen CB rise vs established enforcer",
    },
    {
        "id": "M_OLMO_MACA",
        "label": "Creator: Olmo vs Mac Allister",
        "esp_id": "ESP-AM-OLMO",
        "arg_id": "ARG-CM-MACALLISTER",  # may fallback
        "axis": "chance_creation",
        "historical_frame": "between-lines creator vs box-to-box",
    },
]


def _find_enriched(enriched: list[dict], pid: str, name_substr: str = "") -> dict | None:
    for e in enriched:
        if e["player_id"] == pid:
            return e
    if name_substr:
        for e in enriched:
            if name_substr.lower() in e["name"].lower():
                return e
    return None


def build_matchup(
    esp: dict[str, Any],
    arg: dict[str, Any],
    meta: dict[str, str],
    p_esp_lift: float,
) -> dict[str, Any]:
    """Individual vs rival individual matching with $ and spectrum."""
    se, sa = esp["pressure_spectrum"], arg["pressure_spectrum"]
    ue, ua = esp["usd_weights"], arg["usd_weights"]

    # Pitch edge (0-100 scales)
    pitch_edge_esp = esp["pitch_impact"] - arg["pitch_impact"]
    # Pressure edge: who carries more context pressure
    pressure_edge_arg = sa["s_total"] - se["s_total"]  # positive => ARG more pressured
    # Commercial $ edge
    brand_edge_arg = ua["brand_annual_usd_m"] - ue["brand_annual_usd_m"]
    mv_edge_esp = ue["transfer_mv_usd_m"] - ua["transfer_mv_usd_m"]

    # Matchup win-mass on pitch (softmax of pitch)
    pe, pa = math.exp(esp["pitch_impact"] / 25.0), math.exp(arg["pitch_impact"] / 25.0)
    p_pitch_esp = pe / (pe + pa)

    # Combined matchup score for "who wins the duel" (pitch 60%, clutch 25%, form goals 15%)
    clutch_e, clutch_a = esp["clutch_resilience"] / 100.0, arg["clutch_resilience"] / 100.0
    form_e = 0.5 + 0.1 * esp.get("tournament_g", 0) + 0.05 * esp.get("tournament_a", 0)
    form_a = 0.5 + 0.1 * arg.get("tournament_g", 0) + 0.05 * arg.get("tournament_a", 0)
    score_e = 0.60 * p_pitch_esp + 0.25 * clutch_e + 0.15 * _clamp(form_e)
    score_a = 0.60 * (1 - p_pitch_esp) + 0.25 * clutch_a + 0.15 * _clamp(form_a)
    z = score_e + score_a
    p_duel_esp, p_duel_arg = score_e / z, score_a / z

    # Expected commercial $ from this duel narrative (slice of spikes × duel salience)
    salience = 0.5 * (se["s_commercial"] + sa["s_commercial"])
    e_usd_esp = p_esp_lift * ue["upside_usd_m"] * (0.4 + 0.6 * salience) + (1 - p_esp_lift) * ue["at_risk_usd_m"] * 0.5
    e_usd_arg = (1 - p_esp_lift) * ua["upside_usd_m"] * (0.4 + 0.6 * salience) + p_esp_lift * ua["at_risk_usd_m"] * 0.5

    # Historical composite alignment
    he = esp["best_historical_align"]
    ha = arg["best_historical_align"]

    return {
        "matchup_id": meta["id"],
        "label": meta["label"],
        "axis": meta["axis"],
        "historical_frame": meta["historical_frame"],
        "esp": {
            "name": esp["name"],
            "player_id": esp["player_id"],
            "pitch": esp["pitch_impact"],
            "s_total": se["s_total"],
            "s_toxic": se["s_toxic"],
            "s_productive": se["s_productive"],
            "brand_annual_usd_m": ue["brand_annual_usd_m"],
            "transfer_mv_usd_m": ue["transfer_mv_usd_m"],
            "pressure_mass_usd_m": ue["pressure_mass_usd_m"],
            "upside_usd_m": ue["upside_usd_m"],
            "at_risk_usd_m": ue["at_risk_usd_m"],
            "hist": he,
        },
        "arg": {
            "name": arg["name"],
            "player_id": arg["player_id"],
            "pitch": arg["pitch_impact"],
            "s_total": sa["s_total"],
            "s_toxic": sa["s_toxic"],
            "s_productive": sa["s_productive"],
            "brand_annual_usd_m": ua["brand_annual_usd_m"],
            "transfer_mv_usd_m": ua["transfer_mv_usd_m"],
            "pressure_mass_usd_m": ua["pressure_mass_usd_m"],
            "upside_usd_m": ua["upside_usd_m"],
            "at_risk_usd_m": ua["at_risk_usd_m"],
            "hist": ha,
        },
        "edges": {
            "pitch_edge_esp": round(pitch_edge_esp, 2),
            "pressure_spectrum_edge_arg": round(pressure_edge_arg, 4),
            "brand_annual_edge_arg_usd_m": round(brand_edge_arg, 3),
            "transfer_mv_edge_esp_usd_m": round(mv_edge_esp, 3),
        },
        "p_duel_esp": round(p_duel_esp, 4),
        "p_duel_arg": round(p_duel_arg, 4),
        "duel_favorite": esp["name"] if p_duel_esp >= p_duel_arg else arg["name"],
        "expected_commercial_usd_m": {
            "esp": round(e_usd_esp, 4),
            "arg": round(e_usd_arg, 4),
            "pair_total": round(e_usd_esp + e_usd_arg, 4),
        },
        "pressure_advantage": (
            "ARG more pressured" if pressure_edge_arg > 0.05
            else "ESP more pressured" if pressure_edge_arg < -0.05
            else "balanced pressure"
        ),
    }


def build_star_spectrum_report(p_esp_lift: float = 0.5548) -> dict[str, Any]:
    layer = build_player_layer()
    all_p = layer["players"]["ESP"] + layer["players"]["ARG"]
    enriched = [enrich_player_star_layer(p) for p in all_p]
    enriched.sort(key=lambda x: -x["usd_weights"]["pressure_mass_usd_m"])

    # Team stacks
    def team_stack(team: str) -> dict[str, Any]:
        rows = [e for e in enriched if e["team"] == team and e["starter"]]
        return {
            "team": team,
            "n_starters": len(rows),
            "sum_transfer_mv_usd_m": round(sum(e["usd_weights"]["transfer_mv_usd_m"] for e in rows), 2),
            "sum_brand_annual_usd_m": round(sum(e["usd_weights"]["brand_annual_usd_m"] for e in rows), 2),
            "sum_pressure_mass_usd_m": round(sum(e["usd_weights"]["pressure_mass_usd_m"] for e in rows), 3),
            "sum_upside_usd_m": round(sum(e["usd_weights"]["upside_usd_m"] for e in rows), 3),
            "sum_at_risk_usd_m": round(sum(e["usd_weights"]["at_risk_usd_m"] for e in rows), 3),
            "mean_s_total": round(sum(e["pressure_spectrum"]["s_total"] for e in rows) / max(len(rows), 1), 4),
            "mean_s_toxic": round(sum(e["pressure_spectrum"]["s_toxic"] for e in rows) / max(len(rows), 1), 4),
            "mean_s_productive": round(sum(e["pressure_spectrum"]["s_productive"] for e in rows) / max(len(rows), 1), 4),
            "top_pressure": [
                {
                    "name": e["name"],
                    "s_total": e["pressure_spectrum"]["s_total"],
                    "pressure_mass_usd_m": e["usd_weights"]["pressure_mass_usd_m"],
                }
                for e in sorted(rows, key=lambda x: -x["pressure_spectrum"]["s_total"])[:5]
            ],
        }

    esp_stack = team_stack("ESP")
    arg_stack = team_stack("ARG")

    # Expected team commercial $ given p_lift
    def e_team(stack: dict, p_win: float) -> float:
        return p_win * stack["sum_upside_usd_m"] + (1 - p_win) * stack["sum_at_risk_usd_m"] * 0.6

    e_esp = e_team(esp_stack, p_esp_lift)
    e_arg = e_team(arg_stack, 1 - p_esp_lift)

    # Matchups
    matchups = []
    for m in MATCHUP_DEFS:
        esp = _find_enriched(enriched, m["esp_id"])
        arg = _find_enriched(enriched, m["arg_id"])
        if arg is None and "MACALLISTER" in m["arg_id"]:
            arg = _find_enriched(enriched, "ARG-CM-MACALLISTER", "Mac Allister")
        if esp and arg:
            matchups.append(build_matchup(esp, arg, m, p_esp_lift))

    # MV leaderboard (transfer + brand composite)
    mv_board = sorted(
        [e for e in enriched if e["player_id"] in LIVE_MV_BOOK],
        key=lambda x: -(x["usd_weights"]["transfer_mv_usd_m"] + 3.0 * x["usd_weights"]["brand_annual_usd_m"]),
    )

    return {
        "schema_version": "1.0",
        "currency": "USD_millions_float",
        "disclaimer": (
            "Analytical estimates aligned to public bands (Forbes/Sportico/CIES/TM-class). "
            "Not audited sponsor ledgers or guaranteed transfers."
        ),
        "p_esp_lift": p_esp_lift,
        "p_arg_lift": round(1 - p_esp_lift, 4),
        "spectrum_definition": {
            "s_total": "overall star context pressure ∈ [0,1]",
            "s_context": "heat + stakes + fragility + role",
            "s_performance": "felt performance load",
            "s_commercial": "sponsor/media expectation load",
            "s_productive": "heat × clutch (converts to performance)",
            "s_toxic": "heat × (1−clutch) × fragility (risk zone)",
            "pressure_mass_usd_m": "brand_annual × s_total",
            "upside_usd_m": "final-window commercial upside if decisive",
            "at_risk_usd_m": "downside commercial if poor final",
        },
        "players": enriched,
        "mv_leaderboard": [
            {
                "rank": i + 1,
                "name": e["name"],
                "team": e["team"],
                "transfer_mv_usd_m": e["usd_weights"]["transfer_mv_usd_m"],
                "brand_annual_usd_m": e["usd_weights"]["brand_annual_usd_m"],
                "composite_mv_brand": round(
                    e["usd_weights"]["transfer_mv_usd_m"] + 3.0 * e["usd_weights"]["brand_annual_usd_m"], 2
                ),
                "s_total": e["pressure_spectrum"]["s_total"],
                "pressure_mass_usd_m": e["usd_weights"]["pressure_mass_usd_m"],
                "upside_usd_m": e["usd_weights"]["upside_usd_m"],
                "best_hist": (e["best_historical_align"] or {}).get("id"),
            }
            for i, e in enumerate(mv_board)
        ],
        "team_stacks": {"ESP": esp_stack, "ARG": arg_stack},
        "team_expected_commercial_usd_m": {
            "ESP": round(e_esp, 3),
            "ARG": round(e_arg, 3),
            "note": "E[$] = p(win)·sum_upside + p(loss)·0.6·sum_at_risk",
        },
        "matchups": matchups,
        "historical_anchors": HISTORICAL_MV_ANCHORS,
        "headline": {
            "highest_pressure_spectrum": max(enriched, key=lambda x: x["pressure_spectrum"]["s_total"])["name"],
            "highest_pressure_mass_usd": max(enriched, key=lambda x: x["usd_weights"]["pressure_mass_usd_m"])["name"],
            "highest_transfer_mv": max(enriched, key=lambda x: x["usd_weights"]["transfer_mv_usd_m"])["name"],
            "highest_upside_usd": max(enriched, key=lambda x: x["usd_weights"]["upside_usd_m"])["name"],
            "primary_rival_pair": "Messi vs Yamal",
        },
    }


def render_star_spectrum_md(rep: dict[str, Any]) -> str:
    esp, arg = rep["team_stacks"]["ESP"], rep["team_stacks"]["ARG"]
    te = rep["team_expected_commercial_usd_m"]

    lines = [
        "# Star pressure spectrum × $ weights × rival matchups × MV history",
        "",
        f"> Currency: **USD millions (float)**. {rep['disclaimer']}",
        "",
        f"**p(ESP lift)**={rep['p_esp_lift']:.2%} · **p(ARG lift)**={rep['p_arg_lift']:.2%}",
        "",
        "## Headlines",
        "",
        f"| Metric | Player |",
        f"| --- | --- |",
        f"| Highest pressure spectrum s | **{rep['headline']['highest_pressure_spectrum']}** |",
        f"| Highest pressure mass $ | **{rep['headline']['highest_pressure_mass_usd']}** |",
        f"| Highest transfer MV $ | **{rep['headline']['highest_transfer_mv']}** |",
        f"| Highest final upside $ | **{rep['headline']['highest_upside_usd']}** |",
        f"| Primary rival pair | **{rep['headline']['primary_rival_pair']}** |",
        "",
        "## Pressure spectrum (continuous) + $ weights — starters & stars",
        "",
        "| Player | Team | Tier | s_total | s_prod | s_toxic | Brand $/yr | MV $ | Press mass $ | Upside $ | At-risk $ | Hist align |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]

    show = [p for p in rep["players"] if p["starter"] or p["player_id"] in LIVE_MV_BOOK]
    show.sort(key=lambda x: -x["pressure_spectrum"]["s_total"])
    for p in show:
        s, u = p["pressure_spectrum"], p["usd_weights"]
        hist = (p["best_historical_align"] or {}).get("player", "—")
        hy = (p["best_historical_align"] or {}).get("year", "")
        lines.append(
            f"| {p['name']} | {p['team']} | {p['star_tier']} | {s['s_total']:.3f} | {s['s_productive']:.3f} | "
            f"{s['s_toxic']:.3f} | {u['brand_annual_usd_m']:.1f} | {u['transfer_mv_usd_m']:.1f} | "
            f"{u['pressure_mass_usd_m']:.2f} | {u['upside_usd_m']:.2f} | {u['at_risk_usd_m']:.2f} | "
            f"{hist} {hy} |"
        )

    lines += [
        "",
        "## Team stacks (XI) — $ float",
        "",
        "| Team | Σ transfer MV $M | Σ brand $/yr | Σ pressure mass $ | Σ upside $ | Σ at-risk $ | mean s | mean toxic | E[commercial $] |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        f"| **ESP** | {esp['sum_transfer_mv_usd_m']} | {esp['sum_brand_annual_usd_m']} | "
        f"{esp['sum_pressure_mass_usd_m']} | {esp['sum_upside_usd_m']} | {esp['sum_at_risk_usd_m']} | "
        f"{esp['mean_s_total']:.3f} | {esp['mean_s_toxic']:.3f} | **{te['ESP']}** |",
        f"| **ARG** | {arg['sum_transfer_mv_usd_m']} | {arg['sum_brand_annual_usd_m']} | "
        f"{arg['sum_pressure_mass_usd_m']} | {arg['sum_upside_usd_m']} | {arg['sum_at_risk_usd_m']} | "
        f"{arg['mean_s_total']:.3f} | {arg['mean_s_toxic']:.3f} | **{te['ARG']}** |",
        "",
        f"_E[commercial $] = p(win)·Σupside + p(loss)·0.6·Σat_risk_",
        "",
        "## Individual vs rival individual matchups",
        "",
    ]

    for m in rep["matchups"]:
        lines += [
            f"### {m['label']}",
            "",
            f"Axis: `{m['axis']}` · Frame: {m['historical_frame']}",
            "",
            f"| | **{m['esp']['name']}** (ESP) | **{m['arg']['name']}** (ARG) |",
            f"| --- | ---: | ---: |",
            f"| Pitch | {m['esp']['pitch']:.0f} | {m['arg']['pitch']:.0f} |",
            f"| s_total | {m['esp']['s_total']:.3f} | {m['arg']['s_total']:.3f} |",
            f"| s_productive | {m['esp']['s_productive']:.3f} | {m['arg']['s_productive']:.3f} |",
            f"| s_toxic | {m['esp']['s_toxic']:.3f} | {m['arg']['s_toxic']:.3f} |",
            f"| Brand $/yr | {m['esp']['brand_annual_usd_m']:.1f} | {m['arg']['brand_annual_usd_m']:.1f} |",
            f"| Transfer MV $M | {m['esp']['transfer_mv_usd_m']:.1f} | {m['arg']['transfer_mv_usd_m']:.1f} |",
            f"| Pressure mass $ | {m['esp']['pressure_mass_usd_m']:.2f} | {m['arg']['pressure_mass_usd_m']:.2f} |",
            f"| Upside $ | {m['esp']['upside_usd_m']:.2f} | {m['arg']['upside_usd_m']:.2f} |",
            f"| At-risk $ | {m['esp']['at_risk_usd_m']:.2f} | {m['arg']['at_risk_usd_m']:.2f} |",
            f"| p(duel) | **{m['p_duel_esp']:.1%}** | **{m['p_duel_arg']:.1%}** |",
            f"| E[comm $] | {m['expected_commercial_usd_m']['esp']:.2f} | {m['expected_commercial_usd_m']['arg']:.2f} |",
            "",
            f"**Duel favorite:** {m['duel_favorite']} · **Pressure:** {m['pressure_advantage']} · "
            f"pitch edge ESP {m['edges']['pitch_edge_esp']:+.1f} · "
            f"brand edge ARG ${m['edges']['brand_annual_edge_arg_usd_m']:+.1f}M/yr · "
            f"MV edge ESP ${m['edges']['transfer_mv_edge_esp_usd_m']:+.1f}M",
            "",
        ]
        if m["esp"].get("hist"):
            lines.append(
                f"- ESP hist align: {m['esp']['hist']['player']} ({m['esp']['hist']['year']}) "
                f"s={m['esp']['hist']['pressure_spectrum']} spike=${m['esp']['hist']['brand_spike_usd_m']}M "
                f"align={m['esp']['hist']['align_score']}"
            )
        if m["arg"].get("hist"):
            lines.append(
                f"- ARG hist align: {m['arg']['hist']['player']} ({m['arg']['hist']['year']}) "
                f"s={m['arg']['hist']['pressure_spectrum']} spike=${m['arg']['hist']['brand_spike_usd_m']}M "
                f"align={m['arg']['hist']['align_score']}"
            )
        lines.append("")

    lines += [
        "## MV player leaderboard (transfer MV + 3× brand annual)",
        "",
        "| Rank | Player | Team | MV $M | Brand $/yr | Composite | s | Press mass $ | Upside $ | Hist |",
        "| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for r in rep["mv_leaderboard"]:
        lines.append(
            f"| {r['rank']} | {r['name']} | {r['team']} | {r['transfer_mv_usd_m']:.1f} | "
            f"{r['brand_annual_usd_m']:.1f} | {r['composite_mv_brand']:.1f} | {r['s_total']:.3f} | "
            f"{r['pressure_mass_usd_m']:.2f} | {r['upside_usd_m']:.2f} | {r['best_hist'] or '—'} |"
        )

    lines += [
        "",
        "## Historical MV anchors (alignment library)",
        "",
        "| ID | Player | Event | Year | s | Spike $M | Notes |",
        "| --- | --- | --- | ---: | ---: | ---: | --- |",
    ]
    for h in rep["historical_anchors"]:
        lines.append(
            f"| `{h['id']}` | {h['player']} | {h['event']} | {h['year']} | {h['pressure_spectrum']:.2f} | "
            f"{h['brand_spike_usd_m']:.1f} | {h['notes'][:60]} |"
        )

    lines += [
        "",
        "## Spectrum legend",
        "",
        "| Symbol | Meaning |",
        "| --- | --- |",
    ]
    for k, v in rep["spectrum_definition"].items():
        lines.append(f"| `{k}` | {v} |")

    lines += [
        "",
        "---",
        "",
        "*Pred_sys_sKy — star pressure as continuous spectrum; $ weights are floats in USD millions.*",
        "",
    ]
    return "\n".join(lines)
