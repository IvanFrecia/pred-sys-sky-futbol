# Pred_sys_sKy × FIFA World Cup 2026™  
## Full Data Report Plan — Ratings · Financial Potential · Statistical Predictiveness

| Field | Value |
| --- | --- |
| **System codename** | `Pred_sys_sKy` |
| **Live as-of (UTC)** | `2026-07-19T06:31:56Z` |
| **Local stamp** | `2026-07-19 03:31 -03` |
| **Tournament state** | **Final Day** — Match 104 |
| **Fixture** | **Spain vs Argentina** · MetLife / NY-NJ Stadium · **15:00 ET** |
| **Path** | ESP beat FRA 2–0 (SF) · ARG beat ENG 1–2 (SF) · ENG 6–4 FRA (bronze) |
| **Report goal** | One multi-layer predictive system: *who wins*, *how markets/money move*, *how ratings update* — with historical beacon points and model discovery |
| **Status** | **PLAN v1.0** — iterate → implement → freeze post-final |

---

## 0. Executive summary

**Pred_sys_sKy** is a *hybrid predictive stack* (not a single model):

1. **Beacon-anchored** historical priors (WC 1930–2022 + WC2026 match-by-match).
2. **Dual statistical cores**: continuous (float) ratings/markets + binary outcomes.
3. **Model zoo + discovery** (linear baselines → nonlinear GBMs → sequence LSTM → match-context transformers).
4. **Live financial layer**: odds-implied prob, public money skew, prize/media/sponsor residual value.
5. **Timestamped live loop**: re-score every major information event (lineup, kickoff, goal, final whistle).

**Today’s decision frame (live):** Spain are market favorites to lift the trophy (~55–59% range across books / forecast tools); Argentina is public favorite by ticket share (~59–65% of bets). That **book vs public gap** is a primary financial-signal feature, not noise.

**Recommended architecture (v1):** multi-task ensemble — binary champion + multinomial 90' result + continuous rating delta + continuous fair odds — with **chronological validation** and a **naive Elo/odds baseline** that any deep model must beat.

---

## 1. Map your four Pred_sys questions → WC2026 products

| Pred_sys question | WC2026 product | Primary target type | Why |
| --- | --- | --- | --- |
| **Regressive or non-regressive?** | *Both* as separate heads | Continuous + discrete | Ratings/xG/odds = regression; win/draw/lose & lift-cup = classification |
| **ML nonlinear / LSTM / transformer / best model?** | Model-discovery ladder | Ensemble selection | Sparse international sample; deep nets only win on *sequence* & *text/context* slices |
| **Statistical float or binary?** | Dual output schema | Float + binary | Float for ranking/finance; binary for decisions & calibration |
| **Forecasting with historical beacon points?** | Event-time state machine | Time-indexed states | Beacons = fixed historical anchors (prior finals, Elo peaks, WC cycles) |

### 1.1 Regressive vs non-regressive (precise)

| Family | Targets | Examples | Metrics |
| --- | --- | --- | --- |
| **Regression (float)** | Continuous latent strength | Elo/FIFA points post-match; expected goals; fair win-prob; media value lift ($); jersey search index | MAE, RMSE, CRPS, calibration slope |
| **Classification (binary / multi)** | Discrete outcomes | `lift_trophy` (0/1); 90' W/D/L (3-class); BTTS; Over 2.5 | Log-loss, Brier, ECE, F1, ROC-AUC |
| **Ordinal / ranking** | Ordered preference | Tournament finish rank; Golden Boot rank | Spearman, NDCG |
| **Survival / duration** | Time-to-event | Minute of first goal; time to red card | C-index, IBS |

**Rule for Pred_sys_sKy:** never force one head. A *match state* emits **float ratings + binary decisions** from shared features.

### 1.2 Float vs binary — schema (report tables)

```text
match_id, ts_utc, team_a, team_b, stage
# FLOAT heads
p_win_a, p_draw, p_win_b          # multinomial probs (sum=1)
p_lift_a, p_lift_b                # incl. ET/pens
elo_a, elo_b, elo_delta_post
xg_pred_a, xg_pred_b, goals_total_exp
fair_odds_a, market_odds_a, edge_a
media_value_index, sponsor_exposure_index
# BINARY / multi heads
y_lift_a, y_lift_b                # post-match labels
y_90_result                       # {A,D,B}
y_btts, y_over25
# META
model_version, feature_hash, beacon_set_id
```

---

## 2. Live snapshot (as-of plan stamp) — ground truth for Report §A

### 2.1 Competitive state

| Item | Fact (live) |
| --- | --- |
| Finalists | Spain, Argentina |
| Kickoff | 19 Jul 2026, 15:00 ET, MetLife Stadium |
| Semi paths | ESP 2–0 FRA · ARG 2–1 ENG |
| Bronze | ENG 6–4 FRA |
| Narrative poles | Spain collective dominance / low goals conceded · Messi golden-boot race + late-game clutch |
| Spain form signal | Long unbeaten run; tournament defensive elite (≈1 goal conceded path cited in media power rankings) |
| Argentina form signal | Knockout resilience; Messi high attack power ranking; public money heavy |

### 2.2 Ratings beacons (use as features, not as “truth”)

| System | Spain | Argentina | Note |
| --- | --- | --- | --- |
| **World Football Elo** (≈18 Jul 2026) | **2232** (#1) | **2200** (#2) | Closest pure strength proxy for match models |
| **FIFA/Coca-Cola** (last official pre/during cycle) | Top-2 band | Top-1/2 band | Official points lag; still useful for sponsor/finance narratives |
| **Market “lift cup”** | ≈ **55–59%** favorite | ≈ **41–45%** | DraftKings/Kalshi/Athletic-class range; re-pull at T−6h, T−1h, kickoff |
| **Public tickets (3-way / lift)** | Minority of tickets | **Majority** (~59–65% tickets on ARG side in reported books) | Classic reverse-public feature |

### 2.3 Financial potential axes (not just prize money)

| Axis | What to model | Float target | Binary target |
| --- | --- | --- | --- |
| **Betting market** | Fair vs market edge; public skew | `edge_a`, `kelly_frac` | `market_beat_public` |
| **Prize & federation cash** | FIFA prize ladder by finish | `$ prize residual` | n/a post-final |
| **Media / broadcast residual** | Final viewership, ad rates, streaming peaks | `impressions_pred` | `record_viewership` |
| **Brand / kit / sponsor** | Search, retail, jersey spikes 0–14d post | `brand_lift_%` | `top_search_spike` |
| **Player asset** | Messi / Yamal / Rodri mark-to-narrative | `valuation_delta` | `ballon_boost` proxy |
| **Host city economy** | NY-NJ final day spend | `local_spend_$` | n/a (ex-post econ study) |

---

## 3. Architecture — Pred_sys_sKy stack

```mermaid
flowchart TB
  subgraph BEACONS["Historical Beacon Layer"]
    B1[WC 1930-2022 finals & KO paths]
    B2[Elo / FIFA monthly series]
    B3[Prior ESP vs ARG H2H + 2022 final]
    B4[48-team format novelty flags]
  end

  subgraph LIVE["Timestamped Live Layer"]
    L1[Match events xG shots cards]
    L2[Odds / Kalshi / book ladder]
    L3[Lineups injury news NLP]
    L4[Social / search velocity]
  end

  subgraph FEAT["Feature Factory"]
    F1[Static team strength]
    F2[Form rolling windows]
    F3[Tournament fatigue & travel]
    F4[Market microstructure]
    F5[Beacon distance features]
  end

  subgraph MODELS["Model Zoo + Discovery"]
    M0[Naive: Elo + Poisson]
    M1[Logistic / Multinomial GLM]
    M2[GBM nonlinear tabular]
    M3[LSTM sequence form]
    M4[Transformer match context]
    M5[Stacking meta-learner]
  end

  subgraph OUT["Report Outputs"]
    O1[p_lift + calibration]
    O2[Rating posteriors]
    O3[Financial edge & brand lift]
    O4[Scenario tree ET/pens]
  end

  BEACONS --> FEAT
  LIVE --> FEAT
  FEAT --> MODELS
  MODELS --> OUT
```

### 3.1 Historical beacon points (required set)

Define **beacon set `WC_BEACON_v1`**:

| Beacon ID | Anchor | Use |
| --- | --- | --- |
| `B_WC2022_FINAL` | ARG beat FRA (pens) | Path dependence of defending champion |
| `B_WC2010_ESP` | Spain last title | Spain “title drought vs style continuity” |
| `B_WC_REPEAT` | Brazil 1958–62 last consecutive | Prior on *repeat champion* rarity |
| `B_ELO_GAP_FINAL` | Historical finals by Elo gap | Map ΔElo → empirical win rates |
| `B_PUBLIC_VS_BOOK` | Historical finals where public ≠ book | Upset rate when tickets skew underdog |
| `B_AGE_STAR` | Finals with 35+ superstar minutes | Messi minutes / impact prior |
| `B_DEF_WALL` | Finals teams ≤1 goal conceded to final | Spain-style low xGA path prior |
| `B_FORMAT_48` | First 48-team WC | Uncertainty inflation hyperparameter |
| `B_HOST_NA` | First tri-host NA final in NJ | Travel/climate residual for both (neutral-ish) |

**Beacon distance feature pattern:**

\[
d(t, b) = f\big(\Delta\text{years}, \Delta\text{Elo}, \text{same confederation}, \text{same coach lineage}\big)
\]

Use inverse-distance weighted prior mixture:

\[
p_{\text{prior}} = \sum_b w_b\, p_b,\quad w_b \propto e^{-d(t,b)/\tau}
\]

### 3.2 Model ladder (discovery protocol)

Follow **ML best-practice discovery** (baselines first; chronological splits only).

| Stage | Model | Role | When it wins |
| --- | --- | --- | --- |
| **M0 Baseline** | Elo difference → logistic; independent Poisson goals | Must-beat | Always ship if deep models fail calibration |
| **M1 Linear/GLM** | Multinomial logistic on engineered features | Interpretability | Small-n international sample |
| **M2 Nonlinear tabular** | LightGBM / XGBoost / CatBoost | Main production candidate | Heterogeneous mixed features |
| **M3 LSTM / GRU** | Sequence of last 10–20 team matches (form, xG, rest days) | Form dynamics | When rolling form > static Elo |
| **M4 Transformer (end-case)** | Match-as-token sequence + news/lineup text | Context fusion | Lineup shocks, narrative momentum, multi-source |
| **M5 Stack** | Logistic meta on out-of-fold preds | Final ensemble | Reduces single-model brittleness |

#### Transformer “new end-case uses” for football (deliberate, not hype)

1. **Event stream encoder**: ordered tokens `(minute, event_type, x, y, player_role)` → in-play win prob path.  
2. **Cross-attention market↔pitch**: odds moves attend to live xG spikes (financial microstructure).  
3. **Lineup graph + text**: coach notes / injury reports as text tokens conditioned on formation graph.  
4. **Multi-match tournament memory**: attention over path-to-final (who beat whom, scorelines) as a short “document.”  
5. **Scenario generation**: conditional generation of plausible scorelines for stress tests (not as sole probability engine).

**Hard rule:** transformers are **not** default for 1-row final prediction. They earn a seat only if they improve **log-loss / Brier on chronological holdouts** vs M2.

### 3.3 Best-model discovery procedure (report §D)

1. **Freeze feature store** at each as-of timestamp (no leakage).  
2. **Chronological CV**: train on WC≤2018, validate 2022, walk-forward 2026 group→R32→…→final.  
3. **Baselines**: M0 always reported.  
4. **Identical splits** for all models.  
5. **Primary metrics**: log-loss (multinomial), Brier (lift_trophy), ECE calibration; secondary MAE on xG.  
6. **Bootstrap 95% CI** on metric deltas (M_k − M0).  
7. **Select** model if ΔBrier CI excludes 0 *and* calibration ECE ≤ 0.05 on KO stage.  
8. **Slice analysis**: favorites vs underdogs, high public-skew games, low-scoring paths.  
9. **Operational score**: latency, feature cost, explainability (SHAP for M2).  
10. **Promote** winner to `model_version` in live loop.

---

## 4. Feature store (minimum viable + extended)

### 4.1 Team strength & form (float)

- Elo pre-match, 12-month Elo trajectory, peak Elo  
- FIFA points + rank volatility  
- Rolling xG for / against (last 5, 10, tournament-only)  
- Rest days, travel km (48-team fatigue is material)  
- Knockout experience index (players with prior WC KO minutes)  
- Set-piece xG share, press intensity proxies  

### 4.2 Matchup & style

- Possession vs transition mismatch score  
- Aerial / pace differential  
- H2H residual after Elo adjustment  
- GK shot-stopping residual  

### 4.3 Market microstructure (finance)

- Opening vs current odds (steam)  
- Implied probs (de-vig multi-method: multiplicative, Shin)  
- Public ticket % vs money %  
- Prediction-market (Kalshi-class) mid  
- Line movement after lineup news  

### 4.4 Beacon & narrative

- Defending champion flag  
- Repeat-title historical base rate  
- Star age / minutes load (Messi)  
- Teen star breakout (Yamal-class)  
- NLP sentiment Δ 24h  

### 4.5 Financial potential features

- Pre-tournament sponsorship stack rank  
- Google/retail index for kits  
- Final-host DMA economics  
- Player market values (Capology/Transfermarkt-class proxies)  
- Expected prize step function by finish  

---

## 5. Full Data Report — document structure (deliverable outline)

**Title:** *Pred_sys_sKy Live Intelligence Report — FIFA World Cup 2026 Final Day*  
**Audience:** strategy / quant sports / media-finance / product  
**Cadence:** freeze at T−24h, T−6h, T−1h, kickoff, FT+15m, FT+24h  

### Report sections (full)

| § | Section | Contents | Pred_sys link |
| --- | --- | --- | --- |
| **A** | Live situation dashboard | Bracket, scores, kickoff, weather, referee, lineups | Timestamped state |
| **B** | Ratings stack | Elo, FIFA, power rankings, model latent strength | Float regression |
| **C** | Statistical predictiveness | p(W/D/L), p(lift), scoreline matrix, ET/pens tree | Binary + multi |
| **D** | Model discovery & selection | Ladder M0–M5, metrics, CI, winner | Best model for case |
| **E** | Historical beacon analysis | Prior finals analogous; base rates; uncertainty | Beacon forecasting |
| **F** | Financial potential | Odds edge, public skew, prize, media, brand lift scenarios | Float finance |
| **G** | Scenario book | 5–7 score paths + probability mass | Stress / narrative |
| **H** | Risk, bias, limits | Small-n, format shock, favorite-longshot, narrative bias | Governance |
| **I** | Post-match backtest plan | How labels close; rating updates; model log | Continuous learning |
| **J** | Appendix | Data dictionary, code paths, citations, feature hash | Reproducibility |

### §C depth (core predictiveness tables)

1. **Multinomial 90' table** — Spain / Draw / Argentina  
2. **Lift-cup table** — includes ET + pens (separate pens model if data allows)  
3. **Poisson / Dixon–Coles scoreline grid** (0–5 goals)  
4. **Totals & props** — Over 2.5, BTTS, Messi anytime, Yamal anytime  
5. **Calibration plot** — predicted vs empirical on historical finals slice  
6. **Sensitivity** — ±50 Elo, −1 key player, +public skew shock  

### §F depth (financial)

| Scenario | Condition | Model outputs |
| --- | --- | --- |
| **F1 Market-efficient** | No edge after de-vig | `edge ≈ 0` |
| **F2 Book-public divergence** | ARG tickets heavy, ESP price favorite | `fade_public` signal strength |
| **F3 Title narrative premium** | Messi farewell / repeat story | Brand lift upper band for ARG win |
| **F4 Style premium** | Spain control final | Longer-term federation/sponsor stability index |
| **F5 Host residual** | NY-NJ sellout economics | Local spend independent of winner |

**Unit economics style KPIs (report):**

- Expected log-growth (Kelly fraction capped)  
- Brier skill score vs market  
- Brand-lift $ per win probability point  
- Prize EV difference ESP vs ARG  

---

## 6. Implementation plan (iterate in 4 waves)

### Wave 0 — Freeze live truth (hours) ✅ plan-now / execute first

- [ ] Pull final odds ladder (books + prediction markets) at plan stamp + T−6h + kickoff  
- [ ] Snapshot Elo + FIFA + tournament stats (GF/GA/xG if available)  
- [ ] Confirm lineups when released  
- [ ] Write `snapshots/2026-07-19T{HHMM}Z.json`  

### Wave 1 — Data layer (1–2 days; can partial pre-final)

- [ ] Historical match table 1998–2026 (scores, Elo pre, stage, venue)  
- [ ] WC finals subset + beacon tags  
- [ ] Odds history where available (closing lines)  
- [ ] Feature store schema + validation tests  

### Wave 2 — Model ladder (2–4 days)

- [ ] M0 Elo-logistic + Poisson  
- [ ] M1 GLM multinomial  
- [ ] M2 LightGBM  
- [ ] M3 optional LSTM on club+intl sequence if data ready  
- [ ] M4 optional transformer only if text/event stream ready  
- [ ] Chrono CV + bootstrap CI + calibration  
- [ ] Select `model_version`  

### Wave 3 — Full report production (1–2 days)

- [ ] Notebook or pipeline: story-driven cells (analysis after every result cell)  
- [ ] §A–J markdown/PDF export  
- [ ] Charts: probability cones, score grid heatmap, calibration, money skew  
- [ ] Executive one-pager + full technical annex  

### Wave 4 — Close the loop (post-final +24h)

- [ ] Label outcomes; compute realized Brier/log-loss  
- [ ] Update Elo/FIFA posteriors  
- [ ] Brand/search lift measurement (0–72h)  
- [ ] Write **Post-Mortem Report v1.1** + model card amendments  

---

## 7. Immediate live model (v0 heuristic — ship today)

Until full discovery finishes, publish a **transparent ensemble prior**:

### 7.1 Components

| Component | Weight | Spain lift | Argentina lift | Rationale |
| --- | --- | --- | --- | --- |
| Elo gap (~32 pts) | 0.30 | ~0.56 | ~0.44 | Elo logistic prior |
| Market consensus | 0.35 | ~0.57 | ~0.43 | De-vig lift-cup |
| Tournament defense / xG path | 0.15 | ~0.60 | ~0.40 | Spain GA / control |
| Knockout clutch / champion prior | 0.10 | ~0.45 | ~0.55 | Defending champ + late goals |
| Public fade (mild) | 0.10 | ~0.53 | ~0.47 | Soft fade of extreme public ARG tickets |

**Illustrative blended (pre-lineup):**  
**p(Spain lift) ≈ 0.55–0.58** · **p(Argentina lift) ≈ 0.42–0.45**

### 7.2 90' multinomial sketch (needs Poisson fit)

- Spain control → lower variance scoring, draw mass elevated  
- Under 2.5 often priced favored in media — align totals model with Spain xGA path  
- Pens branch: if 90'+ET level, increase ARG historical shootout / clutch residual slightly  

> These numbers are **plan-time illustrations** for structure; Wave 0 must replace with fresh de-vig odds + fitted Poisson.

### 7.3 Decision rules (binary products)

| Product | Rule |
| --- | --- |
| Trophy pick | `argmax p_lift` with confidence band |
| Value flag | `edge = p_model − p_market`; flag if \|edge\| > 3pp and CI excludes 0 |
| Fade-public | if ticket% − money% gap large on underdog *and* model agrees with book → no fade; if model ≠ book → investigate |
| Ratings update | post-match Elo expected vs actual → residual = surprise index |

---

## 8. Validation, KPIs, risks

### 8.1 Predictive KPIs

| KPI | Target |
| --- | --- |
| Brier skill vs market (KO games 2018–2026) | \> 0 |
| Log-loss vs M0 | significant bootstrap |
| ECE | ≤ 0.05 |
| Scoreline RPS | beat independent Poisson |
| Feature stability | PSI < 0.2 wave-to-wave |

### 8.2 Financial KPIs

| KPI | Target |
| --- | --- |
| Simulated CLV (closing line value) | ≥ +1% on flagged edges |
| Kelly-capped bankroll path | no ruin; Sharpe-like growth |
| Brand-lift MAPE (72h) | track, no hard gate v1 |

### 8.3 Risks

| Risk | Mitigation |
| --- | --- |
| **Small-n** international finals | Strong baselines; hierarchical partial pooling |
| **48-team format novelty** | Uncertainty inflation; avoid overconfident tails |
| **Narrative overfitting** (Messi story) | Separate sentiment feature; ablate |
| **Odds leakage / delayed feeds** | Timestamp discipline; as-of joins only |
| **Public data quality** | Multi-source reconciliation table |
| **Gambling harm** | Report is analytical; no stake advice language in consumer exports |

---

## 9. Tooling & repo layout (proposed)

```text
Pred_sys_sKy_WC2026/
├── PLAN_FULL_DATA_REPORT.md          # this file
├── data/
│   ├── raw/
│   ├── interim/
│   └── processed/
├── snapshots/                        # timestamped live JSON
├── notebooks/
│   ├── 01_eda_beacons.ipynb
│   ├── 02_model_discovery.ipynb
│   └── 03_live_final_report.ipynb
├── src/
│   ├── features/
│   ├── models/   # m0_elo, m1_glm, m2_gbm, m3_lstm, m4_tfm, stack
│   ├── markets/  # devig, edge, kelly
│   └── report/   # render markdown/pdf
├── reports/
│   ├── LIVE_Tminus.md
│   └── POSTMORTEM.md
└── tests/
```

**Stack suggestion:** Python · pandas/polars · scikit-learn · lightgbm · (optional) pytorch for LSTM/transformer · matplotlib/plotly · great_expectations or pandera for schemas.

---

## 10. Iteration log

| Version | Date | Change |
| --- | --- | --- |
| **v1.0** | 2026-07-19 | Initial full plan: architecture, beacon set, model ladder, report outline, live snapshot, Wave 0–4 |
| v1.1 | (post-final) | Close labels, realized metrics, brand lift |
| v1.2 | (next) | Add full Dixon–Coles + pens model; automate snapshot cron |

---

## 11. Next actions (ordered)

1. **Approve scope:** final-only deep dive vs full-tournament retrospective + final.  
2. **Wave 0 snapshot script** — odds + Elo + team tournament stats → JSON.  
3. **Stand up M0/M1/M2** on historical WC KO for honest baselines.  
4. **Produce Report draft §A–C–F** pre-kickoff (even with v0 ensemble).  
5. **Post-FT auto backtest** and v1.1 postmortem.

---

## 12. Clarifying fork (product choice)

| Option | Scope | Time-to-value |
| --- | --- | --- |
| **A. Final Day Pack** | Spain–Argentina only + beacons | Same day |
| **B. Full Tournament Retro** | All 104 matches, model discovery, then final chapter | Multi-day |
| **C. Productized Pred_sys_sKy** | Reusable pipeline for club/WC/ Copa | Week+ |

**Recommendation:** **A now** (capture live alpha & narrative), **B immediately after** (scientific model discovery), **C** if this becomes a product line.

---

*Pred_sys_sKy — ratings are float posteriors; trophies are binary events; money is a third stochastic process. Model the three jointly, validate chronologically, and let discovery — not fashion — pick LSTM/transformer seats.*
