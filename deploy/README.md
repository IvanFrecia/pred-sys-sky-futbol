# Optional deploy scaffolding

**Primary path for this project is local** (see root [README.md](../README.md)).

These scripts and the root `Dockerfile` / `cloudbuild.yaml` are **optional packaging sketches**. They were **not** used for a production cloud deployment of this open-source release. Use only if you want to experiment with containers or a cloud of your choice.

## Principles

- Never commit passwords or API keys
- Prefer env vars and secret managers; keep real values out of git
- Replace all placeholders with **your** project IDs and accounts

## Basic Auth example (local or container)

```bash
mkdir -p deploy/.local
cp deploy/basic-auth-users.example.json deploy/.local/basic-auth-users.json
# edit passwords — file is gitignored under deploy/.local/
chmod 600 deploy/.local/basic-auth-users.json
```

The Next.js middleware (`web/src/middleware.ts`) can read users from `PRED_SKY_BASIC_AUTH_JSON` when auth is enabled.

## Cloud scripts (placeholders only)

Scripts such as `deploy-cloud-run.sh` and `setup-secrets-and-iam.sh` expect:

| Variable | Example |
| --- | --- |
| `PROJECT_ID` | your GCP project id |
| `REGION` | e.g. `us-central1` |
| `SERVICE` | e.g. `pred-sys-sky` |
| `OWNER_USER` / `OWNER_PASS` | your test accounts |

```bash
export PROJECT_ID=your-gcp-project
export REGION=us-central1
# … only if you intentionally pursue cloud packaging
```

No organization-specific accounts are required or assumed by this public repo.

## Local Docker (optional)

```bash
# from repo root — generate reports first if you need baked artifacts
python -m src.cli run
docker build -t pred-sys-sky-futbol:local .
```

Again: **local CLI + optional web host is the supported path.**
