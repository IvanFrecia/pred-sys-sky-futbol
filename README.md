# Pred_sys_sKy

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![CI](https://github.com/IvanFrecia/pred-sys-sky-futbol/actions/workflows/ci.yml/badge.svg)](https://github.com/IvanFrecia/pred-sys-sky-futbol/actions/workflows/ci.yml)

Beacon-anchored **predictive system** for football **ratings (float)**, **outcomes (binary/multi)**, and **financial potential** — a productized CLI with timestamped live snapshots and an optional local web host.

**Author:** [Ivan Frecia](https://github.com/IvanFrecia) (`IvanFrecia`)  
**License:** [MIT](LICENSE)  
**Runtime focus:** **local first** (laptop / workstation). No cloud account required.

**Case study:** FIFA World Cup 2026 Final — Spain vs Argentina (2026-07-19).

---

## What you get

| Layer | Role |
| --- | --- |
| **Beacons** | Historical anchors (repeat titles, public-vs-book, defensive paths, …) |
| **Markets** | American odds → de-vig → edge / fractional Kelly (diagnostic) |
| **Features** | Elo, FIFA, tournament GF/GA, public skew, beacon priors |
| **Models** | M0 Elo+Poisson, M1 logistic, M2 HistGradientBoosting, ensemble blend |
| **Reports** | Live markdown + JSON; optional PDF; player pitch × marketing × revenue |
| **Web host** | Next.js UI — audience levels, docs, CLI bridge, optional Ask Grok |

Educational / research software. **Not** betting or investment advice.

---

## Requirements

- **Python** 3.11+
- **Node.js** 20+ (only if you run the web UI)
- Optional: [Grok CLI](https://x.ai/) for the “Ask Grok” tab and agent-assisted workflows

---

## Quick start (local)

```bash
git clone https://github.com/IvanFrecia/pred-sys-sky-futbol.git
cd pred-sys-sky-futbol

python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .

python -m src.cli run       # snapshot + predict + report (+ tokens)
python -m src.cli status
```

Outputs land under `reports/`, `snapshots/`, and `logs/` (gitignored; regenerated anytime).

### CLI commands

| Command | Purpose |
| --- | --- |
| `python -m src.cli snapshot` | Timestamped live JSON snapshot |
| `python -m src.cli predict` | Model zoo + ensemble |
| `python -m src.cli report` | Full Data Report markdown |
| `python -m src.cli run` | Full pipeline |
| `python -m src.cli status` | Progress tracker |
| `python -m src.cli players` | Pitch × marketing × revenue tables |
| `python -m src.cli tokens` | Depth 1/2/3 token-prob + revenue forecast |
| `python -m src.cli context` | Core idea fitness / readiness context |
| `python -m src.cli close --winner ESP --score-ft 2-1` | Post-match backtest helper |

---

## Local web host (optional)

Stack: **Next.js 15 · React · TypeScript · Tailwind · TanStack Query · lucide · react-markdown**.

```bash
# from repo root (venv recommended for CLI bridge)
source .venv/bin/activate
./scripts/dev-host.sh
# or: cd web && npm ci && npm run dev:host
```

Open **http://localhost:3000**

| Tab | What |
| --- | --- |
| Overview | Audience levels: Simple (8+) → Fan → Analyst → Scientist |
| Docs | Parsed markdown reports (core idea, tokens, stars, context) |
| CLI | Runs `python -m src.cli <cmd>` from the UI |
| Ask Grok | Optional headless Grok CLI (set `GROK_BIN` if not on default path) |

```bash
export GROK_BIN="${GROK_BIN:-$HOME/.grok/bin/grok}"
# optional: PRED_SKY_ROOT=/path/to/this/repo
```

Auth is **off by default** for local dev. See `web/src/middleware.ts` if you enable Basic Auth via env.

---

## Tests

```bash
source .venv/bin/activate
pip install pytest   # if not already installed
python -m pytest tests/ -q
```

Without pytest:

```bash
python -c "from tests.test_pipeline import *; test_devig_sums_to_one(); test_elo_favorite(); test_features_complete(); test_model_zoo_probs(); test_report_writes(); test_edge_sign(); print('ALL PASS')"
```

---

## Layout

```text
src/              Python product code (CLI, models, reports)
web/              Next.js local host
config/           Default YAML config
data/raw/         Sample / seed data
tests/            Pipeline smoke tests
docs/             Iteration notes and design stamps
scripts/          Local dev helpers
deploy/           Optional packaging sketches (not required; never production-hosted)
CORE_IDEA.md      Fitness / readiness thesis
```

Generated at runtime (not in git): `reports/`, `snapshots/`, `logs/`.

---

## Architecture (short)

- **Beacons** — historical priors as explicit anchors  
- **Markets** — de-vig probabilities for diagnostics, not “truth”  
- **Features** — structured match / team / public signals  
- **Models** — small ensemble with transparent blend  
- **Human surface** — context-aware levels (simple → scientist), tables and short stories by default  

More: `CORE_IDEA.md`, `PLAN_FULL_DATA_REPORT.md`, `docs/ITERATION_LOG.md`.

---

## Optional Docker

A `Dockerfile` exists for container experiments. **This project was developed and is intended to run locally**; it was **not** production-deployed to Google Cloud (or any cloud) as part of this release. Treat cloud/build scripts under `deploy/` as **untested scaffolding** with placeholder env vars only.

```bash
# example — build locally if you want; not required
docker build -t pred-sys-sky-futbol:local .
```

---

## Configuration

| Variable | Purpose |
| --- | --- |
| `PRED_SKY_ROOT` | Project root for the web host (defaults to parent of `web/`) |
| `GROK_BIN` | Path to Grok CLI binary (optional) |
| `PRED_SKY_REQUIRE_AUTH` | Enable Basic Auth in the web middleware when set with users JSON |
| `PRED_SKY_BASIC_AUTH_JSON` | JSON map of `user → password` for Basic Auth |

Copy `deploy/basic-auth-users.example.json` only if you experiment with auth — never commit real passwords.

---

## Acknowledgments

This project was made possible by an excellent open and commercial stack. **Thank you** to:

| Project / product | Role in Pred_sys_sKy |
| --- | --- |
| **[Grok](https://x.ai/) / xAI** | Agent-assisted build, iteration, and optional “Ask Grok” host integration |
| **Python** | Core CLI and modeling runtime |
| **NumPy · pandas · SciPy · scikit-learn** | Features, stats, and model zoo |
| **PyYAML · matplotlib · fpdf2** | Config, charts, PDF export |
| **Next.js · React · TypeScript** | Local web host |
| **Tailwind CSS · TanStack Query · lucide · react-markdown** | UI, data fetching, icons, docs rendering |
| **Node.js · npm** | Frontend toolchain |
| **pytest** | Pipeline smoke tests |
| **Docker** (optional) | Packaging sketch only |

And to the broader open-source communities behind every transitive dependency in `pyproject.toml` and `web/package-lock.json`.

If you maintain one of these tools: this repo is a small thank-you note in the form of working software.

---

## Contributing & security

- [CONTRIBUTING.md](CONTRIBUTING.md) — how to help  
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) — community standards  
- [SECURITY.md](SECURITY.md) — private vulnerability reports  

---

## Disclaimer

Analytical and educational only. Predictions and “financial potential” figures are **illustrative**, not guarantees. Not financial, betting, or investment advice. You are responsible for complying with local laws and data source terms of use.

---

## License

[MIT](LICENSE) © 2026 Ivan Frecia ([IvanFrecia](https://github.com/IvanFrecia))
