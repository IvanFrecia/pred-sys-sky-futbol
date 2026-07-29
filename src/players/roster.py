"""
Player-level forecast context vs revenue & marketing pressure.

Each player row joins:
  - pitch forecast (win contribution, prop lenses)
  - marketing pressure (attention, narrative load)
  - revenue exposure (brand/sponsor sensitivity to final result)

Indices are 0–100 analytical scores (not market values in currency).
"""

from __future__ import annotations

from typing import Any

# --- Index definitions (documented for report §J) ---
# pitch_impact: expected contribution to match outcome (role × form × minutes risk)
# marketing_pressure: media/public heat; high = narrative load on individual
# revenue_exposure: short-tail commercial sensitivity to personal + team result
# clutch_resilience: ability to convert pressure into performance (historical proxy)
# brand_half_life_days: how long result-driven brand lift typically lasts for this profile


def _p(
    player_id: str,
    name: str,
    team: str,
    pos: str,
    role: str,
    start: bool,
    age: int,
    club: str,
    *,
    pitch_impact: float,
    marketing_pressure: float,
    revenue_exposure: float,
    clutch_resilience: float,
    brand_half_life_days: int,
    tournament_g: int = 0,
    tournament_a: int = 0,
    power_rating: float | None = None,
    prop_lenses: list[str] | None = None,
    sponsors_tier: str = "club",
    narrative: str = "",
    injury_flag: str = "clear",
    minutes_risk: float = 0.1,
) -> dict[str, Any]:
    # Composite: commercial stake if team lifts trophy (normalized later)
    win_revenue_weight = round(0.45 * revenue_exposure + 0.35 * marketing_pressure + 0.20 * pitch_impact, 2)
    # Pressure-performance gap: high marketing without clutch → risk; high both → alpha
    pressure_gap = round(marketing_pressure - clutch_resilience, 2)
    # Result elasticity: % of player brand lift explained by match result (win/goal)
    result_elasticity = round(min(100.0, 0.5 * revenue_exposure + 0.3 * marketing_pressure + 0.2 * pitch_impact) / 100.0, 3)
    return {
        "player_id": player_id,
        "name": name,
        "team": team,
        "position": pos,
        "role": role,
        "starter": start,
        "age": age,
        "club": club,
        "pitch_impact": pitch_impact,
        "marketing_pressure": marketing_pressure,
        "revenue_exposure": revenue_exposure,
        "clutch_resilience": clutch_resilience,
        "pressure_gap": pressure_gap,
        "win_revenue_weight": win_revenue_weight,
        "result_elasticity": result_elasticity,
        "brand_half_life_days": brand_half_life_days,
        "tournament_g": tournament_g,
        "tournament_a": tournament_a,
        "power_rating": power_rating,
        "prop_lenses": prop_lenses or [],
        "sponsors_tier": sponsors_tier,  # global | national | club | emerging
        "narrative": narrative,
        "injury_flag": injury_flag,
        "minutes_risk": minutes_risk,
    }


def spain_players() -> list[dict[str, Any]]:
    """Projected Spain final squad context (De la Fuente hybrid 4-2-3-1)."""
    return [
        _p("ESP-GK-SIMON", "Unai Simón", "ESP", "GK", "starter_gk", True, 29, "Athletic Club",
           pitch_impact=62, marketing_pressure=35, revenue_exposure=40, clutch_resilience=70,
           brand_half_life_days=14, narrative="Quiet reliability; low brand heat, high final variance if error"),
        _p("ESP-RB-PORRO", "Pedro Porro", "ESP", "RB", "starter_rb", True, 26, "Tottenham",
           pitch_impact=72, marketing_pressure=42, revenue_exposure=48, clutch_resilience=65,
           brand_half_life_days=10, tournament_g=1, power_rating=7.70,
           prop_lenses=["shot_on_target", "assist"], narrative="SF defensive power ranking standout"),
        _p("ESP-CB-CUBARSI", "Pau Cubarsí", "ESP", "CB", "starter_cb", True, 19, "Barcelona",
           pitch_impact=74, marketing_pressure=58, revenue_exposure=62, clutch_resilience=60,
           brand_half_life_days=21, power_rating=7.50, sponsors_tier="emerging",
           prop_lenses=["tackle", "pass_completion"], narrative="Teen CB — high long-term brand, final pressure novel"),
        _p("ESP-CB-LAPORTE", "Aymeric Laporte", "ESP", "CB", "starter_cb", True, 32, "Al-Nassr",
           pitch_impact=71, marketing_pressure=38, revenue_exposure=45, clutch_resilience=72,
           brand_half_life_days=10, power_rating=7.29, narrative="Experienced spine; low marketing load"),
        _p("ESP-LB-CUCURELLA", "Marc Cucurella", "ESP", "LB", "starter_lb", True, 27, "Chelsea",
           pitch_impact=68, marketing_pressure=48, revenue_exposure=50, clutch_resilience=68,
           brand_half_life_days=12, narrative="High-energy fullback; meme-to-mainstream brand path"),
        _p("ESP-DM-RODRI", "Rodri", "ESP", "DM", "captain_pivot", True, 29, "Manchester City",
           pitch_impact=96, marketing_pressure=78, revenue_exposure=82, clutch_resilience=90,
           brand_half_life_days=45, power_rating=8.03, sponsors_tier="global",
           prop_lenses=["pass_completion", "tackle"], narrative="Captain / midfield heartbeat; Ballon d'Or-class control narrative"),
        _p("ESP-CM-RUIZ", "Fabián Ruiz", "ESP", "CM", "starter_cm", True, 30, "PSG",
           pitch_impact=78, marketing_pressure=45, revenue_exposure=52, clutch_resilience=70,
           brand_half_life_days=14, power_rating=5.57, prop_lenses=["assist", "shot"],
           narrative="Progression engine; under-marketed relative to impact"),
        _p("ESP-AM-OLMO", "Dani Olmo", "ESP", "AM", "starter_am", True, 28, "Barcelona",
           pitch_impact=80, marketing_pressure=55, revenue_exposure=58, clutch_resilience=75,
           brand_half_life_days=18, prop_lenses=["anytime_goal", "assist"], narrative="Chance creator between lines"),
        _p("ESP-RW-YAMAL", "Lamine Yamal", "ESP", "RW", "star_winger", True, 19, "Barcelona",
           pitch_impact=92, marketing_pressure=97, revenue_exposure=95, clutch_resilience=72,
           brand_half_life_days=90, tournament_g=0, power_rating=5.90, sponsors_tier="global",
           prop_lenses=["anytime_goal", "assist", "shots"], injury_flag="thigh_monitored",
           minutes_risk=0.22, narrative="Messi-heir media frame; SF thigh wrap → pressure + availability risk"),
        _p("ESP-ST-OYARZABAL", "Mikel Oyarzabal", "ESP", "ST", "starter_st", True, 29, "Real Sociedad",
           pitch_impact=76, marketing_pressure=50, revenue_exposure=55, clutch_resilience=78,
           brand_half_life_days=21, tournament_g=0, power_rating=6.56, prop_lenses=["anytime_goal"],
           narrative="Clinical 9; lower hype, high final finishing elasticity"),
        _p("ESP-LW-WILLIAMS", "Nico Williams", "ESP", "LW", "starter_lw", True, 23, "Athletic Club",
           pitch_impact=82, marketing_pressure=70, revenue_exposure=72, clutch_resilience=68,
           brand_half_life_days=30, sponsors_tier="national", prop_lenses=["anytime_goal", "shots"],
           narrative="Transition threat; rising commercial profile"),
        # Bench / impact
        _p("ESP-MF-MERINO", "Mikel Merino", "ESP", "MF", "impact_sub", False, 29, "Arsenal",
           pitch_impact=70, marketing_pressure=48, revenue_exposure=50, clutch_resilience=80,
           brand_half_life_days=14, power_rating=6.47, prop_lenses=["anytime_goal"],
           narrative="Super-sub goal threat; late-game narrative upside"),
        _p("ESP-MF-PEDRI", "Pedri", "ESP", "CM", "rotation_cm", False, 23, "Barcelona",
           pitch_impact=75, marketing_pressure=65, revenue_exposure=68, clutch_resilience=70,
           brand_half_life_days=25, sponsors_tier="national", narrative="Technical brand; minutes management"),
        _p("ESP-FW-MORATA", "Álvaro Morata", "ESP", "ST", "bench_st", False, 33, "Como / free agent path",
           pitch_impact=55, marketing_pressure=40, revenue_exposure=42, clutch_resilience=60,
           brand_half_life_days=7, narrative="Veteran depth; lower final commercial stake"),
        _p("ESP-CB-LE_NORMAND", "Robin Le Normand", "ESP", "CB", "bench_cb", False, 29, "Atlético Madrid",
           pitch_impact=58, marketing_pressure=28, revenue_exposure=32, clutch_resilience=65,
           brand_half_life_days=7, narrative="Defensive depth"),
        _p("ESP-RB-CARVAJAL", "Dani Carvajal", "ESP", "RB", "bench_rb", False, 34, "Real Madrid",
           pitch_impact=60, marketing_pressure=52, revenue_exposure=55, clutch_resilience=75,
           brand_half_life_days=14, narrative="Experienced RB depth / leadership"),
    ]


def argentina_players() -> list[dict[str, Any]]:
    """Projected Argentina final squad context (Scaloni 4-3-3 / 4-4-2 hybrid)."""
    return [
        _p("ARG-GK-MARTINEZ", "Emiliano Martínez", "ARG", "GK", "starter_gk", True, 33, "Aston Villa",
           pitch_impact=85, marketing_pressure=80, revenue_exposure=75, clutch_resilience=92,
           brand_half_life_days=40, sponsors_tier="global", prop_lenses=["clean_sheet", "saves"],
           narrative="Dibu persona — pens/clutch brand; high marketing, high resilience"),
        _p("ARG-RB-MOLINA", "Nahuel Molina", "ARG", "RB", "starter_rb", True, 28, "Atlético Madrid",
           pitch_impact=65, marketing_pressure=40, revenue_exposure=45, clutch_resilience=68,
           brand_half_life_days=10, power_rating=6.21, narrative="Overlapping RB; moderate profile"),
        _p("ARG-CB-ROMERO", "Cristian Romero", "ARG", "CB", "starter_cb", True, 28, "Tottenham",
           pitch_impact=80, marketing_pressure=55, revenue_exposure=58, clutch_resilience=78,
           brand_half_life_days=18, power_rating=7.34, prop_lenses=["tackle"], narrative="Defensive leader; top ARG defender rank"),
        _p("ARG-CB-OTAMENDI", "Nicolás Otamendi", "ARG", "CB", "starter_cb", True, 38, "Benfica",
           pitch_impact=68, marketing_pressure=48, revenue_exposure=42, clutch_resilience=85,
           brand_half_life_days=14, power_rating=6.23, narrative="Veteran warrior narrative; age minutes risk",
           minutes_risk=0.25),
        _p("ARG-LB-TAGLIAFICO", "Nicolás Tagliafico", "ARG", "LB", "starter_lb", True, 33, "Lyon",
           pitch_impact=64, marketing_pressure=38, revenue_exposure=40, clutch_resilience=72,
           brand_half_life_days=10, narrative="Workhorse fullback"),
        _p("ARG-CM-ENZO", "Enzo Fernández", "ARG", "CM", "starter_cm", True, 25, "Chelsea",
           pitch_impact=82, marketing_pressure=60, revenue_exposure=65, clutch_resilience=70,
           brand_half_life_days=25, power_rating=6.03, sponsors_tier="national",
           prop_lenses=["assist", "shot"], narrative="Midfield engine; club transfer brand residual"),
        _p("ARG-CM-MACALLISTER", "Alexis Mac Allister", "ARG", "CM", "starter_cm", True, 27, "Liverpool",
           pitch_impact=80, marketing_pressure=58, revenue_exposure=62, clutch_resilience=75,
           brand_half_life_days=22, prop_lenses=["anytime_goal", "assist"], narrative="Box-to-box balance"),
        _p("ARG-CM-PAREDES", "Leandro Paredes", "ARG", "DM", "starter_dm", True, 31, "Roma",
           pitch_impact=72, marketing_pressure=42, revenue_exposure=45, clutch_resilience=78,
           brand_half_life_days=12, power_rating=6.72, narrative="Metronome / foul-smart control"),
        _p("ARG-RW-MESSI", "Lionel Messi", "ARG", "RW/SS", "captain_superstar", True, 39, "Inter Miami",
           pitch_impact=98, marketing_pressure=100, revenue_exposure=100, clutch_resilience=96,
           brand_half_life_days=365, tournament_g=8, tournament_a=4, power_rating=8.62,
           sponsors_tier="global", prop_lenses=["anytime_goal", "assist", "shots"],
           minutes_risk=0.28, narrative="Global apex brand; farewell/final narrative; Golden Boot race"),
        _p("ARG-ST-LAUTARO", "Lautaro Martínez", "ARG", "ST", "starter_st", True, 28, "Inter",
           pitch_impact=84, marketing_pressure=65, revenue_exposure=68, clutch_resilience=82,
           brand_half_life_days=25, power_rating=6.66, prop_lenses=["anytime_goal"],
           narrative="SF hero profile; finisher under Messi service"),
        _p("ARG-ST-ALVAREZ", "Julián Álvarez", "ARG", "ST/AM", "starter_second", True, 26, "Atlético Madrid",
           pitch_impact=78, marketing_pressure=62, revenue_exposure=65, clutch_resilience=75,
           brand_half_life_days=28, power_rating=5.28, prop_lenses=["anytime_goal", "assist"],
           narrative="Press + link; rising global commercial"),
        # Bench / impact
        _p("ARG-MF-DEPAUL", "Rodrigo De Paul", "ARG", "CM", "impact_sub", False, 32, "Atlético Madrid",
           pitch_impact=70, marketing_pressure=55, revenue_exposure=52, clutch_resilience=80,
           brand_half_life_days=14, narrative="Pressing intensity / emotional leader"),
        _p("ARG-FW-DIMARIA", "Ángel Di María", "ARG", "W", "impact_sub", False, 38, "Benfica / late career",
           pitch_impact=66, marketing_pressure=70, revenue_exposure=60, clutch_resilience=88,
           brand_half_life_days=30, prop_lenses=["anytime_goal", "assist"], minutes_risk=0.35,
           narrative="Final folklore brand if available; age minutes risk"),
        _p("ARG-CB-LISANDRO", "Lisandro Martínez", "ARG", "CB", "bench_cb", False, 28, "Manchester United",
           pitch_impact=68, marketing_pressure=50, revenue_exposure=55, clutch_resilience=75,
           brand_half_life_days=14, narrative="Defensive depth / PL brand"),
        _p("ARG-MF-GARNACHO", "Alejandro Garnacho", "ARG", "W", "bench_w", False, 22, "Manchester United",
           pitch_impact=60, marketing_pressure=68, revenue_exposure=70, clutch_resilience=55,
           brand_half_life_days=35, sponsors_tier="emerging", prop_lenses=["anytime_goal"],
           narrative="High marketing, lower final minutes expectation — attention without load"),
        _p("ARG-GK-ARMANI", "Franco Armani", "ARG", "GK", "bench_gk", False, 39, "River Plate",
           pitch_impact=40, marketing_pressure=30, revenue_exposure=28, clutch_resilience=70,
           brand_half_life_days=7, narrative="Backup GK"),
    ]


def _agg(players: list[dict[str, Any]], team: str) -> dict[str, Any]:
    starters = [p for p in players if p["starter"]]
    all_p = players

    def mean(key: str, subset: list[dict]) -> float:
        if not subset:
            return 0.0
        return round(sum(p[key] for p in subset) / len(subset), 2)

    def wmean(key: str, wkey: str, subset: list[dict]) -> float:
        num = sum(p[key] * p[wkey] for p in subset)
        den = sum(p[wkey] for p in subset) or 1.0
        return round(num / den, 2)

    # Concentration of commercial risk on top-2 stars
    by_rev = sorted(all_p, key=lambda x: -x["revenue_exposure"])
    top2 = by_rev[:2]
    rev_sum = sum(p["revenue_exposure"] for p in all_p) or 1.0
    concentration_top2 = round(sum(p["revenue_exposure"] for p in top2) / rev_sum, 3)

    # Squad marketing pressure index (starters weighted)
    mkt_starters = mean("marketing_pressure", starters)
    pitch_starters = mean("pitch_impact", starters)
    rev_starters = mean("revenue_exposure", starters)

    # Fragile stars: high marketing, elevated minutes/injury risk
    fragile = [
        p for p in starters
        if p["marketing_pressure"] >= 75 and (p["minutes_risk"] >= 0.2 or p["injury_flag"] != "clear")
    ]

    # Pressure alpha candidates: marketing high AND clutch high
    alpha = [p for p in starters if p["marketing_pressure"] >= 70 and p["clutch_resilience"] >= 80]
    # Pressure risk: marketing high, clutch lower
    risk = [p for p in starters if p["pressure_gap"] >= 15]

    return {
        "team": team,
        "n_players": len(all_p),
        "n_starters": len(starters),
        "mean_pitch_impact_xi": pitch_starters,
        "mean_marketing_pressure_xi": mkt_starters,
        "mean_revenue_exposure_xi": rev_starters,
        "win_revenue_weight_xi": mean("win_revenue_weight", starters),
        "pitch_weighted_marketing": wmean("marketing_pressure", "pitch_impact", starters),
        "commercial_concentration_top2": concentration_top2,
        "top_revenue_players": [p["name"] for p in top2],
        "fragile_stars": [{"name": p["name"], "injury_flag": p["injury_flag"], "minutes_risk": p["minutes_risk"]} for p in fragile],
        "pressure_alpha": [p["name"] for p in alpha],
        "pressure_risk": [p["name"] for p in risk],
        # Scenario revenue multipliers (index points, not $)
        "scenario_brand_lift_if_win": round(0.6 * rev_starters + 0.4 * mkt_starters, 2),
        "scenario_brand_lift_if_loss": round(0.25 * rev_starters + 0.15 * mkt_starters, 2),
        "scenario_star_goal_boost": round(mean("revenue_exposure", [p for p in starters if "anytime_goal" in p["prop_lenses"]] or starters[:3]), 2),
    }


def build_player_layer() -> dict[str, Any]:
    esp = spain_players()
    arg = argentina_players()
    return {
        "schema_version": "1.0",
        "layer": "player_forecast_revenue_marketing",
        "index_defs": {
            "pitch_impact": "0–100 expected contribution to match outcome",
            "marketing_pressure": "0–100 media/public narrative load on player",
            "revenue_exposure": "0–100 commercial sensitivity of player brand to final result",
            "clutch_resilience": "0–100 historical ability to convert pressure into performance",
            "pressure_gap": "marketing_pressure − clutch_resilience (risk if large positive)",
            "win_revenue_weight": "blended commercial stake if team lifts trophy",
            "result_elasticity": "0–1 share of brand outcome driven by match result",
        },
        "players": {"ESP": esp, "ARG": arg},
        "aggregates": {
            "ESP": _agg(esp, "ESP"),
            "ARG": _agg(arg, "ARG"),
        },
        "matchup_notes": [
            "Messi (rev/mkt max) vs Yamal (heir narrative) is the primary commercial polarity",
            "Rodri anchors Spain pitch + secondary global brand without Messi-level pressure gap",
            "Emi Martínez: high marketing with very high clutch → pressure alpha, not risk",
            "Yamal: thigh_monitored + max marketing → fragile star; availability is revenue-at-risk",
            "ARG commercial concentration on Messi is higher half-life (365d) than any ESP player",
        ],
    }


def player_layer_to_features(layer: dict[str, Any]) -> dict[str, float]:
    """Numeric features for team model enrichment."""
    e = layer["aggregates"]["ESP"]
    a = layer["aggregates"]["ARG"]
    return {
        "xi_pitch_esp": e["mean_pitch_impact_xi"],
        "xi_pitch_arg": a["mean_pitch_impact_xi"],
        "xi_mkt_esp": e["mean_marketing_pressure_xi"],
        "xi_mkt_arg": a["mean_marketing_pressure_xi"],
        "xi_rev_esp": e["mean_revenue_exposure_xi"],
        "xi_rev_arg": a["mean_revenue_exposure_xi"],
        "xi_mkt_gap_arg_minus_esp": round(a["mean_marketing_pressure_xi"] - e["mean_marketing_pressure_xi"], 2),
        "xi_rev_gap_arg_minus_esp": round(a["mean_revenue_exposure_xi"] - e["mean_revenue_exposure_xi"], 2),
        "commercial_conc_esp": e["commercial_concentration_top2"],
        "commercial_conc_arg": a["commercial_concentration_top2"],
        "n_fragile_esp": float(len(e["fragile_stars"])),
        "n_fragile_arg": float(len(a["fragile_stars"])),
        "n_pressure_alpha_esp": float(len(e["pressure_alpha"])),
        "n_pressure_alpha_arg": float(len(a["pressure_alpha"])),
        "brand_lift_win_esp": e["scenario_brand_lift_if_win"],
        "brand_lift_win_arg": a["scenario_brand_lift_if_win"],
        "brand_lift_loss_esp": e["scenario_brand_lift_if_loss"],
        "brand_lift_loss_arg": a["scenario_brand_lift_if_loss"],
    }


def summarize_players(layer: dict[str, Any], top_n: int = 12) -> list[dict[str, Any]]:
    """Flat ranked list for report tables."""
    rows = []
    for team, plist in layer["players"].items():
        for p in plist:
            rows.append(p)
    rows.sort(key=lambda x: (-x["win_revenue_weight"], -x["pitch_impact"]))
    return rows[:top_n]


def player_markdown_tables(layer: dict[str, Any]) -> str:
    """Render full player tables for report."""
    lines: list[str] = []

    def table_for(team: str, title: str) -> None:
        lines.append(f"### {title}\n")
        lines.append(
            "| Player | Pos | XI | Age | Pitch | Mkt press | Rev exp | Clutch | Press gap | Win-rev wt | G/A | Flags |\n"
            "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |"
        )
        for p in layer["players"][team]:
            xi = "S" if p["starter"] else "B"
            ga = f"{p['tournament_g']}/{p['tournament_a']}"
            flags = []
            if p["injury_flag"] != "clear":
                flags.append(p["injury_flag"])
            if p["minutes_risk"] >= 0.2:
                flags.append(f"min_risk={p['minutes_risk']}")
            if p["sponsors_tier"] == "global":
                flags.append("global_brand")
            if p["pressure_gap"] >= 15:
                flags.append("press_risk")
            if p["name"] in layer["aggregates"][team]["pressure_alpha"]:
                flags.append("press_alpha")
            flag_s = ", ".join(flags) if flags else "—"
            lines.append(
                f"| {p['name']} | {p['position']} | {xi} | {p['age']} | "
                f"{p['pitch_impact']:.0f} | {p['marketing_pressure']:.0f} | {p['revenue_exposure']:.0f} | "
                f"{p['clutch_resilience']:.0f} | {p['pressure_gap']:+.0f} | {p['win_revenue_weight']:.0f} | "
                f"{ga} | {flag_s} |"
            )
        lines.append("")
        agg = layer["aggregates"][team]
        lines.append(
            f"**XI means** — pitch `{agg['mean_pitch_impact_xi']}` · "
            f"mkt `{agg['mean_marketing_pressure_xi']}` · rev `{agg['mean_revenue_exposure_xi']}` · "
            f"top2 concentration `{agg['commercial_concentration_top2']}` · "
            f"fragile: {', '.join(f['name'] for f in agg['fragile_stars']) or 'none'} · "
            f"pressure α: {', '.join(agg['pressure_alpha']) or 'none'}\n"
        )

    table_for("ESP", "Spain — player forecast × marketing × revenue")
    table_for("ARG", "Argentina — player forecast × marketing × revenue")
    return "\n".join(lines)


def revenue_scenarios(layer: dict[str, Any], p_esp_lift: float) -> dict[str, Any]:
    """Expected brand-lift indices weighted by model p(lift)."""
    e = layer["aggregates"]["ESP"]
    a = layer["aggregates"]["ARG"]
    p_arg = 1 - p_esp_lift
    # Expected brand lift (index) for each federation/player economy
    e_esp = p_esp_lift * e["scenario_brand_lift_if_win"] + p_arg * e["scenario_brand_lift_if_loss"]
    e_arg = p_arg * a["scenario_brand_lift_if_win"] + p_esp_lift * a["scenario_brand_lift_if_loss"]
    # Asymmetric: ARG Messi win has longer half-life
    messi = next(p for p in layer["players"]["ARG"] if p["player_id"] == "ARG-RW-MESSI")
    yamal = next(p for p in layer["players"]["ESP"] if p["player_id"] == "ESP-RW-YAMAL")
    return {
        "p_esp_lift": round(p_esp_lift, 4),
        "p_arg_lift": round(p_arg, 4),
        "expected_brand_lift_index_esp": round(e_esp, 2),
        "expected_brand_lift_index_arg": round(e_arg, 2),
        "messi_win_brand_mass": round(p_arg * messi["revenue_exposure"] * messi["result_elasticity"], 2),
        "yamal_win_brand_mass": round(p_esp_lift * yamal["revenue_exposure"] * yamal["result_elasticity"], 2),
        "messi_half_life_days": messi["brand_half_life_days"],
        "yamal_half_life_days": yamal["brand_half_life_days"],
        "interpretation": (
            "ARG has fatter short-tail global spike if wins (Messi half-life 365d); "
            "ESP has broader squad commercial distribution + Yamal multi-year trajectory if wins."
        ),
    }
