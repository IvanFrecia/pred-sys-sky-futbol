# Core_idea — Pred_sys_sKy skill backbone (v1.1 adopted)

**Status:** adopted · iterated with transparency flags  
**Module:** `src/players/context_final.py`  
**Report:** `reports/FINAL_CONTEXT_latest.md`  
**CLI:** `python -m src.cli context`

---

## Thesis

Live fitness \(F\) is a **first-class residual / near-orthogonal state** variable.  
It is **not** a reliable proxy for experience \(E\), leadership \(L\), or confidence \(C\).

Management capacity \(M\) is the **bridge** for a World Cup final.  
Readiness \(R\) is the joint function of residual physical state + traits + management.

**Wrong:** form ≈ fitness ≈ experience ≈ “good player.”  
**Right:** \(F \perp \{E, L\}\) is allowable (and often observed) in finals; sentiment \(S\) inflates both belief \(C\) and heat \(P\); \(M\) bridges; \(R = f(F, E, L, C, M, P_{\mathrm{eff}})\).

---

## Variables

| Symbol | Name | Range | Independence |
| --- | --- | --- | --- |
| \(F\) | Live fitness | [0,1] + band [lo, hi] | Residual **state** — update alone pre-KO |
| \(E\) | Experience | [0,1] | Trait stock |
| \(L\) | Leadership | [0,1] | Co-moves with \(E\) |
| \(C\) | Confidence | [0,1] | Inflated by \(S\) |
| \(P\) | Pressure load | [0,1] | Spectrum + spotlight |
| \(S\) | Global sentiment | [−1,1] | Public/media polarity |
| \(M\) | Manage under final | [0,1] | **Partially downstream** of \(E,L,C,F\) |
| \(R\) | Readiness | [0,1] | Joint output |

---

## Equations (tunable priors)

\[
P_{\mathrm{eff}} = P \times (1 - 0.50 \cdot M) \times (1 - 0.30 \cdot F)
\]

\[
R = w_F F + w_E E + w_L L + w_C C + w_M M + w_P (1 - P_{\mathrm{eff}})
\]

| Role class | \(w_F\) | \(w_E\) | \(w_L\) | \(w_C\) | \(w_M\) | \(w_P\) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| hybrid (base) | 0.22 | 0.14 | 0.12 | 0.16 | 0.22 | 0.14 |
| sprint_creation | **0.28** | 0.12 | 0.08 | 0.16 | 0.20 | 0.16 |
| organizational (GK/DM/CB) | **0.14** | 0.16 | **0.18** | 0.14 | **0.26** | 0.12 |

Weights renormalized per class. Structure keeps \(M\) dominant while \(F\) stays first-class; **higher \(w_F\)** for pure creation roles.

---

## Transparency flags (required)

1. **\(r\) coefficients and \(R\) weights are stylized priors** from this final’s starter scores — not large-sample external estimates. WC finals are a tiny dataset; treat \(r\) as **illustrative of the pattern**, not population parameters.
2. **\(F\) point estimates** use calibrated bands: Yamal **0.80–0.88** (point 0.84), Messi **0.78–0.85** (point 0.82) — aligned with coach-clearance / load-managed public signals while preserving relative \(F{-}E\) gaps and archetype contrast. Residual risk is carried via flags and \(F_{\mathrm{lo}}\).
3. **\(M\) is partially downstream** of \(E, L, C, F\) — bridge by design, not fully independent.
4. **Role sensitivity:** \(F\) weight on \(R\) is higher for sprint-creation than organizational roles.

---

## Patterns that survive iteration

- \(\mathrm{corr}(F,E)\), \(\mathrm{corr}(F,L)\) weak/negative in this final context (illustrative).
- \(S\) inflates \(C\) and \(P\) (dual-edged for Yamal; more productive for Messi fairytale).
- Same mid/high \(F\) band, different \(R\): Messi via high \(E{+}L{+}C{+}M\); Yamal creation role + elevated \(P/S\) + residual flag → toxic-pressure / management gap — **readiness claim, not talent claim**.
- Spain: slight body-stock edge + system buffers \(F\) variance.
- Argentina: superior \(E/L/M\) stock → higher aggregate \(R\).
- Highest \(M/R\) nodes: Rodri (ESP), Messi (ARG).

---

## Management under final context

| Profile | Action |
| --- | --- |
| High \(E,L\) + mid \(F\) | Minute management, set-pieces, emotional regulation — not full sprint 90+ |
| High \(F\) + low \(E\) | Simplify decisions; captains/structure absorb chaos |
| High \(S\) + high \(P\) | Process goals, narrative control > raw motivation |
| Residual \(F\) flag on high-heat creator | Role redesign (limited press, smart touches) — not hero-ball |
| Organizational roles | Leadership substitutes for fitness better than pure creation |

---

## Operational rule

**Pre-kickoff pure residual update:** refresh **only** \(F\) (and flags) from official medicals / warm-up observations. **Do not** touch \(E/L/C\) priors. Keeps historical library clean and live layer honest.

```bash
python -m src.cli context
```

---

*Adopted as Pred_sys_sKy skill backbone for WC final human-context readiness.*
