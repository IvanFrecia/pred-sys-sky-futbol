"""
Token-probability forecast (depth 1 / 2 / 3) with revenue values.

Vocabulary is discrete outcome "tokens" (not LLM subwords):
  D1 — next global result token (who lifts)
  D2 — path / scoreline tokens conditioned on D1
  D3 — player-event + commercial tokens conditioned on D1→D2

most_probable_next_token = argmax p(token | prefix) at each depth.
Revenue values are analytical index units (not audited USD).
"""

from __future__ import annotations

from typing import Any
import math

from src.models.ensemble import run_model_zoo, poisson_scoreline
from src.players.roster import build_player_layer, revenue_scenarios
from src.features.build_features import build_match_features


# --- Revenue base units (index points; scale later to $ if needed) ---
# Federation prize step + brand spike components (relative)
REV_PRIZE_WIN = 100.0
REV_PRIZE_LOSS = 55.0
REV_BRAND_BASE = 40.0
REV_HOST_DMA = 25.0  # largely winner-invariant


def _norm(dist: dict[str, float]) -> dict[str, float]:
    s = sum(dist.values()) or 1.0
    return {k: v / s for k, v in dist.items()}


def _topk(dist: dict[str, float], k: int = 5) -> list[dict[str, Any]]:
    items = sorted(dist.items(), key=lambda x: -x[1])[:k]
    return [{"token": t, "p": round(p, 6), "p_pct": round(100 * p, 2)} for t, p in items]


def _entropy(dist: dict[str, float]) -> float:
    h = 0.0
    for p in dist.values():
        if p > 0:
            h -= p * math.log(p, 2)
    return round(h, 4)


def build_token_forecast(snap: dict[str, Any], result: Any | None = None) -> dict[str, Any]:
    """
    Build depth-1/2/3 token probability forecast + revenue for most-probable paths.
    """
    result = result or run_model_zoo(snap)
    feats = build_match_features(snap)
    players = snap.get("players") or build_player_layer()
    rev_scen = revenue_scenarios(players, result.p_lift_a)

    # ========== DEPTH 1: lift trophy (most_probable_next_token global) ==========
    d1 = _norm({
        "ESP_LIFT": result.p_lift_a,
        "ARG_LIFT": result.p_lift_b,
    })
    d1_top = max(d1, key=d1.get)
    d1_p = d1[d1_top]

    # 90' multinomial as alternate D1 vocabulary (parallel channel)
    d1_90 = _norm({
        "ESP_WIN_90": result.p_90_a,
        "DRAW_90": result.p_90_d,
        "ARG_WIN_90": result.p_90_b,
    })
    d1_90_top = max(d1_90, key=d1_90.get)

    # ========== DEPTH 2: path + scoreline | D1 ==========
    # Path model: if lift ESP, split how they lifted; same for ARG
    # From 90' probs and lift probs, back out ET/pens mass
    # p(lift_A) = p(win_90_A) + p(draw_90)*p(A|ET/pens) + p(win_90_B is false path...)
    # Simplified structural:
    p90_a, p90_d, p90_b = result.p_90_a, result.p_90_d, result.p_90_b
    # Mass needing ET: approximately draw at 90; also some games go ET without 90 draw rare - ignore
    p_et_entry = p90_d
    # Among ET/pens deciders, slight ARG clutch residual
    p_esp_from_et = 0.48
    p_arg_from_et = 0.52
    # Check consistency with lift probs and renormalize softly
    # p_lift_a ≈ p90_a + p_et_entry * p_esp_from_et  (if no OT after regulation win)
    # Adjust p_esp_from_et to match lift
    # result.p_lift_a = p90_a * 1 + p90_d * p_esp_et + 0 * p90_b  (regulation wins always lift)
    # => p_esp_et = (p_lift_a - p90_a) / p90_d
    if p90_d > 1e-6:
        p_esp_from_et = float(min(0.85, max(0.15, (result.p_lift_a - p90_a) / p90_d)))
        p_arg_from_et = 1.0 - p_esp_from_et

    def path_tokens_for_lift(side: str) -> dict[str, float]:
        """P(path | side lifts)."""
        if side == "ESP":
            # regulation win vs ET/pens
            reg = p90_a
            et_pens = p90_d * p_esp_from_et
            # normalize to condition on ESP lift
            raw = {
                "ESP_REG_WIN": reg,
                "ESP_ET_WIN": et_pens * 0.55,
                "ESP_PENS_WIN": et_pens * 0.45,
            }
        else:
            reg = p90_b
            et_pens = p90_d * p_arg_from_et
            raw = {
                "ARG_REG_WIN": reg,
                "ARG_ET_WIN": et_pens * 0.50,
                "ARG_PENS_WIN": et_pens * 0.50,  # ARG pens residual
            }
        return _norm(raw)

    d2_by_d1 = {
        "ESP_LIFT": path_tokens_for_lift("ESP"),
        "ARG_LIFT": path_tokens_for_lift("ARG"),
    }

    # Joint D1×D2
    joint_d2: dict[str, float] = {}
    for d1_tok, p1 in d1.items():
        for d2_tok, p2 in d2_by_d1[d1_tok].items():
            joint_d2[f"{d1_tok}>{d2_tok}"] = p1 * p2
    joint_d2 = _norm(joint_d2)
    d2_top_joint = max(joint_d2, key=joint_d2.get)

    # Scoreline tokens (unconditional 90' grid) + conditional on D1
    lam_a = 1.15 + 0.35 * (result.p_lift_a - 0.5) - 0.05 * feats.get("ga_a", 1)
    lam_b = 1.05 - 0.35 * (result.p_lift_a - 0.5)
    lam_a, lam_b = max(0.4, lam_a), max(0.4, lam_b)
    grid = poisson_scoreline(lam_a, lam_b, max_goals=4)
    score_tokens = {f"SCORE_{k}": v for k, v in grid.items() if not k.startswith("_")}
    score_tokens = _norm(score_tokens)
    score_top = max(score_tokens, key=score_tokens.get)

    # Scorelines consistent with each lift (ESP goals > ARG for reg, etc. — soft)
    def scores_given_lift(side: str) -> dict[str, float]:
        out = {}
        for k, v in grid.items():
            if k.startswith("_"):
                continue
            i, j = map(int, k.split("-"))
            if side == "ESP" and i > j:
                out[f"SCORE_{k}"] = v
            elif side == "ARG" and j > i:
                out[f"SCORE_{k}"] = v
            elif i == j:
                # draw scorelines feed ET path — half mass to each narrative
                out[f"SCORE_{k}_TO_ET"] = v * 0.5
        return _norm(out) if out else {"SCORE_1-0": 1.0}

    d2_score_by_d1 = {
        "ESP_LIFT": scores_given_lift("ESP"),
        "ARG_LIFT": scores_given_lift("ARG"),
    }

    # ========== DEPTH 3: player-event tokens | D1, D2 ==========
    # Commercial + prop-style tokens conditional on winner
    messi = next(p for p in players["players"]["ARG"] if p["player_id"] == "ARG-RW-MESSI")
    yamal = next(p for p in players["players"]["ESP"] if p["player_id"] == "ESP-RW-YAMAL")
    rodri = next(p for p in players["players"]["ESP"] if p["player_id"] == "ESP-DM-RODRI")
    lautaro = next(p for p in players["players"]["ARG"] if p["player_id"] == "ARG-ST-LAUTARO")
    emi = next(p for p in players["players"]["ARG"] if p["player_id"] == "ARG-GK-MARTINEZ")

    def d3_given(d1_tok: str, d2_tok: str) -> dict[str, float]:
        """Player/commercial event tokens under a path."""
        pens = "PENS" in d2_tok
        et = "ET" in d2_tok or pens
        if d1_tok == "ESP_LIFT":
            raw = {
                "EVT_YAMAL_GOAL": 0.22 if not pens else 0.12,
                "EVT_YAMAL_ASSIST": 0.18,
                "EVT_RODRI_CONTROL_MATCH": 0.35,  # narrative control token
                "EVT_OYARZABAL_GOAL": 0.20,
                "EVT_MESSI_GOAL_LOSS": 0.14,  # star scores in defeat
                "EVT_CLEAN_SHEET_ESP": 0.28 if "REG" in d2_tok else 0.15,
                "EVT_NO_YAMAL_GOAL": 0.55,
                "COM_ESP_KIT_SPIKE": 0.40,
                "COM_YAMAL_BRAND_SPIKE": 0.45,
                "COM_RODRI_LEADER_NARRATIVE": 0.30,
            }
            if yamal["injury_flag"] != "clear":
                raw["EVT_YAMAL_LIMITED_MIN"] = 0.22
                raw["EVT_YAMAL_GOAL"] *= 0.85
        else:
            raw = {
                "EVT_MESSI_GOAL": 0.32 if not pens else 0.18,
                "EVT_MESSI_ASSIST": 0.22,
                "EVT_LAUTARO_GOAL": 0.26,
                "EVT_EMI_PENS_HERO": 0.40 if pens else 0.05,
                "EVT_ALVAREZ_GOAL": 0.18,
                "EVT_YAMAL_GOAL_LOSS": 0.16,
                "EVT_NO_MESSI_GOAL": 0.45,
                "COM_MESSI_FAIRYTALE_SPIKE": 0.55,
                "COM_ARG_KIT_SPIKE": 0.48,
                "COM_EMI_CLUTCH_NARRATIVE": 0.25 if pens or et else 0.12,
            }
        # not mutually exclusive fully — treat as independent Bernoulli-ish then
        # for "next token" we use a mutually exclusive commercial focus set
        focus = {}
        if d1_tok == "ESP_LIFT":
            focus = {
                "TOK_YAMAL_DECIDER": raw.get("EVT_YAMAL_GOAL", 0.2) * 0.5 + 0.08,
                "TOK_RODRI_MASTERCLASS": raw.get("EVT_RODRI_CONTROL_MATCH", 0.3) * 0.45,
                "TOK_OYARZABAL_WINNER": raw.get("EVT_OYARZABAL_GOAL", 0.2) * 0.4,
                "TOK_SQUAD_COLLECTIVE": 0.22,
                "TOK_LATE_ESP_SETPIECE": 0.12,
            }
            if pens:
                focus["TOK_ESP_PENS_TAKER_HERO"] = 0.18
                focus["TOK_SQUAD_COLLECTIVE"] = 0.15
        else:
            focus = {
                "TOK_MESSI_DECIDER": raw.get("EVT_MESSI_GOAL", 0.3) * 0.55 + 0.10,
                "TOK_LAUTARO_FINISHER": raw.get("EVT_LAUTARO_GOAL", 0.25) * 0.45,
                "TOK_MESSI_ASSIST_CHAIN": raw.get("EVT_MESSI_ASSIST", 0.2) * 0.4,
                "TOK_DEFENSE_GRIND": 0.14,
                "TOK_ALVAREZ_PRESS": 0.10,
            }
            if pens:
                focus["TOK_EMI_PENS_HERO"] = 0.28
                focus["TOK_MESSI_DECIDER"] *= 0.7
        return _norm(focus)

    # Most probable D1 → D2 path, then D3
    # Chain: most_probable at each depth given previous most_probable
    chain_d1 = d1_top
    chain_d2_dist = d2_by_d1[chain_d1]
    chain_d2 = max(chain_d2_dist, key=chain_d2_dist.get)
    chain_d3_dist = d3_given(chain_d1, chain_d2)
    chain_d3 = max(chain_d3_dist, key=chain_d3_dist.get)

    # Joint path probability for top chain
    p_chain = d1[chain_d1] * chain_d2_dist[chain_d2] * chain_d3_dist[chain_d3]

    # Also compute top-3 full chains by enumerating
    chains = []
    for d1_tok, p1 in d1.items():
        for d2_tok, p2 in d2_by_d1[d1_tok].items():
            d3dist = d3_given(d1_tok, d2_tok)
            for d3_tok, p3 in d3dist.items():
                chains.append({
                    "tokens": [d1_tok, d2_tok, d3_tok],
                    "path": f"{d1_tok} > {d2_tok} > {d3_tok}",
                    "p_d1": p1,
                    "p_d2_given_d1": p2,
                    "p_d3_given_d1d2": p3,
                    "p_joint": p1 * p2 * p3,
                })
    chains.sort(key=lambda x: -x["p_joint"])
    top_chains = chains[:8]
    for c in top_chains:
        for k in ("p_d1", "p_d2_given_d1", "p_d3_given_d1d2", "p_joint"):
            c[k] = round(c[k], 6)
            c[f"{k}_pct"] = round(100 * c[k], 3)

    # ========== REVENUE VALUES for tokens ==========
    def revenue_for_d1(tok: str) -> dict[str, float]:
        if tok == "ESP_LIFT":
            brand = players["aggregates"]["ESP"]["scenario_brand_lift_if_win"]
            return {
                "prize_index": REV_PRIZE_WIN,
                "brand_index": brand,
                "host_dma_index": REV_HOST_DMA,
                "star_spike_index": yamal["revenue_exposure"] * yamal["result_elasticity"] * 0.55
                + rodri["revenue_exposure"] * rodri["result_elasticity"] * 0.35,
                "total_revenue_index": round(
                    REV_PRIZE_WIN + brand + REV_HOST_DMA
                    + yamal["revenue_exposure"] * 0.25 + rodri["revenue_exposure"] * 0.15,
                    2,
                ),
            }
        brand = players["aggregates"]["ARG"]["scenario_brand_lift_if_win"]
        return {
            "prize_index": REV_PRIZE_WIN,
            "brand_index": brand,
            "host_dma_index": REV_HOST_DMA,
            "star_spike_index": messi["revenue_exposure"] * messi["result_elasticity"] * 0.70
            + emi["revenue_exposure"] * emi["result_elasticity"] * 0.15,
            "total_revenue_index": round(
                REV_PRIZE_WIN + brand + REV_HOST_DMA
                + messi["revenue_exposure"] * 0.45 + lautaro["revenue_exposure"] * 0.10,
                2,
            ),
        }

    def revenue_for_d3(d1_tok: str, d3_tok: str) -> dict[str, float]:
        base = revenue_for_d1(d1_tok)["total_revenue_index"]
        boost = {
            "TOK_MESSI_DECIDER": 28.0,
            "TOK_MESSI_ASSIST_CHAIN": 18.0,
            "TOK_EMI_PENS_HERO": 16.0,
            "TOK_LAUTARO_FINISHER": 12.0,
            "TOK_YAMAL_DECIDER": 24.0,
            "TOK_RODRI_MASTERCLASS": 14.0,
            "TOK_OYARZABAL_WINNER": 11.0,
            "TOK_SQUAD_COLLECTIVE": 8.0,
            "TOK_ESP_PENS_TAKER_HERO": 10.0,
            "TOK_DEFENSE_GRIND": 6.0,
            "TOK_ALVAREZ_PRESS": 7.0,
            "TOK_LATE_ESP_SETPIECE": 9.0,
        }.get(d3_tok, 5.0)
        half_life = messi["brand_half_life_days"] if "MESSI" in d3_tok else (
            yamal["brand_half_life_days"] if "YAMAL" in d3_tok else 21
        )
        return {
            "path_revenue_index": round(base + boost, 2),
            "token_brand_boost": boost,
            "brand_half_life_days": half_life,
            "expected_revenue_index": None,  # filled with joint p
        }

    # Revenue for each D1 token + expected value
    d1_rev = {}
    for tok, p in d1.items():
        r = revenue_for_d1(tok)
        # loser side gets prize loss residual for federation
        r["expected_revenue_index"] = round(p * r["total_revenue_index"], 2)
        r["p"] = round(p, 6)
        d1_rev[tok] = r

    # EV total (winner-side commercial stack only — exclusive)
    ev_winner_stack = sum(d1_rev[t]["expected_revenue_index"] for t in d1_rev)

    # Top chain revenues
    for c in top_chains:
        d1_tok, d2_tok, d3_tok = c["tokens"]
        r3 = revenue_for_d3(d1_tok, d3_tok)
        r3["expected_revenue_index"] = round(c["p_joint"] * r3["path_revenue_index"], 4)
        # path-type modifier
        if "PENS" in d2_tok:
            r3["path_revenue_index"] = round(r3["path_revenue_index"] + 8.0, 2)  # pens drama premium
            r3["expected_revenue_index"] = round(c["p_joint"] * r3["path_revenue_index"], 4)
        if "ET" in d2_tok and "PENS" not in d2_tok:
            r3["path_revenue_index"] = round(r3["path_revenue_index"] + 4.0, 2)
            r3["expected_revenue_index"] = round(c["p_joint"] * r3["path_revenue_index"], 4)
        c["revenue"] = r3

    # Greedy chain = argmax at each depth given prefix (classic next-token decoding)
    greedy_path = f"{chain_d1} > {chain_d2} > {chain_d3}"
    greedy_chain = next(c for c in chains if c["path"] == greedy_path)
    greedy_rev = greedy_chain["revenue"]

    # Global MAP = max joint p over full chains (may differ from greedy when D3 is peakier on lower-p D1)
    global_map_chain = top_chains[0]
    global_map_rev = global_map_chain["revenue"]

    # Depth-wise most_probable_next_token summary
    mpnt = {
        "depth_1": {
            "most_probable_next_token": d1_top,
            "p": round(d1_p, 6),
            "p_pct": round(100 * d1_p, 2),
            "vocab": {k: round(v, 6) for k, v in d1.items()},
            "topk": _topk(d1, 2),
            "entropy_bits": _entropy(d1),
            "revenue": d1_rev[d1_top],
            "alt_channel_90": {
                "most_probable_next_token": d1_90_top,
                "p": round(d1_90[d1_90_top], 6),
                "vocab": {k: round(v, 6) for k, v in d1_90.items()},
            },
        },
        "depth_2": {
            "prefix": chain_d1,
            "most_probable_next_token": chain_d2,
            "p_given_prefix": round(chain_d2_dist[chain_d2], 6),
            "p_pct_given_prefix": round(100 * chain_d2_dist[chain_d2], 2),
            "p_joint_with_prefix": round(d1[chain_d1] * chain_d2_dist[chain_d2], 6),
            "vocab_given_prefix": {k: round(v, 6) for k, v in chain_d2_dist.items()},
            "topk_given_prefix": _topk(chain_d2_dist, 3),
            "topk_joint": _topk(joint_d2, 5),
            "scoreline_channel": {
                "most_probable_next_token": score_top,
                "p": round(score_tokens[score_top], 6),
                "topk": _topk(score_tokens, 5),
                "given_most_probable_d1": _topk(d2_score_by_d1[chain_d1], 5),
            },
            "entropy_bits_given_prefix": _entropy(chain_d2_dist),
        },
        "depth_3": {
            "prefix": f"{chain_d1} > {chain_d2}",
            "most_probable_next_token": chain_d3,
            "p_given_prefix": round(chain_d3_dist[chain_d3], 6),
            "p_pct_given_prefix": round(100 * chain_d3_dist[chain_d3], 2),
            "p_joint_full_chain": round(p_chain, 6),
            "vocab_given_prefix": {k: round(v, 6) for k, v in chain_d3_dist.items()},
            "topk_given_prefix": _topk(chain_d3_dist, 5),
            "entropy_bits_given_prefix": _entropy(chain_d3_dist),
            "revenue": greedy_rev,
        },
    }

    # Also D3 under ARG most-likely if different commercial story
    alt_d1 = "ARG_LIFT" if chain_d1 == "ESP_LIFT" else "ESP_LIFT"
    alt_d2 = max(d2_by_d1[alt_d1], key=d2_by_d1[alt_d1].get)
    alt_d3_dist = d3_given(alt_d1, alt_d2)
    alt_d3 = max(alt_d3_dist, key=alt_d3_dist.get)

    return {
        "schema_version": "1.0",
        "layer": "token_prob_forecast_d1_d2_d3",
        "match_id": snap.get("match_id"),
        "ts_note": "Revenue indices are analytical units (not USD). Scale factor configurable.",
        "most_probable_next_token": {
            "depth_1": mpnt["depth_1"]["most_probable_next_token"],
            "depth_2": mpnt["depth_2"]["most_probable_next_token"],
            "depth_3": mpnt["depth_3"]["most_probable_next_token"],
            "greedy_chain": greedy_path,
            "greedy_p_joint": greedy_chain["p_joint"],
            "greedy_revenue_path_index": greedy_rev["path_revenue_index"],
            "greedy_revenue_expected_index": greedy_rev["expected_revenue_index"],
            "global_map_chain": global_map_chain["path"],
            "global_map_p_joint": global_map_chain["p_joint"],
            "global_map_revenue_path_index": global_map_rev["path_revenue_index"],
            "global_map_revenue_expected_index": global_map_rev["expected_revenue_index"],
            "note": (
                "greedy = argmax next-token at each depth | prefix; "
                "global_map = argmax joint p(D1,D2,D3) — can differ if D3 peaks under lower-p D1"
            ),
        },
        "depth": mpnt,
        "top_chains": top_chains,
        "d1_revenue_table": d1_rev,
        "expected_winner_revenue_stack": round(ev_winner_stack, 2),
        "revenue_scenarios_team": rev_scen,
        "alt_runner_up_chain": {
            "path": f"{alt_d1} > {alt_d2} > {alt_d3}",
            "p_d1": round(d1[alt_d1], 6),
            "p_d2_given_d1": round(d2_by_d1[alt_d1][alt_d2], 6),
            "p_d3_given_d1d2": round(alt_d3_dist[alt_d3], 6),
            "p_joint": round(d1[alt_d1] * d2_by_d1[alt_d1][alt_d2] * alt_d3_dist[alt_d3], 6),
            "revenue": revenue_for_d3(alt_d1, alt_d3),
        },
        "lambdas": {"lam_esp": round(lam_a, 3), "lam_arg": round(lam_b, 3)},
        "p_esp_from_et_pens": round(p_esp_from_et, 4),
    }


def render_token_forecast_md(tf: dict[str, Any]) -> str:
    mp = tf["most_probable_next_token"]
    d1 = tf["depth"]["depth_1"]
    d2 = tf["depth"]["depth_2"]
    d3 = tf["depth"]["depth_3"]

    def tok_table(rows: list[dict], title: str) -> str:
        lines = [
            f"#### {title}",
            "",
            "| Rank | Token | p | p% |",
            "| ---: | --- | ---: | ---: |",
        ]
        for i, r in enumerate(rows, 1):
            lines.append(f"| {i} | `{r['token']}` | {r['p']:.4f} | {r['p_pct']:.2f}% |")
        lines.append("")
        return "\n".join(lines)

    chains_md = [
        "| Rank | Path (D1 > D2 > D3) | p joint | p% | Rev path idx | E[rev] idx |",
        "| ---: | --- | ---: | ---: | ---: | ---: |",
    ]
    for i, c in enumerate(tf["top_chains"][:6], 1):
        rev = c["revenue"]
        chains_md.append(
            f"| {i} | `{c['path']}` | {c['p_joint']:.4f} | {c['p_joint_pct']:.2f}% | "
            f"{rev['path_revenue_index']} | {rev['expected_revenue_index']} |"
        )

    d1_rev_md = [
        "| Token | p | Prize | Brand | Host | Star spike | Total rev idx | E[rev] |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for tok, r in tf["d1_revenue_table"].items():
        d1_rev_md.append(
            f"| `{tok}` | {r['p']:.4f} | {r['prize_index']} | {r['brand_index']} | "
            f"{r['host_dma_index']} | {r['star_spike_index']:.1f} | {r['total_revenue_index']} | "
            f"{r['expected_revenue_index']} |"
        )

    alt = tf["alt_runner_up_chain"]
    md = f"""# Token probability forecast — depth 1 / 2 / 3 + revenue

## Most probable next token (MPNT)

| Depth | most_probable_next_token | p (context) | Revenue |
| ---: | --- | ---: | --- |
| **1** | `{mp['depth_1']}` | {d1['p_pct']:.2f}% (unconditional) | total idx **{d1['revenue']['total_revenue_index']}** · E **{d1['revenue']['expected_revenue_index']}** |
| **2** | `{mp['depth_2']}` | {d2['p_pct_given_prefix']:.2f}% \| `{d2['prefix']}` | path joint p={d2['p_joint_with_prefix']:.4f} |
| **3** | `{mp['depth_3']}` | {d3['p_pct_given_prefix']:.2f}% \| `{d3['prefix']}` | path idx **{d3['revenue']['path_revenue_index']}** · E **{d3['revenue']['expected_revenue_index']}** |

### Greedy next-token chain (argmax | prefix)

`{mp['greedy_chain']}`  
**p(joint)** = **{mp['greedy_p_joint']:.4f}** ({100*mp['greedy_p_joint']:.2f}%)  
**Revenue path index** = **{mp['greedy_revenue_path_index']}** · **E[rev|chain]** = **{mp['greedy_revenue_expected_index']}**

### Global MAP joint chain (argmax p(D1,D2,D3))

`{mp['global_map_chain']}`  
**p(joint)** = **{mp['global_map_p_joint']:.4f}** ({100*mp['global_map_p_joint']:.2f}%)  
**Revenue path index** = **{mp['global_map_revenue_path_index']}** · **E[rev|chain]** = **{mp['global_map_revenue_expected_index']}**

> {mp['note']}  
> Token vocab = discrete match/commercial outcomes. Revenue = analytical index (not USD).

---

## Depth 1 — lift trophy tokens

Entropy: **{d1['entropy_bits']} bits**

{tok_table(d1['topk'], "D1 top tokens")}

{chr(10).join(d1_rev_md)}

**Alt channel (90' result):** most_probable = `{d1['alt_channel_90']['most_probable_next_token']}` (p={d1['alt_channel_90']['p']:.4f})

---

## Depth 2 — path tokens | D1 = `{d2['prefix']}`

Entropy | prefix: **{d2['entropy_bits_given_prefix']} bits**

{tok_table(d2['topk_given_prefix'], "D2 top | D1")}

{tok_table(d2['topk_joint'], "D2 joint (D1>D2)")}

### Scoreline channel (parallel)

Most probable score token: `{d2['scoreline_channel']['most_probable_next_token']}` (p={d2['scoreline_channel']['p']:.4f})

{tok_table(d2['scoreline_channel']['topk'], "Unconditional score tokens")}

{tok_table(d2['scoreline_channel']['given_most_probable_d1'], "Score tokens | most probable D1")}

---

## Depth 3 — player/commercial tokens | `{d3['prefix']}`

Entropy | prefix: **{d3['entropy_bits_given_prefix']} bits**

{tok_table(d3['topk_given_prefix'], "D3 top | D1>D2")}

---

## Top joint chains (D1 → D2 → D3) + revenue

{chr(10).join(chains_md)}

### Runner-up commercial chain (2nd D1 mass)

`{alt['path']}` · p_joint={alt['p_joint']:.4f} · rev path idx={alt['revenue']['path_revenue_index']}

---

## Expected revenue stack (winner-side exclusive)

**Σ_t p(t)·rev(t) [D1]** = **{tf['expected_winner_revenue_stack']}** index units

Team brand scenarios: ESP E[lift brand]={tf['revenue_scenarios_team']['expected_brand_lift_index_esp']} · ARG={tf['revenue_scenarios_team']['expected_brand_lift_index_arg']}

---

*Pred_sys_sKy token forecast — greedy MAP chain uses most_probable_next_token at each depth.*
"""
    return md
