"""
WC Final context layer — Core_idea skill backbone (adopted, iterated).

Live fitness F is a first-class residual / near-orthogonal **state** variable.
It is not a reliable proxy for experience E, leadership L, or confidence C.
Management M is the bridge for a World Cup final; readiness R is the joint
function of residual physical state + trait + management capacity.

See CORE_IDEA.md and TRANSPARENCY flags embedded below.
"""

from __future__ import annotations

from typing import Any
import math

from src.players.roster import build_player_layer
from src.players.star_spectrum import (
    enrich_player_star_layer,
    pressure_spectrum,
    LIVE_MV_BOOK,
)


# ---------------------------------------------------------------------------
# TRANSPARENCY (required) — stylized priors, not population parameters
# ---------------------------------------------------------------------------

TRANSPARENCY: dict[str, Any] = {
    "core_idea_version": "1.1-adopted",
    "status": "skill_backbone",
    "flags": [
        (
            "Correlation coefficients r and base R weights are **stylized priors** "
            "from scores assigned to this final’s starters — not external empirical "
            "estimates from a large historical sample. WC finals are a tiny dataset; "
            "treat r as illustrative of the pattern, not population parameters."
        ),
        (
            "Absolute F point estimates use calibrated bands (Yamal ~0.80–0.88, "
            "Messi ~0.78–0.85) consistent with coach-clearance / load-managed public "
            "signals while preserving relative F−E gaps and archetype contrast. "
            "Residual risk is still carried via flags and F_lo."
        ),
        (
            "M is partially downstream of E, L, C, and residual F capacity — "
            "not a fully independent latent. Reported as bridge variable by design."
        ),
        (
            "Role sensitivity: weight of F on R is higher for pure sprint-creation "
            "roles than for organizational roles (GK / DM / CB)."
        ),
    ],
    "equations": {
        "P_eff": "P * (1 - 0.50*M) * (1 - 0.30*F)",
        "R_base_weights": {
            "F": 0.22,
            "E": 0.14,
            "L": 0.12,
            "C": 0.16,
            "M": 0.22,
            "low_P_eff": 0.14,
        },
        "note": "Weights are tunable priors; structure prioritizes M while keeping F first-class.",
    },
    "wrong_right": {
        "wrong": "form ≈ fitness ≈ experience ≈ 'good player'",
        "right": (
            "F ⊥ {E, L} allowable (often observed) in finals; S inflates C and P; "
            "M is the bridge; R = f(F residual, traits, M)"
        ),
    },
    "next_ops": (
        "Pre-kickoff pure residual update: refresh only F flags from official "
        "medicals / warm-up observations without touching E/L/C priors."
    ),
}


# ---------------------------------------------------------------------------
# Live fitness book — point estimate + band (F_lo, F_hi)
# Scale: 0–1 where 1 = fully fresh / no flags
# Calibrated v1.1: Yamal 0.84 ∈ [0.80, 0.88]; Messi 0.82 ∈ [0.78, 0.85]
# ---------------------------------------------------------------------------

LIVE_FITNESS_BOOK: dict[str, dict[str, Any]] = {
    "ESP-RW-YAMAL": {
        "fitness": 0.84,  # mid of 0.80–0.88 band (coach clearance + residual risk)
        "F_lo": 0.80,
        "F_hi": 0.88,
        "flags": ["thigh_sf_history", "residual_soft_tissue_risk", "media_monitor"],
        "load_index": 0.72,
        "days_rest_proxy": 3,
        "medical_confidence": 0.82,  # public: perfect condition / full training — residual remains
        "notes": (
            "Calibrated up from conservative 0.72: coach clearance + full training. "
            "Band 0.80–0.88 keeps residual risk without over-penalizing F."
        ),
    },
    "ARG-RW-MESSI": {
        "fitness": 0.82,  # mid of 0.78–0.85 carefully load-managed
        "F_lo": 0.78,
        "F_hi": 0.85,
        "flags": ["age_load", "tournament_minutes", "load_managed"],
        "load_index": 0.78,
        "days_rest_proxy": 3,
        "medical_confidence": 0.85,
        "notes": (
            "Calibrated: carefully load-managed final status, not raw age discount. "
            "Band 0.78–0.85; skill/M buffer still dominate R gap vs peers."
        ),
    },
    "ESP-DM-RODRI": {
        "fitness": 0.88,
        "flags": ["acl_history_cleared"],
        "load_index": 0.55,
        "days_rest_proxy": 3,
        "medical_confidence": 0.92,
        "notes": "Back to peak narrative; controlled midfield load profile",
    },
    "ARG-GK-MARTINEZ": {
        "fitness": 0.90,
        "flags": [],
        "load_index": 0.40,
        "days_rest_proxy": 3,
        "medical_confidence": 0.95,
        "notes": "GK load low; pens readiness primary",
    },
    "ARG-ST-LAUTARO": {
        "fitness": 0.86,
        "flags": [],
        "load_index": 0.60,
        "days_rest_proxy": 3,
        "medical_confidence": 0.90,
        "notes": "SF scoring load emotional not physical flag",
    },
    "ESP-LW-WILLIAMS": {
        "fitness": 0.85,
        "flags": ["sprint_load"],
        "load_index": 0.65,
        "days_rest_proxy": 3,
        "medical_confidence": 0.88,
        "notes": "Transition volume high; no acute flag",
    },
    "ARG-CB-OTAMENDI": {
        "fitness": 0.70,
        "flags": ["age_38", "knockout_minutes"],
        "load_index": 0.75,
        "days_rest_proxy": 3,
        "medical_confidence": 0.78,
        "notes": "Veteran CB — experience high, live freshness lower",
    },
    "ESP-CB-CUBARSI": {
        "fitness": 0.90,
        "flags": ["young_minute_management"],
        "load_index": 0.50,
        "days_rest_proxy": 3,
        "medical_confidence": 0.92,
        "notes": "Teen freshness high; experience low — classic F⊥E",
    },
    "ARG-CM-ENZO": {
        "fitness": 0.84,
        "flags": [],
        "load_index": 0.62,
        "days_rest_proxy": 3,
        "medical_confidence": 0.88,
        "notes": "",
    },
    "ESP-AM-OLMO": {
        "fitness": 0.83,
        "flags": ["prior_soft_tissue_history"],
        "load_index": 0.58,
        "days_rest_proxy": 3,
        "medical_confidence": 0.85,
        "notes": "History of soft tissue — residual only",
    },
    "ESP-ST-OYARZABAL": {
        "fitness": 0.87,
        "flags": [],
        "load_index": 0.52,
        "days_rest_proxy": 3,
        "medical_confidence": 0.90,
        "notes": "",
    },
    "ARG-ST-ALVAREZ": {
        "fitness": 0.86,
        "flags": [],
        "load_index": 0.60,
        "days_rest_proxy": 3,
        "medical_confidence": 0.90,
        "notes": "",
    },
    "ARG-CB-ROMERO": {
        "fitness": 0.85,
        "flags": ["aggressive_duel_load"],
        "load_index": 0.65,
        "days_rest_proxy": 3,
        "medical_confidence": 0.88,
        "notes": "",
    },
    "ESP-CB-LAPORTE": {
        "fitness": 0.86,
        "flags": [],
        "load_index": 0.55,
        "days_rest_proxy": 3,
        "medical_confidence": 0.90,
        "notes": "",
    },
    "ARG-CM-MACALLISTER": {
        "fitness": 0.85,
        "flags": [],
        "load_index": 0.58,
        "days_rest_proxy": 3,
        "medical_confidence": 0.90,
        "notes": "",
    },
    "ESP-MF-MERINO": {
        "fitness": 0.88,
        "flags": [],
        "load_index": 0.45,
        "days_rest_proxy": 3,
        "medical_confidence": 0.92,
        "notes": "Impact sub freshness advantage",
    },
    "ARG-MF-DEPAUL": {
        "fitness": 0.82,
        "flags": ["pressing_volume"],
        "load_index": 0.68,
        "days_rest_proxy": 3,
        "medical_confidence": 0.86,
        "notes": "",
    },
    "ARG-FW-DIMARIA": {
        "fitness": 0.62,
        "flags": ["age_38", "minutes_risk_high"],
        "load_index": 0.40,
        "days_rest_proxy": 3,
        "medical_confidence": 0.70,
        "notes": "Folklore impact; live fitness limited — role-managed minutes",
    },
    "ESP-GK-SIMON": {
        "fitness": 0.92,
        "flags": [],
        "load_index": 0.35,
        "days_rest_proxy": 3,
        "medical_confidence": 0.95,
        "notes": "",
    },
    "ESP-RB-PORRO": {
        "fitness": 0.86,
        "flags": [],
        "load_index": 0.60,
        "days_rest_proxy": 3,
        "medical_confidence": 0.90,
        "notes": "",
    },
    "ESP-LB-CUCURELLA": {
        "fitness": 0.85,
        "flags": ["high_energy_role"],
        "load_index": 0.65,
        "days_rest_proxy": 3,
        "medical_confidence": 0.88,
        "notes": "",
    },
    "ARG-RB-MOLINA": {
        "fitness": 0.84,
        "flags": [],
        "load_index": 0.60,
        "days_rest_proxy": 3,
        "medical_confidence": 0.88,
        "notes": "",
    },
    "ARG-LB-TAGLIAFICO": {
        "fitness": 0.83,
        "flags": [],
        "load_index": 0.60,
        "days_rest_proxy": 3,
        "medical_confidence": 0.88,
        "notes": "",
    },
    "ARG-CM-PAREDES": {
        "fitness": 0.84,
        "flags": [],
        "load_index": 0.55,
        "days_rest_proxy": 3,
        "medical_confidence": 0.90,
        "notes": "",
    },
}


# Global sentiment book −1 (hostile/anxious) … +1 (adulatory/confident public)
# Final-week narrative polarity (not match skill)
GLOBAL_SENTIMENT: dict[str, float] = {
    "ARG-RW-MESSI": 0.85,   # fairytale / public favorite
    "ESP-RW-YAMAL": 0.55,   # heir hype + injury anxiety mixed
    "ESP-DM-RODRI": 0.45,   # respect, lower viral heat
    "ARG-GK-MARTINEZ": 0.40,
    "ARG-ST-LAUTARO": 0.50,
    "ESP-LW-WILLIAMS": 0.35,
    "ESP-CB-CUBARSI": 0.25,
    "ARG-FW-DIMARIA": 0.55,
    "ESP-ST-OYARZABAL": 0.15,
    "ARG-CM-ENZO": 0.20,
}


def _clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def experience_score(p: dict[str, Any]) -> dict[str, float]:
    """E ∈ [0,1] from age structure, role, tournament stage path (proxy, no full caps DB)."""
    age = p["age"]
    # inverted-U then veteran stock: peak experience stock mid-30s for leadership sports
    if age <= 21:
        age_e = 0.15 + age * 0.02
    elif age <= 28:
        age_e = 0.45 + (age - 21) * 0.05
    elif age <= 34:
        age_e = 0.80 + (age - 28) * 0.025
    else:
        age_e = 0.92  # high stock, physical separate
    role = p.get("role", "")
    role_e = 0.15 if "captain" in role else 0.08 if "starter" in role or p.get("starter") else 0.0
    # defending champ path bonus for ARG starters
    champ = 0.12 if p["team"] == "ARG" else 0.04  # Spain Euro experience partial
    # KO goals/assists as stage experience proxy
    ko = min(0.15, 0.03 * p.get("tournament_g", 0) + 0.02 * p.get("tournament_a", 0))
    e = _clamp(0.55 * age_e + 0.20 * (1.0 if p.get("starter") else 0.4) + role_e + champ + ko)
    return {
        "E": round(e, 4),
        "age_component": round(age_e, 4),
        "role_component": round(role_e + (0.1 if p.get("starter") else 0), 4),
        "stage_component": round(champ + ko, 4),
    }


def leadership_score(p: dict[str, Any], E: float) -> dict[str, float]:
    role = p.get("role", "")
    L_role = 0.95 if "captain" in role else 0.55 if p.get("position") in ("DM", "CB", "GK") and p.get("starter") else 0.35
    if p["player_id"] in ("ARG-RW-MESSI", "ESP-DM-RODRI", "ARG-GK-MARTINEZ"):
        L_role = max(L_role, 0.90)
    if p["player_id"] in ("ARG-MF-DEPAUL", "ESP-CB-LAPORTE"):
        L_role = max(L_role, 0.70)
    # leadership partially uses experience but not fitness
    L = _clamp(0.65 * L_role + 0.35 * E)
    return {"L": round(L, 4), "L_role": round(L_role, 4)}


def confidence_score(p: dict[str, Any], clutch: float, sentiment: float) -> dict[str, float]:
    """Confidence from clutch + recent decisive moments + mild sentiment lift."""
    clutch_n = clutch / 100.0
    form = _clamp(0.4 + 0.08 * p.get("tournament_g", 0) + 0.05 * p.get("tournament_a", 0))
    # sentiment can inflate confidence (public belief) without adding skill
    sent_boost = 0.15 * max(0.0, sentiment)
    C = _clamp(0.50 * clutch_n + 0.30 * form + 0.20 * (0.5 + sent_boost))
    # overconfidence risk when sentiment >> clutch
    overconf = _clamp(max(0.0, sentiment) - clutch_n)
    return {
        "C": round(C, 4),
        "overconfidence_risk": round(overconf, 4),
        "form_component": round(form, 4),
    }


def manage_under_final(
    F: float,
    E: float,
    L: float,
    C: float,
    P: float,
    S: float,
) -> dict[str, float]:
    """
    Capacity to manage WC final context.

    TRANSPARENCY: M is partially downstream of E, L, C, and residual F —
    intentionally a bridge variable, not an independent latent.
    """
    circus = abs(S)  # global spotlight intensity
    # base regulation skill (downstream structure explicit)
    base = 0.30 * E + 0.25 * L + 0.25 * C + 0.20 * F
    # pressure tax reduced by leadership & experience
    tax = P * (1.0 - 0.45 * L - 0.35 * E) * (0.7 + 0.3 * circus)
    # fitness failure mode: low F amplifies tax (can't manage what body can't do)
    fitness_fail = (1.0 - F) * 0.25
    M = _clamp(base - 0.40 * tax - fitness_fail + 0.05)
    return {
        "M": round(M, 4),
        "regulation_base": round(base, 4),
        "pressure_tax": round(tax, 4),
        "fitness_fail_drag": round(fitness_fail, 4),
        "circus_intensity": round(circus, 4),
        "downstream_of": ["E", "L", "C", "F", "P", "S"],
        "independence": "partial — bridge variable by design",
    }


def role_class(position: str, role: str = "") -> str:
    """Map position → creation vs organizational for role-sensitive F weight."""
    pos = (position or "").upper()
    if pos in ("GK",) or pos in ("DM", "CB") or "captain_pivot" in (role or ""):
        return "organizational"
    if pos in ("RW", "LW", "ST", "RW/SS", "ST/AM", "W", "AM"):
        return "sprint_creation"
    if pos in ("CM", "MF", "RB", "LB"):
        return "hybrid"
    return "hybrid"


def readiness_weights_for_role(role_cls: str) -> dict[str, float]:
    """
    Tunable priors. Sprint-creation gets higher w_F; organizational lower w_F,
    higher w_L / w_M. Always renormalized to sum=1.
    """
    base = {"F": 0.22, "E": 0.14, "L": 0.12, "C": 0.16, "M": 0.22, "low_P_eff": 0.14}
    if role_cls == "sprint_creation":
        w = {"F": 0.28, "E": 0.12, "L": 0.08, "C": 0.16, "M": 0.20, "low_P_eff": 0.16}
    elif role_cls == "organizational":
        w = {"F": 0.14, "E": 0.16, "L": 0.18, "C": 0.14, "M": 0.26, "low_P_eff": 0.12}
    else:  # hybrid
        w = base
    s = sum(w.values())
    return {k: round(v / s, 4) for k, v in w.items()}


def readiness(
    F: float,
    E: float,
    L: float,
    C: float,
    M: float,
    P: float,
    role_cls: str = "hybrid",
) -> dict[str, float]:
    """
    Final performance readiness R ∈ [0,1].

    P_eff = P × (1 − 0.50·M) × (1 − 0.30·F)
    R = wF·F + wE·E + wL·L + wC·C + wM·M + wP·(1 − P_eff)

    Weights are role-sensitive tunable priors (see TRANSPARENCY).
    """
    w = readiness_weights_for_role(role_cls)
    P_eff = P * (1.0 - 0.50 * M) * (1.0 - 0.30 * F)
    R = (
        w["F"] * F
        + w["E"] * E
        + w["L"] * L
        + w["C"] * C
        + w["M"] * M
        + w["low_P_eff"] * (1.0 - P_eff)
    )
    R = _clamp(R)
    F_E_gap = F - E
    return {
        "R": round(R, 4),
        "P_effective": round(P_eff, 4),
        "F_minus_E": round(F_E_gap, 4),
        "role_class": role_cls,
        "weights": w,
        "weights_note": "stylized role-sensitive priors — not large-sample MLE",
    }


def correlation_note_matrix() -> dict[str, Any]:
    """Document expected historical vs final-week correlation structure."""
    return {
        "thesis": (
            "Live fitness is treated as a separate residual. Historically it may "
            "correlate with age/experience; in a WC final week, acute flags and "
            "load make corr(F_live, E) weak or negative (vets more loaded)."
        ),
        "expected_hist_corr": {
            "F_vs_E": "weak/negative in finals (load accumulates with career)",
            "F_vs_L": "near zero (captains not fitter)",
            "F_vs_C": "weak positive if recent fitness enables decisive moments",
            "E_vs_L": "strong positive",
            "E_vs_C": "moderate (clutch skills accumulate)",
            "L_vs_P_management": "strong (leaders buffer pressure)",
            "S_vs_C": "positive but risky (sentiment-inflated confidence)",
            "S_vs_P": "positive (spotlight = pressure)",
            "F_vs_P": "near zero historically; live: low F raises effective pressure",
        },
        "final_context_special": [
            "One-match absorbing state — no series to average fitness variance",
            "Global sentiment circus maxes S and P jointly",
            "Leadership substitutes for fitness in organization roles (GK/DM/CB)",
            "Attackers with low F + high S (Yamal) = toxic pressure zone",
            "Veterans with high E,L,C and mid F (Messi) can still post high R via M",
        ],
        "management_playbook": {
            "high_E_high_L_mid_F": "Minute management, set-piece focus, emotional regulation",
            "high_F_low_E": "Simplify role, leadership cover from captains, limit chaos decisions",
            "high_S_high_P": "Media blackout protocols, task focus, process goals not narrative",
            "low_F_flag": "Role redesign (false 9 / limited press), not hero-ball",
            "team_system": "Spain: system reduces individual F variance; ARG: star minutes optimized",
        },
    }


def build_player_context(p: dict[str, Any]) -> dict[str, Any]:
    pid = p["player_id"]
    fit = LIVE_FITNESS_BOOK.get(pid, {
        "fitness": 0.84,
        "F_lo": 0.80,
        "F_hi": 0.88,
        "flags": [],
        "load_index": 0.55,
        "days_rest_proxy": 3,
        "medical_confidence": 0.88,
        "notes": "default band",
    })
    F = float(fit["fitness"])
    F_lo = float(fit.get("F_lo", max(0.0, F - 0.05)))
    F_hi = float(fit.get("F_hi", min(1.0, F + 0.05)))
    S = float(GLOBAL_SENTIMENT.get(pid, 0.10))
    rcls = role_class(p.get("position", ""), p.get("role", ""))

    exp = experience_score(p)
    E = exp["E"]
    lead = leadership_score(p, E)
    L = lead["L"]
    conf = confidence_score(p, p["clutch_resilience"], S)
    C = conf["C"]

    # Pressure from marketing spectrum + sentiment circus
    star = enrich_player_star_layer(p)
    s_total = star["pressure_spectrum"]["s_total"]
    P = _clamp(0.60 * s_total + 0.40 * (0.5 + 0.5 * abs(S)))

    mgmt = manage_under_final(F, E, L, C, P, S)
    M = mgmt["M"]
    ready = readiness(F, E, L, C, M, P, role_cls=rcls)
    # Band sensitivity: R at F_lo / F_hi (E,L,C,M held — pure residual F stress)
    ready_lo = readiness(F_lo, E, L, C, M, P, role_cls=rcls)
    ready_hi = readiness(F_hi, E, L, C, M, P, role_cls=rcls)

    # Archetype label (thresholds on calibrated F)
    if F >= 0.88 and E < 0.45:
        archetype = "fresh_low_experience"
    elif F <= 0.80 and E >= 0.75:
        archetype = "loaded_veteran"
    elif M >= 0.70 and P >= 0.65:
        archetype = "pressure_manager"
    elif conf["overconfidence_risk"] >= 0.35 and F < 0.82:
        archetype = "sentiment_risk"
    elif star["pressure_spectrum"]["s_toxic"] >= 0.12 and rcls == "sprint_creation":
        archetype = "toxic_pressure_zone"
    else:
        archetype = "balanced_core"

    return {
        "player_id": pid,
        "name": p["name"],
        "team": p["team"],
        "position": p["position"],
        "starter": p["starter"],
        "age": p["age"],
        "role_class": rcls,
        "live_fitness": {
            "F": round(F, 4),
            "F_lo": round(F_lo, 4),
            "F_hi": round(F_hi, 4),
            "flags": fit.get("flags", []),
            "load_index": fit.get("load_index"),
            "medical_confidence": fit.get("medical_confidence"),
            "notes": fit.get("notes", ""),
        },
        "experience": exp,
        "leadership": lead,
        "confidence": conf,
        "global_sentiment_S": round(S, 4),
        "pressure_load_P": round(P, 4),
        "manage_under_final": mgmt,
        "readiness": ready,
        "readiness_F_band": {
            "R_at_F_lo": ready_lo["R"],
            "R_at_F_hi": ready_hi["R"],
            "R_span": round(ready_hi["R"] - ready_lo["R"], 4),
        },
        "archetype": archetype,
        "pitch_impact": p["pitch_impact"],
        "star_s_total": s_total,
        "star_s_toxic": star["pressure_spectrum"]["s_toxic"],
        "final_context_score": round(0.55 * ready["R"] + 0.45 * (p["pitch_impact"] / 100.0), 4),
    }


def sample_correlation_proxy(rows: list[dict[str, Any]]) -> dict[str, float]:
    """Pearson-like proxy among starters for F,E,L,C,P,S,M,R — illustrates weak F corr."""
    def col(key_path: str) -> list[float]:
        out = []
        for r in rows:
            if key_path == "F":
                out.append(r["live_fitness"]["F"])
            elif key_path == "E":
                out.append(r["experience"]["E"])
            elif key_path == "L":
                out.append(r["leadership"]["L"])
            elif key_path == "C":
                out.append(r["confidence"]["C"])
            elif key_path == "P":
                out.append(r["pressure_load_P"])
            elif key_path == "S":
                out.append(r["global_sentiment_S"])
            elif key_path == "M":
                out.append(r["manage_under_final"]["M"])
            elif key_path == "R":
                out.append(r["readiness"]["R"])
        return out

    def pearson(a: list[float], b: list[float]) -> float:
        n = len(a)
        if n < 3:
            return 0.0
        ma, mb = sum(a) / n, sum(b) / n
        num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
        da = math.sqrt(sum((x - ma) ** 2 for x in a))
        db = math.sqrt(sum((y - mb) ** 2 for y in b))
        if da < 1e-9 or db < 1e-9:
            return 0.0
        return round(num / (da * db), 3)

    keys = ["F", "E", "L", "C", "P", "S", "M", "R"]
    cols = {k: col(k) for k in keys}
    matrix = {}
    for ki in keys:
        for kj in keys:
            # store both orders for easy lookup in report
            matrix[f"corr({ki},{kj})"] = pearson(cols[ki], cols[kj])
    return matrix


def build_final_context_report() -> dict[str, Any]:
    layer = build_player_layer()
    all_p = layer["players"]["ESP"] + layer["players"]["ARG"]
    rows = [build_player_context(p) for p in all_p]
    starters = [r for r in rows if r["starter"]]
    corr = sample_correlation_proxy(starters)

    def team_agg(team: str) -> dict[str, Any]:
        rs = [r for r in starters if r["team"] == team]
        n = max(len(rs), 1)
        return {
            "team": team,
            "mean_F": round(sum(r["live_fitness"]["F"] for r in rs) / n, 4),
            "mean_E": round(sum(r["experience"]["E"] for r in rs) / n, 4),
            "mean_L": round(sum(r["leadership"]["L"] for r in rs) / n, 4),
            "mean_C": round(sum(r["confidence"]["C"] for r in rs) / n, 4),
            "mean_P": round(sum(r["pressure_load_P"] for r in rs) / n, 4),
            "mean_S": round(sum(r["global_sentiment_S"] for r in rs) / n, 4),
            "mean_M": round(sum(r["manage_under_final"]["M"] for r in rs) / n, 4),
            "mean_R": round(sum(r["readiness"]["R"] for r in rs) / n, 4),
            "mean_F_minus_E": round(sum(r["readiness"]["F_minus_E"] for r in rs) / n, 4),
            "mean_final_context_score": round(sum(r["final_context_score"] for r in rs) / n, 4),
            "archetype_counts": _count_arch(rs),
            "lowest_F": min(rs, key=lambda x: x["live_fitness"]["F"])["name"],
            "highest_M": max(rs, key=lambda x: x["manage_under_final"]["M"])["name"],
            "highest_R": max(rs, key=lambda x: x["readiness"]["R"])["name"],
        }

    return {
        "schema_version": "1.1",
        "layer": "wc_final_fitness_experience_leadership_sentiment",
        "core_idea_version": TRANSPARENCY["core_idea_version"],
        "status": TRANSPARENCY["status"],
        "transparency": TRANSPARENCY,
        "correlation_framework": correlation_note_matrix(),
        "sample_corr_starters": corr,
        "sample_corr_note": (
            "r values are stylized from this final’s starter scores — "
            "illustrative pattern, not population parameters."
        ),
        "players": sorted(rows, key=lambda x: -x["final_context_score"]),
        "team": {"ESP": team_agg("ESP"), "ARG": team_agg("ARG")},
        "key_pairs": {
            "messi_vs_yamal_context": _pair(rows, "Messi", "Yamal"),
            "rodri_context": next((r for r in rows if r["name"] == "Rodri"), None),
        },
        "implications": [
            "Do not impute fitness from experience or leadership — keep F as residual.",
            "Low F + high S + high P (Yamal-class) requires role management, not narrative load.",
            "High E+L+C with mid F (Messi-class) can maintain R via M (manage_under_final).",
            "System teams (ESP) reduce variance of individual F; star systems (ARG) concentrate M on apex.",
            "Global sentiment raises C and P together — monitor overconfidence_risk.",
            "Final is single-shot: fitness shocks cannot be averaged over a series.",
        ],
    }


def _count_arch(rs: list[dict]) -> dict[str, int]:
    d: dict[str, int] = {}
    for r in rs:
        d[r["archetype"]] = d.get(r["archetype"], 0) + 1
    return d


def _pair(rows: list[dict], a: str, b: str) -> dict[str, Any]:
    ra = next(r for r in rows if a in r["name"])
    rb = next(r for r in rows if b in r["name"])
    return {
        a: {
            "F": ra["live_fitness"]["F"],
            "E": ra["experience"]["E"],
            "L": ra["leadership"]["L"],
            "C": ra["confidence"]["C"],
            "P": ra["pressure_load_P"],
            "S": ra["global_sentiment_S"],
            "M": ra["manage_under_final"]["M"],
            "R": ra["readiness"]["R"],
            "F_minus_E": ra["readiness"]["F_minus_E"],
            "archetype": ra["archetype"],
        },
        b: {
            "F": rb["live_fitness"]["F"],
            "E": rb["experience"]["E"],
            "L": rb["leadership"]["L"],
            "C": rb["confidence"]["C"],
            "P": rb["pressure_load_P"],
            "S": rb["global_sentiment_S"],
            "M": rb["manage_under_final"]["M"],
            "R": rb["readiness"]["R"],
            "F_minus_E": rb["readiness"]["F_minus_E"],
            "archetype": rb["archetype"],
        },
    }


def render_final_context_md(rep: dict[str, Any]) -> str:
    esp, arg = rep["team"]["ESP"], rep["team"]["ARG"]
    corr = rep["sample_corr_starters"]
    fw = rep["correlation_framework"]
    tr = rep.get("transparency", TRANSPARENCY)

    lines = [
        "# WC Final context — Core_idea v1.1 (adopted skill backbone)",
        "",
        f"**Status:** `{rep.get('status', 'skill_backbone')}` · **Version:** `{rep.get('core_idea_version', '1.1')}`",
        "",
        "## Transparency flags (required)",
        "",
    ]
    for i, flag in enumerate(tr.get("flags", []), 1):
        lines.append(f"{i}. {flag}")
    lines += [
        "",
        f"**Wrong:** {tr.get('wrong_right', {}).get('wrong', '')}",
        "",
        f"**Right:** {tr.get('wrong_right', {}).get('right', '')}",
        "",
        f"**Next ops:** {tr.get('next_ops', '')}",
        "",
        "## Thesis",
        "",
        fw["thesis"],
        "",
        "### Expected correlation structure (theory)",
        "",
        "| Pair | Expected relationship |",
        "| --- | --- |",
    ]
    for k, v in fw["expected_hist_corr"].items():
        lines.append(f"| `{k}` | {v} |")

    lines += [
        "",
        "### Sample correlations on **this final's starters** (illustrative)",
        "",
        "| Pair | r |",
        "| --- | ---: |",
        f"| corr(F, E) | **{corr.get('corr(F,E)', 0)}** |",
        f"| corr(F, L) | {corr.get('corr(F,L)', 0)} |",
        f"| corr(F, C) | {corr.get('corr(F,C)', 0)} |",
        f"| corr(F, P) | {corr.get('corr(F,P)', 0)} |",
        f"| corr(E, L) | {corr.get('corr(E,L)', 0)} |",
        f"| corr(E, C) | {corr.get('corr(E,C)', 0)} |",
        f"| corr(L, M) | {corr.get('corr(L,M)', 0)} |",
        f"| corr(S, C) | {corr.get('corr(S,C)', 0)} |",
        f"| corr(S, P) | {corr.get('corr(S,P)', 0)} |",
        f"| corr(M, R) | {corr.get('corr(M,R)', 0)} |",
        f"| corr(F, R) | {corr.get('corr(F,R)', 0)} |",
        "",
        f"> {rep.get('sample_corr_note', '')}",
        "",
        "> If **corr(F,E)** is weak/negative, fitness is doing independent work — do not drop F from the model.",
        "",
        "## Team means (starters)",
        "",
        "| Metric | ESP | ARG | Read |",
        "| --- | ---: | ---: | --- |",
        f"| Live fitness **F** | {esp['mean_F']:.3f} | {arg['mean_F']:.3f} | Body ready now |",
        f"| Experience **E** | {esp['mean_E']:.3f} | {arg['mean_E']:.3f} | Stock of finals knowledge |",
        f"| Leadership **L** | {esp['mean_L']:.3f} | {arg['mean_L']:.3f} | Organize others under heat |",
        f"| Confidence **C** | {esp['mean_C']:.3f} | {arg['mean_C']:.3f} | Belief / recent decisive form |",
        f"| Pressure **P** | {esp['mean_P']:.3f} | {arg['mean_P']:.3f} | Load from heat + sentiment |",
        f"| Sentiment **S** | {esp['mean_S']:.3f} | {arg['mean_S']:.3f} | Global public polarity |",
        f"| Manage final **M** | {esp['mean_M']:.3f} | {arg['mean_M']:.3f} | Regulate under WC final |",
        f"| Readiness **R** | {esp['mean_R']:.3f} | {arg['mean_R']:.3f} | Composite for final |",
        f"| F−E gap | {esp['mean_F_minus_E']:+.3f} | {arg['mean_F_minus_E']:+.3f} | + fresh/young · − loaded vet |",
        f"| Context score | {esp['mean_final_context_score']:.3f} | {arg['mean_final_context_score']:.3f} | 0.55R+0.45 pitch |",
        f"| Lowest F | {esp['lowest_F']} | {arg['lowest_F']} | Live risk name |",
        f"| Highest M | {esp['highest_M']} | {arg['highest_M']} | Best regulators |",
        f"| Highest R | {esp['highest_R']} | {arg['highest_R']} | Most ready |",
        "",
        "## Player board (F · E · L · C · P · S · M · R)",
        "",
        "| Player | Team | Role | F [lo–hi] | E | L | C | P | S | M | R | R@Fband | F−E | Archetype |",
        "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- |",
    ]

    for r in rep["players"]:
        if not r["starter"] and r["name"] not in ("Ángel Di María", "Mikel Merino", "Pedri"):
            continue
        lf = r["live_fitness"]
        rb = r.get("readiness_F_band", {})
        band = f"{lf['F']:.2f} [{lf.get('F_lo', lf['F']):.2f}–{lf.get('F_hi', lf['F']):.2f}]"
        rspan = f"{rb.get('R_at_F_lo', r['readiness']['R']):.2f}–{rb.get('R_at_F_hi', r['readiness']['R']):.2f}"
        lines.append(
            f"| {r['name']} | {r['team']} | {r.get('role_class', '—')} | {band} | "
            f"{r['experience']['E']:.2f} | {r['leadership']['L']:.2f} | {r['confidence']['C']:.2f} | "
            f"{r['pressure_load_P']:.2f} | {r['global_sentiment_S']:+.2f} | "
            f"{r['manage_under_final']['M']:.2f} | {r['readiness']['R']:.2f} | {rspan} | "
            f"{r['readiness']['F_minus_E']:+.2f} | `{r['archetype']}` |"
        )

    pair = rep["key_pairs"]["messi_vs_yamal_context"]
    lines += [
        "",
        "## Focus pair: Messi vs Yamal (F decoupled from E/S)",
        "",
        "| Axis | Messi | Yamal | Implication |",
        "| --- | ---: | ---: | --- |",
        f"| F live fitness | {pair['Messi']['F']:.2f} | {pair['Yamal']['F']:.2f} | Both imperfect; different reasons |",
        f"| E experience | {pair['Messi']['E']:.2f} | {pair['Yamal']['E']:.2f} | Stock vs novelty |",
        f"| L leadership | {pair['Messi']['L']:.2f} | {pair['Yamal']['L']:.2f} | Captain vs heir |",
        f"| C confidence | {pair['Messi']['C']:.2f} | {pair['Yamal']['C']:.2f} | Clutch vs rising form |",
        f"| P pressure | {pair['Messi']['P']:.2f} | {pair['Yamal']['P']:.2f} | Global load |",
        f"| S sentiment | {pair['Messi']['S']:+.2f} | {pair['Yamal']['S']:+.2f} | Fairytale vs heir anxiety |",
        f"| M manage final | {pair['Messi']['M']:.2f} | {pair['Yamal']['M']:.2f} | Regulation capacity |",
        f"| R readiness | {pair['Messi']['R']:.2f} | {pair['Yamal']['R']:.2f} | Final performance readiness |",
        f"| F−E | {pair['Messi']['F_minus_E']:+.2f} | {pair['Yamal']['F_minus_E']:+.2f} | Vet loaded vs young fresher |",
        f"| Archetype | `{pair['Messi']['archetype']}` | `{pair['Yamal']['archetype']}` | |",
        "",
        "## How to manage under WC final context",
        "",
    ]
    for k, v in fw["management_playbook"].items():
        lines.append(f"- **`{k}`** — {v}")

    lines += [
        "",
        "### Final-specific specials",
        "",
    ]
    for s in fw["final_context_special"]:
        lines.append(f"- {s}")

    lines += [
        "",
        "## Implications for Pred_sys_sKy",
        "",
    ]
    for i in rep["implications"]:
        lines.append(f"- {i}")

    lines += [
        "",
        "### Readiness formula (transparent, role-sensitive priors)",
        "",
        "```",
        "P_eff = P × (1 − 0.50·M) × (1 − 0.30·F)",
        "R = wF·F + wE·E + wL·L + wC·C + wM·M + wP·(1 − P_eff)",
        "",
        "base/hybrid:     wF=0.22 wE=0.14 wL=0.12 wC=0.16 wM=0.22 wP=0.14",
        "sprint_creation: wF=0.28 … (higher F)  organizational: wF=0.14 … (higher L,M)",
        "```",
        "",
        "### Variable definitions",
        "",
        "| Symbol | Name | ∈ | Notes |",
        "| --- | --- | --- | --- |",
        "| F | Live fitness | [0,1] + band | Pure residual state; pre-KO update only F |",
        "| E | Experience | [0,1] | Trait stock — not refreshed with F |",
        "| L | Leadership | [0,1] | Partially co-moves with E |",
        "| C | Confidence | [0,1] | Inflated by S |",
        "| P | Pressure load | [0,1] | Spectrum + |S| |",
        "| S | Global sentiment | [-1,1] | Dual-edged (heir anxiety vs fairytale) |",
        "| M | Manage under final | [0,1] | Downstream of E,L,C,F — bridge |",
        "| R | Readiness | [0,1] | Joint; role-sensitive weights |",
        "",
        "---",
        "",
        "*Core_idea v1.1 adopted — F first-class residual; M bridge; R joint readiness under final conditions.*",
        "",
    ]
    return "\n".join(lines)
