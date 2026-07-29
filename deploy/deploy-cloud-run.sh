#!/usr/bin/env bash
# Full deploy: Artifact Registry repo + Cloud Build → Cloud Run
set -euo pipefail

PROJECT="${PROJECT_ID:?Set PROJECT_ID to your GCP project}"
REGION="${REGION:-us-central1}"
SERVICE="${SERVICE:-pred-sys-sky}"
REPO="${REPO:-pred-sys-sky}"
SECRET_ID="${SECRET_ID:-pred-sky-basic-auth-json}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

cd "$ROOT"

echo "==> Auth check (gcloud account with rights on $PROJECT)"
ACCOUNT="$(gcloud config get-value account 2>/dev/null || true)"
echo "    account=$ACCOUNT project=$(gcloud config get-value project 2>/dev/null || true)"
if ! gcloud auth print-access-token >/dev/null 2>&1; then
  echo "ERROR: gcloud credentials expired or missing."
  echo "Run interactively:"
  echo "  gcloud auth login"
  echo "  gcloud auth application-default login"
  echo "  gcloud config set project \"$PROJECT\""
  exit 1
fi

gcloud config set project "$PROJECT" --quiet
gcloud config set run/region "$REGION" --quiet

gcloud services enable \
  run.googleapis.com \
  secretmanager.googleapis.com \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com \
  --project="$PROJECT" --quiet

# Artifact Registry
if ! gcloud artifacts repositories describe "$REPO" --location="$REGION" --project="$PROJECT" &>/dev/null; then
  gcloud artifacts repositories create "$REPO" \
    --repository-format=docker \
    --location="$REGION" \
    --description="Pred_sys_sKy Cloud Run images" \
    --project="$PROJECT" --quiet
fi

if ! gcloud secrets describe "$SECRET_ID" --project="$PROJECT" &>/dev/null; then
  echo "ERROR: Secret $SECRET_ID missing. Run ./deploy/setup-secrets-and-iam.sh first."
  exit 1
fi

SHORT_SHA="$(git rev-parse --short HEAD 2>/dev/null || date -u +%Y%m%d%H%M%S)"
echo "==> Submitting Cloud Build SHORT_SHA=$SHORT_SHA"

gcloud builds submit \
  --project="$PROJECT" \
  --config=cloudbuild.yaml \
  --substitutions=SHORT_SHA="$SHORT_SHA",_REGION="$REGION",_SERVICE="$SERVICE",_REPO="$REPO",_SECRET="$SECRET_ID" \
  --quiet

URL="$(gcloud run services describe "$SERVICE" --region="$REGION" --project="$PROJECT" --format='value(status.url)')"
echo "==> Deployed: $URL"
echo "==> Health (no auth): curl -sS $URL/api/health"
echo "==> Ready (auth):     curl -sS -u 'USER:PASS' $URL/api/ready"
echo "==> E2E hosted:       HOST_URL=$URL ./deploy/e2e-hosted.sh"
