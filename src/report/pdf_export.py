"""
Human-readable full-data PDF export for Pred_sys_sKy.

Tables + simple bar charts (not raw JSON). EN or ES copy for headers.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fpdf import FPDF

from src.progress import ROOT, utc_now_iso, log_progress


REPORTS = ROOT / "reports"
SNAP = ROOT / "snapshots" / "latest.json"


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _pct(x: float | None, digits: int = 1) -> str:
    if x is None:
        return "-"
    try:
        return f"{100 * float(x):.{digits}f}%"
    except Exception:
        return "-"


def _f(x: Any, d: int = 2) -> str:
    try:
        return f"{float(x):.{d}f}"
    except Exception:
        return "-"


def _safe(text: str) -> str:
    """Core Helvetica is latin-1 — normalize unicode punctuation / accents."""
    if text is None:
        return ""
    s = str(text)
    repl = {
        "\u2014": "-",
        "\u2013": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2026": "...",
        "\u00a0": " ",
        "\u2192": "->",
        "\u00d7": "x",
        "ñ": "n",
        "Ñ": "N",
        "á": "a",
        "é": "e",
        "í": "i",
        "ó": "o",
        "ú": "u",
        "Á": "A",
        "É": "E",
        "Í": "I",
        "Ó": "O",
        "Ú": "U",
        "ü": "u",
        "Ü": "U",
        "¿": "?",
        "¡": "!",
        "°": " deg",
    }
    for a, b in repl.items():
        s = s.replace(a, b)
    return s.encode("latin-1", errors="replace").decode("latin-1")


class PredSkyPDF(FPDF):
    def __init__(self, lang: str = "en"):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.lang = lang if lang in ("en", "es") else "en"
        self.set_auto_page_break(auto=True, margin=16)
        self._stamp = utc_now_iso()

    def header(self) -> None:
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 100, 110)
        title = (
            "Pred_sys_sKy - informe de datos"
            if self.lang == "es"
            else "Pred_sys_sKy - full data report"
        )
        self.cell(0, 6, _safe(f"{title}  |  {self._stamp}"), align="R")
        self.ln(4)
        self.set_draw_color(200, 200, 210)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def footer(self) -> None:
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 130)
        self.cell(0, 8, f"{self.page_no()}/{{nb}}", align="C")

    def h1(self, text: str) -> None:
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(15, 23, 42)
        self.multi_cell(0, 8, _safe(text))
        self.ln(2)

    def h2(self, text: str) -> None:
        self.ln(2)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(8, 47, 73)
        self.multi_cell(0, 7, _safe(text))
        self.ln(1)

    def body(self, text: str) -> None:
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 41, 59)
        self.multi_cell(0, 5.5, _safe(text))
        self.ln(1)

    def small(self, text: str) -> None:
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 116, 139)
        self.multi_cell(0, 4.5, _safe(text))
        self.ln(1)

    def kv_table(self, rows: list[tuple[str, str]], col1: float = 70) -> None:
        self.set_font("Helvetica", "", 9)
        for i, (k, v) in enumerate(rows):
            if self.get_y() > 270:
                self.add_page()
            bg = (248, 250, 252) if i % 2 == 0 else (255, 255, 255)
            self.set_fill_color(*bg)
            self.set_text_color(51, 65, 85)
            self.cell(col1, 6, _safe(k)[:42], border=0, fill=True)
            self.set_text_color(15, 23, 42)
            self.set_font("Helvetica", "B", 9)
            self.cell(0, 6, _safe(str(v))[:80], border=0, fill=True, new_x="LMARGIN", new_y="NEXT")
            self.set_font("Helvetica", "", 9)

    def bar(self, label: str, value: float, max_v: float = 1.0, color=(34, 211, 238)) -> None:
        """Simple horizontal bar 0..max_v."""
        if self.get_y() > 265:
            self.add_page()
        self.set_font("Helvetica", "", 9)
        self.set_text_color(51, 65, 85)
        pct = 0.0 if max_v <= 0 else max(0.0, min(1.0, float(value) / max_v))
        disp = f"{100 * float(value):.1f}%" if max_v == 1.0 else f"{float(value):.2f}"
        self.cell(45, 5, _safe(label)[:28])
        self.cell(20, 5, disp)
        x, y = self.get_x(), self.get_y()
        w = 110
        self.set_fill_color(226, 232, 240)
        self.rect(x, y + 1, w, 3.5, style="F")
        self.set_fill_color(*color)
        self.rect(x, y + 1, w * pct, 3.5, style="F")
        self.ln(6)

    def grid_table(self, headers: list[str], rows: list[list[str]], widths: list[float] | None = None) -> None:
        if not rows:
            self.small("(empty)")
            return
        n = len(headers)
        if widths is None:
            w = 190 / n
            widths = [w] * n
        # header
        self.set_font("Helvetica", "B", 8)
        self.set_fill_color(8, 47, 73)
        self.set_text_color(255, 255, 255)
        for h, wi in zip(headers, widths):
            self.cell(wi, 6, _safe(h)[:28], border=0, fill=True)
        self.ln()
        self.set_font("Helvetica", "", 8)
        self.set_text_color(30, 41, 59)
        for i, row in enumerate(rows):
            if self.get_y() > 270:
                self.add_page()
                self.set_font("Helvetica", "B", 8)
                self.set_fill_color(8, 47, 73)
                self.set_text_color(255, 255, 255)
                for h, wi in zip(headers, widths):
                    self.cell(wi, 6, _safe(h)[:28], border=0, fill=True)
                self.ln()
                self.set_font("Helvetica", "", 8)
                self.set_text_color(30, 41, 59)
            bg = (248, 250, 252) if i % 2 == 0 else (255, 255, 255)
            self.set_fill_color(*bg)
            for cell, wi in zip(row, widths):
                self.cell(wi, 5.5, _safe(str(cell))[:36], border=0, fill=True)
            self.ln()


def _T(lang: str, en: str, es: str) -> str:
    return es if lang == "es" else en


def build_full_pdf(lang: str = "en", out_path: Path | None = None) -> Path:
    lang = "es" if lang == "es" else "en"
    stamp = utc_now_iso()
    safe = stamp.replace(":", "").replace("-", "")
    out_path = out_path or (REPORTS / f"FULL_DATA_REPORT_{safe}_{lang}.pdf")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    pred_wrap = _load_json(REPORTS / "predictions_latest.json")
    pred = pred_wrap.get("predictions") or pred_wrap
    tokens = _load_json(REPORTS / "TOKEN_FORECAST_latest.json")
    stars = _load_json(REPORTS / "STAR_SPECTRUM_latest.json")
    context = _load_json(REPORTS / "FINAL_CONTEXT_latest.json")
    snap = _load_json(SNAP)

    teams = snap.get("teams") or {}
    ta = teams.get("a") or {}
    tb = teams.get("b") or {}

    p_esp = float(pred.get("p_lift_a") or 0.55)
    p_arg = float(pred.get("p_lift_b") or 0.45)
    p90a = float(pred.get("p_90_a") or 0)
    p90d = float(pred.get("p_90_d") or 0)
    p90b = float(pred.get("p_90_b") or 0)

    pair = ((context.get("key_pairs") or {}).get("messi_vs_yamal_context")) or {}
    messi = pair.get("Messi") or {}
    yamal = pair.get("Yamal") or {}
    team_ctx = context.get("team") or {}
    corr = context.get("sample_corr_starters") or {}
    mp = tokens.get("most_probable_next_token") or {}
    headline = stars.get("headline") or {}
    team_e = stars.get("team_expected_commercial_usd_m") or {}

    pdf = PredSkyPDF(lang=lang)
    pdf.alias_nb_pages()
    pdf.add_page()

    # —— Cover ——
    pdf.h1(_T(lang, "Pred_sys_sKy Full Data Report", "Informe completo de datos Pred_sys_sKy"))
    pdf.body(
        _T(
            lang,
            "FIFA World Cup 2026 Final — Spain vs Argentina",
            "Final FIFA World Cup 2026 — Espana vs Argentina",
        )
    )
    pdf.small(f"Generated UTC: {stamp}")
    pdf.small(
        _T(
            lang,
            "Human-readable export (tables & bars). Machine JSON stays in /reports for APIs.",
            "Exportacion legible (tablas y barras). El JSON queda en /reports para APIs.",
        )
    )
    pdf.ln(2)

    # —— Executive ——
    pdf.h2(_T(lang, "1. Executive summary", "1. Resumen ejecutivo"))
    fav = (
        _T(lang, "Spain", "Espana")
        if p_esp >= p_arg
        else _T(lang, "Argentina", "Argentina")
    )
    pdf.body(
        _T(
            lang,
            f"Model lean: {fav} is more likely to lift the trophy "
            f"({_pct(max(p_esp, p_arg))} vs {_pct(min(p_esp, p_arg))}).",
            f"Inclinacion del modelo: {fav} tiene mas chances de alzar la copa "
            f"({_pct(max(p_esp, p_arg))} vs {_pct(min(p_esp, p_arg))}).",
        )
    )
    pdf.bar(_T(lang, "Spain lift", "Espana alza"), p_esp, 1.0, (239, 68, 68))
    pdf.bar(_T(lang, "Argentina lift", "Argentina alza"), p_arg, 1.0, (56, 189, 248))
    pdf.kv_table(
        [
            (_T(lang, "90' Spain win", "90' gana Espana"), _pct(p90a)),
            (_T(lang, "90' Draw", "90' Empate"), _pct(p90d)),
            (_T(lang, "90' Argentina win", "90' gana Argentina"), _pct(p90b)),
            (_T(lang, "Model selected", "Modelo"), str(pred.get("selected") or "M5_stack_blend")),
            (
                _T(lang, "Kickoff", "Inicio"),
                str(snap.get("kickoff_local_et") or snap.get("kickoff_utc") or "—"),
            ),
            (_T(lang, "Venue", "Sede"), str((snap.get("venue") or {}).get("name") or "—")),
        ]
    )

    # —— Ratings ——
    pdf.h2(_T(lang, "2. Team ratings (float)", "2. Ratings de equipo (float)"))
    pdf.grid_table(
        [
            _T(lang, "Metric", "Metrica"),
            _T(lang, "Spain", "Espana"),
            _T(lang, "Argentina", "Argentina"),
        ],
        [
            ["Elo", str(ta.get("elo", "—")), str(tb.get("elo", "—"))],
            ["FIFA pts", str(ta.get("fifa_pts", "—")), str(tb.get("fifa_pts", "—"))],
            ["GF / GA", f"{ta.get('tournament_gf','—')}/{ta.get('tournament_ga','—')}", f"{tb.get('tournament_gf','—')}/{tb.get('tournament_ga','—')}"],
            ["Defending champ", str(ta.get("defending_champ", False)), str(tb.get("defending_champ", False))],
        ],
        widths=[60, 65, 65],
    )

    # —— Tokens ——
    pdf.add_page()
    pdf.h2(_T(lang, "3. Token forecast (depth 1–3)", "3. Pronostico de tokens (profundidad 1–3)"))
    pdf.body(
        _T(
            lang,
            "Most probable next tokens (greedy decode) and global MAP joint path.",
            "Tokens mas probables (decodificacion greedy) y camino MAP conjunto.",
        )
    )
    pdf.kv_table(
        [
            ("D1", str(mp.get("depth_1", "—"))),
            ("D2", str(mp.get("depth_2", "—"))),
            ("D3", str(mp.get("depth_3", "—"))),
            ("Greedy chain", str(mp.get("greedy_chain", "—"))[:90]),
            ("Greedy p(joint)", _pct(mp.get("greedy_p_joint"))),
            ("MAP chain", str(mp.get("global_map_chain", "—"))[:90]),
            ("MAP p(joint)", _pct(mp.get("global_map_p_joint"))),
            ("Greedy rev path idx", _f(mp.get("greedy_revenue_path_index"), 1)),
            ("MAP rev path idx", _f(mp.get("global_map_revenue_path_index"), 1)),
        ]
    )
    chains = tokens.get("top_chains") or []
    if chains:
        pdf.small(_T(lang, "Top joint chains", "Principales cadenas conjuntas"))
        rows = []
        for c in chains[:6]:
            rows.append(
                [
                    str(c.get("path", ""))[:40],
                    _pct(c.get("p_joint")),
                    _f((c.get("revenue") or {}).get("path_revenue_index"), 1),
                ]
            )
        pdf.grid_table(
            [_T(lang, "Path", "Camino"), "p", _T(lang, "Rev idx", "Ing. idx")],
            rows,
            widths=[110, 30, 50],
        )

    # —— Stars $ ——
    pdf.h2(_T(lang, "4. Star pressure & commercial $", "4. Presion de estrellas y comercial $"))
    pdf.kv_table(
        [
            (_T(lang, "Highest pressure s", "Mayor presion s"), str(headline.get("highest_pressure_spectrum", "—"))),
            (_T(lang, "Highest pressure mass $", "Mayor masa $"), str(headline.get("highest_pressure_mass_usd", "—"))),
            (_T(lang, "Highest transfer MV", "Mayor MV"), str(headline.get("highest_transfer_mv", "—"))),
            (_T(lang, "Highest upside $", "Mayor upside $"), str(headline.get("highest_upside_usd", "—"))),
            (_T(lang, "Primary pair", "Par principal"), str(headline.get("primary_rival_pair", "—"))),
            (_T(lang, "E[commercial $M] ESP", "E[comercial $M] ESP"), _f(team_e.get("ESP"), 2)),
            (_T(lang, "E[commercial $M] ARG", "E[comercial $M] ARG"), _f(team_e.get("ARG"), 2)),
        ]
    )
    esp_e = float(team_e.get("ESP") or 0)
    arg_e = float(team_e.get("ARG") or 0)
    mx = max(esp_e, arg_e, 1.0)
    pdf.bar("ESP E[$M]", esp_e, mx, (239, 68, 68))
    pdf.bar("ARG E[$M]", arg_e, mx, (56, 189, 248))

    board = stars.get("mv_leaderboard") or []
    if board:
        pdf.small(_T(lang, "MV leaderboard (top 8)", "Ranking MV (top 8)"))
        rows = []
        for r in board[:8]:
            rows.append(
                [
                    str(r.get("rank", "")),
                    str(r.get("name", ""))[:18],
                    str(r.get("team", "")),
                    _f(r.get("transfer_mv_usd_m"), 0),
                    _f(r.get("s_total"), 2),
                    _f(r.get("pressure_mass_usd_m"), 1),
                ]
            )
        pdf.grid_table(
            ["#", _T(lang, "Player", "Jugador"), "T", "MV$", "s", "Press$"],
            rows,
            widths=[12, 50, 18, 30, 25, 35],
        )

    # —— Core idea context ——
    pdf.add_page()
    pdf.h2(
        _T(
            lang,
            "5. Final context — fitness F residual (Core_idea)",
            "5. Contexto final — F residual (Core_idea)",
        )
    )
    pdf.body(
        _T(
            lang,
            "Live fitness F is not a proxy for experience E or leadership L. "
            "Management M bridges pressure; readiness R is the joint score. "
            "Correlation r values are stylized priors for this final — not population parameters.",
            "La forma fisica en vivo F no sustituye experiencia E ni liderazgo L. "
            "La gestion M media la presion; R es la preparacion conjunta. "
            "Las r son priors estilizados de esta final — no parametros poblacionales.",
        )
    )
    pdf.bar("Messi R", float(messi.get("R") or 0), 1.0, (250, 204, 21))
    pdf.bar("Yamal R", float(yamal.get("R") or 0), 1.0, (167, 139, 250))
    pdf.grid_table(
        ["", "Messi", "Yamal"],
        [
            ["F", _f(messi.get("F")), _f(yamal.get("F"))],
            ["E", _f(messi.get("E")), _f(yamal.get("E"))],
            ["L", _f(messi.get("L")), _f(yamal.get("L"))],
            ["C", _f(messi.get("C")), _f(yamal.get("C"))],
            ["P", _f(messi.get("P")), _f(yamal.get("P"))],
            ["S", _f(messi.get("S")), _f(yamal.get("S"))],
            ["M", _f(messi.get("M")), _f(yamal.get("M"))],
            ["R", _f(messi.get("R")), _f(yamal.get("R"))],
            ["Archetype", str(messi.get("archetype", "—"))[:18], str(yamal.get("archetype", "—"))[:18]],
        ],
        widths=[40, 75, 75],
    )

    # Team means
    pdf.h2(_T(lang, "6. Team readiness means (starters)", "6. Medias de preparacion (titulares)"))
    esp_t = team_ctx.get("ESP") or {}
    arg_t = team_ctx.get("ARG") or {}
    pdf.grid_table(
        [_T(lang, "Metric", "Metrica"), "ESP", "ARG"],
        [
            ["mean F", _f(esp_t.get("mean_F")), _f(arg_t.get("mean_F"))],
            ["mean E", _f(esp_t.get("mean_E")), _f(arg_t.get("mean_E"))],
            ["mean L", _f(esp_t.get("mean_L")), _f(arg_t.get("mean_L"))],
            ["mean C", _f(esp_t.get("mean_C")), _f(arg_t.get("mean_C"))],
            ["mean P", _f(esp_t.get("mean_P")), _f(arg_t.get("mean_P"))],
            ["mean M", _f(esp_t.get("mean_M")), _f(arg_t.get("mean_M"))],
            ["mean R", _f(esp_t.get("mean_R")), _f(arg_t.get("mean_R"))],
            ["highest R", str(esp_t.get("highest_R", "—")), str(arg_t.get("highest_R", "—"))],
            ["lowest F", str(esp_t.get("lowest_F", "—")), str(arg_t.get("lowest_F", "—"))],
        ],
        widths=[50, 70, 70],
    )
    for metric, key, color in [
        ("F", "mean_F", (16, 185, 129)),
        ("M", "mean_M", (244, 114, 182)),
        ("R", "mean_R", (34, 211, 238)),
    ]:
        pdf.bar(f"ESP {metric}", float(esp_t.get(key) or 0), 1.0, color)
        pdf.bar(f"ARG {metric}", float(arg_t.get(key) or 0), 1.0, color)

    # Correlations
    pdf.h2(
        _T(
            lang,
            "7. Sample correlations (illustrative priors)",
            "7. Correlaciones de muestra (priors ilustrativos)",
        )
    )
    corr_keys = [
        "corr(F,E)",
        "corr(F,L)",
        "corr(F,C)",
        "corr(E,L)",
        "corr(L,M)",
        "corr(S,C)",
        "corr(S,P)",
        "corr(M,R)",
        "corr(F,R)",
    ]
    rows = [[k, _f(corr.get(k), 3)] for k in corr_keys if k in corr or True]
    pdf.grid_table([_T(lang, "Pair", "Par"), "r"], [[a, b] for a, b in rows], widths=[80, 40])
    for k in corr_keys:
        v = corr.get(k)
        if v is None:
            continue
        # map r in [-1,1] to bar using abs for length, label shows sign
        pdf.bar(k, abs(float(v)), 1.0, (167, 139, 250) if float(v) >= 0 else (248, 113, 113))

    # Player readiness board
    pdf.add_page()
    pdf.h2(_T(lang, "8. Player context board (starters)", "8. Tablero de contexto (titulares)"))
    players = context.get("players") or []
    starters = [p for p in players if p.get("starter")][:22]
    rows = []
    for p in starters:
        rows.append(
            [
                str(p.get("name", ""))[:16],
                str(p.get("team", "")),
                _f((p.get("live_fitness") or {}).get("F")),
                _f((p.get("experience") or {}).get("E")),
                _f((p.get("manage_under_final") or {}).get("M")),
                _f((p.get("readiness") or {}).get("R")),
                str(p.get("archetype", ""))[:14],
            ]
        )
    pdf.grid_table(
        ["Player", "T", "F", "E", "M", "R", "Arch"],
        rows,
        widths=[42, 14, 18, 18, 18, 18, 42],
    )

    # Edges
    edges = pred.get("edges") or {}
    pdf.h2(_T(lang, "9. Market edges (diagnostic)", "9. Edges de mercado (diagnostico)"))
    pdf.kv_table(
        [
            ("edge lift ESP pp", _f(edges.get("edge_lift_a_pp"), 2)),
            ("edge lift ARG pp", _f(edges.get("edge_lift_b_pp"), 2)),
            ("kelly 1/4 ESP", _f((pred.get("kelly") or {}).get("kelly_frac_a_quarter"), 4)),
            ("kelly 1/4 ARG", _f((pred.get("kelly") or {}).get("kelly_frac_b_quarter"), 4)),
        ]
    )
    pdf.small(
        _T(
            lang,
            "Analytical only — not betting advice.",
            "Solo analitico — no es consejo de apuestas.",
        )
    )

    # Transparency
    pdf.h2(_T(lang, "10. Transparency", "10. Transparencia"))
    for flag in (context.get("transparency") or {}).get("flags") or []:
        pdf.small(f"- {flag[:500]}")
    if not (context.get("transparency") or {}).get("flags"):
        pdf.small(
            _T(
                lang,
                "See CORE_IDEA.md: r and R weights are stylized priors for this final sample.",
                "Ver CORE_IDEA.md: r y pesos de R son priors estilizados de esta final.",
            )
        )

    pdf.ln(4)
    pdf.body(
        _T(
            lang,
            f"End of report. Source files under reports/ and snapshots/. Stamp {stamp}.",
            f"Fin del informe. Fuentes en reports/ y snapshots/. Sello {stamp}.",
        )
    )

    pdf.output(str(out_path))
    # also write latest pointers
    latest = REPORTS / f"FULL_DATA_REPORT_latest_{lang}.pdf"
    latest.write_bytes(out_path.read_bytes())
    (REPORTS / "FULL_DATA_REPORT_latest.pdf").write_bytes(out_path.read_bytes())

    log_progress("PDF", f"Wrote {out_path.name}", {"path": str(out_path), "lang": lang})
    return out_path
