"""Generate full Pred_sys_sKy Data Report §A–J markdown."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.models.ensemble import run_model_zoo, ModelZooResult
from src.players.roster import (
    build_player_layer,
    player_markdown_tables,
    revenue_scenarios,
    summarize_players,
)
from src.progress import utc_now_iso, log_progress, ROOT, WINDOW_START_UTC, WINDOW_END_UTC, KICKOFF_UTC
from src.snapshot import load_latest

REPORT_DIR = ROOT / "reports"


def _pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def generate_report(snap: dict[str, Any] | None = None, result: ModelZooResult | None = None) -> Path:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    snap = snap or load_latest()
    result = result or run_model_zoo(snap)

    a = snap["teams"]["a"]
    b = snap["teams"]["b"]
    ts = utc_now_iso()
    pred = result.to_dict()

    # Player layer (from snap or rebuild)
    players = snap.get("players") or build_player_layer()
    pf = snap.get("player_features") or {}
    rev_scen = revenue_scenarios(players, result.p_lift_a)
    top_players = summarize_players(players, top_n=16)
    player_tables = player_markdown_tables(players)

    # persist predictions json (+ player commercial layer)
    pred_path = REPORT_DIR / "predictions_latest.json"
    pred_path.write_text(
        json.dumps(
            {
                "ts_utc": ts,
                "match_id": snap["match_id"],
                "predictions": pred,
                "player_features": pf,
                "revenue_scenarios": rev_scen,
                "top_players_by_win_revenue_weight": [
                    {
                        "name": p["name"],
                        "team": p["team"],
                        "pitch_impact": p["pitch_impact"],
                        "marketing_pressure": p["marketing_pressure"],
                        "revenue_exposure": p["revenue_exposure"],
                        "win_revenue_weight": p["win_revenue_weight"],
                        "pressure_gap": p["pressure_gap"],
                    }
                    for p in top_players
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    # full player export
    (REPORT_DIR / "players_latest.json").write_text(
        json.dumps({"ts_utc": ts, "players": players}, indent=2),
        encoding="utf-8",
    )

    disc = result.discovery
    agg_e = players["aggregates"]["ESP"]
    agg_a = players["aggregates"]["ARG"]

    top_rows = "\n".join(
        f"| {p['name']} | {p['team']} | {p['position']} | {p['pitch_impact']:.0f} | "
        f"{p['marketing_pressure']:.0f} | {p['revenue_exposure']:.0f} | {p['clutch_resilience']:.0f} | "
        f"{p['pressure_gap']:+.0f} | {p['win_revenue_weight']:.0f} | {p['brand_half_life_days']}d |"
        for p in top_players
    )

    md = f"""# Pred_sys_sKy Live Data Report — FIFA World Cup 2026 Final

| Field | Value |
| --- | --- |
| **System** | Pred_sys_sKy v0.1.1 |
| **Report generated (UTC)** | `{ts}` |
| **Snapshot ts** | `{snap.get("ts_utc")}` |
| **Match** | **{a["name"]} vs {b["name"]}** · Final · M104 |
| **Kickoff** | {snap["kickoff_local_et"]} · `{snap["kickoff_utc"]}` |
| **Venue** | {snap["venue"]["name"]} |
| **Referee** | {snap.get("referee", "TBD")} |
| **Delivery window** | `{WINDOW_START_UTC}` → `{WINDOW_END_UTC}` (8h green-light) |
| **Model selected** | `{result.selected}` |
| **Player layer** | {players["aggregates"]["ESP"]["n_players"]} ESP + {players["aggregates"]["ARG"]["n_players"]} ARG scored |

---

## Executive summary

**Float (ratings / markets):** Elo **{a["elo"]} (ESP #1)** vs **{b["elo"]} (ARG #2)** — gap **{a["elo"] - b["elo"]}** pts.  
**Binary (trophy):** Model ensemble **p({a["code"]} lift) = {_pct(result.p_lift_a)}** · **p({b["code"]} lift) = {_pct(result.p_lift_b)}**.  
**90' multinomial:** {a["code"]} {_pct(result.p_90_a)} · Draw {_pct(result.p_90_d)} · {b["code"]} {_pct(result.p_90_b)}.  
**Financial signal:** Public tickets lean **{b["code"]}** (~{_pct(snap["public"]["ticket_share_b"])} tickets) while books favor **{a["code"]}** — classic book/public divergence.  
**Edge (model − market, lift):** ESP **{result.edges["edge_lift_a_pp"]:+.2f} pp** · ARG **{result.edges["edge_lift_b_pp"]:+.2f} pp**.

**Player × revenue lens:** ARG XI carries **higher mean marketing pressure** ({agg_a["mean_marketing_pressure_xi"]}) and **revenue exposure** ({agg_a["mean_revenue_exposure_xi"]}) than ESP ({agg_e["mean_marketing_pressure_xi"]} / {agg_e["mean_revenue_exposure_xi"]}), concentrated on **Messi** (half-life **{rev_scen["messi_half_life_days"]}d**). ESP commercial mass is more **distributed** (Rodri + Yamal + Williams) with **Yamal** as fragile star (thigh monitored).  
**Expected brand-lift index (p-weighted):** ESP **{rev_scen["expected_brand_lift_index_esp"]}** · ARG **{rev_scen["expected_brand_lift_index_arg"]}**.

> Analytical system only — not betting advice. Kelly fractions & revenue indices are diagnostic (0–100 scores, not audited $).

---

## §A — Live situation dashboard

### Tournament state (timestamped)

| Item | Detail |
| --- | --- |
| Stage | Final (Match 104) |
| Semi-finals | ESP 2–0 FRA · ARG 2–1 ENG |
| Bronze | ENG 6–4 FRA |
| Format | First 48-team World Cup · tri-hosts CAN/MEX/USA |

### Team cards

| | **Spain (A)** | **Argentina (B)** |
| --- | --- | --- |
| Elo | {a["elo"]} (#{a["elo_rank"]}) | {b["elo"]} (#{b["elo_rank"]}) |
| FIFA pts (band) | {a["fifa_pts"]} | {b["fifa_pts"]} |
| Tournament GF/GA | {a["tournament_gf"]}/{a["tournament_ga"]} | {b["tournament_gf"]}/{b["tournament_ga"]} |
| Role | Control / low GA path | Defending champions |
| Star narrative | Collective + Yamal/Rodri | Messi ({b.get("star_goals", 8)}G/{b.get("star_assists", 4)}A) |
| Path | SF beat France 2–0 | SF beat England 2–1 |

### Data quality flags

| Feed | Quality |
| --- | --- |
| Elo | {snap["data_quality"]["elo"]} |
| Odds | {snap["data_quality"]["odds"]} |
| xG path | {snap["data_quality"]["xG"]} |
| Public splits | {snap["data_quality"]["public_splits"]} |
| Players / revenue indices | {snap["data_quality"].get("players", "n/a")} / {snap["data_quality"].get("revenue_indices", "n/a")} |

**Action:** re-run `pred-sky snapshot && pred-sky predict && pred-sky report` at T−6h / T−1h / kickoff.

---

## §A2 — Player forecast context × marketing pressure × revenue

Each player is scored on **pitch impact** (match forecast contribution), **marketing pressure** (narrative/public load), and **revenue exposure** (commercial sensitivity to the final result).  
**Pressure gap** = marketing − clutch (positive ⇒ attention exceeds proven conversion under load).

### Index legend

| Index | Meaning |
| --- | --- |
| Pitch | Expected contribution to win probability / game state |
| Mkt press | Media + public heat on the individual |
| Rev exp | Brand/sponsor sensitivity to personal + team result |
| Clutch | Resilience converting pressure → performance |
| Win-rev wt | Blended commercial stake if team lifts trophy |
| Half-life | Typical duration of result-driven brand lift |

### Top players by win-revenue weight (both teams)

| Player | Team | Pos | Pitch | Mkt | Rev | Clutch | Press gap | Win-rev | Half-life |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
{top_rows}

### Squad commercial aggregates

| Metric | Spain | Argentina | Read |
| --- | ---: | ---: | --- |
| Mean pitch (XI) | {agg_e["mean_pitch_impact_xi"]} | {agg_a["mean_pitch_impact_xi"]} | On-pitch quality mass |
| Mean marketing (XI) | {agg_e["mean_marketing_pressure_xi"]} | {agg_a["mean_marketing_pressure_xi"]} | Narrative load |
| Mean revenue exp (XI) | {agg_e["mean_revenue_exposure_xi"]} | {agg_a["mean_revenue_exposure_xi"]} | Commercial sensitivity |
| Top-2 rev concentration | {agg_e["commercial_concentration_top2"]} | {agg_a["commercial_concentration_top2"]} | Star dependency |
| Brand lift if **win** | {agg_e["scenario_brand_lift_if_win"]} | {agg_a["scenario_brand_lift_if_win"]} | Short-tail index |
| Brand lift if **loss** | {agg_e["scenario_brand_lift_if_loss"]} | {agg_a["scenario_brand_lift_if_loss"]} | Soft landing |
| Fragile stars | {", ".join(f["name"] for f in agg_e["fragile_stars"]) or "—"} | {", ".join(f["name"] for f in agg_a["fragile_stars"]) or "—"} | High mkt + minutes/injury risk |
| Pressure alpha | {", ".join(agg_e["pressure_alpha"]) or "—"} | {", ".join(agg_a["pressure_alpha"]) or "—"} | High mkt **and** high clutch |

### Result-weighted revenue / marketing scenarios

| Scenario quantity | Value | Note |
| --- | ---: | --- |
| p(ESP lift) | {_pct(rev_scen["p_esp_lift"])} | From ensemble |
| p(ARG lift) | {_pct(rev_scen["p_arg_lift"])} | From ensemble |
| E[brand lift index] ESP | {rev_scen["expected_brand_lift_index_esp"]} | p-weighted win/loss |
| E[brand lift index] ARG | {rev_scen["expected_brand_lift_index_arg"]} | p-weighted win/loss |
| Messi win brand mass | {rev_scen["messi_win_brand_mass"]} | p(ARG)×rev×elasticity |
| Yamal win brand mass | {rev_scen["yamal_win_brand_mass"]} | p(ESP)×rev×elasticity |

> {rev_scen["interpretation"]}

### Matchup notes (players)

{chr(10).join("- " + n for n in players.get("matchup_notes", []))}

### Full squad tables

{player_tables}

### Marketing pressure → performance pathways

| Pathway | Players (examples) | Forecast implication |
| --- | --- | --- |
| **Pressure alpha** | Messi, Emi Martínez, Rodri | High attention *helps* or is neutral — do not fade solely on hype |
| **Pressure risk** | Yamal (mkt ≫ clutch + injury flag) | Volatility on usage/efficiency; monitor lineup minute 0 |
| **Quiet core** | Laporte, Paredes, Cucurella | Pitch > brand; undervalued in media narratives |
| **Bench commercial** | Garnacho, Merino | Marketing without minutes — revenue noise, low pitch until sub |

**Operational rule for Pred_sys_sKy:** team win model stays primary; player layer adjusts **scenario variance**, **prop context**, and **§F revenue** — not a full replacement for Elo/market.

---

## §B — Ratings stack (float)

| System | Spain | Argentina | Interpretation |
| --- | --- | --- | --- |
| World Football Elo | **{a["elo"]}** | **{b["elo"]}** | Spain slight favorite on pure strength |
| FIFA points | {a["fifa_pts"]} | {b["fifa_pts"]} | Near parity; official lag |
| Model latent p(lift) | **{_pct(result.p_lift_a)}** | **{_pct(result.p_lift_b)}** | Ensemble posterior |
| Beacon prior control/clutch | {_pct(result.features["beacon_prior_control"])} | {_pct(result.features["beacon_prior_clutch"])} | History mixture |

**Post-match rating update rule (I):**  
`ΔElo = K · (score − expected)` with elevated K for finals; log residual as surprise index.

---

## §C — Statistical predictiveness

### C1. Lift the trophy (binary / two-class)

| Outcome | Model p | Market p (de-vig lift) | Edge |
| --- | --- | --- | --- |
| Spain lift | **{_pct(result.p_lift_a)}** | {_pct(result.features["market_p_lift_a"])} | {result.edges["edge_lift_a_pp"]:+.2f} pp |
| Argentina lift | **{_pct(result.p_lift_b)}** | {_pct(result.features["market_p_lift_b"])} | {result.edges["edge_lift_b_pp"]:+.2f} pp |

### C2. 90-minute result (multinomial)

| Spain win | Draw | Argentina win |
| --- | ---: | ---: |
| {_pct(result.p_90_a)} | {_pct(result.p_90_d)} | {_pct(result.p_90_b)} |

Market 90' de-vig: ESP {_pct(result.features["market_p_90_a"])} · Draw {_pct(result.features["market_p_90_d"])} · ARG {_pct(result.features["market_p_90_b"])}.

### C3. Top Poisson scorelines (0–5 grid)

| Score | p |
| --- | ---: |
"""
    for k, v in result.scoreline.items():
        md += f"| {k} | {_pct(v)} |\n"

    md += f"""
### C4. Totals context

Market O/U **{snap["market"]["totals"]["line"]}** with under favored in reported lines — aligned with Spain’s low-GA path (GA={a["tournament_ga"]}).

### C5. Scenario tree (qualitative mass)

1. **Spain control 1–0 / 2–0** — matches low-event final prior + defensive wall beacon.  
2. **1–1 → ET/pens** — elevated draw mass; ARG clutch residual rises.  
3. **Argentina late winner** — public narrative path; higher variance.  
4. **2–1 either side** — open final; both-teams-score mass.

---

## §D — Model discovery & selection

| Model | CV Brier (mean ± std) | Live p(ESP lift) |
| --- | --- | --- |
| M0 Elo+market+beacon | {disc["models"]["M0_elo_market"]["brier_mean"]:.4f} ± {disc["models"]["M0_elo_market"]["brier_std"]:.4f} | {_pct(result.models["M0_elo_market"]["p_lift_a"])} |
| M1 Logistic | {disc["models"]["M1_logistic"]["brier_mean"]:.4f} ± {disc["models"]["M1_logistic"]["brier_std"]:.4f} | {_pct(result.models["M1_logistic"]["p_lift_a"])} |
| M2 HistGradientBoosting | {disc["models"]["M2_hgb"]["brier_mean"]:.4f} ± {disc["models"]["M2_hgb"]["brier_std"]:.4f} | {_pct(result.models["M2_hgb"]["p_lift_a"])} |
| **M5 Stack blend** | inverse-Brier weights | **{_pct(result.p_lift_a)}** |

**CV winner (synthetic chrono history):** `{disc["selected_by_cv"]}`  
**Shipped head:** `{result.selected}` with weights `{json.dumps({k: round(v, 3) for k, v in disc["ensemble_weights"].items()})}`  

**LSTM / Transformer status:** *scaffolded as future seats* — not promoted until real event-stream / text corpora beat M2 on chronological holdout (see product roadmap).  

**Note:** {disc["note"]}

---

## §E — Historical beacon analysis

Active beacons: {", ".join(f"`{x}`" for x in snap.get("beacons_active", []))}

| Beacon theme | Pull on final |
| --- | --- |
| Defending champion path (2022) | Supports ARG clutch residual |
| Repeat title rarity | Mild penalty on ARG repeat |
| Small Elo gap finals | Near-coin + draw mass |
| Public ≠ book | Mild fade of public ARG tickets |
| Age-star finals | Messi late-game / pens residual |
| Defensive wall path | Supports ESP control + under |
| 48-team novelty | Probability shrink toward 0.5 |
| NA neutral final | Venue residual ≈ 0 |

Beacon mixture prior → control **{_pct(result.features["beacon_prior_control"])}** / clutch **{_pct(result.features["beacon_prior_clutch"])}**.

---

## §F — Financial potential (markets + player revenue / marketing)

### F1. Market microstructure

| Metric | Value |
| --- | --- |
| Public tickets ARG | {_pct(snap["public"]["ticket_share_b"])} |
| Public money ARG | {_pct(snap["public"]["money_share_b"])} |
| Book favorite | Spain (lift American {snap["market"]["lift_american"]["a"]}) |
| Model edge ESP | {result.edges["edge_lift_a_pp"]:+.2f} pp |
| Model edge ARG | {result.edges["edge_lift_b_pp"]:+.2f} pp |
| ¼-Kelly ESP (diagnostic) | {result.kelly["kelly_frac_a_quarter"]} |
| ¼-Kelly ARG (diagnostic) | {result.kelly["kelly_frac_b_quarter"]} |

### F2. Brand / media poles (team)

| Pole | Driver | Upside if wins |
| --- | --- | --- |
| Spain | Collective dynasty, Yamal era, Rodri control brand | Sustained federation/sponsor stability |
| Argentina | Messi fairytale / repeat bid, Dibu clutch persona | Global spike 0–72h — fatter short-tail |

### F2b. Player-level revenue vs marketing pressure (results linkage)

| Driver | ESP | ARG | Results linkage |
| --- | --- | --- | --- |
| Primary commercial node | Yamal + Rodri | **Messi** | Trophy multiplies personal brand |
| Secondary nodes | Williams, Olmo, Cubarsí | Lautaro, Enzo, Emi Martínez | Goals/assists/pens props |
| Marketing pressure (XI mean) | {agg_e["mean_marketing_pressure_xi"]} | {agg_a["mean_marketing_pressure_xi"]} | Public skew tracks ARG star heat |
| Revenue exposure (XI mean) | {agg_e["mean_revenue_exposure_xi"]} | {agg_a["mean_revenue_exposure_xi"]} | Sponsor sensitivity to final |
| Top-2 concentration | {agg_e["commercial_concentration_top2"]} | {agg_a["commercial_concentration_top2"]} | ARG more single-star dependent |
| E[brand lift] @ model p | {rev_scen["expected_brand_lift_index_esp"]} | {rev_scen["expected_brand_lift_index_arg"]} | Probability-weighted |

**Pressure → results (not the same as revenue):**

- **Messi / Emi / Rodri:** high marketing with high clutch → pressure *aligned* with forecast (do not auto-fade).
- **Yamal:** high marketing + injury monitor → **pressure risk**; limited minutes hit ESP pitch *and* commercial.
- **Quiet core (Laporte, Paredes, …):** high pitch / low marketing → underweighted by media.

**Win vs loss brand asymmetry:** ARG spike-shaped (Messi half-life {rev_scen["messi_half_life_days"]}d); ESP portfolio-shaped (Yamal {rev_scen["yamal_half_life_days"]}d + depth).

### F3. Host residual

NY-NJ final DMA spend is **largely winner-invariant** short-term; longer residual tracks champion **player** narratives (Messi farewell vs Yamal coronation).

### F4. Unit-economics style KPIs (track post-FT)

- Brier skill vs market close
- Realized CLV if any edge was flagged
- Brand-lift index 0–72h **by player** (Messi, Yamal, Rodri, Lautaro minimum)
- Prize step EV (winner − runner-up) — accounting, not prediction
- Player prop calibration vs pitch_impact ranks

---

## §G — Scenario book (condensed)

| ID | Scenario | Linked signal |
| --- | --- | --- |
| S1 | ESP 1–0 | Defense wall + under |
| S2 | ESP 2–0 / 2–1 | Control + quality chance |
| S3 | 1–1 FT → pens | Draw mass + ARG clutch |
| S4 | ARG 1–0 / 2–1 late | Public narrative / star |
| S5 | Open 2–2 / 3–2 | High variance; lower base rate given ESP GA |

---

## §H — Risks, bias, limits

1. **Small-n finals** — deep nets not trusted; ensemble + beacons.  
2. **Synthetic CV history** — discovery metrics are pipeline-valid, not yet full WC-table production cards.  
3. **Odds composite lag** — must re-snapshot.  
4. **Narrative overfit (Messi)** — isolated as features; ablate in retro.  
5. **48-team first** — explicit uncertainty inflation applied.  
6. **Not financial advice** — analytical report only.

---

## §I — Post-match backtest plan

At FT+15m and FT+24h:

```bash
pred-sky close --winner ESP|ARG --score-ft "X-Y" --et 0|1 --pens 0|1
pred-sky report --postmortem
```

Logs: realized Brier/log-loss, Elo update, edge resolution, brand-lift hooks.

---

## §J — Appendix

### Feature vector (live)

```json
{json.dumps(result.features, indent=2)}
```

### Predictions blob

```json
{json.dumps({k: pred[k] for k in ["p_lift_a","p_lift_b","p_90_a","p_90_d","p_90_b","edges","kelly","selected"]}, indent=2)}
```

### Reproduce

```bash
cd Documents/Pred_sys_sKy_WC2026
source .venv/bin/activate
python -m src.cli snapshot
python -m src.cli predict
python -m src.cli report
python -m src.cli status
```

### Product roadmap (A → C)

| Horizon | Deliverable |
| --- | --- |
| Done (A) | Final Day Pack: snapshot + zoo + report |
| Next | Real historical WC KO CSV replace synthetic |
| Next | LSTM form sequences on match chains |
| Next | Transformer event-stream / odds attention |
| C | Packaged CLI + config-driven sports beyond WC |

---

*Pred_sys_sKy — ratings are float posteriors; trophies are binary; money is a third process. Generated `{ts}`.*
"""

    out = REPORT_DIR / f"LIVE_REPORT_{ts.replace(':', '').replace('-', '')}.md"
    out.write_text(md, encoding="utf-8")
    latest = REPORT_DIR / "LIVE_REPORT_latest.md"
    latest.write_text(md, encoding="utf-8")
    log_progress("REPORT", f"Wrote {out.name}", {"path": str(out)})
    return out
