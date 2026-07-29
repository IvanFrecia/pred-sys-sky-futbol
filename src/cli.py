"""Pred_sys_sKy CLI — product entrypoint (snapshot → predict → report → status)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Allow `python -m src.cli` from project root
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def cmd_snapshot(_: argparse.Namespace) -> int:
    from src.snapshot import write_snapshot
    from src.progress import write_status

    path = write_snapshot()
    write_status(
        "GREEN",
        35,
        "Wave0 snapshot complete",
        ["scaffold", "snapshot"],
        ["predict", "report", "product polish"],
    )
    print(f"OK snapshot → {path}")
    return 0


def cmd_predict(_: argparse.Namespace) -> int:
    from src.snapshot import load_latest
    from src.models.ensemble import run_model_zoo
    from src.players.roster import revenue_scenarios, summarize_players
    from src.progress import write_status, utc_now_iso, ROOT

    snap = load_latest()
    result = run_model_zoo(snap)
    players = snap.get("players") or {}
    rev = revenue_scenarios(players, result.p_lift_a) if players else {}
    top = summarize_players(players, 8) if players else []
    out = ROOT / "reports" / "predictions_latest.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "ts_utc": utc_now_iso(),
        "match_id": snap["match_id"],
        "predictions": result.to_dict(),
        "player_features": snap.get("player_features"),
        "revenue_scenarios": rev,
        "top_players_by_win_revenue_weight": [
            {
                "name": p["name"],
                "team": p["team"],
                "pitch_impact": p["pitch_impact"],
                "marketing_pressure": p["marketing_pressure"],
                "revenue_exposure": p["revenue_exposure"],
                "win_revenue_weight": p["win_revenue_weight"],
            }
            for p in top
        ],
    }
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_status(
        "GREEN",
        65,
        "Model zoo + ensemble complete",
        ["scaffold", "snapshot", "predict"],
        ["report", "tests", "README"],
    )
    print(json.dumps({
        "selected": result.selected,
        "p_lift_ESP": result.p_lift_a,
        "p_lift_ARG": result.p_lift_b,
        "p_90": {"ESP": result.p_90_a, "D": result.p_90_d, "ARG": result.p_90_b},
        "edges_pp": result.edges,
        "revenue_scenarios": rev,
        "top_win_rev": [p["name"] for p in top[:5]],
    }, indent=2))
    print(f"OK predictions → {out}")
    return 0


def cmd_report(_: argparse.Namespace) -> int:
    from src.report.generate import generate_report
    from src.progress import write_status

    path = generate_report()
    write_status(
        "GREEN",
        90,
        "Full report §A–J generated",
        ["scaffold", "snapshot", "predict", "report"],
        ["tests", "close-loop hooks", "post-FT"],
    )
    print(f"OK report → {path}")
    return 0


def cmd_run_all(_: argparse.Namespace) -> int:
    cmd_snapshot(_)
    cmd_predict(_)
    cmd_report(_)
    cmd_tokens(_)
    from src.progress import write_status

    write_status(
        "GREEN",
        100,
        "Full pipeline + token D1/D2/D3 revenue forecast complete",
        ["scaffold", "snapshot", "predict", "report", "cli", "tokens"],
        ["T-6h refresh", "post-FT close"],
    )
    return 0


def cmd_pdf(args: argparse.Namespace) -> int:
    from src.report.pdf_export import build_full_pdf
    from src.progress import write_status

    lang = getattr(args, "lang", "en") or "en"
    path = build_full_pdf(lang=lang)
    write_status(
        "GREEN",
        100,
        f"Full PDF export written ({lang})",
        ["pdf_export", f"lang_{lang}"],
        ["download via UI /api/report/pdf"],
    )
    print(f"OK pdf → {path}")
    return 0


def cmd_context(_: argparse.Namespace) -> int:
    from src.players.context_final import build_final_context_report, render_final_context_md
    from src.progress import log_progress, ROOT, write_status

    rep = build_final_context_report()
    md = render_final_context_md(rep)
    out = ROOT / "reports"
    out.mkdir(parents=True, exist_ok=True)
    (out / "FINAL_CONTEXT_latest.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
    (out / "FINAL_CONTEXT_latest.md").write_text(md, encoding="utf-8")
    log_progress(
        "CONTEXT",
        "Final context fitness/exp/leadership/sentiment report",
        {
            "corr_F_E": rep["sample_corr_starters"].get("corr(F,E)"),
            "esp_R": rep["team"]["ESP"]["mean_R"],
            "arg_R": rep["team"]["ARG"]["mean_R"],
        },
    )
    write_status(
        "GREEN",
        100,
        "Live fitness residual + final management context live",
        ["fitness_residual", "E_L_C_P_S_M_R", "wc_final_context"],
        ["lineup_confirm_F", "post-FT validate R"],
    )
    print(md)
    print(f"\nOK → {out / 'FINAL_CONTEXT_latest.md'}")
    print(json.dumps({
        "corr_F_E": rep["sample_corr_starters"].get("corr(F,E)"),
        "corr_F_L": rep["sample_corr_starters"].get("corr(F,L)"),
        "team_R": {"ESP": rep["team"]["ESP"]["mean_R"], "ARG": rep["team"]["ARG"]["mean_R"]},
        "messi_yamal": rep["key_pairs"]["messi_vs_yamal_context"],
    }, indent=2))
    return 0


def cmd_stars(_: argparse.Namespace) -> int:
    from src.snapshot import load_latest
    from src.models.ensemble import run_model_zoo
    from src.players.star_spectrum import build_star_spectrum_report, render_star_spectrum_md
    from src.progress import log_progress, ROOT, write_status

    snap = load_latest()
    result = run_model_zoo(snap)
    rep = build_star_spectrum_report(p_esp_lift=result.p_lift_a)
    md = render_star_spectrum_md(rep)
    out = ROOT / "reports"
    out.mkdir(parents=True, exist_ok=True)
    # JSON without huge duplication — drop full player narratives if needed; keep full for now
    (out / "STAR_SPECTRUM_latest.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
    (out / "STAR_SPECTRUM_latest.md").write_text(md, encoding="utf-8")
    log_progress("STARS", "Star spectrum $ + matchups written", {"headline": rep["headline"]})
    write_status(
        "GREEN",
        100,
        "Star pressure spectrum $ floats + rival MV matchups live",
        ["stars_spectrum_usd", "rival_matchups", "mv_history"],
        ["T-6h refresh", "post-FT brand-lift $"],
    )
    print(md)
    print(f"\nOK → {out / 'STAR_SPECTRUM_latest.md'}")
    print(json.dumps({"headline": rep["headline"], "team_E_usd_m": rep["team_expected_commercial_usd_m"]}, indent=2))
    return 0


def cmd_tokens(_: argparse.Namespace) -> int:
    from src.snapshot import load_latest
    from src.models.ensemble import run_model_zoo
    from src.tokens.forecast import build_token_forecast, render_token_forecast_md
    from src.progress import utc_now_iso, log_progress, ROOT, write_status

    snap = load_latest()
    result = run_model_zoo(snap)
    tf = build_token_forecast(snap, result)
    md = render_token_forecast_md(tf)
    out_dir = ROOT / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "TOKEN_FORECAST_latest.json").write_text(json.dumps(tf, indent=2), encoding="utf-8")
    (out_dir / "TOKEN_FORECAST_latest.md").write_text(md, encoding="utf-8")
    log_progress("TOKENS", "Depth 1/2/3 token forecast written", {"mpnt": tf["most_probable_next_token"]})
    write_status(
        "GREEN",
        100,
        "Token D1/D2/D3 + revenue forecast live",
        ["tokens_d1_d2_d3", "revenue_mpnt"],
        ["T-6h refresh", "post-FT close"],
    )
    print(md)
    print(f"\nOK json → {out_dir / 'TOKEN_FORECAST_latest.json'}")
    print(f"OK md   → {out_dir / 'TOKEN_FORECAST_latest.md'}")
    print(json.dumps({"most_probable_next_token": tf["most_probable_next_token"]}, indent=2))
    return 0


def cmd_players(_: argparse.Namespace) -> int:
    from src.snapshot import load_latest
    from src.players.roster import player_markdown_tables, summarize_players, revenue_scenarios
    from src.models.ensemble import run_model_zoo

    snap = load_latest()
    layer = snap.get("players")
    if not layer:
        from src.players.roster import build_player_layer
        layer = build_player_layer()
    result = run_model_zoo(snap)
    print(player_markdown_tables(layer))
    print("\n## Top win-revenue weights")
    for p in summarize_players(layer, 12):
        print(
            f"  {p['team']:3} {p['name']:22} pitch={p['pitch_impact']:5.1f} "
            f"mkt={p['marketing_pressure']:5.1f} rev={p['revenue_exposure']:5.1f} "
            f"win_rev={p['win_revenue_weight']:5.1f} gap={p['pressure_gap']:+.0f}"
        )
    print("\n## Revenue scenarios")
    print(json.dumps(revenue_scenarios(layer, result.p_lift_a), indent=2))
    return 0


def cmd_status(_: argparse.Namespace) -> int:
    from src.progress import STATUS_FILE, PROGRESS_FILE, utc_now_iso, WINDOW_END_UTC, KICKOFF_UTC

    if STATUS_FILE.exists():
        print(STATUS_FILE.read_text(encoding="utf-8"))
    else:
        print(json.dumps({"ts_utc": utc_now_iso(), "status": "NO_STATUS_YET"}))
    print(f"\nwindow_end={WINDOW_END_UTC} kickoff={KICKOFF_UTC}")
    if PROGRESS_FILE.exists():
        lines = PROGRESS_FILE.read_text(encoding="utf-8").strip().splitlines()
        print(f"progress_events={len(lines)} (last 3):")
        for line in lines[-3:]:
            print(line)
    return 0


def cmd_close(args: argparse.Namespace) -> int:
    """Post-match label closer for backtest."""
    from src.progress import utc_now_iso, log_progress, ROOT, write_status
    from src.snapshot import load_latest
    from src.features.build_features import build_match_features

    snap = load_latest()
    feats = build_match_features(snap)
    pred_path = ROOT / "reports" / "predictions_latest.json"
    pred = json.loads(pred_path.read_text(encoding="utf-8")) if pred_path.exists() else {}
    winner = args.winner.upper()
    y_esp = 1.0 if winner == "ESP" else 0.0
    p_esp = pred.get("predictions", {}).get("p_lift_a", feats["market_p_lift_a"])
    brier = (p_esp - y_esp) ** 2
    payload = {
        "ts_utc": utc_now_iso(),
        "winner": winner,
        "score_ft": args.score_ft,
        "et": args.et,
        "pens": args.pens,
        "p_lift_esp_model": p_esp,
        "brier_lift_esp": brier,
        "market_p_lift_esp": feats["market_p_lift_a"],
        "brier_market": (feats["market_p_lift_a"] - y_esp) ** 2,
    }
    out = ROOT / "reports" / "postmortem_latest.json"
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    # short md
    md = f"""# Postmortem — {snap['match_id']}

| Field | Value |
| --- | --- |
| Closed UTC | {payload['ts_utc']} |
| Winner | {winner} |
| FT | {args.score_ft} |
| ET/Pens | {args.et}/{args.pens} |
| Model p(ESP) | {p_esp:.4f} |
| Brier model | {brier:.4f} |
| Brier market | {payload['brier_market']:.4f} |
| Skill vs market | {payload['brier_market'] - brier:+.4f} |
"""
    (ROOT / "reports" / "POSTMORTEM.md").write_text(md, encoding="utf-8")
    log_progress("CLOSE", f"Winner {winner}", payload)
    write_status("GREEN", 100, f"Post-match closed winner={winner}", ["all", "close"], [])
    print(json.dumps(payload, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pred-sky", description="Pred_sys_sKy predictive system CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("snapshot", help="Write timestamped live snapshot")
    sub.add_parser("predict", help="Run model zoo + ensemble")
    sub.add_parser("report", help="Generate full §A–J markdown report")
    sub.add_parser("run", help="snapshot + predict + report")
    sub.add_parser("status", help="Show 8h progress tracker")
    sub.add_parser("players", help="Print player pitch/marketing/revenue layer")
    sub.add_parser("tokens", help="Depth 1/2/3 token-prob forecast + revenue")
    sub.add_parser("stars", help="Star pressure spectrum $ + rival matchups + MV history")
    sub.add_parser("context", help="Live fitness ⊥ exp/leadership/sentiment/final management")
    p_pdf = sub.add_parser("pdf", help="Export full human-readable PDF report")
    p_pdf.add_argument("--lang", default="en", choices=["en", "es"], help="Report language")

    p_close = sub.add_parser("close", help="Post-match label closer")
    p_close.add_argument("--winner", required=True, choices=["ESP", "ARG", "esp", "arg"])
    p_close.add_argument("--score-ft", required=True)
    p_close.add_argument("--et", type=int, default=0)
    p_close.add_argument("--pens", type=int, default=0)

    args = parser.parse_args(argv)
    if args.cmd == "snapshot":
        return cmd_snapshot(args)
    if args.cmd == "predict":
        return cmd_predict(args)
    if args.cmd == "report":
        return cmd_report(args)
    if args.cmd == "run":
        return cmd_run_all(args)
    if args.cmd == "status":
        return cmd_status(args)
    if args.cmd == "players":
        return cmd_players(args)
    if args.cmd == "tokens":
        return cmd_tokens(args)
    if args.cmd == "stars":
        return cmd_stars(args)
    if args.cmd == "context":
        return cmd_context(args)
    if args.cmd == "pdf":
        return cmd_pdf(args)
    if args.cmd == "close":
        return cmd_close(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
